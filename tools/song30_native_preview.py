#!/usr/bin/env python3
"""Manufacture provisional Song30 in the unmodified RS1 SPC driver.

Outputs include copyrighted game music and MUST remain outside this repository.
Only the aggregate report is suitable for review and commit. Requires numpy and
an external backend built by song30_native/build_backend.py. No ROM is modified.
"""
import argparse
import ctypes as C
import json
from pathlib import Path
import struct
import wave

import numpy as np
import song30_representability as source

LENGTHS = [192,144,96,64,72,48,32,36,24,16,12,8,6,4,3]
PROGRAM = [0x06,0x21,0x20,0x20]
PITCH = [14,38,2,2]
VOLUME = [120,165,105,115]
VOLUME_REF = [7,8,9,9]
PAN = [64,80,32,100]
ECHO = [True,False,True,True]
BASE_TEMPO = 2*0.0045*256/0.01325


def tempo(ae):
    return round(BASE_TEMPO*ae/4096)


def encode(tracks):
    body = bytearray(16)
    metadata = []
    for ch, track in enumerate(tracks):
        start = len(body)
        struct.pack_into('<H', body, ch*2, 0x2000+start)
        if ch == 0:
            body.extend([0xD2,tempo(4096),0xD8,60,0xE6,70,0])
        body.extend([0xF3,PROGRAM[ch],0xD4,VOLUME[ch],0xD6,PAN[ch],0xF4,0,
                     0xE7 if ECHO[ch] else 0xE8])
        octave, marker, previous = None, None, None
        pending_hold = False
        volume = VOLUME[ch]
        segments, controls = [], []
        tick = 0
        for event in track['events']:
            if event['kind'] == 'command':
                op = event['opcode']
                if op == 0x9B:
                    marker = len(body)
                    octave = None
                elif op == 0xA5:
                    assert marker is not None
                    body.extend([0xF1,(0x2000+marker)&255,(0x2000+marker)>>8])
                    break
                elif op == 0x9F:
                    volume = round(VOLUME[ch]*(event['raw'][1]&15)/VOLUME_REF[ch])
                    assert 0 <= volume <= 255
                    body.extend([0xD4,volume])
                    controls.append(dict(tick=tick, kind='volume', value=volume))
                elif op == 0xAE:
                    ae = event['raw'][1]+256*event['raw'][2]
                    body.extend([0xD2,tempo(ae)])
                    controls.append(dict(tick=tick, kind='tempo', value=tempo(ae), source=ae))
                elif op == 0xA1:
                    pending_hold = True
                continue
            pitch = event['pitch']
            tied = pending_hold and pitch is not None and previous == (pitch,volume)
            # A1 suppresses reset of the next note; rest still clears WSC envelopes.
            if pending_hold and pitch is not None:
                source.require(tied, 'unhandled A1 pitch/volume transition')
            parts = source.duration_parts(event['duration']*2,LENGTHS)
            source.require(parts is not None, 'unrepresentable duration')
            if pitch is not None:
                next_octave, key = divmod(pitch+PITCH[ch],12)
                if octave != next_octave:
                    body.extend([0xEB,next_octave])
                    octave = next_octave
            for i,part in enumerate(parts):
                kind = 'rest' if pitch is None else 'tie' if tied or i else 'note'
                code = 12 if kind == 'rest' else 13 if kind == 'tie' else key
                body.append(code*15+LENGTHS.index(part))
                segments.append(dict(pc=0x2000+len(body), kind=kind, tick=tick,
                                     duration=part, opcode=body[-1],
                                     pitch=None if pitch is None else pitch+PITCH[ch]-10,
                                     source_offset=event['offset']))
                tick += part
            previous = None if pitch is None else (pitch,volume)
            pending_hold = False
        source.require(tick == 10530 and marker is not None, 'track form')
        metadata.append(dict(channel=ch, start=0x2000+start, end=0x2000+len(body),
                             marker=0x2000+marker, segments=segments, controls=controls))
    source.require(len(body)<=4096,'sequence overlaps fixed samples')
    return bytes(body),metadata


