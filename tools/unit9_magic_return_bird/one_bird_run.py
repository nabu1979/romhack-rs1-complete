#!/usr/bin/env python3
"""One finite paired native-bird probe with explicit local inputs."""
from pathlib import Path
import argparse,concurrent.futures,ctypes,ctypes.util,hashlib,json,os,subprocess
from one_bird_fixture import build,need,sha
def lua(x):
 if isinstance(x,dict):return '{'+','.join('['+json.dumps(k)+']='+lua(v)for k,v in x.items())+'}'
 if isinstance(x,list):return '{'+','.join(map(lua,x))+'}'
 if isinstance(x,str):return json.dumps(x)
 return str(x).lower()
def syntax(path):
 lib=ctypes.CDLL(ctypes.util.find_library('lua5.4'));lib.luaL_newstate.restype=ctypes.c_void_p
 lib.luaL_loadfilex.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p];lib.lua_tolstring.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];lib.lua_tolstring.restype=ctypes.c_char_p;lib.lua_close.argtypes=[ctypes.c_void_p]
 state=lib.luaL_newstate()
 try:
  status=lib.luaL_loadfilex(state,os.fsencode(path),None)
  if status:raise ValueError(lib.lua_tolstring(state,-1,None).decode())
 finally:lib.lua_close(state)
def main():
 p=argparse.ArgumentParser()
 for name in ['base','state','reference_ram','core','runner','work']:p.add_argument('--'+name.replace('_','-'),type=Path,required=True)
 a=p.parse_args();root=a.work.resolve();root.mkdir(exist_ok=False);source=Path(__file__).parent
 pins={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'3e707d4a3c8cb9fb1320a7e74d04c63d3d1b0d891f3719676b5776b7f0ac7c5e'}
 for key,pin in pins.items():need(sha(getattr(a,key).read_bytes())==pin,key+' identity')
 def execute(side):
  out=root/side;out.mkdir();(out/'home').mkdir();rom=out/'probe.sfc';data,m=build(a.base.read_bytes(),side);rom.write_bytes(data);(out/'build.json').write_text(json.dumps(m,indent=2)+'\n')
  observer=out/'observer.lua';observer.write_bytes((source/'one_bird_probe.lua').read_bytes())
  helper=out/'capture.lua';helper.write_bytes((source/'capture.lua').read_bytes())
  cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(helper),side=side,labels=m['labels'],bridge_labels=m['bridge_labels'],scratch_dp=m['scratch_dp'])
  job=out/'job.lua';job.write_text('return '+lua(cfg)+'\n')
  syntax(observer);syntax(job);syntax(helper)
  inputs={'base':a.base,'state':a.state,'reference_ram':a.reference_ram,'core':a.core,'runner':a.runner,'rom':rom,'observer':observer,'capture_helper':helper,'job':job}
  identity=dict(inputs={k:dict(sha256=sha(v.read_bytes()),bytes=v.stat().st_size)for k,v in inputs.items()},setup_game_writes=0)
  env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
  try:
   result=subprocess.run([str(a.runner.resolve()),str(rom),str(observer),'60'],env=env,text=True,capture_output=True,timeout=70);log=result.stdout+result.stderr;identity['exit_code']=result.returncode
  except subprocess.TimeoutExpired as e:log='PROCESS_TIMEOUT\n'+str(e);identity['exit_code']=124
  (out/'runner.log').write_text(log);identity['diagnostics']=log.count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
  need(identity['exit_code']==0,side+' runner failed');need((out/'result.json').exists(),side+' no result')
  r=json.loads((out/'result.json').read_text());print(side,json.dumps(r),flush=True);need(r['result']=='PASS_ONE_BIRD_NATIVE_EXIT',side+' functional fail');return r
 results={}
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
  jobs={side:pool.submit(execute,side)for side in ['candidate','control']}
  for side,f in jobs.items():
   try:results[side]=f.result()
   except Exception as e:results[side]={'error':str(e)}
 (root/'run-results.json').write_text(json.dumps(results,indent=2)+'\n');need(all('error'not in r for r in results.values()),'pair failed')
if __name__=='__main__':main()
