#!/usr/bin/env python3
"""Pinned, one-run input acquisition; no ROM construction or RAM setup."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess

PINS = {
    'rom': 'd14ee70ab6bc235af365a2818bd96044af78b58f1bb88a33ae509e39c3e47134',
    'state': '457cbe32f4d51549235cab1dac66edf28ea2d68d120c57ece3a74eec1c2bc9c7',
    'reference_ram': '3e769fd840b7500886b3d877bb0f8aef66befb234775af6754cb4b6d2b582e3b',
    'core': '177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
    'runner': '024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
    'capture_helper': '450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7',
}
def sha(b): return hashlib.sha256(b).hexdigest()
def need(v, message):
    if not v: raise ValueError(message)
def lua(v):
    if isinstance(v, dict): return '{' + ','.join('['+lua(k)+']='+lua(x) for k,x in v.items()) + '}'
    if isinstance(v, str): return json.dumps(v)
    return str(v).lower()

def main():
    p=argparse.ArgumentParser()
    for n in [*PINS, 'out']: p.add_argument('--'+n.replace('_','-'), type=Path, required=True)
    p.add_argument('--prepare-only', action='store_true')
    a=p.parse_args()
    for n,h in PINS.items(): need(sha(getattr(a,n).read_bytes())==h, n+' pin')
    rom=a.rom.read_bytes();ram=a.reference_ram.read_bytes()
    spans=[(0x93b,0x95a,'769f0f6efdf8dc740c2e41284886deb412890001aa53a2f93f1566978d368e83'),(0x80ab,0x80e0,'4137ea67fc5fe9f58300fe34ffe0f484a556f4cfcd8b48d5d2fab8f889bda49a'),(0xccd00,0xcce00,'94af421f5ab9ec6a3fe2d3d9484afe271c632f4da4cf1b3d3309ccb82e302fd5'),(0x98db,0x9900,'2b737fc7e45d67f938d1088daae3b98a7099041c32b5003c82d171c9b98d4c89')]
    for lo,hi,h in spans: need(sha(rom[lo:hi])==h, f'source {lo:06X}')
    route=[(0x1d,y)for y in range(0x30,0x46)]+[(x,0x45)for x in range(0x1e,0x44)]+[(0x43,y)for y in range(0x44,0x2f,-1)]
    need(len(route)==81,'eighty steps')
    for x,y in route: need(ram[0x2000+y*128+x]==0 and ram[0x6000+y*128+x] in (0x61,0x63),'water corridor')
    need(ram[0x3842]==0 and ram[0x7842]==2 and ram[0x38c2]==0x25,'landing/torch distinction')
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir()
    for target,source in [('observe.lua',Path(__file__).with_name('observe.lua')),('capture.lua',a.capture_helper)]: (out/target).write_bytes(source.read_bytes())
    cfg={'output':str(out),'state':str(a.state.resolve()),'reference_ram':str(a.reference_ram.resolve()),'capture_helper':str(out/'capture.lua'),'frame_cap':900}
    (out/'job.lua').write_text('return '+lua(cfg)+'\n')
    for n in ['observe.lua','capture.lua','job.lua']: subprocess.run(['texluac','-p',str(out/n)],check=True)
    obs=(out/'observe.lua').read_text();need('emu.write' not in obs and 'emu.setState' not in obs and obs.count('emu.loadSavestate(')==1 and 'emu.createSavestate' not in obs,'read-only single-load observer')
    identities={n:{'path':str(getattr(a,n).resolve()),'bytes':getattr(a,n).stat().st_size,'sha256':PINS[n]}for n in PINS}
    identities.update({n:{'path':str(out/n),'sha256':sha((out/n).read_bytes())}for n in ['observe.lua','capture.lua','job.lua']})
    meta={'inputs':identities,'source_spans':[{'start':f'{lo:06X}','end':f'{hi:06X}','sha256':h}for lo,hi,h in spans], 'frame_cap':900,'runner_seconds':120,'process_seconds':130,'setup_game_writes':0,'ROM_edits':0,'source_lineage':'Historical artificial B8=2, seven existing stones, 55 free records; not accepted-story continuation.'}
    (out/'prepared.json').write_text(json.dumps(meta,indent=2)+'\n')
    if a.prepare_only: print(json.dumps({'prepared':str(out),'runtime_started':False}));return
    env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(out/'job.lua'))
    try:
        q=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(out/'observe.lua'),'120'],env=env,capture_output=True,text=True,timeout=130)
        stdout,stderr=q.stdout,q.stderr;meta['exit_code']=q.returncode
    except subprocess.TimeoutExpired as e:
        def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
        stdout,stderr=txt(e.stdout),txt(e.stderr);meta.update(exit_code=124,timeout=True)
    meta['diagnostics']=(stdout+stderr).count('Uninitialized memory read')
    for name,data in [('runner.stdout.log',stdout),('runner.stderr.log',stderr),('identity.json',json.dumps(meta,indent=2)+'\n')]: (out/name).write_text(data)
    if meta['exit_code']!=0 or not(out/'result.json').exists():
        if not(out/'FAIL.json').exists(): (out/'FAIL.json').write_text(json.dumps({'failure':'PROCESS_TIMEOUT_OR_MISSING_TERMINAL','exit_code':meta['exit_code']})+'\n')
        print(json.dumps({'result':'FAIL_PROCESS','exit_code':meta['exit_code']}));return
    print((out/'result.json').read_text(),flush=True)
    need(sha(a.rom.read_bytes())==PINS['rom'],'ROM unchanged after run')
    if (out/'final.ram').exists():need((out/'final.ram').read_bytes()[0x101d:0x109d]==ram[0x101d:0x109d],'final bag unchanged')
if __name__=='__main__': main()
