#!/usr/bin/env python3
"""Preflight and launch exactly one bounded, same-ROM native continuation."""
import argparse, hashlib, json, os, subprocess
from pathlib import Path

PINS={
 'rom':'e3cdbf8f925729f777985035da0491e833179dff7b74b3eaa2278bde1c816108',
 'state':'582555a7cd0b6bb09a47d2643cf95f496b97afb5644ea79964c637f7f08ed8da',
 'ram':'ed7eaac5a467d6d795eddd71821bd7a6eca3080248f054da13e528c5a136fa7c',
 'original':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
}
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','execute'])
 for k in [*PINS,'work']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();root=a.work.resolve();inputs={k:getattr(a,k).resolve() for k in PINS}
 for k,f in inputs.items():need(sha(f)==PINS[k],k+' identity')
 original=inputs['original'].read_bytes();rom=inputs['rom'].read_bytes()
 need(original[0xc0da:0xc0ff]==rom[0xc0da:0xc0ff]==bytes.fromhex('2baba5fd8940f01a290385fdadf915c220250daae220bd3e1429fc05fd9d3e1464fd64f660'),'original epilogue identity')
 d=root/'run'
 if a.action=='prepare':
  need(not(d/'launch.once').exists(),'native process already launched; no reprepare')
  d.mkdir(parents=True,exist_ok=True);(d/'home').mkdir(exist_ok=True)
  (d/'probe.sfc').write_bytes(rom)
  (d/'capture.lua').write_bytes(Path(__file__).with_name('capture.lua').read_bytes())
  (d/'observer.lua').write_bytes(Path(__file__).with_name('observe.lua').read_bytes())
  cfg='return {output='+json.dumps(str(d))+',state='+json.dumps(str(inputs['state']))+',capture_helper='+json.dumps(str(d/'capture.lua'))+',frame_cap=2,instruction_cap=2048}\n'
  (d/'job.lua').write_text(cfg)
  for f in ['observer.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/f)],check=True)
  ids={k:{'path':str(f),'sha256':PINS[k],'bytes':f.stat().st_size} for k,f in inputs.items()}
  for k in ['probe.sfc','observer.lua','capture.lua','job.lua']:ids[k]={'path':str(d/k),'sha256':sha(d/k),'bytes':(d/k).stat().st_size}
  ids.update(frame_cap=2,instruction_cap=2048,runner_timeout_seconds=30,process_timeout_seconds=50,setup_writes=0,input_calls=0,native_processes=1)
  (root/'preflight.json').write_text(json.dumps(ids,indent=2)+'\n');print('PREFLIGHT_PASS_NO_NATIVE_RUN');return
 ids=json.loads((root/'preflight.json').read_text())
 for k,f in inputs.items():need(ids[k]['path']==str(f),'preflight input path '+k)
 for k,v in ids.items():
  if isinstance(v,dict):need(sha(Path(v['path']))==v['sha256'],'changed preflight '+k)
 need((d/'observer.lua').read_bytes()==Path(__file__).with_name('observe.lua').read_bytes(),'observer current')
 with (d/'launch.once').open('x') as f:f.write('One authorized native process. Do not retry.\n')
 argv=[str(inputs['runner']),str(d/'probe.sfc'),str(d/'observer.lua'),'30']
 env=os.environ|{'LD_LIBRARY_PATH':str(inputs['core'].parent),'RS1_MESEN_HOME':str(d/'home'),'RS1_MAGIC_JOB':str(d/'job.lua')}
 try:
  q=subprocess.run(argv,env=env,capture_output=True,timeout=50);out=q.stdout;err=q.stderr;code=q.returncode;timeout=False
 except subprocess.TimeoutExpired as e:out=e.stdout or b'';err=e.stderr or b'';code=124;timeout=True
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
 record={'argv':argv,'exit_code':code,'process_timeout':timeout,'diagnostic_count':(out+err).count(b'Uninitialized memory read')}
 for f in sorted(d.iterdir()):
  if f.is_file():record[f.name]={'sha256':sha(f),'bytes':f.stat().st_size}
 (root/'runtime.json').write_text(json.dumps(record,indent=2)+'\n')
 print((d/'result.json').read_text() if (d/'result.json').exists() else 'FAIL_NO_RESULT',flush=True)
 need(code==0 and not timeout and record['diagnostic_count']==0,'runtime failed; no retry')
 need(not any(x in out+err for x in [b'LuaException',b'stack traceback',b'Script failed',b'assertion failed']),'observer failed; no retry')
 need((d/'result.json').exists(),'missing result; no retry')
if __name__=='__main__':main()
