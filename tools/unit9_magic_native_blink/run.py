#!/usr/bin/env python3
"""One candidate/control native fade primitive pair. No new event architecture."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess
PINS={'base':'4ed5b13720751c0eaac777ca016b6f42d0f2767e6d96d76f7a912f9559156ad9','state':'bb844447ed3bf5a2351b36bcc4b36ac4b0d52263302367ee6a0b28d8d3220255','ram':'f4f5f1ce204525511178736eda24d07f26fa6702f997e3d591149109c5ddad54','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,str):return json.dumps(v)
 return str(v).lower()
def arguments(description):
 p=argparse.ArgumentParser(description=description)
 for name in ['work',*PINS]:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args()
 for name,h in PINS.items():need(sha(getattr(a,name).read_bytes())==h,'identity '+name)
 return a
def build(base,side):
 need(sha(base)==PINS['base'] and side in ['candidate','control'],'base and side')
 body=bytes.fromhex('0ff114010ff01401'if side=='candidate'else'14111401')
 need(base[0x114354:0x114356]==bytes.fromhex('00ff'),'unfetched native-tail boundary')
 b=bytearray(base);b[0x114354:0x114354+len(body)]=body
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 dif=[i for i,(x,y)in enumerate(zip(base,b))if x!=y]
 need(all(0x7fdc<=i<0x7fe0 or 0x114354<=i<0x114354+len(body)for i in dif),'only unused tail and checksum')
 need(b[0x10e100:0x110000]==base[0x10e100:0x110000],'inherited helpers untouched')
 return bytes(b),dict(side=side,sha256=sha(b),base_sha256=sha(base),body_hex=body.hex(),changed_offsets=dif,terminal=0xc354+len(body),expected_pumps=39 if side=='candidate' else 40,primitive_pumps=35 if side=='candidate' else 36,postreturn_native_wait_pumps=4,new_persistent_RAM=0,setup_game_writes=0,cross_ROM_unused_tail_compatibility=True,own_ROM_prefix_claim=False)
def main():
 a=arguments(__doc__);root=a.work.resolve();source=Path(__file__).resolve().parent
 for side in ['candidate','control']:
  d=root/'run'/side;d.mkdir(parents=True);(d/'home').mkdir();b,meta=build(a.base.read_bytes(),side);(d/'probe.sfc').write_bytes(b);(d/'build.json').write_text(json.dumps(meta,indent=2)+'\n')
  for name in ['observer.lua','capture.lua']:(d/name).write_bytes((source/name).read_bytes())
  cfg=dict(output=str(d),state=str(a.state.resolve()),reference_ram=str(a.ram.resolve()),side=side,terminal=meta['terminal'],expected_pumps=meta['expected_pumps'],capture_helper=str(d/'capture.lua'))
  (d/'job.lua').write_text('return '+lua(cfg)+'\n')
  for n in ['observer.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
  ids={name:dict(sha256=h,bytes=getattr(a,name).stat().st_size)for name,h in PINS.items()};ids.update(side=side,rom_sha256=meta['sha256'],observer_sha256=sha((d/'observer.lua').read_bytes()),runner_seconds=30,process_seconds=45,frame_cap=64,pump_cap=44)
  env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'))
  try:q=subprocess.run([str(a.runner.resolve()),str(d/'probe.sfc'),str(d/'observer.lua'),'30'],env=env,capture_output=True,text=True,timeout=45);out,err=q.stdout,q.stderr;ids['exit_code']=q.returncode
  except subprocess.TimeoutExpired as e:
   out=e.stdout or b'';err=e.stderr or b'';out=out.decode(errors='replace')if isinstance(out,bytes)else out;err=err.decode(errors='replace')if isinstance(err,bytes)else err;ids.update(exit_code=124,process_timeout=True)
  (d/'runner.stdout.log').write_text(out);(d/'runner.stderr.log').write_text(err);ids['diagnostic_count']=(out+err).count('Uninitialized memory read');(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
  if (d/'result.json').exists():print(side,(d/'result.json').read_text(),flush=True)
  else:(d/'FAIL.json').write_text(json.dumps({'result':'FAIL_NO_TERMINAL','identity':ids},indent=2)+'\n');print(side,'FAIL_NO_TERMINAL',out[-2000:],err[-2000:],flush=True)
  need(ids['exit_code']==ids['diagnostic_count']==0,'process failure')
  need(not any(x in out+err for x in ['LuaException','stack traceback','Script failed','assertion failed']),'observer failure')
  need((d/'result.json').exists(),'terminal required')
if __name__=='__main__':main()
