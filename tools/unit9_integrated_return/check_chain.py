#!/usr/bin/env python3
"""Verify the saved, explicitly prepared acceptance and native return chain."""
import argparse, hashlib, json
from pathlib import Path

ROM = '0f11ff9606b5c502491519055787cbcaf8fd606e84ba7b711d922780a10c5393'
STATE = 'd4c1f31b87e206b3ba4eed76e4468d2a245c1a7d5812efa4725761333e2aba9e'
RAM = '4c966304ba295459ed5a7975c9679c1b19e3c37fdf06d410b0049f49bcf529af'
CORE = '177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER = '024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
CAPTURE = '450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7'
NAMES = ['01_acceptance', '02_upper_tunnel', '03_east_bend', '04_native_slide', '05_exit_drain', '06_stairs_surface', '07_shore_approach', '08_escape_pending', '09_shore_detour', '10_escape_pending']
DIAGNOSTICS = {'05_exit_drain': 3422, '08_escape_pending': 21535}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def need(v, message):
    if not v: raise ValueError(message)

def check(root):
    stages = []; previous = {'state': STATE, 'ram': RAM}; previous_cpu = None
    for index, name in enumerate(NAMES):
        d = root / name; pre = read(d/'preflight.json'); res = read(d/'result.json'); run = read(d/'runtime.json')
        for n, h in run['files'].items(): need(sha(d/n) == h, name+' executed '+n)
        for n, h in pre.get('prepared', pre.get('prepared_files')).items(): need(sha(d/n) == h, name+' prepared '+n)
        need(sha(d/'probe.sfc') == ROM and sha(d/'capture.lua') == CAPTURE, name+' ROM/capture')
        need(run['exit_code'] == 0 and not run['process_timeout'], name+' process')
        need(run['diagnostics'] == DIAGNOSTICS.get(name, 0), name+' diagnostic count')
        if index == 0:
            checked = read(d/'checked.json'); cfg = read(d/'job.json')
            for filename, expected in [('MesenCore.so', CORE), ('mesen_sfc_input_runner', RUNNER)]:
                declarations = [v for v in pre['inputs'].values() if Path(v['path']).name == filename]
                need(len(declarations) == 1, 'acceptance unique runtime input '+filename)
                declared = declarations[0]
                need(declared['sha256'] == expected and sha(Path(declared['path'])) == expected, 'acceptance exact runtime input '+filename)
            source_ram = Path(next(v['path'] for v in pre['inputs'].values() if v['sha256'] == RAM))
            source_state = Path(next(v['path'] for v in pre['inputs'].values() if v['sha256'] == STATE))
            need(sha(source_ram) == RAM and sha(source_state) == STATE, 'pre-acceptance exact input')
            before = source_ram.read_bytes(); after = (d/'setup.ram').read_bytes()
            diff = [i for i, (a,b) in enumerate(zip(before, after)) if a != b]
            need(diff == [0x11b2, 0x11b3] and after[0x11b2:0x11b4] == bytes.fromhex('10ed'), 'exact two changed setup bytes')
            need(res['counts']['setup_writes'] == 6 and pre['declared_setup_bytes'] == 6, 'six declared setup writes')
            need(res['wake_updates'] == 337 and res['departure_updates'] == 344 and res['counts']['b8_writes'] == 1, 'accepted scene')
            need(checked['return_helper_visits'] == 0, 'no helper during acceptance')
            previous_cpu = checked['restore_cpu']; cap = pre['limits']['frame_cap']; observer = 'observe.lua'
            input_hashes = dict(previous, rom=ROM, core=CORE, runner=RUNNER)
        else:
            cfg = pre['config']; observer = 'walk.lua'; cap = cfg['frame_cap']
            for k, h in dict(previous, rom=ROM, core=CORE, runner=RUNNER).items():
                need(pre['inputs'][k]['sha256'] == h and sha(Path(pre['inputs'][k]['path'])) == h, name+' exact input '+k)
            need(cfg['restore_cpu'] == previous_cpu, name+' exact prior CPU')
            need(pre['setup_writes'] == [] and res['setup_writes'] == 0, name+' zero setup')
            source = (d/observer).read_text()
            need('emu.write(' not in source and 'emu.setState(' not in source, name+' observer does not mutate state')
            need('RESTORE_VERIFIED_ZERO_SETUP' in (d/'trace.tsv').read_text(), name+' full WRAM/CPU restore guard')
            input_hashes = {k: v['sha256'] for k,v in pre['inputs'].items()}; previous_cpu = res['restore_cpu']
        need(res['frames'] <= cap, name+' bounded frames')
        r = (d/'final.ram').read_bytes(); w = lambda a: int.from_bytes(r[a:a+2], 'little')
        need(len(r) == 0x20000 and r[0x10f9] == 0x20 and r[0x10f2] == 0x2d, name+' WRAM/progression')
        need(r[0x101d:0x1099] == b'\xff'*124 and r[0x1015:0x1019] == bytes.fromhex('e5061d30') and r[0x1099:0x109d] == b'\xff'*4 and w(0x11b2) == 0xed10, name+' bag and boat affiliation')
        need(r[0x1ff00:0x1ff42] == bytes(66), name+' context/scope')
        previous = {'state': sha(d/'final.mss'), 'ram': sha(d/'final.ram')}
        inputs_path = d/('route_inputs.tsv' if index == 0 else 'inputs.tsv')
        stages.append(dict(name=name, input_hashes=input_hashes, output_hashes=previous.copy(), image_sha256=sha(d/'final.png'), observer_sha256=sha(d/observer), config_sha256=sha(d/'job.json'), preflight_sha256=sha(d/'preflight.json'), runtime_sha256=sha(d/'runtime.json'), inputs_sha256=sha(inputs_path), inputs=inputs_path.read_text().splitlines(), result=res, limits=pre['limits'], diagnostics=run['diagnostics'], final=dict(hero=f'{r[0x100b]:02X}:{r[0x100c]:02X}', raw_map=f'{w(0x15e0):04X}', raw11A0=f'{r[0x11a0]:02X}', boat02_flag=f'{r[0x1167]:02X}', B8B9='20', bag_empty=True, boat1015='E5061D30', boat11B2_word='ED10', pending=[f'{w(a):04X}' for a in [0x180a,0x18f0,0x18f6]], hero_battle_hp=w(0x1600e))))
    return dict(schema='rs1-prepared-integrated-return-v1', status='EXACT_PREPARED_ACCEPTANCE_TO_FIELD_AFTER_TWO_NATIVE_ESCAPES_RETURN_UNPROVEN', rom_sha256=ROM, origin=dict(preacceptance_state_sha256=STATE, preacceptance_ram_sha256=RAM, declared_initial_setup_addresses=['1015','1016','1017','1018','11B2','11B3'], changed_initial_bytes=['11B2:67->10','11B3:DC->ED'], later_setup_writes=0, full_natural_story=False), stages=stages, caveats=['Separate prepared test, not an extension of the preserved old twelve-stage chain. The pre-acceptance source itself retains its documented artificial field preparation.', '04 STOP on original 056F/0F41 was an overly narrow observer boundary. Its exact saved state continued under released input in05; no rewind.', '05 has3422 and08 has21535 unresolved uninitialized-read diagnostics. Other stages having zero does not resolve these. No clean overall runtime claim.', '07 and09 stopped ordinary enemy0D event0E07 as soon as pending was detected.08 and10 each selected native escape once and stopped at the first input-ready field plus2frames.', '09 live target checks could not prevent a pursuing enemy entering contact from behind. Further movement is held at22:2F after10.', 'Boat is visibly drawn and its affiliation is coherent. Boat contact, new drain/helper runtime, recovery, B8=3, original port return, Unit9-wide completion and Unit10 remain unproven.'])

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--private-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=check(a.private_root);a.out.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
