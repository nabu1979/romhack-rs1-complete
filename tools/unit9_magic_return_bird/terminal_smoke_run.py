#!/usr/bin/env python3
"""Exactly one auxiliary zero-step candidate capture/stop smoke."""
from pathlib import Path
import argparse,json,os,subprocess
from one_bird_fixture import sha,need
from one_bird_run import lua,syntax
def main():
 p=argparse.ArgumentParser()
 for n in ['rom','state','reference_ram','reference_state','core','runner','work']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=p.parse_args();root=a.work.resolve();root.mkdir(exist_ok=False);(root/'home').mkdir();here=Path(__file__).parent
 need(sha(a.state.read_bytes())=='b726e871c4a1db70a414fb841d5002d12de14c3600abddf3d1ce735f6ffa2a2b','candidate native return source')
 need(sha(a.rom.read_bytes())=='1e4878a58bea265b962eeee3110f643eed79cff77c23a8939ab95a4f54c2f8a7','ownROM')
 for n in ['terminal_smoke.lua','capture.lua']:(root/n).write_bytes((here/n).read_bytes())
 cfg=dict(output=str(root),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(root/'capture.lua'))
 job=root/'job.lua';job.write_text('return '+lua(cfg)+'\n')
 for f in [root/'terminal_smoke.lua',root/'capture.lua',job]:syntax(f)
 inputs={'rom':a.rom,'state':a.state,'reference_ram':a.reference_ram,'reference_state':a.reference_state,'core':a.core,'runner':a.runner,'observer':root/'terminal_smoke.lua','capture_helper':root/'capture.lua','job':job}
 identity=dict(inputs={k:dict(sha256=sha(v.read_bytes()),bytes=v.stat().st_size)for k,v in inputs.items()},setup_game_writes=0)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(root/'home'),RS1_MAGIC_JOB=str(job))
 q=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(root/'terminal_smoke.lua'),'20'],env=env,text=True,capture_output=True,timeout=30);log=q.stdout+q.stderr;(root/'runner.log').write_text(log)
 identity.update(exit_code=q.returncode,diagnostics=log.count('Uninitialized memory read'));(root/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 need(q.returncode==0 and(root/'result.json').exists(),'terminal failed');r=json.loads((root/'result.json').read_text());need(r['result']=='PASS_ZERO_STEP_SAFE_EXEC_CAPTURE_FLUSH_STOP'and r['emulated_frames']==0,'zero-step outcome')
 need((root/'final.ram').read_bytes()==a.reference_ram.read_bytes(),'restored/capturedRAM')
 def state(f):return dict(line.split('\t',1)for line in f.read_text().splitlines())
 before=state(a.reference_state);after=state(root/'final.state.tsv');delta={k:[before[k],after[k]]for k in before if before[k]!=after[k]}
 need(all(k.startswith('spc.')for k in delta),'mainCPU or non-SPC device mismatch')
 r.update(status='AUX_RUNTIME_PASS_FULL_DEVICE_EQUALITY_FAIL'if delta else'AUX_RUNTIME_AND_DEVICE_CHECK_PASS',full_device_equality=not bool(delta),own_ROM=True,complete_capture=True,whole_WRAM_equal=True,main_CPU_and_non_SPC_device_equal=True,SPC_device_state_equal=not bool(delta),SPC_difference_count=len(delta),SPC_differences=delta,exit_code=q.returncode,diagnostics=identity['diagnostics'],scope='Auxiliary restoration/capture/flush/stop only. Does not replay field, prove audio-state identity or convert earlier process failures toPASS.',capture_helper_sha256=sha((root/'capture.lua').read_bytes()))
 (root/'checked-result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
if __name__=='__main__':main()
