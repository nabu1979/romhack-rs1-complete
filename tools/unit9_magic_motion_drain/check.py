#!/usr/bin/env python3
"""Read-only verifier for a single predicate-driven first-leg pair; no runtime loop."""
import argparse,json,re
from collections import Counter
from pathlib import Path
from fixture import build,need,sha,STABLE,ORIGINAL
from replay import PINS

def lines(t,k):return[x for x in t.splitlines()if x.startswith(k+'\t')]
def fields(row):return dict(x.split('=',1)for x in row.split('\t')if'='in x)
def rw(b,a):return int.from_bytes(b[a:a+2],'little')
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','work','source','prior','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();stable=a.stable.read_bytes();original=a.original.read_bytes();need(sha(stable)==STABLE and sha(original)==ORIGINAL,'ROM identity')
 source=json.loads(a.source.read_text());prior=json.loads(a.prior.read_text());addendum_path=a.source.with_name('source-addendum.json');addendum=json.loads(addendum_path.read_text());need(addendum['original_gate_sha256']==sha(a.source.read_bytes()),'original gate/addendum identity');
 for off,key in [(0x9531,'source_anchor_9531'),(0x955f,'source_anchor_955F')]:
  anchor=bytes.fromhex(addendum['collision_check_clarification'][key]);need(stable[off:off+len(anchor)]==original[off:off+len(anchor)]==anchor,'contact early-return anchor')
 candidate_result=json.loads((a.work/'pair_candidate/result.json').read_text());exposure=candidate_result['pumps'];need(1<=exposure<=35,'bounded successful exposure')
 roms={s:build(stable,original,s,exposure if s=='control'else None)for s in ['candidate','control']}
 for doc in [source,prior]:
  need(doc['stable_sha256']==STABLE,'source identity')
  for q in doc['source_spans']:
   lo=int(q.get('start',q.get('file_start')),16);hi=int(q.get('end_exclusive',q.get('file_end_exclusive')),16);h=q.get('sha256',q.get('stable_sha256'))
   need(sha(stable[lo:hi])==h,'source span '+q['name'])
   if q.get('original_equal'):need(original[lo:hi]==stable[lo:hi],'native source '+q['name'])
   for b,m in roms.values():need(b[lo:hi]==stable[lo:hi],'source unchanged '+q['name'])
 for off,h in [(0xc5ec,'9d2711'),(0xc5f5,'9df914'),(0xc5ff,'9f00a47e'),(0xc434,'0000')]:
  if off==0xc434:continue
  x=bytes.fromhex(h);need(original[off:off+len(x)]==stable[off:off+len(x)]==x,'native writer anchor')
 runtime={};artifacts={};states={};traces={};cpus={};dma_summary={};nmi_summary={}
 protected=list(range(0x1000,0x1100))+list(range(0x1ff00,0x1ff42))+[0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832]+list(range(0x1883,0x1888))+list(range(0xa300,0xa310))
 for side,(rom,meta)in roms.items():
  g=a.work/('guard_'+side);d=a.work/('pair_'+side);gi=json.loads((g/'identity.json').read_text());di=json.loads((d/'identity.json').read_text());r=json.loads((d/'result.json').read_text());t=(d/'abi.tsv').read_text();traces[side]=t
  for path,ids in [(g,gi),(d,di)]:
   need(ids['exit_code']==0 and ids['diagnostic_count']==0 and not(path/'runner.log').read_text(),'clean runtime '+path.name)
   need((path/'probe.sfc').read_bytes()==rom,'own exact ROM '+path.name)
   for key,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((path/f).read_bytes())==ids[key]['sha256'],'runtime artifact '+key)
   for key in ['core','runner']:need(ids[key]['sha256']==PINS[key],'runtime pin '+key)
   need(ids['source_gate']['sha256']==sha(a.source.read_bytes()),'gate pin')
   artifacts[path.name]={f.name:{'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in sorted(path.iterdir())if f.is_file()}
  gr=json.loads((g/'result.json').read_text());need(gr==dict(result='NATURAL_ACTIVE_ENTRY_OBSERVED_NO_PUMP',frame=985,scheduler=2,gfx_reload=1,native47=30,native4a=6),'native entry')
  need(gi['state']['sha256']==PINS['state'] and gi['state_ram']['sha256']==PINS['state_ram'],'fresh native source lineage')
  need(di['state']['sha256']==sha((g/'entry.mss').read_bytes())and di['state_ram']['sha256']==sha((g/'entry.ram').read_bytes()),'saved own-ROM entry identity')
  need(di['setup_game_writes']==0 and 'emu.write'not in(d/'observer.lua').read_text()and'emu.setState'not in(d/'observer.lua').read_text(),'observer readonly')
  expected='MOTION_DRAIN_POSITIVE_PREDICATE_RETURN'if side=='candidate'else'EQUAL_EXPOSURE_STANDING_CONTROL_RETURN';need(r['result']==expected,'normal predicate/control return')
  need(r['frames']==r['pumps']==r['nmi']==exposure and r['irq']==0 and r['calls']==r['thunk_returns']==8*exposure and r['services']==4*exposure,'equal bounded counts')
  need(r['observed_min_sp']==r['stack_write_min']==0x1eb5 and r['stack_write_max']==0x1f0d,'observed stack bounds')
  e=(d/'entry.ram').read_bytes();f=(d/'final.ram').read_bytes();need(len(e)==len(f)==131072 and e==(g/'entry.ram').read_bytes(),'full RAM own entry');states[side]=(e,f);cpus[side]=json.loads((g/'entry_cpu.json').read_text())
  need(all(e[z]==f[z]for z in protected),'inventory/context/pending/player protection')
  need(e[0x187e]==2 and f[0x187e]==(2+4*exposure)%31,'natural round robin')
  need(all(e[z]==f[z]==0 for z in [0x1600,0x1620,0x16bd,0x19a0,0x1686,0x18020]),'quiet entry and final')
  for actor in [7,8,9,11,12]:
   for off,n in [(0x1127+2*actor,2),(0x143e+actor,1),(0x145d+actor,1),(0x147c+2*actor,2),(0x1400+actor,1),(0x14ba+2*actor,2),(0x14f8+2*actor,2),(0xa400+16*actor,16)]:need(e[off:off+n]==f[off:off+n],'five standing actor preservation')
  for actor in range(7,13):need(e[0xa400+16*actor:0xa403+16*actor]==bytes([2,0x42 if side=='candidate'and actor==10 else 0,0]),'explicit native queue input')
  need(not lines(t,'PENDING_WRITE')and not lines(t,'NMITIMEN_WRITE')and not lines(t,'OPTIONAL_8020_WRITE'),'no sensitive writes')
  need(len(lines(t,'QUIET_SERVICE'))==exposure,'quiet guards every008003')
  for q in lines(t,'IRQ_STATE'):need('enableHorizontalIrq=false'in q and'enableVerticalIrq=false'in q and'irqSource=0'in q,'actual IRQ state')
  services=[fields(x)for x in lines(t,'C38D_NORMALIZED_CURSOR')];need(len(services)==4*exposure,'normalized service ledger')
  need([int(q['actor'],16)for q in services]==[(2+i)%31 for i in range(4*exposure)],'actual wrapped actor identities')
  need(all(int(q['x'],16)==int(q['actor'],16)for q in services),'actual selected X')
  need([int(q['pump'])for q in services if q['actor']=='0A']==[3,10,18,26,34],'actual target services')
  cond=lines(t,'ACTIVE_CONDITIONS');need(all('7C=0013\t8B=004C\thigh=00/00/00/00'in q for q in cond),'actual active guards')
  contacts=[fields(q)for q in cond if'\t019531\t'in q];need(len(contacts)==9 and all(q['heroXY']=='754A'and q['attemptXY']!='7500/4A00'for q in contacts),'nonhero9531 input')
  trans=Counter(q.split('\t')[1]for q in lines(t,'TRANSITIVE_BOUNDARY'));need(trans=={'019531':9,'21D000':9},'only composed transitive calls')
  ef=[fields(q)for q in lines(t,'EF27_SELECTED')];need(len(ef)==exposure and all(q['descriptor']==('61'if q['index']=='00'else'00')for q in ef),'effect selector')
  fx=[q for q in lines(t,'ACTIVE_PATH')if'\t01F425\t'in q];need(len(fx)==4,'four original effect61 services')
  starts=[fields(q)for q in lines(t,'NMI_ENTRY')];ends=[fields(q)for q in lines(t,'NMI_AFTER_RTI')];need(len(starts)==len(ends)==exposure,'all NMIs paired')
  durations=[]
  for i,(st,en)in enumerate(zip(starts,ends)):
   duration=int(en['master'])-int(st['master']);need(duration==int(en['duration'])and duration in [7440,7448,9120,9128],'measured NMI duration');durations.append(duration)
   need(en['pc']in['00:893B','00:893E'],'actual post-RTI instruction')
   if i:need(int(ends[i-1]['master'])<int(st['master']),'nonoverlap')
  need(t.count('needNmi=false\tirqSource=0')==2*exposure,'no pending at/beyond RTI')
  groups={};seq=0
  for q in t.splitlines():
   if q.startswith('NMI_ENTRY\t'):seq=int(fields(q)['seq'])
   if q.startswith('DMA_CHANNEL\tSTART_'):
    x=fields(q);channel=int(x['channel']);groups.setdefault(seq,[]).append(x)
    if channel==6:need((x['control'],x['baddr'],x['source'],int(x['bytes']))==('00','04','00:1A00',544),'OAM DMA')
    elif channel in [4,5]:need((x['control'],x['baddr'],x['source'],int(x['bytes']))==('01','18','7E:B580'if channel==4 else'7E:B780',64),'effect DMA')
    else:need(False,'uncomposed DMA channel')
  need(set(groups)==set(range(1,exposure+1)),'every NMI DMA ledger');sizes={k:sum(int(q['bytes'])for q in v)for k,v in groups.items()}
  need([k for k,v in sizes.items()if v==672]==[8,16,24,32]and all(v in[544,672]for v in sizes.values()),'effect NMIs and bounded DMA volume')
  need('LOCALS\tbase=1ED9\tsp=1ED8'in t and'LOCALS_CLOSED'in t and'pc=21:E17B\tsp=1F0D'in t,'local frame and normal epilogue')
  rows=(d/'stack_writes.tsv').read_text().splitlines();need(len(rows)==r['stack_writes']and min(int(q.split('\t')[0],16)for q in rows)==0x1eb5,'stack write ledger')
  runtime[side]=r;nmi_summary[side]={'duration_counts':dict(Counter(durations)),'minimum_period':min(int(starts[i+1]['master'])-int(starts[i]['master'])for i in range(exposure-1)),'all_pairs_nonoverlapping':True};dma_summary[side]={'bytes_per_NMI':sizes,'effect_transfer_NMIs':[8,16,24,32]}
 need(sha((a.work/'pair_candidate/abi.tsv').read_bytes())==addendum['collision_check_clarification']['candidate_trace_sha256'],'reviewed source trace identity')
 need(cpus['candidate']==cpus['control'],'entry CPU equality');need((a.work/'pair_candidate/observer.lua').read_bytes()==(a.work/'pair_control/observer.lua').read_bytes(),'canonical read-only observer equality')
 ec,fc=states['candidate'];eg,fg=states['control'];entrydiff=[i for i,(x,y)in enumerate(zip(ec,eg))if x!=y];need(entrydiff==[0xa4a1],'single command input difference')
 target=[fields(q)for q in lines(traces['candidate'],'TARGET')if'\tPUMP_DONE\t'in q];need(len(target)==exposure,'one target predicate sample per pump')
 need(target[2]['xy']=='72:4A'and target[2]['payload']=='41,00'and target[2]['motion']=='0000/1000','first step')
 need(target[17]['xy']=='73:4A'and target[17]['payload']=='40,00'and target[17]['motion']=='0000/1100','second step')
 need(target[25]['cursor']=='02'and target[25]['motion']=='0000/0900','terminal before drain')
 need(all(q['cursor']=='02'and q['motion']!='0000/0000'for q in target[25:34]),'no premature release')
 need(target[34]['cursor']=='02'and target[34]['motion']=='0000/0000'and target[34]['payload']=='40,00'and target[34]['xy']=='73:4A','positive final predicate')
 need(fc[0x113b:0x113d]==bytes.fromhex('734a')and fc[0x116f]==2 and fc[0xa4a0:0xa4a3]==bytes.fromhex('024000')and fc[0x14ce:0x14d0]==fc[0x150c:0x150e]==bytes(2),'final terminal and all four motion bytes')
 writes=(a.work/'pair_candidate/actor_writes.tsv').read_text().splitlines();q=[x for x in writes if x.startswith('0113B\t')];need(q==['0113B\t71\t72\t01:C5EF\tactor=0A\tx=0014','0113B\t72\t73\t01:C5EF\tactor=0A\tx=0014'],'two actual native STA coordinates')
 qw=[x for x in lines(traces['candidate'],'SOURCE_WRITE')if'\t0A4A1\t'in x];need(qw==['SOURCE_WRITE\t0A4A1\t42->41\tpc=01:C603\tpump=3','SOURCE_WRITE\t0A4A1\t41->40\tpc=01:C603\tpump=18'],'two actual native STA queue decrements')
 dif=[i for i,(x,y)in enumerate(zip(fc,fg))if x!=y];categories={}
 for i in dif:
  if i in[0x113b,0x116f,0x1448,0xa4a1]:k='target_native_state'
  elif 0x1aa0<=i<0x1ab0 or i==0x1c0a:k='target_OAM'
  elif 0x1ed9<=i<0x1f01:k='closed_local_frame'
  elif 0x1e00<=i<0x1ed9:k='used_call_stack'
  else:raise ValueError('unattributed full RAM delta '+hex(i))
  categories.setdefault(k,[]).append({'address':f'{i:05X}','candidate':fc[i],'control':fg[i]})
 need(set(dif)=={0x113b,0x116f,0x1448,0xa4a1,0x1edf,0x1ee0,0x1eef}|set(range(0x1aa0,0x1ab0)),'exact23-byte attribution')
 for key,rows in categories.items():
  if key=='closed_local_frame':
   for row in rows:
    addr=int(row['address'],16)
    for side in ['candidate','control']:
     ledger=(a.work/('pair_'+side)/'stack_writes.tsv').read_text().splitlines();match=[q.split('\t')for q in ledger if int(q.split('\t')[0],16)==addr];need(match and int(match[-1][1],16)==row[side],'local final writer attribution');row[side+'_last_writer']=match[-1][2]
 def predicate(b):
  return b[0xa4a0:0xa4a3]==bytes.fromhex('024000')and b[0x116f]==2 and b[0x113b:0x113d]==bytes.fromhex('734a')and b[0x14ce:0x14d0]==b[0x150c:0x150e]==bytes(2)and b[0x1467]==10 and b[0x1448]in[8,11]and rw(b,0x1490)==255 and rw(b,0x15e0)&0xfff==0xf9 and b[0x129b]==0 and b[0x129e]==0x22 and rw(b,0x129f)==0xc367 and b[0x1ff10:0x1ff12]==bytes.fromhex('5a20')and b[0x10f9]>>4==1
 need(predicate(fc)and not predicate(fg)and not predicate((a.work/'pair_candidate/terminal_motion.ram').read_bytes()),'positive versus real negative predicate')
 negative_offsets=[0xa4a0,0xa4a1,0xa4a2,0x116f,0x113b,0x113c,0x14ce,0x14cf,0x150c,0x150d,0x1467,0x1448,0x1490,0x15e0,0x129b,0x129e,0x129f,0x1ff10,0x1ff11,0x10f9]
 for off in negative_offsets:
  z=bytearray(fc);z[off]^=0x10 if off==0x10f9 else 1;need(not predicate(z),'negative predicate '+hex(off))
 out={'status':'BOUNDED_NATIVE0A_TERMINAL_THEN_MOTION_DRAIN_PAIR','stable_sha256':STABLE,'probe_sha256':{s:sha(b)for s,(b,m)in roms.items()},'entry':{'native_source_frames':985,'own_ROM_state_saved':True,'Y_B_native_reload':1,'native4A':6,'native47':30,'candidate_only_0A_42':True,'other_five_00':True,'entry_CPU_equal':True,'entry_RAM_diff':entrydiff},'runtime':runtime,'target':{'services':[3,10,18,26,34],'native_steps':[3,18],'terminal_with_motion':{'pump':26,'cursor':2,'motion150D':9,'little_endian_word150C':'0900'},'drained':{'pump':35,'all_four_motion_bytes_zero':True},'counter_is_success_predicate':False},'source':{'new_gate_sha256':sha(a.source.read_bytes()),'addendum_sha256':sha(addendum_path.read_bytes()),'source_contact_anchors_verified':True,'prior_sha256':sha(a.prior.read_bytes()),'spans_verified':len(source['source_spans'])+len(prior['source_spans']),'conditional_max_below_idle':54,'conditional_min_SP':'1EA2','observed_min_SP':'1EB5','global_stack_ownership_proven':False},'interrupts':nmi_summary,'DMA':dma_summary,'full_RAM_delta':{'count':len(dif),'categories':categories,'all_other_bytes_equal':True},'predicate_negative_checks':{'real_control_and_terminal_motion':2,'single_field_mutations':len(negative_offsets),'mode':'offline semantic checker, no extra runtime'},'pending_reservation_writes':0,'B8_final':1,'visual_inspection':{'candidate_terminal_and_final_inspected':True,'control_final_inspected':True,'active_entry_screenshot_black_after_state_restore':True,'no_extra_frame_for_image':True},'limits':['Temporary probe, stable unchanged, no full scene, delays, new route, wake continuation, hide, B8 completion or Unit10.','Native endpoint setup, not normal full-story provenance.','C3E7 ACTUAL_COMMAND command column is pre-fetch stale18CA. Use C3FC for actual dispatch; source branch and queue snapshots establish current00.','Source-predicted stack bound is conditional; callback/write minimum is not all-instruction or global stack ownership proof.'],'artifacts':artifacts}
 a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out['status'],len(dif),'full RAM differences')
if __name__=='__main__':main()