def initial(sfc, seq=None, original_song=0x15, minimal=True):
    ram=bytearray(65536)
    offset=0x20602
    while True:
        length,dest=struct.unpack_from('<HH',sfc,offset)
        offset+=4
        if not length:
            source.require(dest==0x0800,'bootstrap entry')
            break
        ram[dest:dest+length]=sfc[offset:offset+length]
        offset+=length
    sampleptr=0x4800
    samples=[]
    assignments=struct.unpack_from('<16H',sfc,0x24980+original_song*32)
    if minimal:
        source.require(assignments[:2]==(1,8),'Battle2 roles')
        assignments=assignments[:2]
    for slot,ident in enumerate(assignments):
        if not ident:
            continue
        ix=ident-1
        off=int.from_bytes(sfc[0x248c0+3*ix:0x248c3+3*ix],'little')-0x28000
        length=source.word(sfc,off)
        ram[sampleptr:sampleptr+length]=sfc[off+2:off+2+length]
        loop=sampleptr+source.word(sfc,0x25180+2*ix)
        struct.pack_into('<HH',ram,0x1f80+slot*4,sampleptr,loop)
        ram[0x1e60+slot]=sfc[0x25200+ix]
        ram[0x1ec0+slot*2:0x1ec2+slot*2]=sfc[0x25240+ix*2:0x25242+ix*2]
        samples.append(dict(program=slot+32, sample_id=ident, start=sampleptr,
                            end=sampleptr+length, bytes=length, loop=loop,
                            tuning=sfc[0x25200+ix], adsr=list(sfc[0x25240+ix*2:0x25242+ix*2]),
                            sha256=source.digest(sfc[off+2:off+2+length])))
        sampleptr+=length
    if seq is None:
        off=int.from_bytes(sfc[0x24800+3*original_song:0x24803+3*original_song],'little')-0x28000
        length=source.word(sfc,off)
        seq=sfc[off+2:off+2+length]
    source.require(len(seq)<=0x1000 and sampleptr<=0xc000,'RAM overlap')
    ram[0x2000:0x2000+len(seq)]=seq
    state=bytearray(0x10200)
    state[:33]=b'SNES-SPC700 Sound File Data v0.30'
    state[33:37]=bytes([26,26,26,30])
    struct.pack_into('<H',state,37,0x0800)
    state[43]=255
    state[0x100:0x10100]=ram
    state[0x1016c]=0x60
    return state,samples


class Engine:
    def __init__(self, path):
        self.lib=C.CDLL(str(path.resolve()))
        for name in ['init_spc','play_spc']:
            getattr(self.lib,name).argtypes=[C.c_void_p,C.c_int]
            getattr(self.lib,name).restype=C.c_char_p
        self.lib.get_ram.restype=C.POINTER(C.c_ubyte)
        self.lib.set_trace.argtypes=[C.c_char_p]
        self.lib.snapshot.argtypes=[C.c_void_p]

    def load(self, data):
        error=self.lib.init_spc(bytes(data),len(data))
        if error:
            raise RuntimeError(error)

    def play(self, frames):
        pcm=np.empty((frames,2),dtype=np.int16)
        error=self.lib.play_spc(pcm.ctypes.data,frames*2)
        if error:
            raise RuntimeError(error)
        return pcm

    def start(self, data):
        self.load(data)
        self.play(12000)
        for port,value in [(1,0x15),(2,15),(3,0),(0,1)]:
            self.lib.put_port(port,value)
        for _ in range(10000):
            if self.lib.get_port(0)==1:
                break
            self.play(1)
        else:
            raise RuntimeError('original driver did not acknowledge command')
        self.lib.put_port(1,0)
        self.lib.put_port(0,0)
        for _ in range(1000):
            self.play(1)
            if self.lib.get_ram()[0x8e]:
                break
        else:
            raise RuntimeError('original driver did not start music')
        # Capture before first note. Exporting an arbitrary mid-note DSP state
        # would lose internal BRR/envelope/echo state in the standard SPC format.
        source.require(self.lib.get_pc()==0x14b6,'unexpected capture point')
        output=bytearray(0x10200)
        self.lib.snapshot((C.c_ubyte*len(output)).from_buffer(output))
        return output

    def trace(self, path):
        self.lib.set_trace(None if path is None else str(path).encode())


def expanded(meta):
    result=list(meta['segments'])
    for traversal in [1,2]:
        result.extend([dict(e,tick=e['tick']+8424*traversal)
                       for e in meta['segments'] if e['tick']>=2106])
    return result


