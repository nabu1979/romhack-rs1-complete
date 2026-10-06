#!/usr/bin/env python3
"""Fail-closed saved NPC protection evidence checker. Does not run emulator."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent
D=ROOT/'corrected'
def need(v,m):
 if not v:raise ValueError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return [dict(tag=q[0],**dict(x.split('=',1) for x in q[1:])) for q in (s.split('\t') for s in p.read_text().splitlines())]
def writes(p):return [dict(frame=int(q[0]),observed_next_pc=q[1],address=int(q[2],16),value=int(q[3],16)) for q in (s.split('\t') for s in p.read_text().splitlines())]
def main():
 proof=json.loads((D/'compatibility.json').read_text())
 need(proof['status']=='COMPATIBLE_MIGRATED_NATIVE_BOUNDARY','proven migration')
 for name,x in proof['inputs'].items():need(sha(Path(x['path']))==x['sha256'],'pinned input '+name)
 results={};boundaries={};wr={}
 for variant in ['original','candidate']:
  p=D/variant;r=json.loads((p/'result.json').read_text());runtime=json.loads((p/'runtime.json').read_text());pre=json.loads((p/'preflight.json').read_text())
  need(r['result']=='PASS_BOUNDED_NPC_DELEGATION' and r['frames']==5,'bounded pass '+variant)
  need(r['observer_RAM_CPU_writes']==0,'read-only observer')
  need(runtime['exit_code']==0 and not runtime['timeout'] and runtime['diagnostics']==0,'clean runtime '+variant)
  for name,x in runtime['artifacts'].items():need(sha(p/name)==x['sha256'],'runtime artifact '+variant+'/'+name)
  for name in ['rom','observer','job']:need(sha(Path(pre[name]['path']))==pre[name]['sha256'],'prepared '+name)
  need(pre['compatibility_sha256']==sha(D/'compatibility.json'),'pinned compatibility')
  rows_=rows(p/'boundaries.tsv');boundaries[variant]=rows_;wr[variant]=writes(p/'writes.tsv');results[variant]=r
  need((p/'setup.ram').read_bytes()==Path(proof['inputs']['ram']['path']).read_bytes(),'unmodified full setup '+variant)
  for name in ['setup','native_dialogue','final']:
   ram=(p/(name+'.ram')).read_bytes();need(len(ram)==0x20000,'full WRAM')
   baseline=(p/'setup.ram').read_bytes()
   for a,z in proof['protected_spans']:need(ram[a:z]==baseline[a:z],'protected '+variant+'/'+name+'/'+hex(a))
   for ext in ['mss','png']:need((p/(name+'.'+ext)).is_file(),'capture '+ext)
  need(r['counts']['NATIVE_DIALOGUE']==r['counts']['RESOLVER_HOOK']==r['counts']['NATIVE_RESOLVER_DELEGATE']==1,'single native boundaries')
 need(results['candidate']['counts']==dict(MAGIC_RESOLVER=1,NATIVE_DIALOGUE=1,NATIVE_RESOLVER_DELEGATE=1,OUTER_B000=1,OUTER_FALLBACK=1,RESOLVER_FALLBACK=1,RESOLVER_HOOK=1,SHERYL_RESOLVER=1),'candidate actual B000/resolver delegation')
 need(results['original']['counts']==dict(NATIVE_DIALOGUE=1,NATIVE_RESOLVER_DELEGATE=1,RESOLVER_HOOK=1),'original native path')
 common=[]
 for x in boundaries['original']:
  yy=[y for y in boundaries['candidate'] if y['tag']==x['tag']];need(len(yy)==1 and yy[0]==x,'exact common CPU/live boundary '+x['tag']);common.append(x)
 diffs={};explanations=[]
 expected={'setup':[],'native_dialogue':[0x1f0c,0x1f0d,0x1f0e,0x1f0f,0x1f10,0x1f11],'final':[0x1f03,0x1f04,0x1f05,0x1f06]}
 for name,tag in [('setup','RESTORED'),('native_dialogue','NATIVE_DIALOGUE'),('final','NATIVE_RESOLVER_DELEGATE')]:
  a=(D/'original'/(name+'.ram')).read_bytes();b=(D/'candidate'/(name+'.ram')).read_bytes();s=int(next(x['sp'] for x in common if x['tag']==tag),16)
  dd=[dict(address=f'7E:{i:04X}',offset=i,original=x,candidate=y) for i,(x,y) in enumerate(zip(a,b)) if x!=y]
  need([x['offset'] for x in dd]==expected[name],'exact explained stack differences '+name)
  need(all(0x1e00<=x['offset']<=s for x in dd),'all differences below live S '+name)
  need(a[s+1:0x2000]==b[s+1:0x2000],'live caller stack equal '+name)
  for x in dd:
   choices=[w for w in wr['candidate'] if w['address']==x['offset'] and ((name=='native_dialogue' and w['observed_next_pc'].startswith('21B0')) or name=='final')]
   need(choices and choices[-1]['value']==x['candidate'],'candidate differing-byte writer '+name+'/'+x['address'])
   w=choices[-1];x['candidate_writer_observed_next_pc']=w['observed_next_pc'];x['candidate_writer_frame']=w['frame']
   if name=='final':
    ow=[z for z in wr['original'] if z['address']==x['offset']][-1];need(ow['value']==x['original'],'original dead-stack writer');x['original_writer_observed_next_pc']=ow['observed_next_pc'];x['original_writer_frame']=ow['frame']
   else:x['original_value_provenance']='Unchanged from identical starting WRAM; no original write to this byte before 00:980C.'
   if name=='native_dialogue':
    meaning={0x1f0c:'PHY saved Y high byte',0x1f0d:'PHX saved X low byte',0x1f0e:'PHX saved X high byte',0x1f0f:'PHA saved full A low byte',0x1f10:'PHA saved full A high byte',0x1f11:'PHP saved P'}[x['offset']]
    need(w['frame']==0 and w['observed_next_pc'] in ['21B001','21B004','21B005','21B006'],'outer stack save provenance');x['reason']='21:B000 '+meaning+'; consumed by fallback PLY/PLX/PLA/PLP before native JML.'
   else:
    need(w['frame']==5 and w['observed_next_pc'] in ['21E405','21E406'],'resolver stack save provenance');x['reason']='21:E400 '+('PHY saved Y' if x['offset']<0x1f05 else 'PHX saved X')+'; consumed before delegation through 21:B200 and original PHX/LDA.'
  diffs[name]=dd
 need(json.loads((ROOT/'original/result.json').read_text())['result']=='FAIL','prior observer cap failure retained')
 result=dict(status='PASS_PAIRED_ORIGINAL_NPC_PROTECTION',candidate_sha256=proof['inputs']['candidate']['sha256'],original_sha256=proof['inputs']['original']['sha256'],source_state_sha256=proof['inputs']['state']['sha256'],frames_each=5,emulator_launches={'prior_retained_cap_failure':1,'corrected_original':1,'corrected_candidate':1},diagnostics_each=0,observer_RAM_CPU_writes=0,common_boundary_rows=common,CPU_full_A_P_DP_DB_S_and_live_stack_equal=True,non_stack_WRAM_equal=True,protected_WRAM_equal=True,SRAM_comparison='Not measured: stopped in native dialogue, no SAVE/LOAD operation in scope.',dead_stack_differences=diffs,candidate_counts=results['candidate']['counts'],original_counts=results['original']['counts'],instruction_count='Not instrumented in corrected pair; result instructions=0 is an unused counter, not zero execution.',scope='Non-target ordinary actor0B/kind45/event0206: before native contact JSL through B000 fallback to 00:980C and first non-target event resolver fallback to 00:A01F. Stops before resolver continuation.',limitations=proof['limitations'],claim='Bounded original protection evidence only. No whole dialogue return, Magic trajectory, battle, save compatibility or release-adoption claim.')
 out=json.dumps(result,indent=2)+'\n'
 if len(sys.argv)>1:Path(sys.argv[1]).write_text(out)
 print(out)
if __name__=='__main__':main()
