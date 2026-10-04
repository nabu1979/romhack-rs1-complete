#!/usr/bin/env python3
"""Verify saved bounded first-sentinel evidence; no new native execution."""
import argparse,json,re
from pathlib import Path
from fixture import build,sha,need,STABLE,ORIGINAL
from run import PINS

def check(a):
 b,m=build(a.stable.read_bytes(),a.original.read_bytes());w=a.work
 stable=a.stable.read_bytes();original=a.original.read_bytes()
 native_segments=[]
 for v in m['source_segments']+ [dict(start=0x0000,end=0x0017),dict(start=0x098f,end=0x09d0)]:
  lo,hi=v['start'],v['end'];cpu=((lo//0x8000)<<16)|(0x8000+lo%0x8000);need(((cpu>>16)&0x7f)*0x8000+(cpu&0x7fff)==lo,'LoROM mapping');need(stable[lo:hi]==original[lo:hi]==b[lo:hi],'native original unchanged');native_segments.append(dict(file_start=lo,file_end_exclusive=hi,cpu_start=f'{cpu>>16:02X}:{cpu&65535:04X}',sha256=sha(original[lo:hi])))
 need(sha(a.stable.read_bytes())==STABLE and sha(a.original.read_bytes())==ORIGINAL,'stable/original pins')
 artifacts={}
 for name in ['guard','normal','normal_v2','isolated_v2']:
  d=w/name;ids=json.loads((d/'identity.json').read_text())
  for k,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((d/f).read_bytes())==ids[k]['sha256'],name+' '+k+' integrity')
  for k in ['core','runner']:need(ids[k]['sha256']==PINS[k],name+' '+k+' pin')
  need(ids['diagnostic_count']==0,name+' diagnostics')
  artifacts[name]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(d.iterdir())if f.is_file()and f.suffix in ['.py','.json','.lua','.tsv','.log','.mss','.ram']}
  if name!='normal_v2':need(ids['exit_code']==0,name+' process')
  else:need(ids['exit_code']==124 and not(d/'result.json').exists(),'historical timeout retained')
 need(json.loads((w/'guard/result.json').read_text())['result']=='ENTRY_OBSERVED_NO_PUMP','entry-only')
 need(json.loads((w/'normal/result.json').read_text())['result']=='FAIL_PUMP_ABI','v1 failure retained')
 sw=(w/'guard/setup_writes.tsv').read_text().splitlines()[1:];need(len(sw)==130 and sum(x.split('\t')[1]!=x.split('\t')[2]for x in sw)==9,'130/9 setup')
 d=w/'isolated_v2';ids=json.loads((d/'identity.json').read_text());res=json.loads((d/'result.json').read_text());obs=(d/'observer.lua').read_text();trace=(d/'abi.tsv').read_text()
 need('emu.write'not in obs and 'emu.setState'not in obs,'isolated observer no game/CPU writes')
 need((d/'probe.sfc').read_bytes()==b,'independent ROM reproduction')
 need(ids['state']['sha256']==sha((w/'guard/final.mss').read_bytes()) and ids['state_ram']['sha256']==sha((w/'guard/final.ram').read_bytes()),'natural entry lineage')
 old=(w/'guard/probe.sfc').read_bytes();diff={i for i,(x,y)in enumerate(zip(old,b))if x!=y};need(diff==set(ids['compatibility']['changed_offsets']),'compatibility diff');need(diff<=set(range(0x7fdc,0x7fe0))|set(range(0x10ea6c,0x10ea87)),'only checksum/unexecuted scene tail');need(old[0x10e100:0x10e400]==b[0x10e100:0x10e400]and old[0x114200:0x114400]==b[0x114200:0x114400],'same bridge/event layout')
 expected=dict(result='ONE_SENTINEL_NORMAL_ABI_RETURN',frames=4,observed_min_sp=0x1eb5,stack_write_min=0x1eb5,stack_write_max=0x1f0d,stack_writes=1972,nmi=4,irq=0,pumps=4,calls=32,thunk_returns=32,services=16)
 need(res==expected,'isolated bounded result');need('LOCALS\tbase=1ED9\tsp=1ED8' in trace and 'LOCALS_CLOSED' in trace,'local frame checks');need(trace.count('PUMP_RETURN\t')==4,'four normal pump returns');need('END\tONE_SENTINEL_NORMAL_ABI_RETURN\tpc=21:E194\tsp=1F0D' in trace,'bridge return')
 ids_seen=re.findall(r'SERVICE\t\d+\tactor=([0-9A-F]{2})',trace);need(ids_seen==[f'{i:02X}'for i in range(0x15,0x20)]+[f'{i:02X}'for i in range(1,6)],'observed IDs, not inferred eligibility')
 rows=[x.split('\t')for x in(d/'stack_writes.tsv').read_text().splitlines()];need(len(rows)==1972,'write count');need(min(int(x[0],16)for x in rows)==0x1eb5 and max(int(x[0],16)for x in rows)==0x1f0d,'actual write bounds')
 need(b[0x2172:0x2176]==a.stable.read_bytes()[0x2172:0x2176],'common hook unchanged');need([i for i in m['changed_offsets']if i<0x100000]==[0x7fdc,0x7fde],'only original checksum changes')
 edge_results={}
 for name in ['reset','scope','phase','depth','bank','source','end','map','stage']:
  ed=w/('edge_'+name);ei=json.loads((ed/'identity.json').read_text());er=json.loads((ed/'result.json').read_text());et=(ed/'abi.tsv').read_text();eo=(ed/'observer.lua').read_text();el=(ed/'runner.log').read_text()
  need(ei['exit_code']==0,name+' edge exit')
  for k,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((ed/f).read_bytes())==ei[k]['sha256'],name+' edge integrity')
  need(ei['rom']['sha256']==sha(b) and ei['state']['sha256']==ids['state']['sha256'],name+' edge input lineage')
  for k in ['core','runner']:need(ei[k]['sha256']==PINS[k],name+' runtime pin')
  need('emu.setState'not in eo,name+' no CPU forcing')
  if name=='reset':
   need(er['result']=='RESET_ABANDONED_LIVE_FRAME'and er['frames']==180 and er['calls']==0 and er['pumps']==1,'reset result')
   need('RESET_TXS\tpc=00:812B\tsp=1F1F'in et and 'RESET_HOLD_180\tscope=0000\tB8B9=00\tstale=0\tsaves=0'in et,'reset native abandonment')
   need(ei['diagnostic_count']==2 and el.splitlines()==['[CPU] Uninitialized memory read: $001760','[CPU] Uninitialized memory read: $001761'],'reset diagnostic exception')
   need('emu.write'not in eo,'reset no game writes')
  else:
   need(er==dict(result='ISOLATED_GUARD_DELEGATION',case=name,frames=0,changed_addresses=[0x1f07,0x1f0c,0x1f0d]),name+' rejection ABI')
   need(ei['diagnostic_count']==0 and not el,name+' clean rejection')
   need('EXPLICIT_NEGATIVE_SETUP\t'+name in et and 'DELEGATE\tpc=21:E800'in et,'declared artificial helper setup')
   need(eo.count('emu.write(')==1,'one setup write only')
  edge_results[name]=dict(result=er,diagnostics=ei['diagnostic_count'])
  artifacts['edge_'+name]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(ed.iterdir())if f.is_file()and f.suffix in ['.json','.lua','.tsv','.log']}
 result=dict(status='BOUNDED_INACTIVE_ABI_IRQ_NMI_LIFETIME_WITH_LIMITS',edge_results=edge_results,stable_sha256=STABLE,probe_v2_sha256=sha(b),native_result=res,native_service_counts=dict(thunk_RTS_to_RTL_calls=32,thunk_returns=32,original_008003_calls=4,total_service_calls=36,C38D_calls=16,proof='32 callee entries and32 bare-RTL return callbacks;4 observed pump entries/completions with source-pinned initial JSL008003.'),source_segments=native_segments,entry=dict(source='22:C2AC',end='22:C2D3',continuation='22:C2AE',mode='native M8/X16',P='A0',A='FF00',X='0000',Y='0000',DP='1200',DB='00',SP='1F0D'),locals=dict(bytes=40,range='1ED9..1F00',idle_SP='1ED8',opaque_bytes_preserved=38,counter_bytes=2,counter_initial=4,counter_final=0),observed_C38D_ids=ids_seen,minimum_SP_coverage='Only callee/return/NMI/stack-write callbacks, not every instruction. Lowest written address1EB5 can imply following push SP1EB4; no owned lower-bound or universal maximum proof.',failures_retained=['v1 FAIL_PUMP_ABI after one pump due private counter-loop M16','v2 full-approach external90-second timeout exit124 with no final report'],not_run=['post-wake second sentinel','title LOAD after this reset','non-reset live-frame abort/unwind'],limits=['No participant07..0C C38D entry occurs in this16-call window. These are observed IDs, not eligibility or movement evidence.','NMI4 observed; IRQ0 observed is not IRQ safety coverage.','Reset diagnostics at001760/001761 remain unexplained; this is not an all-clean claim.','Stack lower-bound ownership and all transitive/nonlocal lifetimes remain unclosed.','No fullscene/stagger/route implementation, B8 completion policy, stable adoption, or Unit9 completion.'],artifacts=artifacts)
 from argparse import Namespace
 from check_irq_pending import check as check_followup
 result['irq_pending_followup']=check_followup(Namespace(stable=a.stable,original=a.original,work=w/'irq_pending'))
 from check_nmi_dma import check as check_nmi
 result['nmi_dma_followup']=check_nmi(Namespace(stable=a.stable,original=a.original,work=w/'nmi_dma'))
 result['limits'].append('TheIRQ-only window did not prove NMI non-overlap. The final entry/RTI ledger establishes non-overlap for itsactualinactive4-pump conditions only;IRQdisabled does not mask NMI.')
 return result
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','work','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();v=check(a);a.output.write_text(json.dumps(v,indent=2)+'\n');print(v['status'])
if __name__=='__main__':main()