def verify_trace(path, metadata):
    events=[[] for _ in range(4)]
    pitches=[[] for _ in range(4)]
    kon=[[] for _ in range(4)]
    koff=[[] for _ in range(4)]
    dsp={}
    for line in path.read_text().splitlines():
        v=line.split(',')
        if v[0]=='C':
            pc=int(v[2],16)
            ch=int(v[4])//2
            source.require(ch<4,'unexpected fifth voice')
            if pc==0x0a62:
                events[ch].append(dict(clock=int(v[1]),opcode=int(v[7]),duration=int(v[8]),pc=int(v[9])))
            elif pc==0x0a8f:
                pitches[ch].append(int(v[3]))
        else:
            reg=int(v[2],16);value=int(v[3]);clock=int(v[1])
            dsp[reg]=value
            if reg in [0x4c,0x5c]:
                source.require(not(value&0xf0),'unexpected upper voice KON/KOFF')
                for ch in range(4):
                    if value&(1<<ch):
                        (kon if reg==0x4c else koff)[ch].append(clock)
    summary=[]
    for ch,meta in enumerate(metadata):
        expected=expanded(meta)[:len(events[ch])]
        source.require(len(events[ch])>len(meta['segments'])*1.5,'insufficient loop playback')
        source.require(expected[-1]['tick']>=18954,'second loop end not reached')
        for a,b in zip(events[ch],expected):
            source.require(all(a[k]==b[k] for k in ['opcode','duration','pc']),f'native sequence mismatch ch{ch}')
        expected_pitches=[e['pitch'] for e in expected if e['kind']=='note']
        source.require(pitches[ch]==expected_pitches,f'native pitch mismatch ch{ch}')
        source.require(len(kon[ch])==len(expected_pitches),f'KON count mismatch ch{ch}')
        # A duration partition/A1 continuation must not generate KOFF or KON.
        # Check the interval across each tie boundary, leaving original-driver
        # 2-tick release before the final span end intact.
        ties_checked=0
        attack_index=-1
        for i,e in enumerate(expected):
            if e['kind']=='note':
                attack_index+=1
            if e['kind']!='tie':
                continue
            source.require(attack_index>=0,'tie without prior attack')
            a=kon[ch][attack_index];b=events[ch][i]['clock']
            source.require(not any(a < t <= b for t in koff[ch]),f'KOFF before tie ch{ch}')
            ties_checked+=1
        summary.append(dict(channel=ch,segments=len(expected),note_attacks=len(kon[ch]),
                            ties_checked=ties_checked,last_tick=expected[-1]['tick'],
                            sequence_mismatches=0,pitch_mismatches=0,unexpected_tie_key_events=0))
    source.require([dsp.get(0x04+16*c) for c in range(4)]==PROGRAM,'DSP source numbers')
    source.require(dsp.get(0x4d)==13,'echo channel mask')
    return summary,events


