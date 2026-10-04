#!/usr/bin/env python3
import argparse,json,os,subprocess,hashlib
from pathlib import Path
from fixture import build,sha,need,STABLE,ORIGINAL
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4'}
def lua(v):
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x) for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','state','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--mode',choices=['guard','normal','reset'],required=True);p.add_argument('--build-version',choices=['v1','v2'],default='v2');a=p.parse_args()
 for k,h in PINS.items():need(sha(getattr(a,k).read_bytes())==h,k+' pin')
 need(sha(a.stable.read_bytes())==STABLE and sha(a.original.read_bytes())==ORIGINAL,'ROM pins')
 builder=build
 if a.build_version=='v1':
  from fixture_v1 import build as builder
 b,m=builder(a.stable.read_bytes(),a.original.read_bytes());d=a.work.resolve();d.mkdir();(d/'home').mkdir();rom=d/'probe.sfc';rom.write_bytes(b);(d/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 r=a.state.with_suffix('.ram').read_bytes();need(r[0x100b:0x100d]==bytes.fromhex('7555')and r[0x15e0]==249,'source endpoint');need(r[0x1ff10:0x1ff12]==bytes(2),'inactive source')
 stones=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9];bag=sum(([i,1]for i in stones),[])+[255]*108
 setup=[[0x10f2,r[0x10f2]&15],[0x10f9,0x1d]]+[[0x101d+i,v]for i,v in enumerate(bag)]+[[0x1015+i,v]for i,v in enumerate(bytes.fromhex('e5061d30'))]
 cfg=dict(output=str(d),state=str(a.state.resolve()),frames=1500,inputs=[[30,208,'up']],dialogue=True,choices=[2,1],stop_return=True,setup=setup,event_snap=False,mode=a.mode,bridge=m['bridge_labels'],scene=m['scene_labels'],local_words=m['local_words'])
 job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n');obs=d/'observer.lua';obs.write_bytes(Path(__file__).with_name('guard_observer.lua'if a.mode=='guard'else'observer.lua').read_bytes())
 ids={k:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for k,f in {'rom':rom,'stable':a.stable,'original':a.original,'state':a.state,'state_ram':a.state.with_suffix('.ram'),'core':a.core,'runner':a.runner,'observer':obs,'job':job}.items()}
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(obs),'90'],env=env,capture_output=True,text=True,timeout=110);log=q.stdout+q.stderr;ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'))
 except subprocess.TimeoutExpired as e:log=str(e);ids.update(exit_code=124,diagnostic_count=-1)
 (d/'runner.log').write_text(log);(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print(json.dumps(ids));print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT')
 need(ids['exit_code']==0,'runtime FAIL/timeout');need(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),'Lua failure')
if __name__=='__main__':main()
