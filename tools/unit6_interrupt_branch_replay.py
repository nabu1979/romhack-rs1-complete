"""Reproduce Issue5's completed expiry/selected-battle evidence, not its full exit.

Private inputs and exact Windows core are required. Countdown/minute setup,
pending NMI, and battle HP setup are explicit test interventions. IRQ enable,
disable, battle result and all post-injection provenance changes are game code.
"""
import collections,pathlib,re,sys
SRC=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(SRC))
# Acquisition predates the lightweight-Issue policy; preserve its frozen status
# as historical metadata, never as a current tracking or execution gate.
ACQUISITION_REPLAY_SHA='993501b782271c7085520285b797c3b6cd3244109cfb13fc008360d73236e9fa'
import unit6_interrupt_replay as old

def check(runs,original,cases):
 allrows={n:old.parse(runs/n/'events.tsv')for n in cases};results={};pcs=set()
 for name,cfg in cases.items():
  d=runs/name;rows=allrows[name];kind=cfg['kind'];forced=cfg['raise_nmi'];minute=cfg['minute']
  assert rows[-1]['tag']=='FINISH'and not any(r['tag']in ['REENTRY_HOOK','TIMEOUT','UNEXPECTED_ABORT','VIRQ_ENABLE','VIRQ_DISABLE']for r in rows),name
  assert all(r['hirq']==r['virq']=='false'and r['nmi_enabled']=='true'for r in rows)
  v=[r for r in rows if r['tag']=='VECTOR'];ret={r['id']:r for r in rows if r['tag']=='IRQ_RETURN'}
  assert len(v)==len(ret)==({'call':10,'jump':31,'native':90}[kind]+int(forced))
  for r in v:
   t=ret[r['id']];assert r['kind']=='NMI'
   assert all(r[k]==t[k]for k in ['a','x','y','d','db','context','scope','mode'])
   assert t['pc']==r['return_pc']and t['p']==r['return_p']and t['sp']==r['return_sp']
   before=(d/f'irq_{r["id"]}_before.watched.bin').read_bytes();after=(d/f'irq_{r["id"]}_after.watched.bin').read_bytes()
   assert len(before)==len(after)==140 and before[40:]==after[40:]
  code=collections.defaultdict(list);widths={};candidate=(runs/(kind+'.sfc')).read_bytes()
  for line in (d/'interrupt_code.tsv').read_text().splitlines():
   c=line.split('\t');pc=int(c[1],16);b=bytes.fromhex(c[2]);offset=((pc>>16)&0x7f)*0x8000+(pc&0x7fff)
   assert original[offset:offset+4]==candidate[offset:offset+4]==b
   code[int(c[0])].append(pc);pcs.add(pc)
   if pc==0x8569:widths[int(c[0])]=dict(x.split('=')for x in c[3:])
  assert set(code)==set(map(int,ret))and all(x[0]==0x8488 and x[-1]==0x84ab for x in code.values())
  access=collections.defaultdict(list);positive=collections.Counter()
  for line in (d/'access.tsv').read_text().splitlines():
   c=line.split('\t');a=int(c[2],16);iid=int(c[5].split('=')[1]);pc=int(c[4].split('=')[1],16)
   if iid:
    assert not old.protected(a);access[iid].append((c[1],a,int(c[3],16),pc))
   elif old.protected(a):positive[c[1]]+=1
  assert positive['read']and positive['write']
  expiries=[iid for iid,p in code.items()if 0x8569 in p]
  assert len(expiries)==int(minute>=0)
  for iid,acc in access.items():
   reads={a:v for k,a,v,p in acc if k=='read'and p==0x8562};writes={a:v for k,a,v,p in acc if k=='write'and p==0x8565}
   assert set(reads)==set(writes)=={0x12f5,0x12f6}
   before=reads[0x12f5]+(reads[0x12f6]<<8);after=writes[0x12f5]+(writes[0x12f6]<<8);assert after==(before-1)&65535
   assert (iid in expiries)==(before==1)
   if iid in expiries:
    assert int(widths[iid]['p'],16)&0x30==0x20 and widths[iid]['d']=='1200'and widths[iid]['db']=='00'
    branch=[x for x in acc if 0x8569<=x[3]<0x857e]
    assert set(a for k,a,v,p in branch)==({0x12f5,0x12f6,0x119e,0x119f}if minute==59 else{0x12f5,0x12f6,0x119e})
    assert [(a,v)for k,a,v,p in branch if k=='write'and p==0x856c]==[(0x12f5,0x10),(0x12f6,0x0e)]
    assert [(a,v)for k,a,v,p in branch if k=='write'and p==0x857b]==[(0x119e,0 if minute==59 else 59)]
    assert (0x8576 in code[iid])==(minute==59)
    assert code[iid].index(0x857b)<code[iid].index(0x857e)
  hw=[line.split('\t')for line in (d/'hardware.tsv').read_text().splitlines()]
  assert hw and all(int(c[1],16)&0x40ffff==0x420b for c in hw),'4200 write or absent bus-watch positive control'
  final=(d/'final.ram').read_bytes();assert len(final)==131072
  if kind=='native':
   a=old.first(rows,'NATIVE_BEGIN');b=old.first(rows,'NATIVE_RESTORED')
   assert all(a[k]==b[k]for k in ['x','y','p','d','db','sp','context','scope'])
   assert a['a']=='0000'and b['a']=='8822'and old.first(rows,'NATIVE_INTERNAL')['d']=='1800'
   delta=[]
  else:
   base_name=f'{kind}_minute{minute}_natural';base=allrows[base_name]
   tags=['CALL_HELPER','CALL_BEGIN','CALL_CHILD_CREATED','A01A','RESOLVE_DONE','RETURN_UNWIND','RETURN_PARENT','EVENT_EXIT','FINISH']if kind=='call'else['JUMP_HELPER','JUMP_CLASSIFY','EVENT_EXIT','FINISH']
   for tag in tags:
    aa=[r for r in rows if r['tag']==tag];bb=[r for r in base if r['tag']==tag];assert len(aa)==len(bb)==1
    assert all(aa[0][k]==bb[0][k]for k in old.FIELDS+['sp'])
   assert [r['context']for r in rows if r['tag']=='DISPATCH']==[r['context']for r in base if r['tag']=='DISPATCH']
   other=(runs/base_name/'final.ram').read_bytes();delta=[i for i,(a,b)in enumerate(zip(final,other))if a!=b]
   assert delta==([0x12f5]if forced else[])
   assert int.from_bytes(final[0x12f5:0x12f7],'little')==int.from_bytes(other[0x12f5:0x12f7],'little')-int(forced)
   injected=(d/'injected.ram').read_bytes();assert injected[0x12f5:0x12f7]==b'\x01\x00'and injected[0x119e]==minute
   assert final[0x119e]==(0 if minute==59 else 59)and final[0x119f]==(injected[0x119f]+int(minute==59))&255
   if forced:
    vr=next(r for r in v if r['return_pc'].startswith('21'));assert int(vr['id'])in expiries
    initial=bytearray.fromhex(old.first(rows,'CALL_HELPER'if kind=='call'else'JUMP_HELPER')['context']);initial[9 if kind=='call'else 1]=0x80 if kind=='call'else 0
    assert vr['context']==initial.hex().upper()and vr['return_pc']==('21BEB9'if kind=='call'else'21BC24')
  log=(d/'runner.log').read_text(errors='replace');bad=[line for line in filter(str.strip,log.splitlines())if not(re.fullmatch(r'\[CPU\] Uninitialized memory read: \$[0-9A-Fa-f]{6}',line)or line in ['Loading script...','Script loaded successfully.']or re.fullmatch(r'(Registered|Removed) memory callback from \$[0-9A-Fa-f]+ to \$[0-9A-Fa-f]+',line))];assert not bad,(name,bad[:4])
  results[name]={'termination':'FINISH','nmi_count':len(v),'expiry_ids':expiries,'expiry_entry_cpu':{str(k):v for k,v in widths.items()},'protected_access_count':0,'cpu_and_protected_restore':True,'register_bus_positive_writes':len(hw),'4200_writes':0,'final_wram_diff':[f'{i:06X}'for i in delta],'uninitialized_diagnostics':log.count('Uninitialized memory read'),'counter':int.from_bytes(final[0x12f5:0x12f7],'little'),'timer_bytes':final[0x119e:0x11a0].hex()}
 return {'cases':results,'executed_nmi_pcs':[f'{p:06X}'for p in sorted(pcs)],'status':'PASS bounded NMI expiry and native0800 supplement'}

