#!/usr/bin/env python3
"""Bounded native menu SAVE/title LOAD with original controls; no ROM edits.

Stage0 is the previously verified actual escape field state, adopted by user.
Stage1 is regenerated via the approved equipment/current50/max40000 combat
fixture and native victory/reward, never by writing B8/E4/result/HP0.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,os,subprocess
from unit9_diamond_definition_fixture import build
from unit9_sheryl_gate_reward_fixture import build_code
from unit9_sheryl_choice_replay import rows,CORE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA
from unit9_sheryl_reward_connection_replay import lua,EQUIPMENT

BASE='d80d8e45e181fa0a983ff03a62c462ec35028f35'
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
DIAMOND='597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e'
ESCAPE='9fc62a4452bed274e645358e310c46a1933385f7038b7b0f7a994b83672b8aca'
ACCEPTED='f48ed798e7813502dd0d690865695612fd1c5b305c0c07e71a33eb720688ebf7'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser()
 for n in ('poc','sfc','wsc','escape','accepted','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
 a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
 saved=json.loads((a.work/'report.json').read_text())if a.verify_only else None
 assert a.work.is_dir()if a.resume or a.verify_only else not a.work.exists()
 ids={k:dict(bytes=getattr(a,k).stat().st_size,sha256=digest(getattr(a,k)))for k in ('poc','sfc','wsc','escape','accepted','core','runner')}
 for k,h in [('poc',POC_SHA),('sfc',SFC),('wsc',WSC_SHA),('accepted',ACCEPTED),('escape',ESCAPE),('core',CORE)]:assert ids[k]['sha256']==h,k
 rom,m=build(a.poc.read_bytes(),a.wsc.read_bytes());rom2,m2=build(a.poc.read_bytes(),a.wsc.read_bytes())
 assert rom==rom2 and m==m2 and hashlib.sha256(rom).hexdigest()==DIAMOND
 if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
 rp=a.work/'diamond.sfc'
 if a.resume or a.verify_only:assert rp.read_bytes()==rom
 else:rp.write_bytes(rom)
 original=a.sfc.read_bytes();assert rom[0x652:0x797]==original[0x652:0x797]
 save_code=dict(address='00:8652..8796',bytes=0x145,sha256=hashlib.sha256(original[0x652:0x797]).hexdigest(),unchanged=True)
 _,labels=build_code(org=0xBE00,callable_gate=True);storage=0x210000+labels['reward']
 arm=0x21B600+rom[0x10B600:0x10B640].index(bytes.fromhex('2200C021'))+4
 def run(name,rompath,observer,cfg,var='RS1_UNIT9_MENU_SAVE_JOB'):
  d=a.work/name;cfg=dict(output=str(d),**cfg);obs=tool/observer;job='return '+lua(cfg)+'\n'
  expected=dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner']['sha256'],core_sha256=ids['core']['sha256'],rom_sha256=digest(rompath),state_sha256=digest(cfg['state']),job_sha256=hashlib.sha256(job.encode()).hexdigest())
  if a.verify_only or a.resume and d.exists():
   assert (d/'job.lua').read_text()==job and json.loads((d/'execution.json').read_text())==expected,name
  else:
   d.mkdir();(d/'job.lua').write_text(job);(d/'home').mkdir()
   env=os.environ|dict(RS1_MESEN_HOME=str(d/'home'),LD_LIBRARY_PATH=str(a.core.resolve().parent))|{var:str(d/'job.lua')}
   p=subprocess.run([str(a.runner.resolve()),str(Path(rompath).resolve()),str(obs),'120'],env=env,capture_output=True,text=True,timeout=135)
   (d/'runner.log').write_text(p.stdout+p.stderr);(d/'execution.json').write_text(json.dumps(expected|dict(exit_code=p.returncode),indent=2)+'\n')
   assert p.returncode==0,(name,p.returncode)
  log=(d/'runner.log').read_text();assert not any(s in log for s in ('stack traceback','LuaException','Script failed','assertion failed','must be called')),(name,log[-1000:])
  result=json.loads((d/'result.json').read_text());print(name,'EXIT0',result,flush=True);return d,rows(d/'trace.tsv'),result
 pre,pr,pres=run('victory_prepare',rp,'unit9_sheryl_reward_connection_probe.lua',dict(state=str(a.accepted.resolve()),mode='prepare',frames=180,equipment=EQUIPMENT,arm_return=arm),'RS1_UNIT9_REWARD_JOB')
 assert pres['result']=='PREPARED_BATTLE'and pres['scope']=='5A05'
 win,wr,wres=run('victory_field',rp,'unit9_sheryl_reward_connection_probe.lua',dict(state=str(pre/'final.mss'),mode='victory',setup=True,frames=1800,arm_return=arm),'RS1_UNIT9_REWARD_JOB')
 assert wres['result']=='FIELD_RETURN'and wres['awards']==1 and wres['flagbyte']==29 and wres['scope']=='0000'
 ar=next(x for x in wr if x['tag']=='AWARD_RETURN');assert ar['scope']=='5A08'and ar['B8B9']=='1D'and int(ar['a'],16)&255==1
 assert any(x['tag']=='ENGINE_WRITE_1700E_00'for x in wr)
 assert int.from_bytes((win/'qualification_entry.ram').read_bytes()[0x1700e:0x17010],'little')==0
 assert int(next(x for x in wr if x['tag']=='NATIVE_CLEANUP')['result'],16)&1
 wb=(win/'final.ram').read_bytes();assert sum(wb[0x101d+i*2]==0xe4 and wb[0x101e+i*2]==1 for i in range(62))==1
 assert wb[0x129b]==wb[0x1684]==0 and wb[0x1ff00:0x1ff12]==bytes(18)
 inputs=[[30,32,'y'],[90,92,'right'],[150,152,'a']]
 def config(state,slot):
  inp=inputs+([[210,212,'right']]if slot>=1 else[])+([[270,272,'right']]if slot>=2 else[])
  # Title LOAD selects this source's unique valid slot automatically.
  # cfg.slot controls extra title Right pulses, so zero moves are required.
  return dict(state=str(state),slot=0,storage=storage,frames=1250,reset_frame=630,shots=[200,380,500,620],inputs=inp+[[330,332,'a'],[390,392,'a'],[450,452,'a'],[510,512,'b'],[570,572,'b']])
 sources={0:a.escape.resolve(),1:win/'final.mss'};case_defs=[]
 for stage,slot in [(0,0),(0,1),(0,2),(1,0)]:
  for variant,rompath in [('target',rp),('original',a.sfc)]:case_defs.append((stage,slot,variant,rompath))
 def one(c):
  stage,slot,variant,rompath=c;name=f'stage{stage}_slot{slot+1}_{variant}'
  return name,run(name,rompath,'unit9_native_menu_save_probe.lua',config(sources[stage],slot))
 # Separate native processes/homes and outputs: independent paired cases.
 with ThreadPoolExecutor(max_workers=2)as pool:executed=dict(pool.map(one,case_defs))
 cases={};comparisons={}
 for stage,slot,variant,_ in case_defs:
  name=f'stage{stage}_slot{slot+1}_{variant}';d,rs,res=executed[name];setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
  assert res['saves']==res['save_returns']==1 and res['loads']==10 and res['title_loads']==4 and res['reset_requested']
  assert res['awards']==res['stores']==0 and res['flagbyte']==stage*16+13 and res['scope']=='0000'and res['depth']==res['mode']==0
  assert setup[0x1ff00:0x1ff12]==bytes(18)and setup[0x10f9]==stage*16+13
  for sl in [(0x101d,0x109d),(0x45,0x63),(0x100b,0x100d)]:assert setup[slice(*sl)]==final[slice(*sl)],(name,sl)
  assert final[0x1ff00:0x1ff42]==bytes(66)
  sram=(d/'save_1_return.sram').read_bytes();base=slot*0xa00;b=sram[base:base+0xa00]
  calc=sum(int.from_bytes(b[i:i+2],'little')for i in range(0,0x9fc,2))&65535
  assert len(sram)==8192 and b[0x8f9]==stage*16+13 and b[0x9fe:0xa00]==b'\xcd\xcd'and calc==int.from_bytes(b[0x9fc:0x9fe],'little')
  assert sram==(d/'final.sram').read_bytes()
  assert b[0x81d:0x89d]==setup[0x101d:0x109d]
  assert int(next(x for x in rs if x['tag']=='SAVE_ENTRY')['a'],16)&255==slot
  assert int([x for x in rs if x['tag']=='LOAD_ENTRY'][-1]['a'],16)&255==slot
  assert sum(final[0x101d+i*2]==0xe4 and final[0x101e+i*2]==1 for i in range(62))==stage
  before=(d/'setup.sram').read_bytes();diff=[i for i,(x,y)in enumerate(zip(before,sram))if x!=y]
  assert all(base<=i<base+0xa00 or 0x1e00<=i<0x1e06 for i in diff),(name,diff)
  writes=(d/'sram_writes.tsv').read_text().splitlines();assert writes and set(x.split('\t')[3]for x in writes)=={'00:865B','00:8675','00:868D','00:8697','00:86A8','00:86C2','00:86D3','00:86EF','00:86F8','00:86FF','00:8728','00:872F','00:8736'}
  cases[name]=dict(result=res,checksum=calc,terminator='CDCD',inventory_equipment_position_preserved=True,persistent_flag=stage*16+13,diamond_count=stage,sram_retained=True,sram_changed_addresses=[f'{i:04X}'for i in diff],sram_writes=len(writes))
 for stage,slot in [(0,0),(0,1),(0,2),(1,0)]:
  td,tr,_=executed[f'stage{stage}_slot{slot+1}_target'];od,orr,_=executed[f'stage{stage}_slot{slot+1}_original'];paired={}
  for tag in ['SAVE_1_RETURN']+[f'LOAD_{n}_RETURN'for n in range(1,11)]:
   t=next(x for x in tr if x['tag']==tag);o=next(x for x in orr if x['tag']==tag)
   assert all(t[k]==o[k]for k in ('pc','a','x','y','p','d','db','sp')),(tag,t,o)
   prefix=tag.lower();tb=(td/(prefix+'.ram')).read_bytes();ob=(od/(prefix+'.ram')).read_bytes();sp=int(t['sp'],16)
   diffs=[i for i,(x,y)in enumerate(zip(tb,ob))if x!=y];assert all(0x1e00<=i<=sp for i in diffs),(tag,diffs)
   assert tb[sp+1:0x2000]==ob[sp+1:0x2000]
   paired[tag]=dict(cpu_equal=True,live_stack_equal=True,other_wram_equal=True,used_stack_differences=[dict(address=f'7E:{i:04X}',target=tb[i],original=ob[i])for i in diffs])
  assert(td/'save_1_return.sram').read_bytes()==(od/'save_1_return.sram').read_bytes()
  comparisons[f'stage{stage}_slot{slot+1}']=dict(boundaries=paired,saved_sram_equal=True)
 cancels={}
 for mode,inp in [('file_cancel',inputs+[[330,332,'b'],[390,392,'b']]),('confirm_no',inputs+[[330,332,'a'],[390,392,'down'],[450,452,'a'],[510,512,'b'],[570,572,'b']])]:
  d,rs,res=run(mode,rp,'unit9_native_menu_save_probe.lua',dict(state=str(a.escape.resolve()),storage=storage,frames=500 if mode=='file_cancel' else 620,shots=[380,500],inputs=inp))
  assert res['saves']==res['save_returns']==res['title_loads']==res['awards']==res['stores']==0 and not res['reset_requested']and res['scope']=='0000'
  assert res['flagbyte']==13 and res['depth']==res['mode']==0 and not(d/'sram_writes.tsv').read_text()
  assert(d/'setup.sram').read_bytes()==(d/'final.sram').read_bytes()
  sb=(d/'setup.ram').read_bytes();fb=(d/'final.ram').read_bytes();assert sb[0x101d:0x109d]==fb[0x101d:0x109d]and sb[0x45:0x63]==fb[0x45:0x63]
  cancels[mode]=dict(result=res,no_save_or_sram_write=True)
 reentries={}
 for stage in (0,1):
  state=executed[f'stage{stage}_slot1_target'][0]/'final.mss'
  d,rs,res=run(f'reentry_stage{stage}',rp,'unit9_native_load_reentry_probe.lua',dict(state=str(state),stage=stage,storage=storage),'RS1_UNIT9_NATIVE_LOAD_JOB')
  assert res['result']=='FRESH_CONVERSATION_END'and res['wrappers']==1 and res['stores']==res['battles']==0
  assert res['flagbyte']==stage*16+13 and res['scope']=='0000'and res['depth']==res['mode']==0
  assert next(x for x in rs if x['tag']=='NEW_WRAPPER')['scope']=='0000'
  assert any(x['tag']==f'NEW_ROOT_22:{"BA"if stage==0 else"BC"}'for x in rs)
  assert res['awards']==(1 if stage==0 else 0)
  sb=(d/'setup.ram').read_bytes();fb=(d/'final.ram').read_bytes();assert sb[0x101d:0x109d]==fb[0x101d:0x109d]and sb[0x45:0x63]==fb[0x45:0x63]
  reentries[f'stage{stage}']=res
 private={}
 for p in sorted(a.work.rglob('*')):
  if p.is_file()and'home'not in p.relative_to(a.work).parts and p.name not in ('report.json','diamond.sfc'):
   private[str(p.relative_to(a.work))]=dict(bytes=p.stat().st_size,sha256=digest(p))
 diagnostics={str(p.parent.relative_to(a.work)):p.read_text().count('Uninitialized memory read')for p in a.work.rglob('runner.log')if'home'not in p.relative_to(a.work).parts}
 tool_ids={n:digest(tool/n)for n in ('unit9_native_menu_save_replay.py','unit9_native_menu_save_probe.lua','unit9_sheryl_reward_connection_probe.lua','unit9_native_load_reentry_probe.lua')}
 report=dict(tools=tool_ids,status='BOUNDED_NATIVE_MENU_SAVE_LOAD_PASS',base_commit=BASE,identities=ids,original_save_code=save_code,rom=dict(bytes=len(rom),sha256=DIAMOND,changed_bytes=0,additional_allocation=0),victory_preparation=dict(result=pres,win=wres,nonzero_current_hp_seed=50,max_enemy_hp=40000,native_victory=True),cases=cases,comparisons=comparisons,cancel_controls=cancels,reentries=reentries,diagnostics=diagnostics,private_files=private,limits=['One recorded map02/one-member party; slot1 both B8=0 and native-reward B8=1; slots2/3 B8=0 only.','Victory source uses approved equipment and nonzero current50/max40000 fixture; not full-HP/balance proof.','Historical parent-backup PoC; not Unit7 production RAM conversion.','Failed/corrupt LOAD, power-cut/save interruption, Magic Island, Song30, normal approach and final regression remain open.','User-adopted ordinary escape is intentional; no suppression investigation/connection.'])
 if a.verify_only:assert report==saved;print('VERIFY_ONLY_COMPLETE_REPORT_AND_PAYLOAD_PASS',flush=True)
 else:(a.work/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print('BOUNDED_NATIVE_MENU_SAVE_LOAD_PASS',flush=True)
if __name__=='__main__':main()
