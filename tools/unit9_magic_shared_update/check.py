#!/usr/bin/env python3
"""Validate one immutable two-update pair. Read-only; no emulator or extra matrix."""
import argparse,json,re
from pathlib import Path
from fixture import build,sha,need,STABLE,ORIGINAL
from replay import PINS

def lines(t,tag):return [x for x in t.splitlines()if x.startswith(tag+'\t')]
def diff(a,b):return {i for i,(x,y)in enumerate(zip(a,b))if x!=y}
def read(p):return json.loads(p.read_text())
def fields(x):return dict(z.split('=',1)for z in x.split('\t')if '='in z)
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','work','source','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();stable=a.stable.read_bytes();original=a.original.read_bytes();need(sha(stable)==STABLE and sha(original)==ORIGINAL,'input pins')
 source=read(a.source);w=a.work;roms={s:build(stable,original,s)for s in ['candidate','control']}
 # Every source anchor/span in the independently supplied design contract is unchanged.
 for q in source['anchors']:
  off=int(q['file_offset'],16);b=bytes.fromhex(q['bytes']);need(stable[off:off+len(b)]==original[off:off+len(b)]==b,'source anchor '+q.get('meaning',''))
  for rom,meta in roms.values():need(rom[off:off+len(b)]==b,'probe source anchor')
 for q in source['source_spans']:
  lo,hi=int(q['file_start'],16),int(q['file_end_exclusive'],16);need(sha(stable[lo:hi])==q['stable_sha256'],'span '+q['name'])
  if q.get('original_equal',True):need(stable[lo:hi]==original[lo:hi],'original span')
  for rom,meta in roms.values():need(rom[lo:hi]==stable[lo:hi],'probe span')
 scratch={0x1800+i for i in [0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]}
 pending=[0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832]
 coords={0x1127+2*i for i in range(7,13)};cursors={0x1165+i for i in range(7,13)};settings={0x143e+i for i in range(7,13)};interpolation={0x14f8+2*i+(i>=10)for i in range(7,13)};queues={0xa401+16*i for i in range(7,13)}
 frame=bytes.fromhex(roms['candidate'][1]['frame_hex']);runtime={};artifacts={};entries={};finals={};cpus={};ledgers={};sweeps={};traces={};stacklast={}
 for side,(rom,meta)in roms.items():
  g=w/('guard_'+side);d=w/('pair_'+side);gi=read(g/'identity.json');di=read(d/'identity.json');t=(d/'abi.tsv').read_text();traces[side]=t
  for name,dr,ids in [('guard_'+side,g,gi),('pair_'+side,d,di)]:
   log=(dr/'runner.log').read_text();expected_diagnostics=21341 if name=='guard_candidate'else 0
   need(ids['exit_code']==0 and ids['diagnostic_count']==expected_diagnostics and len(log.splitlines())==expected_diagnostics and all(re.fullmatch(r'\[CPU\] Uninitialized memory read: \$[0-9A-F]{6}',x)for x in log.splitlines()),'runtime diagnostics exact '+name)
   need((dr/'probe.sfc').read_bytes()==rom,'independent build '+name)
   need(read(dr/'build.json')==meta,'exact build metadata')
   for key,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((dr/f).read_bytes())==ids[key]['sha256'],'runtime hash '+name+' '+key)
   for key in ['core','runner']:need(ids[key]['sha256']==PINS[key],'runtime pin')
   artifacts[name]={f.name:{'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for f in sorted(dr.iterdir())if f.is_file()}
  need(read(g/'result.json')==dict(result='NATURAL_ACTIVE_ENTRY_OBSERVED_NO_PUMP',frame=985,scheduler=2,gfx_reload=1,native47=30,native4a=6),'natural entry')
  need(gi['state']['sha256']==PINS['state']and gi['state_ram']['sha256']==PINS['state_ram'],'source state pins')
  setup=(g/'setup_writes.tsv').read_text().splitlines()[1:];need(len(setup)==130 and sum(x.split('\t')[1]!=x.split('\t')[2]for x in setup)==9,'declared setup')
  need(di['state']['sha256']==sha((g/'entry.mss').read_bytes())and di['state_ram']['sha256']==sha((g/'entry.ram').read_bytes()),'own-ROM continuation')
  o=(d/'observer.lua').read_text();need(di['setup_game_writes']==0 and 'emu.write'not in o and 'emu.setState'not in o,'read-only active observer')
  rr=read(d/'result.json');need(rr==dict(result='SHARED_UPDATE_NORMAL_RETURN',frames=2,observed_min_sp=0x1eb5,stack_write_min=0x1eb5,stack_write_max=0x1f0d,stack_writes=1196 if side=='candidate'else 1136,nmi=2,irq=0,pumps=2,calls=16,thunk_returns=28,services=8),'exact terminal result')
  e=(d/'entry.ram').read_bytes();f=(d/'final.ram').read_bytes();entries[side]=e;finals[side]=f;cpus[side]=read(g/'entry_cpu.json');need(e==(g/'entry.ram').read_bytes(),'entry RAM')
  need(e[0x187e]==2 and f[0x187e]==10 and e[0x10f9]==f[0x10f9]==0x1d,'cursor and B8')
  need(all(e[x]==f[x]for x in pending),'pending unchanged')
  need(e[0x1000:0x1100]==f[0x1000:0x1100]and e[0x1ff00:0x1ff42]==f[0x1ff00:0x1ff42],'inventory/progress/FF unchanged')
  need(e[0x1883:0x1888]==f[0x1883:0x1888]and e[0xa300:0xa310]==f[0xa300:0xa310],'player pending')
  for i in list(range(1,7))+list(range(13,32)):
   for off,n in [(0x1127+2*i,2),(0x1165+i,1),(0x143e+i,1),(0x145d+i,1),(0x147c+2*i,2),(0x1400+i,1),(0x14ba+2*i,2),(0x14f8+2*i,2),(0xa400+16*i,16)]:need(e[off:off+n]==f[off:off+n],'background actor preservation')
  need(re.findall(r'SERVICE\t\d+\tactor=([0-9A-F]{2})',t)==[f'{i:02X}'for i in range(2,10)],'ordinary02..09')
  se=[fields(x)for x in lines(t,'SELECTED_ENTRY')];sr=[fields(x)for x in lines(t,'SELECTED_RETURN')];need(len(se)==len(sr)==20,'selected ledger')
  expected=[(1,'ordinary',i)for i in range(2,6)]+[(1,'owned',i)for i in range(7,13)]+[(2,'ordinary',i)for i in range(6,10)]+[(2,'owned',i)for i in range(7,13)]
  for n,(tick,owner,actor)in enumerate(expected):
   x,y=se[n],sr[n];need((int(x['tick']),x['owner'],int(x['actor'],16))==(tick,owner,actor),'selected order')
   need(all(x[k]==y[k]for k in ['tick','owner','actor']),'selected return identity')
   if tick==2 and actor>=7:
    need(all(x[k]==y[k]for k in ['xy','motion','cursor','queue']),'duplicate busy leaves actor unchanged')
    need(x['motion']==('00/0000/'+('0F00'if actor<10 else'000F')if side=='candidate'else'00/0000/0000'),'busy interpolation')
  sweeps[side]=[]
  for tick in [1,2]:
   b=(d/f'sweep_before_{tick}.ram').read_bytes();z=(d/f'sweep_after_{tick}.ram').read_bytes();need(all(b[q]==z[q]for q in scratch),'11 scratch restored')
   need(b[0x1ed9:0x1f01]==z[0x1ed9:0x1f01]==frame,'40 immutable locals')
   ds=diff(b,z)-set(range(0x1e00,0x2000));want=(coords|cursors|settings|interpolation|queues if side=='candidate'else cursors)if tick==1 else set();need(ds==want,'exact per-sweep nonstack deltas')
   sweeps[side].append({'update':tick,'nonstack_changed_bytes':len(ds),'scratch_restored':True,'all40_local_bytes_unchanged':True})
  need(len(lines(t,'SWEEP_RESTORED'))==2 and len(lines(t,'SWEEP_SAVED'))==2 and 'LOCALS_CLOSED'in t,'snapshot and frame complete')
  need(not any(lines(t,k)for k in ['TRANSITIVE_BOUNDARY','PENDING_WRITE','QUIET_WRITE','NMITIMEN_WRITE']),'no contacts/dispatch/pending/quiet/IRQ-enabling writes')
  need(len(lines(t,'QUIET_008003'))==2 and all(x.endswith('00,00,00,00,00')for x in lines(t,'QUIET_008003')),'quiet source guards each pump')
  irq=lines(t,'IRQ_STATE');need(len(irq)==29 and all('enableHorizontalIrq=false'in x and'enableVerticalIrq=false'in x and'irqSource=0'in x for x in irq),'actual IRQ state')
  need('all_mirror4200_writes=0\tpending_writes=0\t8020_writes=0\tgfx_header_writes=0'in t and 'contact_calls=0\tdispatch_calls=0'in t,'source condition counters')
  need(re.findall(r'EF27_SELECTED\tindex=([0-9A-F]+)\tx=([0-9A-F]+)\tdescriptor=([0-9A-F]+)',t)==[('02','0004','00'),('03','0006','00')],'effects retained')
  ns=[fields(x)for x in lines(t,'NMI_ENTRY')];nr=[fields(x)for x in lines(t,'NMI_AFTER_RTI')];need(len(ns)==len(nr)==2,'two complete NMI returns')
  need(all(int(nr[i]['master'])-int(ns[i]['master'])==int(nr[i]['duration'])for i in range(2))and int(nr[0]['master'])<int(ns[1]['master']),'NMI timing/nonoverlap')
  need([int(x['duration'])for x in nr]==([7440,7448]if side=='candidate'else[7440,7440]),'NMI durations')
  need(t.count('needNmi=false\tirqSource=0')==4,'pending interrupts at/beyond RTI')
  dma=[fields(x)for x in lines(t,'DMA_CHANNEL')if'\tSTART_'in x];need(len(dma)==2 and all(x==dict(channel='6',control='00',baddr='04',source='00:1A00',count_raw='0220',bytes='544')for x in dma),'selected DMA')
  aw=[x.split('\t')for x in(d/'actor_writes.tsv').read_text().splitlines()];cw=[x for x in aw if int(x[0],16)in coords]
  need(len(cw)==(6 if side=='candidate'else 0),'exact one coordinate write per actor')
  for x in cw:need(x[3]==('01:C57D'if int(x[0],16)<0x113b else'01:C5EF'),'original coordinate writer')
  sw=[x.split('\t')for x in(d/'stack_writes.tsv').read_text().splitlines()];need(len(sw)==rr['stack_writes']and min(int(x[0],16)for x in sw)==0x1eb5,'stack ledger')
  need(not any(0x1ed9<=int(x[0],16)<=0x1f00 and x[2][:2]!='21'for x in sw),'native stack does not overwrite locals')
  stacklast[side]={int(x[0],16):{'value':x[1],'next_pc':x[2],'sp':x[3]}for x in sw}
  native=[x.split('\t')for x in(d/'native_writes.tsv').read_text().splitlines()];ledgers[side]={int(x[0],16):{'before':x[1],'value':x[2],'next_pc':x[3],'context':x[4:]}for x in aw+native}
  rr.update(nmi_durations=[int(x['duration'])for x in nr],nmi_period=int(ns[1]['master'])-int(ns[0]['master']),nmi_return_pcs=[x['pc']for x in nr],ordinary_calls=8,owned_calls=12,selected_total=20);runtime[side]=rr
 need(cpus['candidate']==cpus['control'],'pair entry CPU equal');need(diff(entries['candidate'],entries['control'])==queues,'only6 entry RAM differences')
 need(diff(roms['candidate'][0],roms['control'][0])=={0x1142ac+25*i+3 for i in range(6)}|set(range(0x7fdc,0x7fe0)),'only6 ROM queue bytes and checksum')
 oam={0x1a00+16*i+4*j+k for i in range(7,13)for j in range(4)for k in range(4 if i>=10 else 3)}
 dead={0x1ebb,0x1ebc,0x1ebd,0x1ebe,0x1ec6,0x1ed4,0x1ed6,0x1ed8};cats=dict(coordinates=coords,settings=settings,interpolation=interpolation,queue=queues,OAM=oam,ordinary_scratch={0x18ca},used_stack=dead)
 ds=diff(finals['candidate'],finals['control']);need(ds==set().union(*cats.values())and len(ds)==117,'all117 pair differences')
 attribution=[]
 for key,addrs in cats.items():
  for addr in sorted(addrs):
   item={'category':key,'address':f'{addr:05X}'}
   for side in ['control','candidate']:
    val=finals[side][addr];writer=(stacklast if key=='used_stack'else ledgers)[side].get(addr)
    need(writer is not None or val==entries[side][addr],'unattributed changed byte')
    if writer:need(int(writer['value'],16)==val,'last writer equals final')
    item[side]={'value':f'{val:02X}','last_writer':writer or'unchanged entry value'}
   attribution.append(item)
 for i,cmd in [(7,0x32),(8,0x34),(9,0x34),(10,0x42),(11,0x44),(12,0x44)]:
  e=entries['candidate'];c=finals['candidate'];z=finals['control'];x=0x1127+2*i;q=0xa400+16*i;it=0x14f8+2*i+(i>=10)
  need(c[x]==e[x]+(-1 if i<10 else 1)and c[x+1]==e[x+1]and z[x:x+2]==e[x:x+2],'one coordinate step')
  need(e[q:q+3]==bytes([2,cmd,0])and c[q:q+3]==bytes([2,cmd-1,0])and z[q:q+3]==bytes([2,0,0]),'official firstleg nibble remains')
  need(c[it]==15 and c[0x1165+i]==1,'still busy; no terminal transition')
 need((w/'pair_candidate/final.png').read_bytes()==(w/'pair_control/final.png').read_bytes(),'same actual displayed image')
 result={'status':'BOUNDED_TWO_SHARED_UPDATE_FUNCTIONAL_PAIR_WITH_GUARD_DIAGNOSTIC_EXCEPTION','stable_sha256':STABLE,'probe_sha256':{s:sha(b)for s,(b,m)in roms.items()},'runtime':runtime,'diagnostics':{'guard_candidate':21341,'guard_control':0,'pair_candidate':0,'pair_control':0,'cause':'unresolved','clean_global_claim':False},'sweeps':sweeps,'private_frame':{'bytes':40,'all_bytes_unchanged':True,'R16':[0]*6,'phase_MOVE':[1]*6,'updates_unrolled':2,'delay_or_phase_transition_implemented':False},'pair_WRAM_difference':{'bytes':117,'categories':{k:len(v)for k,v in cats.items()},'attribution':attribution},'stack':{'sweep_snapshot_bytes':21,'conditional_selected_path_with_one_NMI':48,'conditional_overall_bound_below_idle':54,'idle_SP':'1ED8','conditional_SP_floor':'1EA2','observed_min_SP':'1EB5','lowest_write_may_imply_following_SP':'1EB4','global_stack_reservation_claim':False},'source_contract_sha256':sha(a.source.read_bytes()),'pixels':{'final_sha256':sha((w/'pair_candidate/final.png').read_bytes()),'visually_inspected_candidate':True,'pair_identical':True,'new_displayed_walking_claim':False},'limits':['Temporary probe; stable unchanged.','Each ROM has its own natural frame985 entry after declared mage_approach endpoint setup.','No E4/E6 delay countdown, timer loop, terminal00 transition, full route, hide, completion or stable adoption verified.','Fixed2 unrolled updates; does not prove arbitrary loop scheduling or general IRQ/NMI safety.','B8 remains1 and pending original request02D0 remains untouched.','Candidate natural-approach guard has21341 uninitialized-memory diagnostics; other3 processes have0. Cause unresolved; not diagnostic-clean.'],'artifacts':artifacts}
 a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['status'])
if __name__=='__main__':main()
