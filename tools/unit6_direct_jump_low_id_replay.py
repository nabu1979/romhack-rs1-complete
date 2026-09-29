"""Close the patched-ROM low original-ID gap in the existing Unit 6 fixture.

Reuse the original builder/helper/observer. Run only the 00FF matrix:
unpatched/patched candidate x active/inactive scope. Private ROMs and WRAM
snapshots stay outside git. This is not a production-hook or interrupt test.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

import unit6_direct_jump_replay as base

PARENT_COMMIT = 'e0359042de07e0302cdc5d1462552e1f055aa019'
BUILDER_SHA = 'f0d984c10d66bf1812bfeaa8360fd62379b9ddc2f28096f9c93f2846f88abea5'
OBSERVER_SHA = 'f4a1fb8d6f7b2d07d2c56cf8120d9d427ecfad34c13776d7a92d779a0f220309'
ROM_SHA = {
    'base': 'c7328ad8b7dd20b130e947638296fbef0b39021794a58b81cc42ad554be37099',
    'fixed': '9c4bca9e47f32e217c48d27bf21377cb5d4066ced8386330a90312ee401eeb61',
}
CASES = {
    'base_active': (False, False),
    'fixed_active': (True, False),
    'base_inactive': (False, True),
    'fixed_inactive': (True, True),
}
FIELDS = ('pc', 'a', 'x', 'y', 'p', 'd', 'db', 'sp', 'depth', 'current', 'mode', 'scope')
BOUNDARIES = {
    'classify': 'JUMP_CLASSIFY',
    'low_branch': 'EVENT_JUMP_BRANCH',
    'resolved': 'RESOLVE_DONE',
    'clear_done': 'WRAPPER_CLEAR_DONE',
}


def differences(a: bytes, b: bytes) -> list[dict]:
    assert len(a) == len(b) == 131072
    return [{'offset': f'{i:05X}', 'base': x, 'fixed': y}
            for i, (x, y) in enumerate(zip(a, b)) if x != y]


def verify(runs: Path) -> dict:
    rows = {name: base.parse(runs / name / 'trace.tsv') for name in CASES}
    executions = json.loads((runs / 'execution.json').read_text())
    diagnostics = {}
    for name, (fixed, inactive) in CASES.items():
        trace = rows[name]
        tags = [row['tag'] for row in trace]
        assert executions[name]['exit_code'] == 0
        log = (runs / name / 'runner.log').read_text()
        # A restored state can produce core memory-access-tracker diagnostics.
        # Preserve and count these, but reject every other log line (including
        # Lua exceptions). Empty logs are reported, never assumed.
        assert all(re.fullmatch(r'\[CPU\] Uninitialized memory read: \$[0-9A-F]{6}', line)
                   for line in log.splitlines()), (name, 'unexpected runner diagnostics')
        diagnostics[name] = {'bytes': len(log.encode()), 'native_uninitialized_read_lines': len(log.splitlines())}
        assert tags[-1] == 'FINISH' and 'TIMEOUT' not in tags, name
        assert tags.count('INJECT_AFTER') == 1
        assert tags.count('JUMP_HELPER') == int(fixed), (name, tags)
        assert 'NATIVE_JSL' not in tags and 'NATIVE_BRANCH' not in tags
        for tag in ('JUMP_CLASSIFY', 'EVENT_JUMP_BRANCH', 'EVENT_JUMP_RESOLVE',
                    'RESOLVE_CORE', 'RESOLVE_DONE', 'WRAPPER_CLEAR_DONE'):
            assert tags.count(tag) == 1, (name, tag, tags)
        core = base.first(trace, 'RESOLVE_CORE')
        assert core['x'] == '00FF' and core['depth'] == '00'
        resolved = base.first(trace, 'RESOLVE_DONE')
        assert resolved['current'] == '1A:E04E-E04F' and resolved['depth'] == '00'
        assert resolved['scope'] == ('0000' if inactive else '5A03')
        assert base.first(trace, 'WRAPPER_CLEAR_DONE')['scope'] == '0000'
        assert (runs / name / 'clear_done.ram').read_bytes() == (runs / name / 'final.ram').read_bytes()

    comparisons = {}
    for scope in ('active', 'inactive'):
        lhs, rhs = f'base_{scope}', f'fixed_{scope}'
        left, right = rows[lhs], rows[rhs]
        entry = base.first(left, 'JUMP_CLASSIFY')
        entry_sp = int(entry['sp'], 16)
        assert int(entry['p'], 16) & 0x20, 'helper assumes 8-bit accumulator here'
        # PHP/PHA are the only additional stack writes in this delegate path.
        saved_bytes = {entry_sp: int(entry['p'], 16), entry_sp - 1: int(entry['a'], 16) & 255}
        comparison = {}
        assert [r['tag'] for r in left] == [r['tag'] for r in right if r['tag'] != 'JUMP_HELPER']
        for name, tag in BOUNDARIES.items():
            lr, rr = base.first(left, tag), base.first(right, tag)
            assert all(lr[key] == rr[key] for key in FIELDS), (scope, tag, lr, rr)
            a = (runs / lhs / f'{name}.ram').read_bytes()
            b = (runs / rhs / f'{name}.ram').read_bytes()
            delta = differences(a, b)
            if name == 'classify':
                assert not delta, delta
            elif name == 'low_branch':
                assert all(int(d['offset'], 16) in saved_bytes for d in delta), (scope, name, delta)
                assert all(d['fixed'] == saved_bytes[int(d['offset'], 16)] for d in delta)
            elif name == 'resolved' and scope == 'inactive':
                # The reviewed environment leaves a popped stack byte differing
                # at this intermediate boundary. Record it exactly, never call
                # this full-WRAM equality. Adjacent bytes encode 00:893B/893E,
                # both in the original wait loop; interrupt-PC origin is an
                # inference, not a runtime write-provenance proof.
                assert delta == [{'offset': '01EEF', 'base': 0x3B, 'fixed': 0x3E}], delta
                assert a[0x1ef0:0x1ef2] == b[0x1ef0:0x1ef2] == bytes.fromhex('89 00')
            else:
                assert not delta, (scope, name, delta)
            sp = int(lr['sp'], 16)
            assert sp < 0x2000
            assert a[sp + 1:0x2000] == b[sp + 1:0x2000], (scope, name, 'live stack')
            assert all(int(d['offset'], 16) <= sp for d in delta), (scope, name, delta)
            comparison[name] = {
                'cpu_slot_scope_equal': True, 'cpu': {key: lr[key] for key in FIELDS},
                'live_stack_range': f'{sp + 1:04X}..1FFF', 'live_stack_equal': True,
                'full_wram_equal': not delta, 'wram_differences': delta,
            }
        comparisons[scope] = comparison
    for rom in ('base', 'fixed'):
        assert (runs / f'{rom}_active' / 'final.ram').read_bytes() == (runs / f'{rom}_inactive' / 'final.ram').read_bytes()
    return {
        'status': 'PASS bounded patched-ROM low-ID jump delegation',
        'cases': len(CASES), 'comparisons': comparisons,
        'active_inactive_final_wram_equal_within_each_rom': True,
        'all_runner_exit_codes_zero': True,
        'all_runner_logs_empty': all(value['bytes'] == 0 for value in diagnostics.values()),
        'runner_diagnostics': diagnostics,
        'lua_exceptions_or_unclassified_log_lines': 0,
        'all_runs_reached_explicit_finish': True,
        'intermediate_inactive_stack_difference': {
            'offset': '01EEF', 'base': '3B', 'fixed': '3E', 'boundary_sp': '1F05',
            'gone_at_final_boundary': True,
            'interpretation': 'Saved 00:893B versus 00:893E in the original wait loop; interrupt timing is inferred, not independently traced.',
        },
        'limitations': [
            'Only original target 00FF at depth0 from the existing private source is exercised.',
            'The unpatched baseline is the reviewed 9/23 connection PoC, not the stock SFC ROM.',
            'Any reported differences at popped stack bytes are retained; live-stack equality is not full-WRAM equality.',
            'This does not retest the prior overlay0412 cases or prove arbitrary low IDs/depths.',
            'Interrupt/reentry, final hook layout and failed-load live-caller lifetime remain open.',
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace', type=Path)
    parser.add_argument('--runs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    root, runs = args.workspace.resolve(), args.runs.resolve()
    tools = Path(__file__).resolve().parent
    poc = root / 'analysis/work/sheryl_event/connection_probe.sfc'
    state = root / 'analysis/work/sheryl_event/ui_fixed_return/state.mss'
    core = root / 'recovery/runtime/base/analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so'
    runner = root / 'analysis/work/runtime_restored/runner'
    observer = tools / 'unit6_direct_jump_low_id_probe.lua'
    builder = tools / 'unit6_direct_jump_replay.py'
    base_observer = tools / 'unit6_direct_jump_probe.lua'
    for path, expected in ((poc, base.POC), (state, base.STATE), (core, base.CORE),
                           (builder, BUILDER_SHA), (base_observer, OBSERVER_SHA)):
        assert base.digest(path) == expected, path
    identities = {key: base.digest(path) for key, path in {
        'poc_rom': poc, 'source_state': state, 'core': core, 'runner': runner,
        'base_builder': builder, 'base_observer': base_observer,
        'observer': observer, 'replay': Path(__file__).resolve(),
    }.items()}
    if not args.verify_only:
        runs.mkdir(parents=True, exist_ok=False)
        (runs / 'environment.json').write_text(json.dumps(identities, indent=2) + '\n')
        for kind in ('base', 'fixed'):
            rom = runs / f'{kind}.sfc'
            rom.write_bytes(base.build(poc.read_bytes(), kind == 'fixed'))
            assert base.digest(rom) == ROM_SHA[kind], kind
        left, right = (runs / 'base.sfc').read_bytes(), (runs / 'fixed.sfc').read_bytes()
        allowed = set(range(0x2172, 0x2176)) | set(range(0x7fdc, 0x7fe0)) | set(range(0x10bc00, 0x10bc00 + len(base.helper()))) | {0x10bd00}
        changed = [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
        assert all(i in allowed for i in changed)
        (runs / 'rom.json').write_text(json.dumps({'hashes': ROM_SHA, 'helper_bytes': len(base.helper()),
            'changed_offsets_base_to_fixed': [f'{i:06X}' for i in changed]}, indent=2) + '\n')
        executions = {}
        for name, (fixed, inactive) in CASES.items():
            directory = runs / name
            directory.mkdir()
            job = {'source': str(state), 'output': str(directory), 'ptr': base.ORIGINAL_SRC,
                'finish': base.ORIGINAL_SRC + 2, 'scope_control': inactive,
                'stop_at_native': False, 'base_observer': str(base_observer)}
            (directory / 'job.lua').write_text('return ' + base.lua(job) + '\n')
            with (directory / 'runner.log').open('w') as log:
                result = subprocess.run([str(runner), str(runs / ('fixed.sfc' if fixed else 'base.sfc')),
                    str(observer), '20'], cwd=root,
                    env=os.environ | {'RS1_UNIT6_DIRECT_JUMP_JOB': str(directory / 'job.lua')},
                    stdout=log, stderr=subprocess.STDOUT, timeout=30)
            executions[name] = {'exit_code': result.returncode}
            (runs / 'execution.json').write_text(json.dumps(executions, indent=2) + '\n')
            assert result.returncode == 0, (name, result.returncode)
    assert json.loads((runs / 'environment.json').read_text()) == identities
    report = verify(runs)
    report.update({'base_commit': PARENT_COMMIT, 'identities': identities,
        'probe_roms': json.loads((runs / 'rom.json').read_text()), 'files': {}})
    for name in CASES:
        for path in sorted((runs / name).iterdir()):
            report['files'][str(path.relative_to(runs))] = {'sha256': base.digest(path), 'bytes': path.stat().st_size}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'cases': report['cases'],
        'final_differences': {scope: data['clear_done']['wram_differences'] for scope, data in report['comparisons'].items()}}))


if __name__ == '__main__':
    main()
