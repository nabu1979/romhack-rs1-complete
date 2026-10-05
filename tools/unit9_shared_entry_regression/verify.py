#!/usr/bin/env python3
"""Verify saved pairs and retained failures without launching an emulator."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def need(v,m):
 if not v:raise ValueError(m)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def retained_failure(d,detail,frame):
 r=json.loads((d/'result.json').read_text());rt=json.loads((d/'runtime.json').read_text());p=json.loads((d/'preflight.json').read_text())
 need(r['result']=='FAIL'and r['detail']==detail and r['frames']==frame,'retained FAIL identity')
 need((d/'failure.json').is_file()and rt['exit_code']==0 and not rt['timeout']and rt['uninitialized_reads']==0,'retained clean stop')
 for name,x in rt['artifacts'].items():need(digest(d/name)==x['sha256'],'retained runtime artifact '+name)
 for name,x in p['prepared_files'].items():need(digest(d/name)==x['sha256'],'retained prepared artifact '+name)
 return dict(result='FAIL_RETAINED',frame=frame,reason=detail,not_reclassified_as_PASS=True)
def verify(root):
 native=module('shared_native_check',HERE/'native/check.py');boundary=module('shared_boundary_run',HERE/'sheryl/run.py')
 n=native.compare(root/'corrected/run/native_nearest_parent',root/'corrected/run/native_nearest_current')
 s=boundary.compare(root/'sheryl-boundary/run/parent',root/'sheryl-boundary/run/current')
 failures=[retained_failure(root/'run/native_nearest_parent','one expected choice branch',107),retained_failure(root/'corrected/run/sheryl_decline_parent','complete shared chain',377)]
 need(not(root/'corrected/run/sheryl_decline_current/launch.once').exists(),'unaffected current decline must remain unlaunched')
 need(len(list(root.rglob('launch.once')))==6,'only six recorded native launches')
 need(all(not v for v in n['used_stack_differences'].values())and all(not v for v in s['paired_used_stack_differences'].values()),'both pairs RAM-equal including used stack')
 return dict(status='SAVED_TWO_PAIRS_PASS_TWO_FAILURES_RETAINED',native=dict(status=n['status'],frames=n['parent']['frames'],boundaries=n['boundaries'],chains=n['parent']['private_chains'],paired_RAM_differences=0),sheryl=dict(status=s['status'],frames=s['frames'],stopped_before_BC00_instruction=True,paired_RAM_differences=0,battle_reward_entries=0),retained_failures=failures,current_decline_unlaunched=True,launches=6,native_execution_performed=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('--private-root',type=Path,required=True);p.add_argument('--out',type=Path);a=p.parse_args();r=verify(a.private_root.resolve());s=json.dumps(r,indent=2)+'\n'
 if a.out:a.out.write_text(s)
 print(s)
if __name__=='__main__':main()
