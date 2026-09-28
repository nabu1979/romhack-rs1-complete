#!/usr/bin/env python3
"""Bounded, read-only WSC song30 / SFC sequence representability probe.

Requires the identified, user-provided ROMs and unicorn==2.1.4.
Default output contains aggregates, hashes and code locations, not music data.
Optional private output contains copyrighted sequence data: keep it outside Git.
The SFC core stream is an analysis specimen, NOT a playable/final conversion.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import struct

SFC_SHA = 'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
WSC_SHA = '82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
SONG_START, SONG_END = 0x330000, 0x330C3C
# Only commands actually present in song30; reject anything else.
WIDTH = {0x80:1, 0x82:2, 0x8F:2, 0x94:1, 0x95:1, 0x9B:1,
         0x9D:2, 0x9E:2, 0x9F:2, 0xA1:1, 0xA5:1, 0xAB:2, 0xAE:3}
HANDLERS = {0x80:0x185A, 0x82:0x196A, 0x8F:0x1AD9, 0x94:0x1B6C,
            0x95:0x1B77, 0x9B:0x188F, 0x9D:0x1BFE, 0x9E:0x1C0F,
            0x9F:0x1C20, 0xA1:0x1C64, 0xA5:0x1BD2, 0xAB:0x1D1E,
            0xAE:0x1D41}
SPC_FILE_BASE = 0x1FE06  # file offset = this + SPC address, for bootstrap driver


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def jhash(obj) -> str:
    return digest(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identified(path: Path, size: int, sha: str) -> bytes:
    raw = path.read_bytes()
    require(len(raw) == size and digest(raw) == sha, f'ROM identity mismatch: {path.name}')
    return raw


def word(data, offset):
    return int.from_bytes(data[offset:offset+2], 'little')


def decode_wsc(wsc):
    block = wsc[SONG_START:SONG_END]
    require(wsc[0x3400D8:0x3400DC] == bytes.fromhex('0000f300'), 'song30 pointer')
    starts = list(struct.unpack_from('<4H', block))
    require(starts == [0xD, 0x1B8, 0x5D2, 0x878], 'track starts')
    tracks = []
    for ch, (start, end) in enumerate(zip(starts, starts[1:]+[len(block)])):
        pos, tick, events = start, 0, []
        loop_tick, loop_offset = None, None
        while pos < end:
            op = block[pos]
            width = 2 if op < 0x80 else WIDTH[op]
            require(pos + width <= end, 'truncated event')
            raw = block[pos:pos+width]
            e = dict(offset=pos, tick=tick, raw=list(raw))
            if op < 0x80:
                require(raw[1] != 0, 'zero duration requires separate tick analysis')
                e.update(kind='rest' if op == 0x7F else 'note', pitch=None if op == 0x7F else op,
                         duration=raw[1])
                tick += raw[1]
            else:
                e.update(kind='command', opcode=op)
                if op == 0x9B:
                    require(loop_offset is None, 'multiple markers')
                    loop_offset, loop_tick = pos, tick
            events.append(e)
            pos += width
            if op == 0x80:
                break
        require(loop_offset is not None and events[-2]['opcode'] == 0xA5, 'unexpected loop structure')
        require(bytes(b for e in events for b in e['raw']) == block[start:pos], 'token roundtrip')
        tracks.append(dict(channel=ch, start=start, bound=end, parsed_end=pos, events=events,
                           loop_offset=loop_offset, intro_ticks=loop_tick,
                           loop_ticks=tick-loop_tick, first_pass_ticks=tick))
    return block, tracks


def model_fetch_trace(track, loop_returns=2):
    by_pos = {e['offset']:e for e in track['events']}
    pos, marker, returns, fetches, notes = track['start'], None, 0, [], []
    tick = 0
    for _ in range(20000):
        e = by_pos[pos]
        fetches.append([pos, e['raw']])
        if e['kind'] != 'command':
            notes.append([pos, e['pitch'], e['duration'], tick])
            tick += e['duration']
        elif e['opcode'] == 0x9B:
            marker = pos  # original handler stores cursor BEFORE advancing past 9B
        elif e['opcode'] == 0xA5:
            returns += 1
            if returns == loop_returns:
                return fetches, notes
            require(marker is not None, 'missing marker')
            pos = marker
            continue
        elif e['opcode'] == 0x80:
            raise ValueError('stop opcode unexpectedly reachable')
        pos += len(e['raw'])
    raise ValueError('model budget exhausted')


def native_wsc_replay(wsc, block, track):
    """Execute ORIGINAL 16-bit x86 parser bytes, skipping the wait/envelope stage.

    This fixture verifies bytecode parsing, immediate command writes and cursor
    looping. It does not run the game's interrupt scheduler or synthesize audio.
    """
    import unicorn
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_ES,
                                  UC_X86_REG_SS, UC_X86_REG_SP, UC_X86_REG_SI,
                                  UC_X86_REG_BX, UC_X86_REG_IP)
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x100000)
    uc.mem_write(0x40000, wsc[0x340000:0x350000])
    uc.mem_write(0x20000, wsc[0x330000:0x340000])
    for reg, value in [(UC_X86_REG_CS, 0x4000), (UC_X86_REG_DS, 0),
                       (UC_X86_REG_ES, 0x2000), (UC_X86_REG_SS, 0),
                       (UC_X86_REG_SP, 0xF000), (UC_X86_REG_SI, 0x240)]:
        uc.reg_write(reg, value)
    # Four isolated channel fixtures. Only current track selector differs.
    uc.mem_write(0x444, bytes([track['channel']]))
    fetches, notes, states = [], [], []
    selected_fields = [0, 4, 5, 0x0C, 0x0E, 0x0F, 0x10, 0x11, 0x2E, 0x34, 0x38, 0x39]
    expected_state = bytearray(64)
    expected_timing = [0]
    counters = dict(returns=0, instructions=0, tick=0)

    def hook(machine, address, size, _):
        counters['instructions'] += 1
        if address == 0x4112A:
            pos = machine.reg_read(UC_X86_REG_BX)
            require(track['start'] <= pos < track['parsed_end'], 'native cursor escaped track')
            op = block[pos]
            width = 2 if op < 0x80 else WIDTH[op]
            fetches.append([pos, list(block[pos:pos+width])])
            operand = block[pos+1] if width > 1 else None
            if op == 0x82:
                expected_state[0x2E] = operand
            elif op == 0x8F:
                expected_state[5] = operand
                expected_state[0] |= 4
            elif op == 0x94:
                expected_state[0] |= 4
            elif op == 0x95:
                expected_state[0] &= 0xFB
            elif op == 0x9D:
                expected_state[0x0E] = expected_state[0x0F] = operand
            elif op == 0x9E:
                expected_state[0x10] = expected_state[0x11] = operand
            elif op == 0x9F:
                expected_state[0x0C] = (operand & 15)*17
            elif op == 0xA1:
                expected_state[0] |= 0x18
            elif op == 0xAB:
                expected_state[0x34] = (operand & 15)<<4 if operand & 16 else (15-operand)&15
            elif op == 0xAE:
                expected_timing[0] = word(block, pos+1)
            elif op == 0x9B:
                struct.pack_into('<H', expected_state, 0x38, pos-track['start'])
            if op == 0xA5:
                counters['returns'] += 1
                if counters['returns'] == 2:
                    machine.emu_stop()
        elif address == 0x41218:
            pos, raw = fetches[-1]
            require(raw[0] < 0x80, 'note boundary without note')
            duration = machine.mem_read(0x244, 1)[0]
            pitch = None if raw[0] == 0x7F else machine.mem_read(0x26F, 1)[0]
            cursor = word(machine.mem_read(0x247, 2), 0)
            require(cursor == pos-track['start']+2, 'native cursor advance')
            notes.append([pos, pitch, duration, counters['tick']])
            counters['tick'] += duration
            state = list(machine.mem_read(0x240, 0x40))
            expected_state[0] &= 0xE7
            expected_state[4] = raw[1]
            require(all(state[i] == expected_state[i] for i in selected_fields),
                    f'native immediate state-write mismatch at {pos:04X}')
            require(word(machine.mem_read(0x474, 2), 0) == expected_timing[0], 'native timing-word mismatch')
            states.append(state)
            machine.emu_stop()

    uc.hook_add(UC_HOOK_CODE, hook)
    for _ in range(5000):
        uc.emu_start(0x41107, 0x50000, count=20000)
        require(uc.reg_read(UC_X86_REG_SP) == 0xF000, 'unbalanced native stack')
        if counters['returns'] == 2:
            break
        require(uc.reg_read(UC_X86_REG_IP) == 0x1218, 'native instruction budget/stop failure')
    require(counters['returns'] == 2, 'native replay budget exhausted')
    expected_fetches, expected_notes = model_fetch_trace(track)
    require(fetches == expected_fetches, 'native/model fetch mismatch')
    require(notes == expected_notes, 'native/model pitch/duration/tick mismatch')
    return dict(emulator='Unicorn '+unicorn.__version__, instructions=counters['instructions'],
                fetched_events=len(fetches), note_or_rest_events=len(notes),
                logical_ticks=counters['tick'], loop_returns_observed=2, mismatches=0,
                fetch_trace_sha256=jhash(fetches), note_trace_sha256=jhash(notes),
                post_note_channel_state_sha256=jhash(states), stack_balanced=True,
                immediate_control_fields_compared=selected_fields, global_timing_word_compared=True)


def duration_parts(total, lengths):
    # Fewest native length tokens; longer first is a deterministic tie breaker.
    best = [()] + [None]*total
    for n in range(1, total+1):
        for length in sorted(lengths, reverse=True):
            if length <= n and best[n-length] is not None:
                trial = (length,) + best[n-length]
                if best[n] is None or len(trial) < len(best[n]):
                    best[n] = trial
    return best[total]


def make_sfc_core(tracks, lengths):
    """Measure notes/rests/octaves/ties/gotos only. All sound controls excluded.

    Technical test choice: SFC internal pitch index equals source numeric pitch;
    this preserves semitone intervals, NOT proven absolute audible pitch/timbre.
    WSC time unit is scaled by two, NOT a selected hardware tempo policy.
    """
    body = bytearray(16)
    metadata = []
    for track in tracks:
        start = len(body)
        struct.pack_into('<H', body, 2*track['channel'], 0x2000+start)
        octave = None
        marker = None
        token_counts = Counter()
        expected_segments = []
        tick = 0
        for e in track['events']:
            if e['kind'] == 'command':
                if e['opcode'] == 0x9B:
                    marker = len(body)
                    octave = None  # explicitly re-establish after each back edge
                elif e['opcode'] == 0xA5:
                    require(marker is not None, 'SFC missing loop label')
                    body.extend([0xF1, (0x2000+marker)&255, (0x2000+marker)>>8])
                    token_counts['goto'] += 1
                    break
                continue
            pitch = e['pitch']
            parts = duration_parts(e['duration']*2, lengths)
            require(parts is not None, 'SFC length not expressible')
            if pitch is not None:
                new_octave, key = divmod(pitch+10, 12)
                if octave != new_octave:
                    body.extend([0xEB, new_octave])
                    octave = new_octave
                    token_counts['octave'] += 1
            for i, part in enumerate(parts):
                kind = 'rest' if pitch is None else 'note' if i == 0 else 'tie'
                key_code = 12 if pitch is None else key if i == 0 else 13
                body.append(key_code*15 + lengths.index(part))
                token_counts[kind] += 1
                expected_segments.append([kind, pitch, part, tick])
                tick += part
        metadata.append(dict(start=start, end=len(body), marker=marker,
                             counts=dict(token_counts), expected=expected_segments))
    return bytes(body), metadata


def verify_sfc_core(core, metadata, tracks, lengths):
    # Independent consumer: decode the emitted bytes, following a real back edge.
    results = []
    for ch, (meta, track) in enumerate(zip(metadata, tracks)):
        pc = word(core, ch*2)-0x2000
        octave, held_pitch, tick, returns = None, None, 0, 0
        segments, first, second = [], None, None
        marker_segment = None
        for _ in range(20000):
            require(meta['start'] <= pc < meta['end'], 'SFC branch escaped track')
            if pc == meta['marker'] and marker_segment is None:
                marker_segment = len(segments)
            op = core[pc]
            pc += 1
            if op < 0xD2:
                key, duration_index = divmod(op, 15)
                duration = lengths[duration_index]
                if key < 12:
                    require(octave is not None, 'SFC octave undefined')
                    held_pitch = octave*12+key-10
                    kind = 'note'
                elif key == 13:
                    require(held_pitch is not None, 'SFC tie without pitch')
                    kind = 'tie'
                else:
                    held_pitch = None
                    kind = 'rest'
                segments.append([kind, held_pitch, duration, tick])
                tick += duration
            elif op == 0xEB:
                octave = core[pc]
                pc += 1
            elif op == 0xF1:
                dest = word(core, pc)-0x2000
                require(dest == meta['marker'], 'SFC loop target mismatch')
                returns += 1
                if returns == 1:
                    first = list(segments)
                    require(first == meta['expected'], 'SFC emitted schedule mismatch')
                    source_onsets = [[e['pitch'],e['tick']*2] for e in track['events'] if e['kind']=='note']
                    emitted_onsets = [[s[1],s[3]] for s in first if s[0]=='note']
                    require(source_onsets == emitted_onsets, 'SFC/source note-onset mismatch')
                else:
                    second = segments[len(first):]
                    break
                pc = dest
            else:
                raise ValueError(f'unexpected core command {op:02x}')
        require(returns == 2, 'SFC replay did not complete second loop')
        expected_loop = [s.copy() for s in first[marker_segment:]]
        shift = track['loop_ticks']*2
        for row in expected_loop:
            row[3] += shift
        require(second == expected_loop, 'SFC second-loop schedule drift')
        results.append(dict(first_pass_segments=len(first), second_loop_segments=len(second),
                            first_pass_ticks=sum(s[2] for s in first),
                            loop_ticks=sum(s[2] for s in second),
                            original_source_note_onsets_compared=len(source_onsets), mismatches=0))
    return results


def bootstrap_blocks(sfc):
    offset, result = 0x20602, []
    for _ in range(32):
        length, dest = struct.unpack_from('<HH', sfc, offset)
        if length == 0:
            require(dest == 0x800, 'SPC bootstrap entry')
            return result
        result.append(dict(header_file_offset=offset, size=length, spc_start=dest,
                           spc_end_exclusive=dest+length,
                           sha256=digest(sfc[offset+4:offset+4+length])))
        offset += 4+length
    raise ValueError('bootstrap table termination')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sfc', type=Path, required=True)
    ap.add_argument('--wsc', type=Path, required=True)
    ap.add_argument('--summary', type=Path, required=True)
    ap.add_argument('--private-output', type=Path)
    args = ap.parse_args()
    sfc = identified(args.sfc, 0x100000, SFC_SHA)
    wsc = identified(args.wsc, 0x400000, WSC_SHA)
    if args.private_output:
        root = Path(__file__).resolve().parents[1]
        require(not args.private_output.resolve().is_relative_to(root), 'private output must be outside repository')
    block, tracks = decode_wsc(wsc)
    for op, handler in HANDLERS.items():
        require(word(wsc, 0x3417DE+(op-0x80)*2) == handler, 'WSC handler mismatch')
    # SFC original command dispatch, length reader and needed handlers.
    anchors = {0xA56:'8d00cd0f9ef806f6f419d457',
               0xC0B:'a8d21cfdf631192df630192ddd5cfdf68c19',
               0x100F:'fd3f1f0cc810b004db07d4086f',
               0xF31:'d5c1036f'}
    for address, raw in anchors.items():
        require(sfc[SPC_FILE_BASE+address:SPC_FILE_BASE+address+len(bytes.fromhex(raw))] == bytes.fromhex(raw), 'SFC anchor mismatch')
    for op, handler in {0xEB:0xF31, 0xF1:0x100F}.items():
        require(word(sfc, SPC_FILE_BASE+0x1930+(op-0xD2)*2) == handler, 'SPC RET dispatch target mismatch')
    lengths = list(sfc[SPC_FILE_BASE+0x19F4:SPC_FILE_BASE+0x1A03])
    require(lengths == [192,144,96,64,72,48,32,36,24,16,12,8,6,4,3], 'native length table')
    native = [native_wsc_replay(wsc, block, t) for t in tracks]
    core, metadata = make_sfc_core(tracks, lengths)
    verified = verify_sfc_core(core, metadata, tracks, lengths)
    boot = bootstrap_blocks(sfc)
    next_block = min(b['spc_start'] for b in boot if b['spc_start'] >= 0x2000)
    require(next_block == 0x3000, 'SPC next occupied bootstrap range changed')
    require(sfc[0x201D4:0x201DA] == bytes.fromhex('a200208e4221'), 'SFC sequence destination setup')
    durations = sorted({e['duration'] for t in tracks for e in t['events'] if 'duration' in e})
    summaries = []
    for t, cpu, meta, check in zip(tracks, native, metadata, verified):
        cmds = Counter(e['opcode'] for e in t['events'] if e['kind']=='command')
        summaries.append(dict(channel=t['channel'], source_start=t['start'], source_parsed_end=t['parsed_end'],
                              source_bound=t['bound'], token_count=len(t['events']),
                              note_or_rest_count=sum('duration' in e for e in t['events']),
                              loop_marker=t['loop_offset'], intro_ticks=t['intro_ticks'], loop_ticks=t['loop_ticks'],
                              first_pass_ticks=t['first_pass_ticks'],
                              command_counts={f'{k:02X}':v for k,v in sorted(cmds.items())},
                              native_parser=cpu, sfc_core_bytes=meta['end']-meta['start'],
                              sfc_core_token_counts=meta['counts'], sfc_core_verification=check))
    summary = dict(schema_version=1, scope='Unit5 partial: parser/control-flow and SFC structural core, not audio equivalence',
                   source_roms={'sfc':dict(size=len(sfc),sha256=digest(sfc)), 'wsc':dict(size=len(wsc),sha256=digest(wsc))},
                   wsc_song=dict(id=0x30, source_offset=SONG_START, bound=SONG_END,
                                 bounded_bytes=len(block),sha256=digest(block),
                                 unparsed_tail_bytes=len(block)-tracks[-1]['parsed_end'],
                                 used_commands=[f'{c:02X}' for c in sorted(set().union(*(Counter(e['opcode'] for e in t['events'] if e['kind']=='command') for t in tracks)))],
                                 native_driver_file_bank=0x340000, native_fixture_cs=0x4000,
                                 used_waveform_indices=sorted({e['raw'][1] for t in tracks for e in t['events'] if e.get('opcode')==0x82}),
                                 waveform_table_file_offset=0x340000+word(wsc,0x340E00),
                                 waveform_hashes={str(i):digest(wsc[0x340000+word(wsc,0x340E00)+16*i:0x340000+word(wsc,0x340E00)+16*(i+1)]) for i in [1,3]},
                                 timing_word_values=sorted({word(e['raw'],1) for t in tracks for e in t['events'] if e.get('opcode')==0xAE}),
                                 durations=durations),
                   sfc=dict(driver_transfer_header=0x20602,driver_spc_start=0x800,
                            duration_table_spc=0x19F4,duration_table=lengths,
                            command_pointer_table_spc=0x1930,command_width_table_spc=0x198C,
                            sequence_destination=0x2000,next_bootstrap_occupied_address=next_block,
                            gap_bytes=next_block-0x2000,bootstrap_blocks=boot,
                            unscaled_unrepresentable_durations=[d for d in durations if duration_parts(d,lengths) is None],
                            analysis_scale=2,core_bytes=len(core),core_sha256=digest(core),
                            core_includes_header_bytes=16,core_gap_margin=next_block-0x2000-len(core),
                            excluded=['tempo and hardware clock equivalence','instrument/waveform and tuning mapping',
                                      'envelope/pitch modulation/volume commands','driver runtime/DSP/audio validation',
                                      'music selection/upload integration']),
                   tracks=summaries,
                   status='PASS for bounded checks; Unit5 remains incomplete')
    if args.private_output:
        args.private_output.mkdir(parents=True,exist_ok=True)
        (args.private_output/'wsc_song30_ir.json').write_text(json.dumps(tracks,indent=2)+'\n')
        (args.private_output/'sfc_song30_structural_core.bin').write_bytes(core)
    args.summary.parent.mkdir(parents=True,exist_ok=True)
    args.summary.write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(status=summary['status'],tracks=len(tracks),
                          native_notes=sum(t['native_parser']['note_or_rest_events'] for t in summaries),
                          core_bytes=len(core),core_gap_margin=summary['sfc']['core_gap_margin']),indent=2))


if __name__ == '__main__':
    main()
