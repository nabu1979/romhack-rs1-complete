#!/usr/bin/env python3
"""Read-only evidence verification. Preserves functional results and process failures separately."""
from pathlib import Path
import argparse,ast,hashlib,json,re
from one_bird_run import syntax
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(p):return json.loads(p.read_text())
def state(p):return dict(line.split('\t',1)for line in p.read_text().splitlines())
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--public-output',type=Path,help='Optional metadata export without raw SPC state values.');a=p.parse_args();r=a.work
 need(a.public_output is None or a.public_output.resolve()!=a.output.resolve(),'public/private outputs must differ')
 need(sha(a.base.read_bytes())=='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0','stable unchanged')
 report=data(r/'one-bird-proof.json');allowed={0x1135,0x116c,0x1445,0x1507,0xa471}|set(range(0x1a70,0x1a80))
 for name in ['staged','update_8','update_16','update_32','body_return']:
  candidate=(r/'pair2/candidate'/(name+'.ram')).read_bytes();control=(r/'pair2/control'/(name+'.ram')).read_bytes();diff=[i for i,(x,y)in enumerate(zip(candidate,control))if x!=y]
  need(set(diff)<=allowed,'non-targetWRAM');need([f'{i:05X}'for i in diff]==report['body']['comparisons'][name]['offsets'],'reported diff ledger')
 for side in ['candidate','control']:
  q=r/'pair2'/side;trace=(q/'trace.tsv').read_text();need(trace.count('\tNATIVE_47\t')==13 and trace.count('\tNATIVE_4A\t')==1,'native initializer counts')
  need(trace.count('\tUPDATE\t')==32 and '\t32\tPOSITIVE\t'in trace and '\t32\tBODY_RETURN\t'in trace,'positive32 capture')
  need('FAIL_'not in trace,'body guard failure');need(data(q/'identity.json')['exit_code']==124,'wholeprocess failure retained')
  for identname in ['rom','observer','job']:
   actual={'rom':q/'probe.sfc','observer':q/'observer.lua','job':q/'job.lua'}[identname]
   need(sha(actual.read_bytes())==data(q/'identity.json')['inputs'][identname]['sha256'],'recorded runtime source')
  q=r/'close1'/side;need(data(q/'identity.json')['exit_code']==124 and not(q/'final.mss').exists()and not(q/'result.json').exists(),'terminal failure retained')
  need((q/'npc_return.mss').exists(),'valid native-return capture');trace=(q/'trace.tsv').read_text()
  for tag in ['NATIVE_records','NATIVE_oam','OAM_CLEARED','NATIVE_motion','NATIVE_draw','NPC_RETURN']:need(tag in trace,'native reconstruction '+tag)
 for name in ['npc_return','final']:
  need((r/'close1/candidate'/(name+'.ram')).read_bytes()==(r/'close1/control'/(name+'.ram')).read_bytes(),'whole exitWRAM')
  need((r/'close1/candidate'/(name+'.png')).read_bytes()==(r/'close1/control'/(name+'.png')).read_bytes(),'exit image')
  x=state(r/'close1/candidate'/(name+'.state.tsv'));y=state(r/'close1/control'/(name+'.state.tsv'));delta={k:[x[k],y[k]]for k in x if x[k]!=y[k]}
  need(set(delta)=={'cpu.cycleCount','internalRegisters.aluMulDiv.prevCpuCycle'},'explicit exit counter differences')
 smoke=r/'terminal-smoke';result=data(smoke/'result.json');identity=data(smoke/'identity.json')
 need(result['result']=='PASS_ZERO_STEP_SAFE_EXEC_CAPTURE_FLUSH_STOP'and result['emulated_frames']==0 and identity['exit_code']==0 and identity['diagnostics']==0,'auxiliary terminal runtime')
 need((smoke/'final.ram').read_bytes()==(r/'close1/candidate/npc_return.ram').read_bytes(),'terminal restoredWRAM')
 before=state(r/'close1/candidate/npc_return.state.tsv');after=state(smoke/'final.state.tsv');delta={k:dict(before=before[k],after=after[k])for k in before if before[k]!=after[k]}
 need(bool(delta)and all(k.startswith('spc.')for k in delta),'preserve SPC-only full-device postcheck failure')
 need(all((smoke/('final.'+ext)).exists()for ext in ['ram','png','mss','state.tsv']),'complete safeexec capture')
 report['auxiliary_terminal_smoke']=dict(runtime_result=result['result'],exit_code=0,emulated_frames=0,diagnostics=0,complete_capture=True,original_postcheck_status='FAIL_FULL_DEVICE_EQUALITY',original_python_postcheck_exit=1,whole_WRAM_equal=True,main_CPU_and_non_SPC_device_equal=True,full_device_equality=False,SPC_difference_count=len(delta),SPC_difference_fields=list(delta),SPC_raw_differences=delta,scope='Restoration/capture/flush/stop only. No new field replay. Does not convert earlier processFAILs toPASS and does not establish audio-state identity.')
 helper=Path(__file__).with_name('capture.lua');need(sha(helper.read_bytes())==identity['inputs']['capture_helper']['sha256'],'shared helper identity')
 source_files={}
 for f in Path(__file__).parent.iterdir():
  if f.suffix=='.py':ast.parse(f.read_text(),str(f))
  elif f.suffix=='.lua':syntax(f)
  else:continue
  need(re.search(r'/workspace/(?:shared|scratch)/',f.read_text())is None,'portable source path');source_files[f.name]=sha(f.read_bytes())
 for n in ['one_bird_probe.lua','close_bird.lua']:
  source=Path(__file__).with_name(n).read_text();need('createSavestate'not in source and "assert(execDepth>0,'capture requires exec callback')"in source and "phase='finish_pending'"in source and'shared.capture'in source and'shared.finish'in source,'local capture guard')
 report['tool_correction']=dict(shared_capture_helper_sha256=sha(helper.read_bytes()),Lua_and_Python_syntax='PASS',capture_guard='Snapshot wrapper requires registered exec context; terminal requests defer to a one-shot exec callback. Field observers use sibling shared.capture/shared.finish. No direct createSavestate remains in those field observers.',corrected_field_observers_rerun=False,portable_sources=source_files)
 report['verification_status']='VERIFIED_MIXED_FUNCTIONAL_EVIDENCE_AND_PRESERVED_FAILURES';a.output.write_text(json.dumps(report,indent=2)+'\n');private_sha=sha(a.output.read_bytes())
 public_sha=None
 if a.public_output is not None:
  public=json.loads(json.dumps(report))
  del public['auxiliary_terminal_smoke']['SPC_raw_differences']
  # Other report fields are semantic findings, field names/offsets or artifact hashes;
  # no RAM/VRAM/CGRAM/OAM/SPC byte dumps are included in this evidence report.
  public['private_evidence_sha256']=private_sha
  a.public_output.write_text(json.dumps(public,indent=2)+'\n');public_sha=sha(a.public_output.read_bytes())
 print(json.dumps(dict(status=report['verification_status'],body_non_target_WRAM_equal=True,exit_whole_WRAM_equal=True,terminal_runtime_exit=0,terminal_full_device_check='FAIL',SPC_difference_count=len(delta),private_sha256=private_sha,public_sha256=public_sha)))
if __name__=='__main__':main()
