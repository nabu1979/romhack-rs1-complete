#!/usr/bin/env python3
"""One bounded future-tail component run from the acquired same-version seam."""
from pathlib import Path
import argparse,json,os,subprocess
from tail_fixture import build,sha,need,SCRATCH
from capture_seam import lua,syntax,PINS
SEAM='3efc62704d3a2dcc524086e4b19d39128888966af8114c8ca4744478fc781059'
RAM='87c7ebf628c307789d1a6e36e119e3366876a04a5fca9d5719990f71e6b80d22'
def main():
 p=argparse.ArgumentParser()
 for n in ['base','wsc','state','reference_ram','destination_reference','core','runner','work']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 p.add_argument('--prepare-only',action='store_true');a=p.parse_args()
 need(sha(a.state.read_bytes())==SEAM and sha(a.reference_ram.read_bytes())==RAM,'actual seam inputs')
 for k in ['core','runner']:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' identity')
 dest=a.destination_reference.read_bytes();need(sha(dest)=='fc7a820b4ce39cdc7d594812c009952ba6de5803cdf19bbf9cd9693a5dc03916','native destination reference')
 out=a.work.resolve();out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir();here=Path(__file__).parent
 b,m=build(a.base.read_bytes(),a.wsc.read_bytes());rom=out/'probe.sfc';rom.write_bytes(b);(out/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 for n in ['observe_tail.lua','capture.lua']:(out/n).write_bytes((here/n).read_bytes())
 cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(out/'capture.lua'),G=m['gateway_labels'],L=m['actor_labels'],scratch=SCRATCH,west=m['west'],west_hold=m['west_end']-5,frame_hex=m['frame_hex'],destination_actor06_hex=(dest[0x1133:0x1135]+dest[0x1444:0x1445]+dest[0x1463:0x1464]+dest[0x1488:0x148a]).hex())
 job=out/'job.lua';job.write_text('local c='+lua(cfg)+'\nlocal function bytes(h)return h:gsub("..",function(x)return string.char(tonumber(x,16))end)end\nc.frame_bytes=bytes(c.frame_hex);c.destination_actor06=bytes(c.destination_actor06_hex)\nreturn c\n')
 for f in [job,out/'observe_tail.lua',out/'capture.lua']:syntax(f)
 files={k:getattr(a,k)for k in ['base','wsc','state','reference_ram','destination_reference','core','runner']}|{'rom':rom,'observer':out/'observe_tail.lua','helper':out/'capture.lua','job':job}
 identity=dict(inputs={k:dict(sha256=sha(v.read_bytes()),bytes=v.stat().st_size)for k,v in files.items()},prefix_frames=140,actor_updates=13,presentation_frames=280,outward_frames=32,exit_frames=256,total_frame_cap=768,runner_seconds=80,process_seconds=90,setup_game_writes=0)
 (out/'prepared.json').write_text(json.dumps(identity,indent=2)+'\n')
 if a.prepare_only:print(json.dumps({'prepared':str(out),'ROM_sha256':sha(b),'runtime_started':False}));return
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(out/'observe_tail.lua'),'80'],env=env,text=True,capture_output=True,timeout=90);log=q.stdout+q.stderr;identity['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
  log=txt(e.stdout)+txt(e.stderr)+'\nPROCESS_TIMEOUT\n';identity['exit_code']=124
 (out/'runner.log').write_text(log);identity['diagnostics']=log.count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 need(identity['exit_code']==0 and identity['diagnostics']==0 and(out/'result.json').exists(),'terminal/process failure');r=json.loads((out/'result.json').read_text());print(json.dumps(r));need(r['result']=='PASS_ACTOR06_TEXT_STEP_EXIT_VISUAL_REVIEW_PENDING','functional failure')
if __name__=='__main__':main()
