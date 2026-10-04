#!/usr/bin/env python3
"""Pinned portable runner; one finite process per explicit mode. Never extends a timeout."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import build,sha,need,BASE_SHA,STATE_SHA
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def lua(v):
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['base','state','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--reference-ram',type=Path);p.add_argument('--lineage',type=Path);p.add_argument('--side',choices=['candidate','control'],required=True);p.add_argument('--mode',choices=['baseline','seam','active','terminal','close'],required=True);p.add_argument('--exposure',type=int,default=164);a=p.parse_args()
 for k in ['core','runner']:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' pin')
 need(sha(a.base.read_bytes())==BASE_SHA,'base ROM pin');b,m=build(a.base.read_bytes(),a.side,a.exposure)
 if a.mode=='baseline':b=a.base.read_bytes()
 d=a.work.resolve();d.mkdir(parents=True);(d/'home').mkdir();rom=d/'probe.sfc';rom.write_bytes(b);(d/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 cfg=dict(output=str(d),state=str(a.state.resolve()),side=a.side,mode=a.mode,labels=m['labels'],gateway_labels=m['gateway_labels'],frame_words=m['frame_words'],exposure_cap=m['exposure_cap'],capture_helper=str(d/'capture.lua'))
 if a.mode in ['baseline','seam']:
  need(sha(a.state.read_bytes())==STATE_SHA,'immutable old boundary');need(a.reference_ram is not None,'reference RAM');cfg['reference_ram']=str(a.reference_ram.resolve())
 elif a.mode=='active':
  need(a.lineage is not None and (a.lineage/'probe.sfc').read_bytes()==b,'own-ROM route-entry lineage');need(a.state.read_bytes()==(a.lineage/'entry.mss').read_bytes(),'own entry bytes');need(json.loads((a.lineage/'result.json').read_text())['result']=='OWN_ROM_ROUTE_ENTRY_BEFORE_FIRST_PUMP','entry provenance')
 else:
  need(a.lineage is not None and(a.lineage/'probe.sfc').read_bytes()==b,'own terminal lineage')
  if a.mode=='close':
   need(a.state.read_bytes()==(a.lineage/'final.mss').read_bytes(),'own successful final state')
   need(json.loads((a.lineage/'identity.json').read_text())['exit_code']==0 and not json.loads((a.lineage/'result.json').read_text())['result'].startswith('FAIL'),'successful parent runtime')
 script='seam.lua'if a.mode in ['baseline','seam']else'close.lua'if a.mode=='close'else'active.lua'
 for source,target in [(script,'observer.lua'),('capture.lua','capture.lua')]: (d/target).write_bytes(Path(__file__).with_name(source).read_bytes())
 job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n');seconds=300 if a.mode=='active'else 30;timeout=seconds+20
 ids={k:{'sha256':sha(f.read_bytes()),'bytes':f.stat().st_size}for k,f in {'rom':rom,'base':a.base,'state':a.state,'core':a.core,'runner':a.runner,'observer':d/'observer.lua','capture_helper':d/'capture.lua','job':job}.items()};ids.update(mode=a.mode,side=a.side,runner_timeout_seconds=seconds,process_timeout_seconds=timeout,setup_game_writes=0)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(d/'observer.lua'),str(seconds)],env=env,capture_output=True,text=True,timeout=timeout);log=q.stdout+q.stderr;ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'))
 except subprocess.TimeoutExpired as e:
  def decode(x):return x.decode('utf-8','replace')if isinstance(x,bytes)else(x or'')
  partial_stdout=decode(e.stdout);partial_stderr=decode(e.stderr);log='PROCESS_TIMEOUT\n'+str(e)+'\nPARTIAL_STDOUT\n'+partial_stdout+'\nPARTIAL_STDERR\n'+partial_stderr;ids.update(exit_code=124,diagnostic_count=-1,partial_stdout_bytes=len(partial_stdout.encode()),partial_stderr_bytes=len(partial_stderr.encode()))
 (d/'runner.log').write_text(log);(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT',flush=True)
 need(ids['exit_code']==0,'runtime FAIL/timeout');need(ids['diagnostic_count']==0,'uninitialized read');need(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),'observer failure');need((d/'result.json').exists(),'result exists');need(not json.loads((d/'result.json').read_text())['result'].startswith('FAIL'),'runtime negative')
if __name__=='__main__':main()
