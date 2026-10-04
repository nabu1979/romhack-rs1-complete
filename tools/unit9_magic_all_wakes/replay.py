#!/usr/bin/env python3
import argparse,json,os,subprocess
from pathlib import Path
from fixture import build,sha,need,STABLE,ORIGINAL
RUNNER_SECONDS=600
PROCESS_TIMEOUT_SECONDS=620
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4','state_ram':'63aa91337cedd90e794ccc09ca72d2c4dc7fb3edb527a65fa8400b1db6a28cf9'}
def lua(v):
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','state','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--side',choices=['control','candidate'],required=True);p.add_argument('--mode',choices=['guard','active'],required=True);p.add_argument('--lineage',type=Path);a=p.parse_args()
 for k in ['core','runner']:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' pin')
 b,m=build(a.stable.read_bytes(),a.original.read_bytes(),a.side);d=a.work.resolve();d.mkdir(parents=True);(d/'home').mkdir();rom=d/'probe.sfc';rom.write_bytes(b);(d/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 capture_path=d/'capture.lua';capture_path.write_bytes(Path(__file__).with_name('capture.lua').read_bytes())
 cfg=dict(capture_helper=str(capture_path),output=str(d),state=str(a.state.resolve()),labels=m['scene_labels'],words=m['local_words'],resume=m['bridge_labels']['resume_jump'],transform=m['transform'],sentinel=m['sentinel'],continuation=m['continuation'],script_end=m['script_end'],side=a.side,registrations=m['registrations'],next_unregistered_sentinel=m['next_unregistered_sentinel'],bridge_labels=m['bridge_labels'])
 if a.mode=='guard':
  need(sha(a.state.read_bytes())==PINS['state'],'source state');r=a.state.with_suffix('.ram').read_bytes();need(sha(r)==PINS['state_ram'],'source ram');need(r[0x100b:0x100d]==bytes.fromhex('7555')and r[0x15e0]==249,'source endpoint')
  stones=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9];bag=sum(([i,1]for i in stones),[])+[255]*108
  setup=[[0x10f2,r[0x10f2]&15],[0x10f9,0x1d]]+[[0x101d+i,v]for i,v in enumerate(bag)]+[[0x1015+i,v]for i,v in enumerate(bytes.fromhex('e5061d30'))]
  cfg.update(inputs=[[30,32,'y'],[100,102,'b'],[160,338,'up']],choices=[2,1],setup=setup)
 else:
  need(a.lineage is not None,'explicit lineage');ids=json.loads((a.lineage/'identity.json').read_text());need((a.lineage/'probe.sfc').read_bytes()==b,'exact ROM continuation; no prefix change');need(a.state.read_bytes()==(a.lineage/'entry.mss').read_bytes(),'own guard entry');need(json.loads((a.lineage/'result.json').read_text())['result']=='NATURAL_ACTIVE_ENTRY_OBSERVED_NO_PUMP','accepted natural entry')
 job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n');obs=d/'observer.lua';obs.write_bytes(Path(__file__).with_name(a.mode+'.lua').read_bytes())
 ids={k:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for k,f in dict(rom=rom,stable=a.stable,original=a.original,state=a.state,state_ram=a.state.with_suffix('.ram'),core=a.core,runner=a.runner,observer=obs,job=job,capture_helper=capture_path).items()}
 ids['lineage']=str(a.lineage.resolve())if a.lineage else None;ids['setup_game_writes']=130 if a.mode=='guard'else 0;ids['runner_timeout_seconds']=RUNNER_SECONDS;ids['process_timeout_seconds']=PROCESS_TIMEOUT_SECONDS
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(obs),str(RUNNER_SECONDS)],env=env,capture_output=True,text=True,timeout=PROCESS_TIMEOUT_SECONDS);log=q.stdout+q.stderr;ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'))
 except subprocess.TimeoutExpired as e:log=str(e);ids.update(exit_code=124,diagnostic_count=-1)
 (d/'runner.log').write_text(log);(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT',flush=True)
 need(ids['exit_code']==0,'runtime FAIL/timeout');need(ids['diagnostic_count']==0,'uninitialized memory reads');need(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),'Lua failure');need((d/'result.json').exists(),'final result');need(not json.loads((d/'result.json').read_text())['result'].startswith('FAIL'),'guard/runtime FAIL')
if __name__=='__main__':main()
