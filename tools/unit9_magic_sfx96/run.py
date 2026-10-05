#!/usr/bin/env python3
"""One native96 audition; two explicit driver-request parameter setup writes."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess
PINS={'base':'4ed5b13720751c0eaac777ca016b6f42d0f2767e6d96d76f7a912f9559156ad9','state':'bb844447ed3bf5a2351b36bcc4b36ac4b0d52263302367ee6a0b28d8d3220255','ram':'f4f5f1ce204525511178736eda24d07f26fa6702f997e3d591149109c5ddad54','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
PINS['original']='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
SOURCE_SHA='d7e0611ce3ac6d55f7471caaf120044d2f4f254aa8fd9c6f082391894fed7f7a'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,str):return json.dumps(v)
 return str(v).lower()
def build(base,ident):
 need(sha(base)==PINS['base'] and ident==0x96,'inputs');b=bytearray(base);body=bytes([0x0b,ident,0x14,8]);need(b[0x114354:0x114356]==bytes.fromhex('00ff'),'unused seam')
 b[0x114354:0x114358]=body;b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 dif=[i for i,(x,y)in enumerate(zip(base,b))if x!=y];need(all(0x7fdc<=i<0x7fe0 or 0x114354<=i<0x114358 for i in dif),'only unused tail and checksum')
 return bytes(b),dict(id=ident,sha256=sha(b),base_sha256=PINS['base'],body_hex=body.hex(),changed_offsets=dif,new_persistent_RAM=0,new_audio_or_sample_bytes=0,field_packet='019611F8',audition_packet='01960F2F',observer_setup_writes=2,setup_addresses=['1702','1703'],actual_DarkWeb_battle_executed=False)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['work',*PINS]:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--source-contract',type=Path,required=True)
 a=p.parse_args();source=Path(__file__).resolve().parent
 for n,h in PINS.items():need(sha(getattr(a,n).read_bytes())==h,'identity '+n)
 original=a.original.read_bytes();base=a.base.read_bytes();need(base[0x20000:0x24800]==original[0x20000:0x24800],'original driver and resident audio bytes')
 need(sha(a.source_contract.read_bytes())==SOURCE_SHA,'source contract identity');contract=json.loads(a.source_contract.read_text())
 for span in contract['source_spans']:
  lo=int(span['file_start'],16);hi=int(span['file_end_exclusive'],16);need(sha(original[lo:hi])==span['sha256'],'source span '+span['name'])
 for ident in [0x96]:
  d=a.work.resolve()/'run'/f'{ident:02X}';d.mkdir(parents=True);(d/'home').mkdir();b,meta=build(a.base.read_bytes(),ident);(d/'probe.sfc').write_bytes(b);(d/'build.json').write_text(json.dumps(meta,indent=2)+'\n');(d/'observer.lua').write_bytes((source/'observer.lua').read_bytes())
  cfg=dict(output=str(d),state=str(a.state.resolve()),ram=str(a.ram.resolve()),ident=ident);(d/'job.lua').write_text('return '+lua(cfg)+'\n')
  for n in ['observer.lua','job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
  ids={n:dict(sha256=h,bytes=getattr(a,n).stat().st_size)for n,h in PINS.items()};ids.update(id=ident,rom_sha256=meta['sha256'],observer_sha256=sha((d/'observer.lua').read_bytes()),source_contract_sha256=SOURCE_SHA,frame_cap=32,pump_cap=20,runner_seconds=30,process_seconds=45,packet='01960F2F',observer_setup_writes=2)
  env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'))
  try:q=subprocess.run([str(a.runner.resolve()),str(d/'probe.sfc'),str(d/'observer.lua'),'30'],env=env,capture_output=True,text=True,timeout=45);out,err=q.stdout,q.stderr;ids['exit_code']=q.returncode
  except subprocess.TimeoutExpired as e:
   out=e.stdout or b'';err=e.stderr or b'';out=out.decode(errors='replace')if isinstance(out,bytes)else out;err=err.decode(errors='replace')if isinstance(err,bytes)else err;ids.update(exit_code=124,process_timeout=True)
  (d/'runner.stdout.log').write_text(out);(d/'runner.stderr.log').write_text(err);ids['diagnostic_count']=(out+err).count('Uninitialized memory read');(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
  print(f'{ident:02X}',(d/'result.json').read_text()if(d/'result.json').exists()else((d/'FAIL.json').read_text()if(d/'FAIL.json').exists()else'FAIL_NO_RESULT'),flush=True)
  need(ids['exit_code']==ids['diagnostic_count']==0 and not(out+err).strip(),'clean runtime');need((d/'result.json').exists(),'normal terminal required')
if __name__=='__main__':main()
