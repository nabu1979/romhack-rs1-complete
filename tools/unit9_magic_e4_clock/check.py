#!/usr/bin/env python3
"""Read-only verification of the single saved officialE4 prefix pair; no emulator runs."""
import argparse,json,re,collections
from pathlib import Path
from fixture import build,sha,need,STABLE,ORIGINAL
from replay import PINS
from semantics import check as semantic_check
def read(p):return json.loads(p.read_text())
def lines(t,tag):return [x for x in t.splitlines()if x.startswith(tag+'\t')]
def fields(x):return dict(z.split('=',1)for z in x.split('\t')if '='in z)
def diff(a,b):return {i for i,(x,y)in enumerate(zip(a,b))if x!=y}
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','wsc','work','source','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();stable=a.stable.read_bytes();original=a.original.read_bytes();wsc=a.wsc.read_bytes();source=read(a.source);w=a.work
 need(sha(stable)==STABLE and sha(original)==ORIGINAL and sha(wsc)==source['wsc_input']['sha256'],'input identities')
 roms={s:build(stable,original,s)for s in ['candidate','control']};need(source['private_controller']['sha256']==sha(Path(__file__).with_name('fixture.py').read_bytes()),'controller source pin')
 for q in source['anchors']:
  off=int(q['file_offset'],16);b=bytes.fromhex(q['bytes']);need(stable[off:off+len(b)]==original[off:off+len(b)]==b,'native anchor')
  for rom,m in roms.values():need(rom[off:off+len(b)]==b,'probe native anchor')
 for q in source['source_spans']:
  lo,hi=int(q['file_start'],16),int(q['file_end_exclusive'],16);need(sha(stable[lo:hi])==q['stable_sha256'],'native source span '+q['name'])
  if q.get('original_equal',True):need(stable[lo:hi]==original[lo:hi],'original span')
  for rom,m in roms.values():need(rom[lo:hi]==stable[lo:hi],'probe source unchanged')
 for q in source['wsc_anchors']:
  off=int(q['file_offset'],16);b=bytes.fromhex(q['bytes']);need(wsc[off:off+len(b)]==b,'WSC anchor')
 for q in source['wsc_source_spans']:need(sha(wsc[int(q['file_start'],16):int(q['file_end_exclusive'],16)])==q['sha256'],'WSC source span')
 scratch={0x1800+i for i in[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]};pending=[0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832];ownedcoords={0x1127+2*i for i in range(7,13)};cursors={0x1165+i for i in range(7,13)}
 artifacts={};results={};entries={};finals={};cpus={};traces={};last={};timers={};sweeps={};nmis={};damas={};background={};base=0x1ed9
 for side,(rom,m)in roms.items():
  g=w/('guard_'+side);d=w/('pair_'+side);gi=read(g/'identity.json');di=read(d/'identity.json');t=(d/'abi.tsv').read_text();traces[side]=t
  for label,dr,ids,mode in [('guard_'+side,g,gi,'guard'),('pair_'+side,d,di,'active')]:
   need(ids['exit_code']==0 and ids['diagnostic_count']==0 and (dr/'runner.log').read_text()=='','clean newruntime '+label)
   need((dr/'probe.sfc').read_bytes()==rom and read(dr/'build.json')==m,'exact independently rebuilt ROM')
   need((dr/'observer.lua').read_bytes()==Path(__file__).with_name(mode+'.lua').read_bytes(),'published observer matches run')
   for k,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((dr/f).read_bytes())==ids[k]['sha256'],'saved runtime hash')
   for k in ['core','runner']:need(ids[k]['sha256']==PINS[k],'runtime core/runner pin')
   artifacts[label]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(dr.iterdir())if f.is_file()}
  need(read(g/'result.json')==dict(result='NATURAL_ACTIVE_ENTRY_OBSERVED_NO_PUMP',frame=985,scheduler=2,gfx_reload=1,native47=30,native4a=6),'natural ownROM lineage')
  need(gi['state']['sha256']==PINS['state']and gi['state_ram']['sha256']==PINS['state_ram'],'source state pins')
  setup=(g/'setup_writes.tsv').read_text().splitlines()[1:];need(len(setup)==130 and sum(x.split('\t')[1]!=x.split('\t')[2]for x in setup)==9,'declared setup')
  need(di['state']['sha256']==sha((g/'entry.mss').read_bytes())and di['state_ram']['sha256']==sha((g/'entry.ram').read_bytes()),'own saved entry')
  o=(d/'observer.lua').read_text();need(di['setup_game_writes']==0 and 'emu.write'not in o and 'emu.setState'not in o,'observer read-only')
  rr=read(d/'result.json');need(rr==dict(result='OFFICIAL_E4_PREFIX_POSITIVE_RETURN'if side=='candidate'else'EQUAL38_STANDING_CONTROL_RETURN',frames=38,observed_min_sp=0x1eb5,stack_write_min=0x1eb5,stack_write_max=0x1f0d,stack_writes=23039 if side=='candidate'else 23035,nmi=38,irq=0,pumps=38,calls=304,thunk_returns=532,services=152),'exact runtime result')
  e=(d/'entry.ram').read_bytes();f=(d/'final.ram').read_bytes();entries[side]=e;finals[side]=f;cpus[side]=read(g/'entry_cpu.json');need(e==(g/'entry.ram').read_bytes(),'entry WRAM equality')
  need(e[0x187e]==2 and f[0x187e]==30 and e[0x10f9]==f[0x10f9]==0x1d,'natural rotation andB8')
  need(all(e[i]==f[i]for i in pending),'pending protected')
  for lo,hi in[(0x1000,0x1100),(0x1ff00,0x1ff42),(0x1883,0x1888),(0xa300,0xa310)]:need(e[lo:hi]==f[lo:hi],'protected source span')
  before=[fields(x)for x in lines(t,'TIMER_BEFORE')];after=[fields(x)for x in lines(t,'TIMER_AFTER')];need(len(before)==len(after)==38,'exact38 timer opportunities');timers[side]=[]
  for tick,(x,y)in enumerate(zip(before,after),1):
   R=0 if tick==1 else max(37-tick,0);ph=1 if tick==1 else 2 if tick<38 else 3 if side=='candidate'else 4
   need(int(x['update'])==int(y['update'])==tick and int(y['R'])==R and int(y['phase'])==ph,'official perupdate R/phase')
   need(y['queue']==('023400'if tick==38 and side=='candidate'else'020000')and y['xy']=='794B'and y['motion']=='00/0000/0000','no premature release')
   if tick>1:need(x['R']==after[tick-2]['R']and x['phase']==after[tick-2]['phase'],'actor visits did nottick privateclock')
   timers[side].append(dict(update=tick,R=R,phase=ph,queue=y['queue']))
  se=[fields(x)for x in lines(t,'SELECTED_ENTRY')];sr=[fields(x)for x in lines(t,'SELECTED_RETURN')];need(len(se)==len(sr)==380,'complete native selected ledger');ordinary=[]
  for idx,(x,y)in enumerate(zip(se,sr)):
   tick=idx//10+1;j=idx%10;owner='ordinary'if j<4 else'owned';actor=(2+(tick-1)*4+j)%31 if j<4 else j+3
   need((int(x['tick']),x['owner'],int(x['actor'],16))==(tick,owner,actor),'native service order')
   need(all(x[k]==y[k]for k in['tick','owner','actor']),'native return pairing')
   if owner=='ordinary':ordinary.append(actor)
   if 7<=actor<=12:
    if side=='candidate'and tick==38 and owner=='owned'and actor==8:need(x['xy']=='794B'and y['xy']=='784B'and x['queue']=='023400'and y['queue']=='023300'and y['motion']=='00/0000/1000','actual firststep')
    else:need(all(x[k]==y[k]for k in['xy','motion','queue']),'held owned actor protected')
  need(len(ordinary)==152 and all(ordinary.count(i)==5 for i in range(13,19)),'background finite schedule')
  sweeps[side]=[]
  for tick in range(1,39):
   b=(d/f'sweep_before_{tick}.ram').read_bytes();z=(d/f'sweep_after_{tick}.ram').read_bytes();need(all(b[q]==z[q]for q in scratch),'scratch restored')
   expected=bytearray.fromhex(m['frame_hex']);expected[2:4]=tick.to_bytes(2,'little');expected[8:10]=(0 if tick==1 else max(37-tick,0)).to_bytes(2,'little');expected[10]=1 if tick==1 else 2 if tick<38 else 3 if side=='candidate'else 4
   need(b[base:base+40]==z[base:base+40]==expected,'fullframe/canaries/ownedrecords')
   ds=diff(b,z)-set(range(0x1e00,0x2000));want=cursors if tick==1 else{0x1137,0x1446,0x1508,0xa481}if tick==38 and side=='candidate'else set();need(ds==want,'exact sweep nonstack footprint')
   sweeps[side].append(dict(update=tick,nonstack_changed_bytes=len(ds),fullCPU_and_scratch_restored=True,full40byte_frame_preserved_during_sweep=True))
  need(len(lines(t,'SWEEP_RESTORED'))==len(lines(t,'SWEEP_SAVED'))==38 and len(lines(t,'POSITIVE_FINAL'))==1 and 'LOCALS_CLOSED'in t,'positive return and38restores')
  need(not any(lines(t,k)for k in['PENDING_WRITE','QUIET_WRITE','NMITIMEN_WRITE']),'no pending/quiet/4200 writes')
  irq=lines(t,'IRQ_STATE');need(len(irq)==271 and all('enableHorizontalIrq=false'in x and'enableVerticalIrq=false'in x and'irqSource=0'in x for x in irq),'actual IRQ flags')
  need(len(lines(t,'QUIET_008003'))==38 and all(x.endswith('00,00,00,00,00')for x in lines(t,'QUIET_008003')),'retained quiet native pumps')
  effects=[fields(x)for x in lines(t,'EF27_SELECTED')];need([i+1 for i,x in enumerate(effects)if x['descriptor']=='61']==[7,15,23,31]and all(x['descriptor']in['00','61']for x in effects),'retainedEF61')
  trans=lines(t,'TRANSITIVE_BOUNDARY');need(all(x.split('\t')[1]in['019531','21D000']for x in trans),'no excluded contacts/dispatch')
  need(sum('019531'in x for x in trans)==10 and sum('21D000'in x for x in trans)==10,'bounded native noncontact checks')
  background[side]={'ordinary_visits_0D_to_12':[ordinary.count(i)for i in range(13,19)],'contact_prechecks_9531':10,'F9_lookup_fallbacks_21D000':10,'contact_or_event_dispatches':0,'effect61_updates':[7,15,23,31]}
  ns=[fields(x)for x in lines(t,'NMI_ENTRY')];nr=[fields(x)for x in lines(t,'NMI_AFTER_RTI')];need(len(ns)==len(nr)==38 and len(lines(t,'NMI_RTI'))==38,'completeNMI/RTI/actualreturn')
  need(all(int(nr[i]['master'])-int(ns[i]['master'])==int(nr[i]['duration'])for i in range(38))and all(int(nr[i]['master'])<int(ns[i+1]['master'])for i in range(37)),'NMI duration/nonoverlap')
  need(t.count('needNmi=false\tirqSource=0')==76,'no pending interrupts at/beyondRTI')
  dma=[fields(x)for x in lines(t,'DMA_CHANNEL')if'\tSTART_'in x];counts=collections.Counter((x['channel'],x['bytes'])for x in dma);need(counts=={('6','544'):38,('4','64'):4,('5','64'):4},'actualDMA affected exposures')
  nmis[side]=[dict(sequence=i+1,duration_master_clocks=int(x['duration']),return_pc=x['pc'],entry_master_clock=int(ns[i]['master']),return_master_clock=int(x['master']))for i,x in enumerate(nr)];damas[side]={'counts':[dict(channel=int(k[0]),bytes=int(k[1]),selections=v)for k,v in sorted(counts.items())],'total_bytes':sum(int(x['bytes'])for x in dma)}
  aw=[x.split('\t')for x in(d/'actor_writes.tsv').read_text().splitlines()];cw=[x for x in aw if int(x[0],16)in ownedcoords];need(len(cw)==(1 if side=='candidate'else 0),'exact ownedcoordinate writer count')
  if cw:need(cw[0][:4]==['01137','79','78','01:C57D'],'original coordinate writer')
  need(len(lines(t,'CPU_RELEASE'))==(1 if side=='candidate'else 0)and len(lines(t,'ORIGINAL_STEP'))==(1 if side=='candidate'else 0),'exactCPU handoffandnative firststep')
  sw=[x.split('\t')for x in(d/'stack_writes.tsv').read_text().splitlines()];need(len(sw)==rr['stack_writes']and min(int(x[0],16)for x in sw)==0x1eb5,'stack writeledger')
  allowedlocal={base+2,base+3,base+8,base+9,base+10};writers={f"21:{(m['scene_labels'][k]+2)&65535:04X}"for k in['update_write','R_decrement_write','R_initialize_write','leading_phase_write','delay_phase_write','released_phase_write','held_phase_write']}
  localwrites=[x for x in sw if base<=int(x[0],16)<base+40];initwriters={f'21:{0xea05+3*i:04X}'for i in range(20)};need(len(localwrites)==193 and all(x[2]in initwriters for x in localwrites[:40])and all(int(x[0],16)in allowedlocal and x[2]in writers for x in localwrites[40:]),'exact privateframe writerprovenance')
  native=[x.split('\t')for x in(d/'native_writes.tsv').read_text().splitlines()];last[side]={int(x[0],16):dict(before=x[1],value=x[2],next_pc=x[3],context=x[4:])for x in aw+native}
  last[side].update({int(x[0],16):dict(value=x[1],next_pc=x[2],sp=x[3])for x in sw});results[side]=rr
 need(cpus['candidate']==cpus['control']and entries['candidate']==entries['control'],'identical pair entryCPU andWRAM')
 pair_rom_offsets=diff(roms['candidate'][0],roms['control'][0]);need(pair_rom_offsets=={0x7fdc,0x7fde,0x10ebbf,0x10ec77,0x10ec9d,0x10eca9,0x10ecbc,0x10ecc9},'only releaseenable/finalexpectedpredicate/checksum pair ROM differences')
 ds=diff(finals['candidate'],finals['control']);cats={'coordinate':{0x1137},'direction':{0x1446},'interpolation':{0x1508},'queue':{0xa481},'dead_call_stack':{0x1ebb,0x1ebc,0x1ebd,0x1ebe,0x1ed6},'disposed_local_phase':{0x1ee3}};need(ds==set().union(*cats.values())and len(ds)==10,'all10fullWRAM pair differences')
 attribution=[]
 for cat,addrs in cats.items():
  for addr in sorted(addrs):
   item=dict(category=cat,address=f'{addr:05X}')
   for side in roms:
    val=finals[side][addr];wr=last[side].get(addr);need(wr is not None or val==entries[side][addr],'lastwriter attribution');need(wr is None or int(wr['value'],16)==val,'lastwriter value');item[side]=dict(value=f'{val:02X}',last_writer=wr or'unchanged entry value')
   attribution.append(item)
 need((w/'pair_candidate/final.png').read_bytes()==(w/'pair_control/final.png').read_bytes(),'actual displayed pairimage equal')
 result={'status':'BOUNDED_OFFICIAL_E4_PREFIX_PAIR_VERIFIED','input_sha256':{'stable':STABLE,'original':ORIGINAL,'wsc':sha(wsc)},'probe_sha256':{s:sha(b)for s,(b,m)in roms.items()},'pair_ROM_changed_offsets':[f'{x:06X}'for x in sorted(pair_rom_offsets)],'runtime':results,'per_update_timer':timers,'sweeps':sweeps,'background':background,'NMI_ledger':nmis,'DMA_ledger':damas,'pair_WRAM_difference':{'bytes':10,'categories':{k:len(v)for k,v in cats.items()},'attribution':attribution},'offline_semantics':semantic_check(roms,entries['candidate']),'private_controller':{'bytes':roms['candidate'][1]['scene_bytes'],'local_frame_bytes':40,'new_persistent_RAM':0,'CPU_queue_writer':f"{roms['candidate'][1]['scene_labels']['queue_release_write']:06X}",'queue_callback_next_PC':f"{roms['candidate'][1]['scene_labels']['queue_release_write']+4:06X}",'native_coordinate_writer':'01:C57A','native_coordinate_callback_next_PC':'01:C57D','extra_held_stack':0},'stack':{'idle_SP':'1ED8','snapshot_bytes':21,'conditional_selected_plus_one_NMI':48,'conditional_quiet_plus_one_NMI':54,'conditional_floor':'1EA2','observed_minimum_SP_and_write':'1EB5','lowest_write_may_imply_following_SP':'1EB4','global_reservation_claim':False},'pixels':{'final_sha256':sha((w/'pair_candidate/final.png').read_bytes()),'candidate_control_identical':True,'first_step_visible_claim':False,'visually_inspected_candidate':True},'source_contract_sha256':sha(a.source.read_bytes()),'limits':['One temporary official00,E4,34 prefix for native08 only.','38shared updates, not measured WSC/SFC seconds or pixel equivalence.','No full leg, otherfive exits, next route, hide, B8completion, E6test, stable adoption or Unit9completion.','Saved states36/37/38 add no execution.','Offline busy checks do not prove a runtime busy case.','Prior shared-update approach21341diagnostic exception remains historical and unresolved; this newpair has0 in allfour processes.'],'artifacts':artifacts}
 a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['status'])
if __name__=='__main__':main()
