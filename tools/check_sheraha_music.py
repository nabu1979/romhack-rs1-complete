#!/usr/bin/env python3
"""Compact, local-only verifier for bounded Sheraha/native Song30 routing.

A complete runtime_cases.json is required for a PASS. Raw traces/ROMs/states
remain local. The existing transfer verifier is imported, never duplicated.
A sibling tools/check_song30_transfer.py is preferred for portable packaging.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import shutil
import tempfile

PINS = {
    'sfc': 'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
    'spc': 'be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff',
    'core': '177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
    'runner': '024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
}
CANDIDATE_SHA = '737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248'
PREDECESSOR_SHA = '8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77'
CPU_ABI = ('a', 'x', 'y', 'ps', 'd', 'dbr', 'sp', 'emulationMode')
LIMITS = [
    'Bounded prepared-state/input replays; no full-story traversal or Unit10 production approval.',
    'Native sequence/sample transfer and routing checked; no new human listening or musical approval.',
    'Supplied core and runner hashes verified; exact source-to-binary runtime-core provenance remains unproved.',
    'Diagnostic guard mutations and combat/equipment fixtures are declared separately from natural approach input.',
    'SPC/DSP execution and native sound workspace may differ after different songs or elapsed CPU cycles; no whole-machine equality claim.',
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def filehash(path):
    return sha(Path(path).read_bytes())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def lua_value(value):
    if isinstance(value, dict):
        return '{' + ','.join(key + '=' + lua_value(item) for key, item in value.items()) + '}'
    if isinstance(value, list):
        return '{' + ','.join(map(lua_value, value)) + '}'
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def word(data, offset):
    require(offset >= 0 and offset + 2 <= len(data), 'word outside dump')
    return int.from_bytes(data[offset:offset + 2], 'little')


def state(path):
    output = {}
    for line in Path(path).read_text().splitlines():
        key, value = line.split('=', 1)
        require(key not in output, 'duplicate state key ' + key)
        try:
            value = int(value)
        except ValueError:
            pass
        output[key] = value
    return output


def readtrace(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        fields = line.split('\t')
        require(len(fields) >= 3, 'short trace row')
        row = dict(index=int(fields[0]), frame=int(fields[1]), tag=fields[2])
        detail = []
        for field in fields[3:]:
            if '=' in field:
                key, value = field.split('=', 1)
                require(key not in row, 'duplicate trace field ' + key)
                row[key] = value
            elif field:
                detail.append(field)
        if detail:
            row['detail'] = detail
        rows.append(row)
    return rows


def load_transfer():
    root = Path(__file__).resolve()
    choices = [root.with_name('check_song30_transfer.py'),
               root.parents[2] / 'rs1-song30-transfer/tools/check_song30_transfer.py']
    path = next((p for p in choices if p.is_file()), None)
    require(path is not None, 'place committed check_song30_transfer.py beside this checker')
    spec = importlib.util.spec_from_file_location('sheraha_transfer_checks', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # The natural observer appends an unkeyed FINAL reason; packet checks are unchanged.
    mod.readtrace = readtrace
    return mod, path


TRANSFER, TRANSFER_PATH = load_transfer()


def dump(directory, name, size=None):
    data = (Path(directory) / name).read_bytes()
    require(size is None or len(data) == size, name + ' dump size')
    return data


def diff_offsets(left, right):
    require(len(left) == len(right), 'compared lengths differ')
    return {i for i, (a, b) in enumerate(zip(left, right)) if a != b}


def unchanged_except(left, right, allowed, label):
    differences = diff_offsets(left, right)
    unexpected = differences - set(allowed)
    require(not unexpected, label + ' unexpected bytes ' + ','.join(f'{x:05X}' for x in sorted(unexpected)[:12]))
    return differences


def cpu_equal(left, right, label, keys=CPU_ABI):
    for key in keys:
        require(left['cpu.' + key] == right['cpu.' + key], label + ' ABI ' + key)


def native_return_abi(directory, number):
    prefix = f'request{number:02d}'
    before = state(Path(directory) / (prefix + '_before.state'))
    after = state(Path(directory) / (prefix + '_return.state'))
    cpu_equal(before, after, prefix, ('a', 'x', 'y', 'd', 'dbr', 'emulationMode'))
    require(after['cpu.sp'] == before['cpu.sp'] + 3, prefix + ' native RTL stack')
    expected_p = (before['cpu.ps'] & ~0x82) | (0x80 if before['cpu.dbr'] & 128 else 0) | (2 if before['cpu.dbr'] == 0 else 0)
    require(after['cpu.ps'] == expected_p, prefix + ' original PLB flags')
    a = dump(directory, prefix + '_before.ram', 0x20000)
    b = dump(directory, prefix + '_return.ram', 0x20000)
    sp = after['cpu.sp']
    require(a[sp + 1:0x1F20] == b[sp + 1:0x1F20], prefix + ' caller live stack')
    return before, after, a, b


def nonmusic_request(directory, number):
    prefix = f'request{number:02d}'
    _, after_cpu, before, after = native_return_abi(directory, number)
    command = before[0x1701]
    require(before[0x1700] == 1 and command >= 0x80, prefix + ' nonmusic request contract')
    require(after[0x1700] == 0 and before[0x1705] == after[0x1705], prefix + ' nonmusic completion')
    require(before[:0x1200] == after[:0x1200] and before[0x1FF00:] == after[0x1FF00:], prefix + ' protected gameplay')
    writes = TRANSFER.pairs(Path(directory) / (prefix + '_writes.bin'))
    reads = TRANSFER.pairs(Path(directory) / (prefix + '_reads.bin'))
    expected = [(3, before[0x1703]), (2, before[0x1702]), (1, command), (0, 1), (1, 0), (0, 0)]
    require(writes == expected and reads == [(0, 0), (0, 1)], prefix + ' native nonmusic packets')
    require(not dump(directory, prefix + '_markers.tsv'), prefix + ' nonmusic transfer phases')
    counts = dict(line.split('=', 1) for line in (Path(directory) / (prefix + '_counts.txt')).read_text().splitlines())
    require(all(int(counts.get(key, 0)) == 0 for key in ('COPY2', 'COPY3', 'MOVE')), prefix + ' nonmusic loader executed')
    prior = dump(directory, prefix + '_before.spcram', 0x10000)
    current = dump(directory, prefix + '_return.spcram', 0x10000)
    require(prior[0x800:0x1B03] == current[0x800:0x1B03] and prior[0x3000:0x4800] == current[0x3000:0x4800], prefix + ' fixed SPC content')
    return dict(request=number, kind='native_sfx_or_fade', command=f'{command:02X}', packets=len(writes), caller_return=f'{after_cpu["cpu.k"]:02X}:{after_cpu["cpu.pc"]:04X}', ABI=True)


def native_control_request(directory, number):
    prefix = f'request{number:02d}'
    _, returned, before, after = native_return_abi(directory, number)
    command = before[0x1700]
    require(command in (0xF0, 0xF2), prefix + ' unknown native control command')
    if command == 0xF2:
        require(before[0x1701:0x1704] == bytes(3), prefix + ' native reset control parameters')
    require(after[0x1700] == 0, prefix + ' native reset completion')
    require(before[:0x1200] == after[:0x1200] and before[0x1FF00:] == after[0x1FF00:], prefix + ' reset protected state')
    require(TRANSFER.pairs(Path(directory) / (prefix + '_writes.bin')) == [(3, before[0x1703]), (2, before[0x1702]), (1, before[0x1701]), (0, command), (0, 0)], prefix + ' original reset packets')
    require(TRANSFER.pairs(Path(directory) / (prefix + '_reads.bin')) == [(0, 0), (0, command)], prefix + ' original reset acknowledgements')
    require(not dump(directory, prefix + '_markers.tsv'), prefix + ' reset unexpected loader phases')
    return dict(request=number, kind='native_original_control', command=f'{command:02X}', caller_return=f'{returned["cpu.k"]:02X}:{returned["cpu.pc"]:04X}', ABI=True)


def check_requests(directory, original, accepted, stop_native=False):
    rows = readtrace(Path(directory) / 'trace.tsv')
    before = [row for row in rows if row['tag'] == 'BEFORE']
    returned = [row for row in rows if row['tag'] == 'RETURN']
    require([r['index'] for r in before] == list(range(1, len(before) + 1)), 'native request numbering')
    require([r['index'] for r in returned] == list(range(1, len(returned) + 1)), 'native return numbering')
    require(len(before) == len(returned) + (1 if stop_native else 0), 'unfinished native request')
    results = []
    for row in returned:
        number = row['index']
        request = dump(directory, f'request{number:02d}_before.ram', 0x20000)
        if request[0x1700] != 1:
            results.append(native_control_request(directory, number))
        elif request[0x1701] < 0x80:
            item = TRANSFER.reqcheck(Path(directory), number, request[0x1701], original, accepted)
            item.update(request=number, kind='native_music')
            results.append(item)
        else:
            results.append(nonmusic_request(directory, number))
    return results


def normalize_wram(address):
    if 0x7E0000 <= address <= 0x7FFFFF:
        return address - 0x7E0000
    require(0 <= address < 0x20000, 'wrapper write outside WRAM')
    return address


def wrapper_checks(directory):
    directory = Path(directory)
    rows = readtrace(directory / 'trace.tsv')
    entries = [row for row in rows if row['tag'] == 'WRAPPER_ENTRY']
    logs = []
    for line in (directory / 'wrapper_writes.tsv').read_text().splitlines():
        fields = line.split('\t')
        logs.append((int(fields[0]), normalize_wram(int(fields[1], 16)), int(fields[2], 16)))
    require(all(1 <= index <= len(entries) for index, _, _ in logs), 'unmatched wrapper writes')
    output = []
    for index, entry in enumerate(entries, 1):
        number = entry['index'] + 1
        prefix = f'request{number:02d}_before'
        source = f'wrapper{index}_entry'
        left = state(directory / (source + '.state'))
        right = state(directory / (prefix + '.state'))
        cpu_equal(left, right, source)
        for key in left:
            if key.startswith('cpu.') and key not in ('cpu.k', 'cpu.pc', 'cpu.cycleCount'):
                require(left[key] == right[key], source + ' full CPU ' + key)
        require(right['cpu.k'] == 4 and right['cpu.pc'] == 0x8004, source + ' native tail entry')
        require(left['cpu.emulationMode'] == 'false', source + ' native mode')
        a = dump(directory, source + '.ram', 0x20000)
        b = dump(directory, prefix + '.ram', 0x20000)
        sp = left['cpu.sp']
        expected_values = [left['cpu.ps'], left['cpu.a'] >> 8, left['cpu.a'] & 255,
                           left['cpu.x'] >> 8, left['cpu.x'] & 255, left['cpu.y'] >> 8, left['cpu.y'] & 255]
        expected = [(sp - i, value) for i, value in enumerate(expected_values)]
        actual = [(address, value) for n, address, value in logs if n == index]
        rewritten = a[0x1701] != b[0x1701]
        if rewritten:
            require((a[0x1700], a[0x1701], b[0x1701]) == (1, 2, 0x30), source + ' only Song02 to30 rewrite')
            expected.append((0x1701, 0x30))
        require(actual == expected, source + ' exact wrapper writes')
        differences = unchanged_except(a, b, [address for address, _ in expected], source)
        require(a[sp + 1:0x1F20] == b[sp + 1:0x1F20], source + ' live stack')
        output.append(dict(wrapper=index, request=number, request_before=f'{a[0x1701]:02X}', request_after=f'{b[0x1701]:02X}', rewritten=rewritten, ABI=True, exact_writes=len(actual), changed_bytes=len(differences), used_stack_bytes=7))
    return output


def check_identity(directory, spec, work, fixture, args):
    directory = Path(directory)
    identity = json.loads((directory / 'identity.json').read_text())
    result = json.loads((directory / 'result.json').read_text())
    require(identity['exit_code'] == 0, directory.name + ' runtime exit')
    expected_diagnostics = spec.get('diagnostic_count', 0)
    require(identity['diagnostic_count'] == expected_diagnostics, directory.name + ' runtime diagnostics')
    require(not expected_diagnostics or spec.get('diagnostic_exception'), directory.name + ' undocumented diagnostic exception')
    log = (directory / 'runner.log').read_text()
    require(not any(x in log for x in ('LuaException', 'stack traceback', 'Script failed', 'assertion failed')), directory.name + ' runner error')
    require(log.count('Uninitialized memory read') == expected_diagnostics, directory.name + ' diagnostic log count')
    artifacts = identity['artifacts']
    actual_names = {p.name for p in directory.iterdir() if p.is_file() and p.name != 'identity.json'}
    require(set(artifacts) == actual_names, directory.name + ' artifact inventory')
    records = []
    for name, digest in sorted(artifacts.items()):
        require(Path(name).name == name, 'unsafe artifact name')
        path = directory / name
        require(filehash(path) == digest, directory.name + ' changed artifact ' + name)
        records.append([name, path.stat().st_size, digest])
    for key in ('core', 'runner'):
        require(identity['inputs'][key] == {'sha256': PINS[key], 'bytes': getattr(args, key).stat().st_size}, directory.name + ' runtime identity ' + key)
    expected_rom = fixture['output_sha256'] if spec['role'] == 'target' else fixture['predecessor_sha256']
    require(identity['inputs']['rom']['sha256'] == expected_rom, directory.name + ' ROM identity')
    observer = directory / 'observer.lua'
    require(identity['inputs']['observer.lua'] == {'sha256': filehash(observer), 'bytes': observer.stat().st_size}, directory.name + ' copied observer identity')
    require(filehash(observer) == spec.get('observer_sha256', filehash(Path(__file__).with_name('unit9_sheraha_music_probe.lua'))), directory.name + ' pinned observer version')
    for key, path in [('runner.py', Path(__file__).with_name('run_sheraha_music.py')),
                      ('job.lua', directory / 'job.lua')]:
        require(identity['inputs'][key] == {'sha256': filehash(path), 'bytes': path.stat().st_size}, directory.name + ' source identity ' + key)
    require((directory / 'job.lua').read_text() == 'return ' + lua_value(identity['config']) + '\n', directory.name + ' job/config identity')
    source = Path(identity['config']['state'])
    require(identity['inputs']['state'] == {'sha256': filehash(source), 'bytes': source.stat().st_size}, directory.name + ' source state identity')
    if source.is_relative_to(work):
        for suffix in ('.ram', '.spcram', '.dsp', '.state'):
            require(source.with_suffix(suffix).read_bytes() == (directory / ('restored' + suffix)).read_bytes(), directory.name + ' exact source lineage ' + suffix)
    if 'source_sha256' in spec:
        require(identity['inputs']['state']['sha256'] == spec['source_sha256'], directory.name + ' pinned source state')
    if 'config' in spec:
        cfg_path = Path(spec['config'])
        if not cfg_path.is_absolute():
            cfg_path = work / cfg_path
        require(identity['inputs']['config'] == {'sha256': filehash(cfg_path), 'bytes': cfg_path.stat().st_size}, directory.name + ' config file identity')
        expected_config = json.loads(cfg_path.read_text())
        actual_config = {k: v for k, v in identity['config'].items() if k not in ('output', 'state')}
        require(actual_config == expected_config, directory.name + ' config semantics')
    if 'config_sha256' in spec:
        require(identity['inputs']['config']['sha256'] == spec['config_sha256'], directory.name + ' pinned config')
    for key, value in spec.get('result', {}).items():
        require(result.get(key) == value, directory.name + ' result ' + key)
    require(result['active'] is False, directory.name + ' active native service at stop')
    rows = readtrace(directory / 'trace.tsv')
    require(rows and rows[-1]['tag'] == 'FINAL', directory.name + ' final observation')
    require(result['requests'] == len([r for r in rows if r['tag'] == 'BEFORE']), directory.name + ' request count')
    return identity, result, dict(artifact_count=len(records), artifact_bytes=sum(r[1] for r in records), directory_sha256=sha(canonical(records)), identity_sha256=filehash(directory / 'identity.json'), source_state_sha256=identity['inputs']['state']['sha256'], config_sha256=identity['inputs']['config']['sha256'], observer_sha256=identity['inputs']['observer.lua']['sha256'])


def check_setup(directory, spec, config):
    lines = (Path(directory) / 'setup.tsv').read_text().splitlines()
    allowed = spec.get('setup_labels', [])
    expected = []
    if config.get('equipment'):
        expected += [('initial_equipment', 0x45 + i, value) for i, value in enumerate(config['equipment'])]
    if config.get('combat_setup'):
        values = [(0x1600E, 1 if config['mode'] == 'defeat' else 999), (0x16010, 999), (0x1700E, 50 if config['mode'] == 'victory' else 40000)]
        for address, value in values:
            expected += [('combat_fixture', address, value & 255), ('combat_fixture', address + 1, value >> 8)]
        for i in range(8):
            expected += [('combat_fixture', 0x16016 + i, 4 if i == 3 else 99), ('combat_fixture', 0x1601E + i, 4 if i == 3 else 99)]
        expected += [('combat_fixture', 0x16054, 15), ('combat_rng', 0x1FF08, 83), ('combat_rng', 0x1FF09, 9)]
    for key, label in [('mutations', 'isolated_guard'), ('guard_at_stub', 'isolated_guard_after_dispatch')]:
        expected += [(label, address, value & 255) for address, value in config.get(key, [])]
    actual = []
    for line in lines:
        frame, label, address, old, value = line.split('\t')
        require(label in allowed, 'undeclared setup label ' + label)
        actual.append((label, int(address, 16), int(value, 16)))
    require(sorted(actual) == sorted(expected), 'setup writes differ from declared config')
    restored = bytearray(dump(directory, 'restored.ram', 0x20000))
    for line in lines:
        frame, label, address, old, value = line.split('\t')
        if label != 'isolated_guard_after_dispatch':
            offset = int(address, 16)
            require(restored[offset] == int(old, 16), 'setup previous byte')
            restored[offset] = int(value, 16)
    require(bytes(restored) == dump(directory, 'setup.ram', 0x20000), 'undeclared initial setup WRAM change')
    return dict(writes=len(actual), labels=sorted(set(a[0] for a in actual)), no_music_or_port_injection=not any(0x1700 <= a[1] <= 0x179F for a in actual))


def natural_approach(directory, role):
    rows = readtrace(Path(directory) / 'trace.tsv')
    before = [r for r in rows if r['tag'] == 'BEFORE']
    require(len(before) == 3, 'natural approach request count')
    require([int(r['request'][2:4], 16) for r in before] == [0x83, 0x8C, 0x30 if role == 'target' else 2], 'natural approach command order')
    require([r['tag'] for r in rows].count('FRONT_A') == 1 and [r['tag'] for r in rows].count('CHOICE_WAIT') == 1, 'natural approach input/choice')
    require(any(r['tag'] == 'NATIVE_DISPATCH' for r in rows), 'natural VM dispatch snapshot missing')
    for row, top in [(before[1], '8085'), (before[2], '80BC')]:
        require(row['vm'] == 'A0D31D' and row['vtop'] == top and row['scope'] == '5A04' and row['context'] == '0108C709000000010000000000000000', 'natural request provenance')
    return dict(natural_requests=['83', '8C', '30' if role == 'target' else '02'], native_vm='1D:D3A0', start_vm_return='80BC', fade_vm_return='8085', scope='5A04', pending_context='0108C709000000010000000000000000')


def paired_boundary(left, right, left_snapshot, right_snapshot=None, rewrite=False, sound_workspace=False, compare_cpu=True):
    right_snapshot = right_snapshot or left_snapshot
    a = dump(left, left_snapshot + '.ram', 0x20000)
    b = dump(right, right_snapshot + '.ram', 0x20000)
    ca, cb = state(Path(left) / (left_snapshot + '.state')), state(Path(right) / (right_snapshot + '.state'))
    if compare_cpu:
        cpu_equal(ca, cb, 'paired native boundary')
        for key in ca:
            if key.startswith('cpu.') and key != 'cpu.cycleCount':
                require(ca[key] == cb[key], 'paired full CPU ' + key)
    # The native VM's JSL target is decoded from the corresponding ROM.
    require(a[0x16B2:0x16B6] == bytes.fromhex('22048004') and b[0x16B2:0x16B6] == bytes.fromhex('22048024'), 'paired native JSL stub target')
    allowed = {0x16B5}
    sp = cb['cpu.sp']
    allowed.update(range(sp - 6, sp + 1))
    if rewrite:
        require((a[0x1701], b[0x1701]) == (2, 0x30), 'paired intended song rewrite')
        allowed.add(0x1701)
    if sound_workspace:
        allowed.update(range(0x1700, 0x17A0))
    differences = unchanged_except(a, b, allowed, 'paired WRAM ' + left_snapshot)
    require(a[sp + 1:0x1F20] == b[sp + 1:0x1F20], 'paired live stack')
    return dict(left=Path(left).name, right=Path(right).name, snapshot=left_snapshot, right_snapshot=right_snapshot, CPU_ABI=compare_cpu, changed_wram_bytes=len(differences), allowed_regions=['native_VM_JSL_bank_16B5_04_to24', 'seven_used_wrapper_stack_bytes'] + (['request1701_02_to30'] if rewrite else []) + (['native_sound_workspace_1700..179F'] if sound_workspace else []), SPC_DSP='independently verified; cycle-dependent state not pair-masked')


def paired_exact(left, right, names):
    for name in names:
        require(dump(left, name) == dump(right, name), 'paired exact ' + name)
    return dict(left=Path(left).name, right=Path(right).name, exact_artifacts=len(names), names=names, masked_bytes=0)


def paired_lifecycle(left, right):
    left, right = Path(left), Path(right)
    a, b = dump(left, 'final.ram', 0x20000), dump(right, 'final.ram', 0x20000)
    regions = [(0, 0x1200, 'persistent_gameplay_inventory_field'), (0x15F0, 0x15F4, 'battle_command_result'),
               (0x16000, 0x18000, 'battle_actor_state'), (0x1FF00, 0x20000, 'private_context_scope')]
    for start, end, label in regions:
        require(a[start:end] == b[start:end], 'paired lifecycle ' + label)
    for address in (0x1705, 0x13F6):
        require(a[address] == b[address], 'paired lifecycle final music ' + hex(address))
    ar, br = readtrace(left / 'trace.tsv'), readtrace(right / 'trace.tsv')
    commands = lambda rows: [r['request'][:8] for r in rows if r['tag'] == 'BEFORE']
    require(commands(ar) == commands(br), 'paired lifecycle command sequence')
    lifecycle_tags = {'BATTLE_ENTRY', 'CLEANUP', 'FIELD_RESTORE', 'AWARD_ENTRY', 'STORE_ENTRY', 'AWARD_RETURN', 'NPC_RETURN', 'ORIGINAL_INIT'}
    project = lambda rows: [(r['tag'], r['scope'], r['context'], r['result'], r['B8B9']) for r in rows if r['tag'] in lifecycle_tags]
    require(project(ar) == project(br), 'paired lifecycle scope/result/award sequence')
    ra, rb = json.loads((left / 'result.json').read_text()), json.loads((right / 'result.json').read_text())
    require({k: v for k, v in ra.items() if k not in ('frames', 'wrapper')} == {k: v for k, v in rb.items() if k not in ('frames', 'wrapper')}, 'paired lifecycle outcome counters')
    return dict(left=left.name, right=right.name, comparison='explicit_semantic_regions_not_whole_machine_equality', exact_regions=[dict(start=f'{a:05X}', end_exclusive=f'{b:05X}', purpose=c) for a, b, c in regions], commands=commands(ar), exact_lifecycle_events=len(project(ar)), final_music=f'{a[0x1705]:02X}', private_context_cleared=a[0x1FF00:0x1FF12] == bytes(18), full_wram_changed_bytes=len(diff_offsets(a, b)), exact_changed_ranges=diff_runs(a, b), noncompared_state='Other WRAM is not declared equal. Only 1700..179F is classified as native sound workspace and 16B5 as the ROM-decoded native target bank; all other differing addresses remain causally unresolved. SPC/DSP independently verified through native transfer checks.')


def semantic_negatives(directory, original, accepted, request=3):
    prefix = f'request{request:02d}'
    cases = [('sequence', prefix + '_return.spcram', 0x2050), ('driver', prefix + '_return.spcram', 0x900),
             ('fixed_sample', prefix + '_return.spcram', 0x3200), ('sample', prefix + '_return.spcram', 0x4820),
             ('loop', prefix + '_return.spcram', 0x1F82), ('tuning', prefix + '_return.spcram', 0x1E60),
             ('ADSR', prefix + '_return.spcram', 0x1EC0), ('port_payload', prefix + '_writes.bin', 19),
             ('port_ack', prefix + '_reads.bin', 3), ('caller_live_stack', prefix + '_return.ram', 0x1F1E)]
    output = []
    for label, filename, offset in cases:
        with tempfile.TemporaryDirectory(prefix='sheraha-check-negative-') as tmp:
            target = Path(tmp)
            for source in Path(directory).iterdir():
                if source.is_file() and (source.name.startswith(prefix) or source.name == 'trace.tsv'):
                    shutil.copyfile(source, target / source.name)
            path = target / filename
            data = bytearray(path.read_bytes()); data[offset] ^= 1; path.write_bytes(data)
            try:
                TRANSFER.reqcheck(target, request, 0x30, original, accepted)
            except ValueError as error:
                output.append(dict(case=label, status='REJECTED', reason=str(error)))
            else:
                raise ValueError('semantic mutation accepted ' + label)
    return output


def check_case(work, name, spec, fixture, args, original, accepted):
    directory = work / name
    identity, result, evidence = check_identity(directory, spec, work, fixture, args)
    config = identity['config']
    setup = check_setup(directory, spec, config)
    requests = check_requests(directory, original, accepted, bool(config.get('stop_native')))
    wrappers = wrapper_checks(directory)
    require(result['wrapper'] == len(wrappers), name + ' wrapper count')
    if 'rewrites' in spec:
        require(sum(w['rewritten'] for w in wrappers) == spec['rewrites'], name + ' rewrite count')
    before = [r for r in readtrace(directory / 'trace.tsv') if r['tag'] == 'BEFORE']
    if 'commands' in spec:
        require([r['request'][2:4] for r in before] == spec['commands'], name + ' command list')
    source_path = Path(config['state'])
    try:
        source_reference = str(source_path.relative_to(work))
    except ValueError:
        source_reference = spec.get('source_label', 'external_prepared_state')
    output = dict(result=result, checked_snapshot_bytes=spec.get('ram', {}), config={k: v for k, v in config.items() if k not in ('output', 'state')}, source_state=dict(reference=source_reference, sha256=identity['inputs']['state']['sha256']), diagnostics=dict(count=identity['diagnostic_count'], exception=spec.get('diagnostic_exception'), first_read_addresses=re.findall(r'Uninitialized memory read: \$(\w+)', (directory / 'runner.log').read_text())[:12]), setup=setup, requests=requests, wrappers=wrappers, evidence=evidence)
    if spec.get('natural_approach'):
        require(not setup['writes'], name + ' natural approach has setup writes')
        output['natural_approach'] = natural_approach(directory, spec['role'])
    for snapshot, expectations in spec.get('ram', {}).items():
        data = dump(directory, snapshot + '.ram', 0x20000)
        for address, expected in expectations.items():
            offset = int(address, 16)
            value = bytes.fromhex(expected)
            require(data[offset:offset + len(value)] == value, name + ' ' + snapshot + ' RAM ' + address)
    for tag, count in spec.get('tags', {}).items():
        require(sum(r['tag'] == tag for r in readtrace(directory / 'trace.tsv')) == count, name + ' tag ' + tag)
    return output


def routing_negatives(left, right):
    left, right = Path(left), Path(right)
    mutations = [
        ('wrapper_A', 'request03_before.state', 'cpu.a', wrapper_checks),
        ('wrapper_P', 'request03_before.state', 'cpu.ps', wrapper_checks),
        ('wrapper_live_stack', 'request03_before.ram', 0x1F1E, wrapper_checks),
        ('wrapper_context_write', 'request03_before.ram', 0x1FF04, wrapper_checks),
        ('wrapper_wrong_song', 'request03_before.ram', 0x1701, wrapper_checks),
        ('wrapper_extra_write', 'wrapper_writes.tsv', None, wrapper_checks),
        ('paired_A', 'request03_before.state', 'cpu.a', None),
        ('paired_gameplay_byte', 'request03_before.ram', 0x45, None),
    ]
    output = []
    for label, filename, offset, check in mutations:
        with tempfile.TemporaryDirectory(prefix='sheraha-routing-negative-') as tmp:
            target = Path(tmp)
            for source in right.iterdir():
                if source.is_file() and source.suffix in ('.ram', '.state', '.tsv'):
                    shutil.copyfile(source, target / source.name)
            path = target / filename
            if isinstance(offset, str):
                lines = path.read_text().splitlines()
                lines = [f'{offset}={int(line.split("=", 1)[1]) ^ 1}' if line.startswith(offset + '=') else line for line in lines]
                path.write_text('\n'.join(lines) + '\n')
            elif offset is None:
                path.write_text(path.read_text() + '2\t7E1711\t01\n')
            else:
                data = bytearray(path.read_bytes()); data[offset] ^= 1; path.write_bytes(data)
            try:
                if check:
                    check(target)
                else:
                    paired_boundary(left, target, 'request03_before', rewrite=True)
            except ValueError as error:
                output.append(dict(case=label, status='REJECTED', reason=str(error)))
            else:
                raise ValueError('routing mutation accepted ' + label)
    return output


def diff_runs(left, right):
    offsets = sorted(diff_offsets(left, right))
    runs = []
    for offset in offsets:
        if runs and runs[-1][1] == offset:
            runs[-1][1] += 1
        else:
            runs.append([offset, offset + 1])
    def category(start, end):
        if start == 0x16B5 and end == 0x16B6:
            return 'verified_ROM_decoded_native_JSL_bank'
        if 0x1700 <= start and end <= 0x17A0:
            return 'native_sound_workspace'
        return 'unresolved_native_or_timing_residual_no_cause_claim'
    return [dict(start=f'{start:05X}', end_exclusive=f'{end:05X}', bytes=end-start, predecessor=left[start:end].hex().upper(), target=right[start:end].hex().upper(), classification=category(start, end)) for start, end in runs]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('work', 'sfc', 'spc', 'core', 'runner'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    for key, pin in PINS.items():
        require(filehash(getattr(args, key)) == pin, key + ' pinned input identity')
    work = args.work.resolve()
    manifest_path = args.manifest or work / 'runtime_cases.json'
    require(manifest_path.is_file(), 'runtime_cases.json is required; no final PASS without all declared lifecycle traces')
    manifest = json.loads(manifest_path.read_text())
    require(manifest.get('schema') == 'rs1-sheraha-music-runtime-cases-v1', 'runtime manifest schema')
    fixture = json.loads((work / 'fixture.json').read_text())
    require(filehash(work / 'target.sfc') == fixture['output_sha256'] == CANDIDATE_SHA, 'candidate fixture identity')
    require(fixture['predecessor_sha256'] == PREDECESSOR_SHA, 'predecessor fixture identity')
    original = args.sfc.read_bytes()
    accepted = args.spc.read_bytes()[256:65792]
    require(len(accepted) == 0x10000, 'accepted SPC RAM size')
    cases = manifest['cases']
    require(cases, 'no declared cases')
    results = {name: check_case(work, name, spec, fixture, args, original, accepted) for name, spec in cases.items()}
    comparisons = []
    for pair in manifest.get('pairs', []):
        require(pair['left'] in cases and pair['right'] in cases, 'pair outside checked cases')
        left, right = work / pair['left'], work / pair['right']
        if pair['kind'] == 'exact':
            comparisons.append(paired_exact(left, right, pair['files']))
        elif pair['kind'] == 'lifecycle':
            comparisons.append(paired_lifecycle(left, right))
        else:
            require(pair['kind'] == 'native_boundary', 'unknown pair kind')
            comparisons.append(paired_boundary(left, right, pair['snapshot'], pair.get('right_snapshot'), pair.get('rewrite', False), pair.get('sound_workspace', False), pair.get('compare_cpu', True)))
    negatives = []
    if manifest.get('semantic_negative_source'):
        source = manifest['semantic_negative_source']
        require(source['case'] in cases, 'negative source outside checked cases')
        negatives = semantic_negatives(work / source['case'], original, accepted, source.get('request', 3))
    if manifest.get('routing_negative_pair'):
        pair = manifest['routing_negative_pair']
        require(pair['left'] in cases and pair['right'] in cases, 'routing negative pair outside checked cases')
        negatives += routing_negatives(work / pair['left'], work / pair['right'])
    complete = manifest.get('complete') is True
    if complete:
        required = set(manifest.get('required_coverage', []))
        covered = {item for spec in cases.values() for item in spec.get('coverage', [])}
        require(required and required <= covered, 'incomplete declared lifecycle coverage')
        require(negatives, 'semantic negative tests required')
        require(any(spec.get('natural_approach') and spec['role'] == 'target' for spec in cases.values()), 'natural target approach required')
        require(comparisons, 'paired baseline comparison required')
    has_exceptions = any(result['diagnostics']['count'] for result in results.values())
    final_status = 'BOUNDED_NATURAL_SHERAHA_ROUTING_VERIFIED_WITH_DIAGNOSTIC_EXCEPTION' if has_exceptions else 'BOUNDED_NATURAL_SHERAHA_SONG30_ROUTING_PASS'
    report = dict(schema='rs1-sheraha-music-runtime-evidence-v1', status=final_status if complete else 'INCOMPLETE_LIFECYCLE_NOT_FINAL_PASS', inputs=PINS, candidate_sha256=fixture['output_sha256'], predecessor_sha256=fixture['predecessor_sha256'], checker_sha256=filehash(Path(__file__)), transfer_checker_sha256=filehash(TRANSFER_PATH), manifest_sha256=filehash(manifest_path), summary=dict(cases=len(results), artifact_count=sum(r['evidence']['artifact_count'] for r in results.values()), all_case_artifacts_sha256=sha(canonical([[name, result['evidence']['directory_sha256'], result['evidence']['identity_sha256']] for name, result in sorted(results.items())])), completed_native_services=sum(len(r['requests']) for r in results.values()), wrapper_calls=sum(len(r['wrappers']) for r in results.values()), song30_rewrites=sum(sum(w['rewritten'] for w in r['wrappers']) for r in results.values()), semantic_mutations_rejected=len(negatives), diagnostics_total=sum(r['diagnostics']['count'] for r in results.values()), diagnostic_exception_cases=[n for n, r in results.items() if r['diagnostics']['count']]), runs=results, paired_checks=comparisons, semantic_negative_guards=negatives, limits=LIMITS + manifest.get('limits', []))
    output = work / 'runtime_evidence.json'
    if args.verify_only:
        require(json.loads(output.read_text()) == report, 'saved aggregate mismatch')
    else:
        output.write_text(json.dumps(report, indent=2) + '\n')
    print(report['status'], len(results), 'cases', sum(r['evidence']['artifact_count'] for r in results.values()), 'hashed artifacts')


if __name__ == '__main__':
    main()
