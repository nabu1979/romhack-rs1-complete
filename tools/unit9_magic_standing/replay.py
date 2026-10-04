#!/usr/bin/env python3
"""Reproduce four bounded native probes from explicit private inputs.

These are temporary test ROMs. Do not replace the stable fixture with them.
The menu probes have no setup writes. Standing probes use the previously
approved 130 initial endpoint writes (9 changed), then native input/event code.
"""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import build,need,sha,CURRENT
from check import SFC,WSC,STATE,CORE,RUNNER
STATE_RAM='63aa91337cedd90e794ccc09ca72d2c4dc7fb3edb527a65fa8400b1db6a28cf9'
def lua(v):
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def material(p):
 b=bytearray(p);need(b[0xcfc94:0xcfc96]==bytes(2),'descriptor zero');b[0xcfc94:0xcfc96]=bytes.fromhex('b506');b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little');return bytes(b)
def setup(r):
 need(r[0x100b:0x100d]==bytes.fromhex('7555')and r[0x15e0]==0xf9,'source endpoint')
 need(r[0x180a:0x180c]==r[0x18f6:0x18f8]==r[0x1ff10:0x1ff12]==bytes(2)and r[0x1ff20:0x1ff42]==bytes(34),'source quiescent')
 bag=sum(([x,1]for x in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9]),[])+[255]*108
 return [[0x10f2,r[0x10f2]&15],[0x10f9,0x1d]]+[[0x101d+i,v]for i,v in enumerate(bag)]+[[0x1015+i,v]for i,v in enumerate(bytes.fromhex('e5061d30'))]
def main():
 ap=argparse.ArgumentParser()
 for n in ['sfc','wsc','current','state','state-ram','core','runner','work']:ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args()
 for key,pin in [('sfc',SFC),('wsc',WSC),('current',CURRENT),('state',STATE),('state_ram',STATE_RAM),('core',CORE),('runner',RUNNER)]:need(sha(getattr(a,key).read_bytes())==pin,key+' identity')
 a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False);p=a.current.read_bytes();r=a.state_ram.read_bytes();m=material(p);(a.work/'material.sfc').write_bytes(m)
 for standing in [False,True]:
  b,info=build(p,standing);side='standing'if standing else'control';(a.work/('probe_'+side+'.sfc')).write_bytes(b)
 for name in ['menu_parent','menu_material','stand_v2_control','stand_v2_standing']:
  d=a.work/name;d.mkdir();(d/'home').mkdir();menu=name.startswith('menu_');rom=a.current.resolve()if name=='menu_parent'else a.work/('material.sfc'if menu else'probe_'+('standing'if name.endswith('standing')else'control')+'.sfc')
  obs=d/'observer.lua';obs.write_bytes(Path(__file__).with_name('menu_probe.lua'if menu else'stand_probe.lua').read_bytes())
  cfg=dict(output=str(d),state=str(a.state.resolve()),inputs=[[30,32,'y'],[100,102,'b']])
  if not menu:
   old=p[0x114200:0x1142cf];k=old.index(bytes.fromhex('130c3024'));cfg.update(frames=1200,inputs=[[30,32,'y'],[100,102,'b'],[160,338,'up']],dialogue=True,choices=[2,1],stop_return=True,setup=setup(r),event_snap=False,marks=dict(transform=0xc200+k,wake=0xc200+k+144))
  job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n');env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
  q=subprocess.run([str(a.runner.resolve()),str(rom),str(obs),'100'],env=env,capture_output=True,text=True,timeout=120);log=q.stdout+q.stderr;(d/'runner.log').write_text(log)
  ids={key:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for key,f in dict(rom=rom,state=a.state,core=a.core,runner=a.runner,observer=obs,job=job).items()};ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'));(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
  need(q.returncode==0 and not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),name+' runtime');print(name,(d/'result.json').read_text().strip(),flush=True)
 # Two short read-only native-PC observations, without modifying either state.
 for side in ['control','standing']:
  d=a.work/('boundary_'+side);d.mkdir();(d/'home').mkdir();state=a.work/('stand_v2_'+side)/'final.mss';rom=a.work/('probe_'+side+'.sfc');obs=d/'observer.lua';obs.write_bytes(Path(__file__).with_name('boundary_probe.lua').read_bytes());job=d/'job.lua';job.write_text('return '+lua(dict(output=str(d),state=str(state)))+'\n')
  q=subprocess.run([str(a.runner.resolve()),str(rom),str(obs),'20'],env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job)),capture_output=True,text=True,timeout=30);log=q.stdout+q.stderr;(d/'runner.log').write_text(log)
  ids={key:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for key,f in dict(rom=rom,state=state,core=a.core,runner=a.runner,observer=obs,job=job).items()};ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'));(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');need(q.returncode==0 and not log,'boundary runtime');print('boundary_'+side,(d/'result.json').read_text().strip(),flush=True)
if __name__=='__main__':main()
