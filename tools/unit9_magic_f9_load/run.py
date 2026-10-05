#!/usr/bin/env python3
"""One bounded cold-boot F9 LOAD from existing unchanged SRAM; no reruns."""
import argparse, hashlib, json, os, shutil, subprocess
from pathlib import Path

PINS = {
    'rom': 'd14ee70ab6bc235af365a2818bd96044af78b58f1bb88a33ae509e39c3e47134',
    'sram': 'c229ae82cca90d1d7d170bcdba8c3ab9d282c28aadad0259619ea1676a663cff',
    'capture': '450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7',
    'core': '177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
    'runner': '024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
}
ASSET = '037b6e919a54841d27fe0685e033a5844459c72aae651f168a3f74e0d48bd85d'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser()
    for k in [*PINS,'original','out']: p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--prepare-only',action='store_true')
    a=p.parse_args();paths={k:getattr(a,k).resolve() for k in [*PINS,'original']}
    for k,h in PINS.items():
        if sha(paths[k].read_bytes())!=h: raise ValueError(k+' identity')
    rom=paths['rom'].read_bytes();original=paths['original'].read_bytes()
    if len(rom)!=2097152 or len(paths['sram'].read_bytes())!=8192: raise ValueError('input sizes')
    if sha(original[0x6ea00:0x6ec00])!=ASSET or rom[0x6ea00:0x6ec00]!=original[0x6ea00:0x6ec00]:raise ValueError('asset')
    if rom[0xcfc94:0xcfc96]!=bytes.fromhex('b506'):raise ValueError('descriptor')
    anchors=[(0xbd29,0xbd35),(0xd169,0xd1eb)]
    for lo,hi in anchors:
        if rom[lo:hi]!=original[lo:hi]:raise ValueError('native anchor')
    if rom[0xd1c0:0xd1c3]!=bytes.fromhex('547f0d'):raise ValueError('MVN instruction')
    d=a.out.resolve();d.mkdir(parents=True,exist_ok=False);(d/'home'/'Saves').mkdir(parents=True)
    shutil.copy2(paths['rom'],d/'probe.sfc');shutil.copy2(paths['sram'],d/'home'/'Saves'/'probe.srm')
    shutil.copy2(paths['capture'],d/'capture.lua');shutil.copy2(Path(__file__).with_name('observer.lua'),d/'observer.lua')
    cfg=dict(output=str(d),capture_helper=str(d/'capture.lua'),sram=str(paths['sram']),original=str(paths['original']))
    (d/'job.lua').write_text('return {'+','.join(k+'='+json.dumps(v)for k,v in cfg.items())+'}\n')
    for name in ['observer.lua','job.lua','capture.lua']:subprocess.run(['texluac','-p',str(d/name)],check=True)
    ids=dict(inputs={k:dict(path=str(v),bytes=v.stat().st_size,sha256=sha(v.read_bytes()))for k,v in paths.items()},source={n:sha((d/n).read_bytes())for n in ['observer.lua','job.lua','capture.lua']},caps=dict(frames=750,post_load_frames=180,runner_seconds=120,process_seconds=130),native_anchors=[dict(offset=f'{lo:06X}',bytes=hi-lo,sha256=sha(original[lo:hi]))for lo,hi in anchors])
    (d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
    if a.prepare_only: print('PREPARED: all pins, native anchors and Lua syntax pass');return
    raise ValueError('Launch the prepared directory with --prepared-run, not by implicitly preparing and executing')

def run_prepared(d):
    d=Path(d).resolve();ids=json.loads((d/'identity.json').read_text())
    if (d/'runner.log').exists():raise ValueError('Existing run; no rerun')
    for k,v in ids['inputs'].items():
        if sha(Path(v['path']).read_bytes())!=v['sha256']:raise ValueError(k+' identity')
    for n,h in ids['source'].items():
        if sha((d/n).read_bytes())!=h:raise ValueError(n+' identity')
    if sha((d/'probe.sfc').read_bytes())!=PINS['rom'] or sha((d/'home'/'Saves'/'probe.srm').read_bytes())!=PINS['sram']:raise ValueError('local launch identity')
    for n in ['observer.lua','job.lua','capture.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
    runner=ids['inputs']['runner']['path'];core=Path(ids['inputs']['core']['path'])
    try:
        q=subprocess.run([runner,str(d/'probe.sfc'),str(d/'observer.lua'),'120'],env=os.environ|dict(LD_LIBRARY_PATH=str(core.parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua')),capture_output=True,text=True,timeout=130)
        out,err=q.stdout,q.stderr;ids['exit_code']=q.returncode
    except subprocess.TimeoutExpired as e:
        def dec(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or '')
        out,err=dec(e.stdout),dec(e.stderr);ids.update(exit_code=124,process_timeout=True)
    (d/'runner.stdout.log').write_text(out);(d/'runner.stderr.log').write_text(err);(d/'runner.log').write_text(out+err)
    ids['diagnostics']=(out+err).count('Uninitialized memory read');ids['artifacts']={f.name:sha(f.read_bytes())for f in d.iterdir()if f.is_file()and f.name!='identity.json'}
    (d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print(json.dumps({k:ids[k]for k in ['exit_code','diagnostics']}));print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT')

if __name__=='__main__':
    import sys
    if len(sys.argv)==3 and sys.argv[1]=='--prepared-run':run_prepared(sys.argv[2])
    else:main()
