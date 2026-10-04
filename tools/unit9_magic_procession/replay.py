#!/usr/bin/env python3
"""One finite native invocation; original source and own-ROM lineage are explicit inputs."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import build,sha,need
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4','state_ram':'63aa91337cedd90e794ccc09ca72d2c4dc7fb3edb527a65fa8400b1db6a28cf9'}
def lua(v):
 if isinstance(v,dict):return '{'+','.join(('['+lua(k)+']')+'='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,(list,tuple)):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','state','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--lineage',type=Path);p.add_argument('--side',choices=['candidate','control'],required=True);p.add_argument('--mode',choices=['prefix','active','terminal','close'],required=True);a=p.parse_args()
 for k in ['core','runner']:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' pin')
 b,m=build(a.stable.read_bytes(),a.original.read_bytes(),a.side);d=a.work.resolve();d.mkdir(parents=True);(d/'home').mkdir();rom=d/'probe.sfc';rom.write_bytes(b);(d/'build.json').write_text(json.dumps(m,indent=2)+'\n');pm=m['prefix_metadata']
 cfg={k:m[k]for k in ['labels','gateway_labels','frame_words','exposure_cap','script_end','sentinel','prefix_counts','routes','counts','publications','local_writers']};cfg.update(output=str(d),state=str(a.state.resolve()),side=a.side,mode=a.mode,capture_helper=str(d/'capture.lua'),publication_by_label={p['label']:p for p in m['publications']})
 if a.mode=='prefix':
  need(sha(a.state.read_bytes())==PINS['state'],'original endpoint state');r=a.state.with_suffix('.ram').read_bytes();need(sha(r)==PINS['state_ram'],'original endpoint RAM')
  stones=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9];bag=sum(([i,1]for i in stones),[])+[255]*108
  setup=[[0x10f2,r[0x10f2]&15],[0x10f9,0x1d]]+[[0x101d+i,v]for i,v in enumerate(bag)]+[[0x1015+i,v]for i,v in enumerate(bytes.fromhex('e5061d30'))]
  cfg.update(inputs=[[30,32,'y'],[100,102,'b'],[160,338,'up']],choices=[2,1],setup=setup,transform=pm['transform'],sentinel=pm['sentinel'],departure_sentinel=m['sentinel'],bridge_labels=pm['bridge_labels'],prefix_labels=pm['scene_labels'])
 else:
  need(a.lineage is not None and(a.lineage/'probe.sfc').read_bytes()==b,'exact own-ROM lineage');kind='final'if a.mode=='close'else'entry';need(a.state.read_bytes()==(a.lineage/(kind+'.mss')).read_bytes(),'exact own state bytes');need(json.loads((a.lineage/'identity.json').read_text())['exit_code']==0,'clean own parent process')
  result=json.loads((a.lineage/'result.json').read_text())['result'];need(not result.startswith('FAIL'),'accepted own lineage')
  if a.mode!='close':need(result=='FRESH_OWN_ROM_ROUTE_ENTRY_BEFORE_FIRST_PUMP','fresh own prefix')
 script='prefix.lua'if a.mode=='prefix'else'close.lua'if a.mode=='close'else'active.lua'
 for src,target in [(script,'observer.lua'),('capture.lua','capture.lua')]: (d/target).write_bytes(Path(__file__).with_name(src).read_bytes())
 job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n');
 for file in [job,d/'observer.lua',d/'capture.lua']:subprocess.run(['texluac','-p',str(file)],check=True)
 seconds=600 if a.mode=='active'else 180 if a.mode=='prefix'else 30;timeout=seconds+20
 ids={k:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for k,f in {'rom':rom,'stable':a.stable,'original':a.original,'state':a.state,'core':a.core,'runner':a.runner,'observer':d/'observer.lua','capture_helper':d/'capture.lua','job':job}.items()};ids.update(mode=a.mode,side=a.side,runner_timeout_seconds=seconds,process_timeout_seconds=timeout,setup_game_writes=130 if a.mode=='prefix'else 0)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(d/'observer.lua'),str(seconds)],env=env,capture_output=True,text=True,timeout=timeout);log=q.stdout+q.stderr;ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'))
 except subprocess.TimeoutExpired as e:
  def decode(x):return x.decode('utf-8','replace')if isinstance(x,bytes)else(x or'')
  log='PROCESS_TIMEOUT\n'+str(e)+'\nPARTIAL_STDOUT\n'+decode(e.stdout)+'\nPARTIAL_STDERR\n'+decode(e.stderr);ids.update(exit_code=124,diagnostic_count=-1)
 (d/'runner.log').write_text(log);(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT',flush=True)
 need(ids['exit_code']==0 and ids['diagnostic_count']==0,'runtime fail/timeout/diagnostic');need(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),'observerfailure');need((d/'result.json').exists()and not json.loads((d/'result.json').read_text())['result'].startswith('FAIL'),'nativepositive')
if __name__=='__main__':main()
