#!/usr/bin/env python3
"""One bounded native display continuation; never replays boarding."""
from pathlib import Path
import argparse,json,os,subprocess
from boarding_run import sha,need,lua,syntax,PINS
PINS2={'rom':'91826a60035935f251286560705169e7c18b5460d59690a874ec6c52c5860473','state':'68085a14b3f00ae91b70e80bc272380d07a642c710d26c5c431479c63c8aca93','reference_ram':'418becf9cdceb9e07733ad7be119b32b7027359d4fb4818e6257bd671efacb5d','core':PINS['core'],'runner':PINS['runner']}
def build(src):
 need(sha(src)==PINS2['rom'],'own source ROM');need(src[0x114404:0x114406]==bytes.fromhex('00ff'),'unfetched sentinel')
 b=bytearray(src);b[0x114404:0x11440a]=bytes.fromhex('0f01140200ff');b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 diff=[i for i,(a,z)in enumerate(zip(src,b))if a!=z];need(all(0x7fdc<=i<0x7fe0 or 0x114404<=i<0x11440a for i in diff),'future tail only')
 return bytes(b),dict(parent_ROM_sha256=sha(src),sha256=sha(b),changed_offsets=diff,script='0F01 1402 00FF',entry='unfetched22:C404 at00:A0A5',terminal='unfetched22:C408',boarding_replay=False)
def main():
 ap=argparse.ArgumentParser()
 for n in [*PINS2,'work']:ap.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=ap.parse_args()
 for n,h in PINS2.items():need(sha(getattr(a,n).read_bytes())==h,n+' identity')
 out=a.work.resolve();out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir();here=Path(__file__).parent
 b,m=build(a.rom.read_bytes());rom=out/'probe.sfc';rom.write_bytes(b);(out/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 for n in ['display.lua','capture.lua']:(out/n).write_bytes((here/n).read_bytes())
 cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(out/'capture.lua'),frame_cap=32)
 job=out/'job.lua';job.write_text('return '+lua(cfg)+'\n')
 for p in [job,out/'display.lua',out/'capture.lua']:syntax(p)
 files={n:getattr(a,n)for n in PINS2}|{'probe_rom':rom,'observer':out/'display.lua','capture_helper':out/'capture.lua','job':job}
 meta=dict(inputs={k:dict(sha256=sha(v.read_bytes()),bytes=v.stat().st_size)for k,v in files.items()},setup_game_writes=0,frame_cap=32,runner_seconds=30)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(out/'display.lua'),'30'],env=env,text=True,capture_output=True,timeout=35);log=q.stdout+q.stderr;meta['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
  log=txt(e.stdout)+txt(e.stderr)+'\nPROCESS_TIMEOUT\n';meta['exit_code']=124
 (out/'runner.log').write_text(log);meta['diagnostics']=log.count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(meta,indent=2)+'\n')
 need(meta['exit_code']==0 and (out/'result.json').exists(),'terminal/process failure');r=json.loads((out/'result.json').read_text());print(json.dumps(r),flush=True);need(r['result']=='PASS_NATIVE_BOAT_DISPLAY_CONTINUATION','functional failure')
if __name__=='__main__':main()