def verify_timing(metadata, events):
    controls=[dict(tick=0,value=tempo(4096),source=4096)]
    for meta in metadata:
        for event in meta['controls']:
            if event['kind']!='tempo':
                continue
            controls.append(event)
            if event['tick']>=2106:
                controls.extend(dict(event,tick=event['tick']+8424*n) for n in [1,2])
    controls.sort(key=lambda e:e['tick'])

    def elapsed(tick,native):
        total=0
        for i,e in enumerate(controls):
            end=min(tick,controls[i+1]['tick'] if i+1<len(controls) else tick)
            if end>e['tick']:
                unit=0.0045*256/e['value'] if native else 0.01325*4096/e['source']/2
                total+=(end-e['tick'])*unit
        return total

    result=[]
    for ch,meta in enumerate(metadata):
        actual=events[ch]
        expected=expanded(meta)[:len(actual)]
        origin=actual[0]['clock']/1024000
        measured=[e['clock']/1024000-origin for e in actual]
        native_errors=[t-elapsed(e['tick'],True) for t,e in zip(measured,expected)]
        wsc_errors=[t-elapsed(e['tick'],False) for t,e in zip(measured,expected)]
        source.require(max(abs(x) for x in native_errors)<0.01,'native timer deviation')
        source.require(max(abs(x) for x in wsc_errors)<0.075,'WSC real-time drift')
        boundaries=[]
        for tick in [2106,10530,18954]:
            i=next(i for i,e in enumerate(expected) if e['tick']==tick)
            boundaries.append(dict(tick=tick,native_seconds=measured[i],
                                   wsc_continuous_reference_seconds=elapsed(tick,False)))
        result.append(dict(channel=ch,native_model_max_error_seconds=max(abs(x) for x in native_errors),
                           wsc_continuous_reference_max_error_seconds=max(abs(x) for x in wsc_errors),
                           loop_boundaries=boundaries))
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sfc',type=Path,required=True)
    ap.add_argument('--wsc',type=Path,required=True)
    ap.add_argument('--backend',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    out=args.output.resolve()
    source.require(not out.is_relative_to(Path(__file__).resolve().parents[1]),'private output must be outside repository')
    out.mkdir(parents=True,exist_ok=True)
    sfc=source.identified(args.sfc,0x100000,source.SFC_SHA)
    wsc=source.identified(args.wsc,0x400000,source.WSC_SHA)
    _,tracks=source.decode_wsc(wsc)
    seq,metadata=encode(tracks)
    (out/'song30.sequence').write_bytes(seq)
    (out/'private-metadata.json').write_text(json.dumps(metadata))
    initial_state,samples=initial(sfc,seq)
    engine=Engine(args.backend)
    state=engine.start(initial_state)
    state[0x2e:0x2e+32]=b'RS1 Song30 4-voice provisional'.ljust(32,b'\0')
    state[0x4e:0x4e+32]=b'Romancing SaGa SFC driver'.ljust(32,b'\0')
    state[0xa9:0xac]=b'128'
    state[0xac:0xb1]=b'00000'
    (out/'song30-provisional.spc').write_bytes(state)
    # Reload the saved artifact, so the validated PCM is reproducible from SPC.
    engine.load(state)
    engine.trace(out/'private-native.trace')
    pcm=engine.play(32000*128)
    engine.trace(None)
    checks,events=verify_trace(out/'private-native.trace',metadata)
    timing=verify_timing(metadata,events)
    # Original driver code, fixed samples, and loaded dynamic samples remain
    # byte-identical throughout execution (runtime tables are separate).
    ram=bytes(engine.lib.get_ram()[:65536])
    for start,end in [(0x0800,0x1b03),(0x3000,0x4800),(0x4800,samples[-1]['end'])]:
        source.require(ram[start:end]==initial_state[0x100+start:0x100+end],'driver/sample mutation')
    with wave.open(str(out/'song30-provisional.wav'),'wb') as f:
        f.setparams((2,2,32000,0,'NONE','not compressed'))
        f.writeframes(pcm.tobytes())
    report=dict(status='provisional real-driver listening baseline; not final adoption',
                source_roms=dict(sfc=source.SFC_SHA,wsc=source.WSC_SHA),
                sequence=dict(bytes=len(seq),sha256=source.digest(seq),start=0x2000,
                              end_exclusive=0x2000+len(seq),remaining_bytes=4096-len(seq),
                              track_bytes=[m['end']-m['start'] for m in metadata]),
                dynamic_samples=samples,echo_region=[0xc000,0xe800],
                choices=dict(program=PROGRAM,pitch_correction=PITCH,volume=VOLUME,
                             volume_reference=VOLUME_REF,pan=PAN,echo=ECHO,
                             tempo={str(x):tempo(x) for x in [3962,4015,4069,4096]},
                             source_tick_seconds=0.01325,sfc_timer_seconds=0.0045,
                             duration_multiplier=2),
                native_verification=checks,timing_verification=timing,
                audio=dict(sample_rate=32000,seconds=128,channels=2,
                           peak=int(np.max(np.abs(pcm.astype(np.int32)))),
                           clipped_samples=int(np.sum((pcm==32767)|(pcm==-32768))),
                           rms=float(np.sqrt(np.mean(pcm.astype(float)**2)))),
                artifacts={name:dict(bytes=(out/name).stat().st_size,sha256=source.digest((out/name).read_bytes()))
                           for name in ['song30-provisional.spc','song30-provisional.wav']},
                original_roms_modified=False,driver_modified=False,samples_modified=False,driver_and_sample_RAM_bytes_unchanged_after_playback=True,
                game_integration_tested=False,hardware_tested=False)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
