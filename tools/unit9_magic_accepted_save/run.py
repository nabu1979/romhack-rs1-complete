#!/usr/bin/env python3
"""Portable explicit-input wrapper; updated after the single historical run.
Use --prepare-only to reconstruct inputs without launching the emulator.
Executed historical observer/config/helper and native artifacts are immutable.
"""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
PINS={
 'rom':'d14ee70ab6bc235af365a2818bd96044af78b58f1bb88a33ae509e39c3e47134',
 'state':'150e55334aeef547945f802d2cf717f6114a4169018156f4167f9d768a3c7843',
 'ram':'842910f56c9aafa93cb3faf3eb12a2c875a4b25c6b7a908d775e67b5de05bd0b',
 'boundaries':'3a9df2b481bcc84cb65cb27c78b3d385299c6e0691d80255b922512dd2382197',
 'capture':'450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
 'original':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def lua(v):
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,list):return '{'+','.join(lua(x)for x in v)+'}'
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
 return str(v)
def prepare(d,inputs,prior):
 need(not d.exists(),'New isolated output required')
 for k,p in inputs.items():need(sha(p.read_bytes())==PINS[k],'Input pin '+k)
 r=inputs['rom'].read_bytes();o=inputs['original'].read_bytes()
 spans=[(0xc0da,0xc0ff),(0xc170,0xc19d),(0xcf0d,0xd169),(0xc7702,0xc7748)]
 for lo,hi in spans:need(r[lo:hi]==o[lo:hi],'Native source anchor '+hex(lo))
 d.mkdir(parents=True);(d/'home').mkdir()
 shutil.copy2(inputs['rom'],d/'probe.sfc');shutil.copy2(inputs['capture'],d/'capture.lua');shutil.copy2(Path(__file__).with_name('observer.lua'),d/'observer.lua')
 cfg=dict(output=str(d),state=str(inputs['state']),ram=str(inputs['ram']),capture_helper=str(d/'capture.lua'),frames=1700,reset_frame=900,inputs=[[150,152,'y'],[300,302,'right'],[360,362,'a'],[540,542,'a'],[600,602,'a'],[660,662,'a'],[720,722,'b'],[780,782,'b']])
 (d/'job.lua').write_text('return '+lua(cfg)+'\n')
 for n in ['observer.lua','job.lua','capture.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
 ids=dict(inputs={k:dict(path=str(p),sha256=PINS[k],bytes=p.stat().st_size)for k,p in inputs.items()},source={n:sha((d/n).read_bytes())for n in ['observer.lua','job.lua','capture.lua']},caps=dict(frames=1700,initial_field=120,stable_field_frames=30,reset_frame=900,post_load_frames=180,runner_seconds=240,process_seconds=250),native_anchors=[dict(start=f'{lo:06X}',end=f'{hi:06X}',sha256=sha(r[lo:hi]))for lo,hi in spans],prior_source={k:sha(p.read_bytes())for k,p in prior.items()})
 (d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print('PREPARED, pins and all Lua syntax pass; not launched')
def run(d):
 ids=json.loads((d/'identity.json').read_text())
 need(not(d/'launch.once').exists(),'No replay of this run')
 for k,v in ids['inputs'].items():need(sha(Path(v['path']).read_bytes())==v['sha256'],'Input identity '+k)
 for n,h in ids['source'].items():need(sha((d/n).read_bytes())==h,'Executed source identity '+n)
 need(sha((d/'probe.sfc').read_bytes())==PINS['rom'],'Launch ROM')
 for n in ['observer.lua','job.lua','capture.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
 (d/'launch.once').write_text('One bounded current accepted-scene persistence continuation. No rerun.\n')
 try:
  q=subprocess.run([ids['inputs']['runner']['path'],str(d/'probe.sfc'),str(d/'observer.lua'),'240'],env=os.environ|dict(RS1_MESEN_HOME=str(d/'home'),LD_LIBRARY_PATH=str(Path(ids['inputs']['core']['path']).parent),RS1_MAGIC_JOB=str(d/'job.lua')),capture_output=True,text=True,timeout=250)
  out,err=q.stdout,q.stderr;ids['exit_code']=q.returncode;ids['process_timeout']=False
 except subprocess.TimeoutExpired as e:
  dec=lambda v:v.decode(errors='replace')if isinstance(v,bytes)else(v or '')
  out,err=dec(e.stdout),dec(e.stderr);ids.update(exit_code=124,process_timeout=True)
 (d/'stdout.log').write_text(out);(d/'stderr.log').write_text(err);ids['diagnostics']=(out+err).count('Uninitialized memory read')
 ids['artifacts']={str(p.relative_to(d)):sha(p.read_bytes())for p in d.rglob('*')if p.is_file()and p.name!='identity.json'}
 (d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print(json.dumps({k:ids[k]for k in ['exit_code','diagnostics','process_timeout']}));print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT')
if __name__=='__main__':
 p=argparse.ArgumentParser();mode=p.add_mutually_exclusive_group(required=True);mode.add_argument('--prepare-only',action='store_true');mode.add_argument('--prepared-run',action='store_true');p.add_argument('--out',type=Path,required=True)
 for k in PINS:p.add_argument('--'+k,type=Path)
 for k in ['menu_job','menu_observer','native_load_observer']:p.add_argument('--prior-'+k.replace('_','-'),type=Path)
 a=p.parse_args()
 if a.prepare_only:
  names=[*PINS,*['prior_'+k for k in ['menu_job','menu_observer','native_load_observer']]]
  for k in names:
   if getattr(a,k)is None:p.error('--'+k.replace('_','-')+' is required for --prepare-only')
  prepare(a.out.resolve(),{k:getattr(a,k).resolve()for k in PINS},{k:getattr(a,'prior_'+k).resolve()for k in ['menu_job','menu_observer','native_load_observer']})
 else:run(a.out.resolve())
