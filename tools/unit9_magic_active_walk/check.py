#!/usr/bin/env python3
"""Verify the exact bounded active/control first-step pair. No emulator execution."""
import argparse,json,re
from pathlib import Path
from fixture import build,sha,need,STABLE,ORIGINAL
from replay import PINS

def val(t,key):return [z for z in t.splitlines()if z.startswith(key+'\t')]
def check(a):
 stable=a.stable.read_bytes();original=a.original.read_bytes();need(sha(stable)==STABLE and sha(original)==ORIGINAL,'ROM identities');w=a.work
 source=json.loads(a.source.read_text());need(source['stable_sha256']==STABLE and source['original_sha256']==ORIGINAL,'source identities')
 roms={side:build(stable,original,side)for side in ['control','candidate']}
 for seg in source['source_spans']:
  lo,hi=int(seg['file_start'],16),int(seg['file_end_exclusive'],16);need(sha(stable[lo:hi])==seg['stable_sha256'],'source span '+seg['name'])
  if seg.get('original_equal'):need(stable[lo:hi]==original[lo:hi],'original source '+seg['name'])
  for b,m in roms.values():need(b[lo:hi]==stable[lo:hi],'unchanged source '+seg['name'])
 for anchor in source['anchors']:
  lo=int(anchor['file_offset'],16);data=bytes.fromhex(anchor['bytes']);need(stable[lo:lo+len(data)]==data,'source anchor')
  for b,m in roms.values():need(b[lo:lo+len(data)]==data,'candidate source anchor')
 # Exact independently checked native writer instruction sites. Memory callbacks report the post-instruction PC.
 for lo,data in [(0xc3d0,'9d6511'),(0xc57a,'9d2711'),(0xc583,'9df814'),(0xc58d,'9f00a47e'),(0xc59a,'9d3e14'),(0xc5ec,'9d2711'),(0xc5f5,'9df914'),(0xc5ff,'9f00a47e'),(0xc60a,'9d3e14')]:need(stable[lo:lo+len(bytes.fromhex(data))]==original[lo:lo+len(bytes.fromhex(data))]==bytes.fromhex(data),'writer anchor')
 artifacts={};runtime={};entries={};finals={};cpus={};traces={}
 pending=[0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad]
 quiet=[0x1600,0x1620,0x16bd,0x19a0,0x1686]
 for side,(rom,meta)in roms.items():
  g=w/('guard_'+side);d=w/('pair_'+side);gi=json.loads((g/'identity.json').read_text());di=json.loads((d/'identity.json').read_text());gr=json.loads((g/'result.json').read_text());rr=json.loads((d/'result.json').read_text());t=(d/'abi.tsv').read_text();o=(d/'observer.lua').read_text();traces[side]=t
  for name,p,ids in [('guard_'+side,g,gi),('pair_'+side,d,di)]:
   need(ids['exit_code']==0 and ids['diagnostic_count']==0 and not(p/'runner.log').read_text(),name+' clean runtime')
   need((p/'probe.sfc').read_bytes()==rom,name+' exact ROM build')
   for k,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((p/f).read_bytes())==ids[k]['sha256'],name+' identity '+k)
   for k in ['core','runner']:need(ids[k]['sha256']==PINS[k],name+' native runtime identity')
   artifacts[name]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(p.iterdir())if f.is_file()and f.suffix in ['.json','.lua','.ram','.mss','.tsv','.log','.png']}
  need(gr==dict(result='NATURAL_ACTIVE_ENTRY_OBSERVED_NO_PUMP',frame=985,scheduler=2,gfx_reload=1,native47=30,native4a=6),'natural guard result')
  need(gi['state']['sha256']==PINS['state'] and gi['state_ram']['sha256']==PINS['state_ram'],'mage approach lineage')
  sw=(g/'setup_writes.tsv').read_text().splitlines()[1:];need(len(sw)==130 and sum(x.split('\t')[1]!=x.split('\t')[2]for x in sw)==9,'approved endpoint setup count')
  need(di['state']['sha256']==sha((g/'entry.mss').read_bytes()) and di['state_ram']['sha256']==sha((g/'entry.ram').read_bytes()),'same-side saved-state lineage')
  need(di['setup_game_writes']==0 and 'emu.write'not in o and 'emu.setState'not in o,'read-only active observer')
  expected=dict(result='ACTIVE_FIRST_STEP_NORMAL_RETURN',frames=3,observed_min_sp=0x1eb5,stack_write_min=0x1eb5,stack_write_max=0x1f0d,stack_writes=1584 if side=='control'else 1608,nmi=3,irq=0,pumps=3,calls=24,thunk_returns=24,services=12)
  need(rr==expected,'bounded normal result');runtime[side]=rr
  e=(d/'entry.ram').read_bytes();f=(d/'final.ram').read_bytes();entries[side]=e;finals[side]=f;cpus[side]=json.loads((g/'entry_cpu.json').read_text());need(e==(g/'entry.ram').read_bytes(),'restored full RAM match')
  need(e[0x187e]==2 and f[0x187e]==14,'natural scheduler');need(e[0x10f9]==f[0x10f9]==0x1d,'B8 remains1/B9D')
  need(all(e[x]==f[x]for x in pending),'pending preservation');need(all(e[x]==f[x]==0 for x in quiet),'quiet guards entry and return')
  need(e[0x1000:0x1100]==f[0x1000:0x1100] and e[0x1ff00:0x1ff42]==f[0x1ff00:0x1ff42],'inventory/progress/scope protection')
  need(e[0x1883:0x1888]==f[0x1883:0x1888]and e[0xa300:0xa310]==f[0xa300:0xa310],'player pending queue')
  for actor in range(1,32):
   if 7<=actor<=12:continue
   ranges=[(0x1127+2*actor,2),(0x1165+actor,1),(0x143e+actor,1),(0x145d+actor,1),(0x147c+2*actor,2),(0x1400+actor,1),(0x14ba+2*actor,2),(0x14f8+2*actor,2),(0xa400+16*actor,16)]
   for off,n in ranges:need(e[off:off+n]==f[off:off+n],'other actor preserved '+str(actor))
  need(re.findall(r'SERVICE\t\d+\tactor=([0-9A-F]{2})',t)==[f'{i:02X}'for i in range(2,14)],'exact12 actor services')
  need(len(val(t,'ACTIVE_CONDITIONS'))==27 and all('7C=0013\t8B=004C\thigh=00/00/00/00'in z for z in val(t,'ACTIVE_CONDITIONS')),'actual native boundary source guards')
  collision=val(t,'ACTIVE_CONDITIONS');collision=[x for x in collision if '\t019661\t'in x]
  need(len(collision)==1 and 'actor=0D'in collision[0]and 'actorXY=5B61\tattemptXY=5C00/6100\theroXY=754A'in collision[0],'actual unrelated collision origin')
  need(len([x for x in val(t,'ACTIVE_PATH')if '\t01CAF7\t'in x])==2,'bounded F4 attempts')
  need(not val(t,'TRANSITIVE_BOUNDARY')and not val(t,'PENDING_WRITE'),'no contact setters/dispatch/inherited helper')
  need('all_mirror4200_writes=0\tpending_writes=0\t8020_writes=0\tgfx_header_writes=0'in t and 'pending_unchanged=true\tgfx_unchanged=true'in t,'unchanged source-sensitive fields')
  irqs=val(t,'IRQ_STATE');need(len(irqs)==11 and all('enableHorizontalIrq=false'in x and 'enableVerticalIrq=false'in x and 'irqSource=0'in x for x in irqs),'actual IRQ flags')
  need(re.findall(r'EF27_SELECTED\tindex=([0-9A-F]{2})\tx=([0-9A-F]{4})\tdescriptor=([0-9A-F]{2})',t)==[('02','0004','00'),('03','0006','00'),('04','0008','00')],'three selected inactive gfx descriptors')
  starts=[int(x)for x in re.findall(r'NMI_ENTRY\tseq=\d+\tmaster=(\d+)',t)];ends=[(int(x),int(y))for x,y in re.findall(r'NMI_AFTER_RTI\tseq=\d+\tmaster=(\d+)\tduration=(\d+)',t)]
  need(len(starts)==len(ends)==3 and all(ends[i][0]-starts[i]==ends[i][1]==7440 for i in range(3)),'NMI ledger durations')
  need(all(ends[i][0]<starts[i+1]for i in range(2))and t.count('needNmi=false\tirqSource=0')==6,'nonoverlap and no pending at RTI')
  need(t.count('target=00893E')==3 and t.count('sp=1ECB\tpc=00:893E')==3,'actual RTI target')
  dma=re.findall(r'DMA_CHANNEL\tSTART_(\d+)\tchannel=(\d+)\tcontrol=([0-9A-F]+)\tbaddr=([0-9A-F]+)\tsource=([0-9A-F:]+)\tcount_raw=([0-9A-F]+)\tbytes=(\d+)',t)
  need(dma==[(str(i),'6','00','04','00:1A00','0220','544')for i in range(1,4)],'fixed OAM DMA')
  ctrl=re.findall(r'DMA_CONTROL_WRITE\taddress=([0-9A-F]+)\tvalue=([0-9A-F]+)\tmaster=\d+\tpc=[0-9A-F:]+\tnmi_depth=(\d+)',t)
  need(ctrl==[('00420C','00','1'),('00420B','00','1'),('00420B','40','1'),('00420C','03','1')]*3,'NMI control order')
  need('LOCALS\tbase=1ED9\tsp=1ED8'in t and 'LOCALS_CLOSED'in t and t.count('PUMP_RETURN\t')==3 and 'pc=21:E17B\tsp=1F0D'in t,'40byte frame/normal epilogue')
  rows=[x.split('\t')for x in(d/'stack_writes.tsv').read_text().splitlines()];need(len(rows)==rr['stack_writes']and min(int(x[0],16)for x in rows)==0x1eb5,'bounded actual stack ledger')
  runtime[side]['nmi_period_master_clocks']=[starts[i+1]-starts[i]for i in range(2)];runtime[side]['nmi_duration_master_clocks']=[x[1]for x in ends]
 # Pair starts identically except the six command bytes, including every CPU state field.
 need(cpus['control']==cpus['candidate'],'identical entry CPU state');queue_addrs={0xa401+16*i for i in range(7,13)}
 need({i for i,(x,y)in enumerate(zip(entries['control'],entries['candidate']))if x!=y}==queue_addrs,'onlysix entry RAM command differences')
 b0,m0=roms['control'];b1,m1=roms['candidate'];rd={i for i,(x,y)in enumerate(zip(b0,b1))if x!=y};need(rd=={0x114200+0xac+25*j+3 for j in range(6)}|{0x7fdc,0x7fdd,0x7fde,0x7fdf},'onlysixROM command bytes plus checksum')
 categories={'coordinates':{0x1127+2*i for i in range(7,13)},'settings':{0x143e+i for i in range(7,13)},'interpolation':{0x14f8+2*i+(i>=10)for i in range(7,13)},'queue':queue_addrs,'OAM':{0x1a00+16*i+4*j+k for i in range(7,10)for j in range(4)for k in range(3)}}
 dif={i for i,(x,y)in enumerate(zip(finals['control'],finals['candidate']))if x!=y};need(dif==set().union(*categories.values())and len(dif)==60,'exact full RAM delta attribution')
 for i,cmd in [(7,0x32),(8,0x34),(9,0x34),(10,0x42),(11,0x44),(12,0x44)]:
  e=entries['candidate'];f=finals['candidate'];g=finals['control'];x=0x1127+2*i;need(g[x]==e[x]and f[x]==e[x]+(-1 if i<10 else 1)and f[x+1]==e[x+1],'one nativecoordinate step')
  need(f[0x1165+i]==g[0x1165+i]==1 and e[0x1165+i]==0,'first queue fetch')
  need(e[0xa400+16*i:0xa403+16*i]==bytes([2,cmd,0])and f[0xa400+16*i:0xa403+16*i]==bytes([2,cmd-1,0])and g[0xa400+16*i:0xa403+16*i]==bytes([2,0,0]),'native queue decrement/control stop')
  off=0x14f8+2*i+(i>=10);need(f[off]==(15 if i<10 else 16),'movement still interpolating')
  t=traces['candidate'];need(len([z for z in val(t,'ACTIVE_PATH')if f'\t{0x01c54d if i<10 else 0x01c5bd:06X}\tactor={i:02X}\t'in z])==1,'native direction dispatch once')
  ledger=(w/'pair_candidate/actor_writes.tsv').read_text();need(f'{x:05X}\t{e[x]:02X}\t{f[x]:02X}\t01:{"C57D"if i<10 else"C5EF"}\tactor={i:02X}'in ledger,'original coordinate store callback')
 need(not any('\t01C54D\t'in z or '\t01C5BD\t'in z for z in val(traces['control'],'ACTIVE_PATH')),'control no normalwalk dispatch')
 need((w/'pair_control/final.png').read_bytes()==(w/'pair_candidate/final.png').read_bytes(),'current PNG byte-identical')
 return dict(status='BOUNDED_SIX_ACTIVE_FIRST_STEP_PAIR_NORMAL_RETURN',stable_sha256=STABLE,probe_sha256={s:sha(b)for s,(b,m)in roms.items()},entry={'source':'22:C342','end':'22:C367','resume':'22:C344','native_approach_frames':985,'actor_scheduler':'02','entryCPU_equal':True,'entryRAM_differences':6,'script_insert_bytes':150,'sentinels':1},runtime=runtime,owned_results={'actors':'07..0C','one_service_each':True,'native_3n_dispatch':[7,8,9],'native_4n_dispatch':[10,11,12],'x_right':'79→78','x_left':'71→72','movement_completion':False,'interpolation_remaining_right':15,'interpolation_remaining_left':16,'writer_cpu_pc_semantics':'write callbacks report next-PC; actual coordinate STA is01:C57A/C5EC, callback01:C57D/C5EF. Queue decrement attribution is source plus observed native handler/entry-final bytes, not a queue-write callback.'},full_RAM_pair_delta={'bytes':60,'categories':{k:len(v)for k,v in categories.items()},'all_other_bytes_equal':True,'other_actors_entry_to_return_preserved':True,'pending_fields_unchanged_no_writes':True,'B8':1},interrupts={'actual_HV_IRQ_enabled':False,'all_128_NMITIMEN_mirror_writes':0,'NMI_pairs_each':3,'max_NMI_duration_master_clocks':7440,'DMA_channel':6,'DMA_bytes_each':544,'no_overlap_in_observed_window':True},source_bound={'evidence_sha256':sha(a.source.read_bytes()),'spans_verified':len(source['source_spans']),'anchors_verified':len(source['anchors'])+9,'active_boundary_preconditions_verified':True,'quiet_guards_entry_and_return_zero':True,'quiet_guards_intra_call_telemetry':False,'conditional_bound_bytes_below_idle':54,'conditional_lowest_SP':'1EA2','claim':'Conditional source composition; quiet00:8003 guard invariance during calls is not independently instrumented here.'},pixels={'sha256':sha((w/'pair_control/final.png').read_bytes()),'candidate_control_byte_identical':True,'visually_inspected':True,'finding':'Both show six standing NPCs. No visible movement or movement-completion claim at this stop point.'},limits=['Temporary probe only; stableROM unchanged; no fullscene, stagger, exit, B8completion or Unit9completion.','Mage approach is an explicitly initialized endpoint followed by native input, not natural full-story lineage.','Final six actors are still interpolating; screenshot does not yet show new movement.','MinimumSP1EB5 is boundedcallback observation; loweststackwrite can imply nextSP1EB4. Neither establishes global stack ownership.','One preliminary control execution is retained separately; canonical pair adds read-only boundary telemetry and CPU-mirror address normalization.','Conditional54-byte bound remains source-guarded, not universal IRQ/NMI/reentry safety.'],artifacts=artifacts)
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','work','source','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();r=check(a);a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(r['status'])
if __name__=='__main__':main()