def branch_cases():
 result={'native_natural':{'kind':'native','minute':-1,'force_pc':-1,'raise_nmi':False}}
 for kind,pc in [('call',0x21beb6),('jump',0x21bc21)]:
  for minute in [58,59]:
   for forced in [False,True]:result[f'{kind}_minute{minute}_{"forced"if forced else"natural"}']={'kind':kind,'minute':minute,'force_pc':pc if forced else -1,'raise_nmi':forced}
 return result

def build_battle(probe,fixed):
 if not fixed:return old.module('unit6_native_abort_replay').build_rom(probe,bytes.fromhex('1B080015'),False)
 data=bytearray(old.module('unit6_direct_jump_replay').build(old.module('unit6_overlay_call_replay').build(probe,True)[0],True))
 assert data[0x113900:0x113904]==bytes.fromhex('1B002E15');data[0x113900:0x113904]=bytes.fromhex('1B080015')
 data[0x7fdc:0x7fe0]=bytes(4);cs=(sum(data)+510)&65535;data[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little');return bytes(data)

def check_ownership(runs,original):
 records={};rows={n:old.parse(runs/n/'events.tsv')for n in ['battle_fixed','battle_control']}
 for name,rs in rows.items():
  assert rs[-1]['tag']=='FINISH'and rs[-1]['frame']==982 and not any(r['tag']=='TIMEOUT'for r in rs)
  assert int(rs[-1]['irq_count'])==422 and int(rs[-1]['nmi_count'])==968
  assert all(r['hirq']=='false'for r in rs)
  old.module('unit6_overlay_call_replay').subseq(rs,['INJECT_AFTER','NATIVE_BEGIN','BATTLE_INIT','ENABLE_BEGIN','DISABLE_END','INTRO_RETURN','HP_SETUP_AFTER','PLAYER_HP_SETUP','BATTLE_CLEANUP','FIELD_RETURN','NATIVE_RESTORED','ROOT_CLEAR_DONE','FINISH'])
  owners=[];pending=[];enable_sites=collections.Counter();disable_sites=collections.Counter()
  for r in rs:
   tag=r['tag']
   if tag in ['DISPATCH','RESOLVE','CALL_HELPER','JUMP_HELPER','CALL_INSTALL','JUMP_INSTALL','NATIVE_RESTORED','FIELD_RETURN']:
    assert r['virq']=='false'and r['in_irq']==r['in_nmi']=='false',(name,tag)
   if tag in ['CALL_INSTALL','JUMP_INSTALL']:raise AssertionError('Battle message incorrectly authorized as synthetic source')
   if tag=='ENABLE_BEGIN':
    caller=0x20000+int(r['stack_return'],16)-2;assert original[(caller&0xffff)+0x8000:(caller&0xffff)+0x8003]==bytes.fromhex('201CBC')
    assert r['lease']=='00'and r['virq']=='false';enable_sites[f'{caller:06X}']+=1;pending.append((caller,r))
   elif tag=='ENABLE_END':assert r['lease']=='01'and r['shadow']=='A1'and r['virq']=='true'
   elif tag=='DISABLE_BEGIN':
    caller=0x20000+int(r['stack_return'],16)-2;assert original[(caller&0xffff)+0x8000:(caller&0xffff)+0x8003]==bytes.fromhex('2051BC');disable_sites[f'{caller:06X}']+=1
    if pending:
     e,b=pending.pop();assert r['lease']=='01'and r['virq']=='true';owners.append({'enable_caller':f'{e:06X}','disable_caller':f'{caller:06X}','start_frame':b['frame'],'end_frame':r['frame']})
    else:assert caller==0x2c01a and r['lease']=='00'and r['virq']=='false'
   elif tag=='DISABLE_END':assert r['lease']=='00'and r['shadow']=='81'and r['virq']=='false'
  assert not pending and len(owners)==17
  assert set(enable_sites)=={'0288E2','028934','02AB1C','02AC71','02C08A','02C295'}
  assert set(disable_sites)=={'028909','02894F','02AB52','02AC9C','02C0E9','02C2A7','02C01A'}
  hardware=[r for r in rs if r['tag']=='WRITE_4200'];assert len(hardware)==37
  for r in hardware:assert r['value']in ['01','00','81','A1']and r['address']=='004200'
  hp=old.first(rs,'HP_SETUP_AFTER');assert hp['slot']=='16'and hp['current']=='1'and hp['maximum']=='40000'
  assert sum(r['tag']=='HP_SETUP_AFTER'for r in rs)==1 and sum(r['tag']=='PLAYER_HP_SETUP'for r in rs)==1
  assert {r['slot']for r in rs if r['tag']=='PLAYER_HP_BEFORE'}==set(map(str,range(6)))
  log=(runs/name/'runner.log').read_text(errors='replace')
  for line in filter(str.strip,log.splitlines()):assert re.fullmatch(r'\[CPU\] Uninitialized memory read: \$[0-9A-Fa-f]{6}',line)or line in ['Loading script...','Script loaded successfully.']or re.fullmatch(r'(Registered|Removed) memory callback from \$[0-9A-Fa-f]+ to \$[0-9A-Fa-f]+',line),(name,line)
  records[name]={'termination':'FINISH','irq_count':422,'nmi_count':968,'enabled_intervals':owners,'enable_callers':dict(enable_sites),'disable_callers':dict(disable_sites),'4200_writes':len(hardware),'event_or_helper_in_enabled_interval':0,'authorized_install_count':0,'uninitialized_diagnostics':log.count('Uninitialized memory read')}
 assert (runs/'battle_fixed/final.ram').read_bytes()==(runs/'battle_control/final.ram').read_bytes()
 # Observers add helper callbacks only to the fixed case; compare all other boundaries.
 tags=['NATIVE_BEGIN','BATTLE_INIT','INTRO_RETURN','BATTLE_CLEANUP','FIELD_RETURN','NATIVE_RESTORED','FINISH']
 for tag in tags:
  a=old.first(rows['battle_fixed'],tag);b=old.first(rows['battle_control'],tag)
  assert all(a[k]==b[k]for k in ['context','scope','mode','p','d','db','sp','shadow','lease','virq','hirq'])
 return {'status':'PASS bounded battle ownership comparison; not all required-path IRQ reachability','cases':records,'control_full_wram_equal':True}

def main():
 import argparse,hashlib,json,os,subprocess
 ap=argparse.ArgumentParser(description='Issue5 NMI-expiry supplement and bounded IRQ ownership evidence. Full Issue5 acceptance is not claimed.')
 ap.add_argument('workspace',type=pathlib.Path);ap.add_argument('--runs',type=pathlib.Path,required=True);ap.add_argument('--verify-only',action='store_true');args=ap.parse_args()
 root=args.workspace.resolve();runs=args.runs.resolve();static_path=SRC.parent/'research/evidence/UNIT6_INTERRUPT_BRANCH_STATIC_2026-10-02.json'
 inputs={'probe':root/'handoff/private/probe/connection_probe.sfc','state':root/'handoff/private/state/ui_fixed_return_state.mss','original':root/'inputs/sfc_rev1.sfc','core':root/'runtime/official/MesenCore.dll','header':root/'runtime/mesen_2.1.1_source/Core/Shared/SettingTypes.h','runner':SRC/'mesen_windows_headless_runner.py','branch_observer':SRC/'unit6_interrupt_branch_probe.lua','ownership_observer':SRC/'unit6_irq_ownership_probe.lua','replay':pathlib.Path(__file__).resolve(),'base_replay':SRC/'unit6_interrupt_replay.py','call_builder':SRC/'unit6_overlay_call_replay.py','jump_builder':SRC/'unit6_direct_jump_replay.py','native_builder':SRC/'unit6_native_abort_replay.py','static':static_path}
 for key,want in [('probe',old.POC),('state',old.STATE),('original',old.SFC),('core',old.CORE),('header',old.HEADER)]:assert old.sha(inputs[key])==want,key
 identities={}
 for name,p in inputs.items():
  data=p.read_bytes();normalize=p.suffix in ['.py','.lua','.json']
  if normalize:data=data.replace(b'\r\n',b'\n')
  identities[name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'basis':'LF normalized'if normalize else'raw'}
 probe=inputs['probe'].read_bytes();original=inputs['original'].read_bytes();static=json.loads(static_path.read_text())
 assert static['original_sha256']==old.SFC
 for block in static['blocks'].values():
  for r in block['instructions']:
   pc=int(r['pc'],16);offset=((pc>>16)&0x7f)*0x8000+(pc&0x7fff);raw=bytes.fromhex(r['bytes']);assert original[offset:offset+len(raw)]==raw
 # For the six observed owners, every intraprocedural return after enable
 # passes its matching disable. Calls are assumed to return; this does NOT
 # prove their transitive call graphs or exclude all possible reentry.
 for name,enable,disable in [('intro',0x2c08a,0x2c0e9),('graphics_88c4',0x288e2,0x28909),('graphics_891b',0x28934,0x2894f),('graphics_ab07',0x2ab1c,0x2ab52),('graphics_ac5e',0x2ac71,0x2ac9c),('graphics_c27d',0x2c295,0x2c2a7)]:
  nodes={int(r['pc'],16):r for r in static['blocks'][name]['instructions']};todo=[(enable+3,False)];seen=set();returns=0
  while todo:
   pc,cleared=todo.pop()
   if (pc,cleared)in seen:continue
   seen.add((pc,cleared));r=nodes[pc];raw=bytes.fromhex(r['bytes']);op=raw[0];cleared=cleared or pc==disable
   if op==0x60:assert cleared;returns+=1;continue
   assert op not in [0x40,0x6b,0x4c,0x5c,0x6c,0x7c,0xdc,0xfc,0x00,0x02]
   if op in [0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0,0x80,0x82]:todo.append((r['next']+int.from_bytes(raw[1:],'little',signed=True),cleared))
   if op not in [0x80,0x82]:todo.append((r['next'],cleared))
  assert returns
 cases=branch_cases();roms={}
 for k in ['call','jump']:
  data=old.module('unit6_overlay_call_replay'if k=='call'else'unit6_direct_jump_replay').build(probe,True);roms[k]=data[0]if isinstance(data,tuple)else data
 roms['native']=old.module('unit6_native_abort_replay').build_rom(probe,bytes.fromhex('080015'),False)
 for k in ['battle_fixed','battle_control']:roms[k]=build_battle(probe,k=='battle_fixed')
 if not args.verify_only:
  runs.mkdir(parents=True,exist_ok=False);old.save(runs/'identities.json',identities)
  for k,data in roms.items():(runs/(k+'.sfc')).write_bytes(data)
  execution={}
  for name,cfg in list(cases.items())+[(k,{'kind':k})for k in ['battle_fixed','battle_control']]:
   d=runs/name;d.mkdir();kind=cfg['kind'];battle=kind.startswith('battle');job=cfg|{'source':inputs['state'].as_posix(),'output':d.as_posix()}
   if not battle:job.update(dict(zip(['ptr','finish'],{'call':(0xba80,0xba84),'jump':(0xba20,0xba22),'native':(0xb900,0xb903)}[kind])))
   (d/'job.lua').write_text('return '+old.module('unit6_overlay_call_replay').lua(job)+'\n',encoding='utf-8',newline='\n')
   key='RS1_UNIT6_OWNERSHIP_JOB'if battle else'RS1_UNIT6_INTERRUPT_BRANCH_JOB';observer=inputs['ownership_observer'if battle else'branch_observer']
   env=os.environ|{key:str(d/'job.lua'),'RS1_MESEN_CORE':str(inputs['core']),'RS1_MESEN_SETTING_TYPES':str(inputs['header']),'RS1_MESEN_HOME':str(root/'runtime/home')}
   with(d/'runner.log').open('w',encoding='utf-8')as log:
    p=subprocess.run([sys.executable,'-B',str(inputs['runner']),str(runs/(kind+'.sfc')),str(observer),'50'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=60)
   execution[name]={'exit_code':p.returncode};old.save(runs/'execution.json',execution);print(name,p.returncode,flush=True);assert p.returncode==0
 else:
  frozen=json.loads((runs/'result.json').read_text())
  for rel,identity in frozen['files'].items():assert old.sha(runs/rel)==identity['sha256']and (runs/rel).stat().st_size==identity['bytes'],rel
 recorded=json.loads((runs/'identities.json').read_text())
 assert {k:v for k,v in recorded.items()if k!='replay'}=={k:v for k,v in identities.items()if k!='replay'}
 assert recorded['replay']['sha256']in [identities['replay']['sha256'],ACQUISITION_REPLAY_SHA]
 identities=recorded
 assert all((runs/(k+'.sfc')).read_bytes()==data for k,data in roms.items())
 execution=json.loads((runs/'execution.json').read_text());assert set(execution)==set(cases)|{'battle_fixed','battle_control'}and all(r['exit_code']==0 for r in execution.values())
 result={'status':frozen['status']if args.verify_only else'PASS completed bounded supplement; tracking state is separate from technical scope','nmi':check(runs,original,cases),'irq_ownership':check_ownership(runs,original),'static':static,'identities':identities,'roms':{k:hashlib.sha256(v).hexdigest()for k,v in roms.items()}}
 result['files']={p.relative_to(runs).as_posix():{'bytes':p.stat().st_size,'sha256':old.sha(p)}for p in sorted(runs.rglob('*'))if p.is_file()and p.name!='result.json'}
 if args.verify_only:assert result==frozen
 else:old.save(runs/'result.json',result)
 print('PASS completed bounded supplement; tracking state is separate from technical scope')

if __name__=='__main__':main()
