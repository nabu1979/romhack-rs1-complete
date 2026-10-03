#!/usr/bin/env python3
"""Verify actual native escape in the historical Sheryl fixture.

This records a WSC-compatibility gap, not approval of escape as official behavior.
No ROM alteration or forced action/result/HP is introduced by this replay.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess
from unit9_diamond_definition_fixture import build
from unit9_sheryl_gate_reward_fixture import build_code
from unit9_sheryl_choice_replay import rows,CORE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA
from unit9_sheryl_reward_connection_replay import lua

BASE='5ea14e0230ca677856e946a3948e9f0091f3bd1c'
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
BATTLE='be90b8227582318da075596e15c616469d9050c02f30484be484a5b6a070756d'
DIAMOND='597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def lorom(a):return ((a>>16)&0x7f)*0x8000+(a&0x7fff)
def compare(td,od,tr,orr,name,allowed=()):
 t=next(x for x in tr if x['tag']==name);o=next(x for x in orr if x['tag']==name)
 fields=('pc','a','x','y','p','d','db','sp')
 assert all(t[k]==o[k]for k in fields),(name,t,o)
 tb=(td/'final.ram').read_bytes();ob=(od/'final.ram').read_bytes();sp=int(t['sp'],16)
 diff=[i for i,(x,y)in enumerate(zip(tb,ob))if x!=y]
 assert all(0x1e00<=i<=sp or i in allowed for i in diff),(name,diff)
 assert tb[sp+1:0x2000]==ob[sp+1:0x2000]
 return dict(cpu_equal=True,live_stack_equal=True,other_wram_equal_except_explicit_context=True,
             differences=[dict(address=f'{0x7e+(i>>16):02X}:{i&65535:04X}',target=tb[i],original=ob[i],kind='transient_context'if i in allowed else'used_stack')for i in diff])
def main():
 ap=argparse.ArgumentParser()
 for n in ('poc','sfc','wsc','battle','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
 a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
 saved=json.loads((a.work/'report.json').read_text())if a.verify_only else None
 assert a.work.is_dir()if a.resume or a.verify_only else not a.work.exists()
 ids={k:dict(bytes=getattr(a,k).stat().st_size,sha256=digest(getattr(a,k)))for k in ('poc','sfc','wsc','battle','core','runner')}
 for k,h in [('poc',POC_SHA),('sfc',SFC),('wsc',WSC_SHA),('battle',BATTLE),('core',CORE)]:assert ids[k]['sha256']==h,k
 rom,manifest=build(a.poc.read_bytes(),a.wsc.read_bytes());rom2,m2=build(a.poc.read_bytes(),a.wsc.read_bytes())
 assert rom==rom2 and manifest==m2 and hashlib.sha256(rom).hexdigest()==DIAMOND
 if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
 rp=a.work/'diamond.sfc'
 if a.resume or a.verify_only:assert rp.read_bytes()==rom
 else:rp.write_bytes(rom)
 original=a.sfc.read_bytes();blocks={}
 for addr,n in [(0x028004,4),(0x1d8300,0xba),(0x1daef6,0x18)]:
  o=lorom(addr);assert rom[o:o+n]==original[o:o+n]
  blocks[f'{addr:06X}']=dict(bytes=n,sha256=hashlib.sha256(original[o:o+n]).hexdigest(),hex=original[o:o+n].hex(),unchanged=True)
 _,labels=build_code(org=0xBE00,callable_gate=True);storage=0x210000+labels['reward']
 def run(name,rompath,observer,cfg,env_name='RS1_UNIT9_ESCAPE_JOB'):
  d=a.work/name;cfg=dict(output=str(d),**cfg);obs=tool/observer;job='return '+lua(cfg)+'\n'
  expected=dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner']['sha256'],core_sha256=ids['core']['sha256'],rom_sha256=digest(rompath),job_sha256=hashlib.sha256(job.encode()).hexdigest(),state_sha256=digest(cfg['state']))
  if a.verify_only or a.resume and d.exists():
   assert (d/'job.lua').read_text()==job and json.loads((d/'execution.json').read_text())==expected,name
  else:
   d.mkdir();(d/'job.lua').write_text(job);(d/'home').mkdir()
   env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'))|{env_name:str(d/'job.lua')}
   p=subprocess.run([str(a.runner.resolve()),str(Path(rompath).resolve()),str(obs),'120'],env=env,capture_output=True,text=True,timeout=135)
   (d/'runner.log').write_text(p.stdout+p.stderr);(d/'execution.json').write_text(json.dumps(expected|dict(exit_code=p.returncode),indent=2)+'\n')
   assert p.returncode==0,(name,p.returncode)
  log=(d/'runner.log').read_text();assert not any(s in log for s in ('stack traceback','LuaException','Script failed','assertion failed','must be called')),(name,log[-1000:])
  rs=rows(d/'trace.tsv');r=json.loads((d/'result.json').read_text());print(name,'EXIT0',r,flush=True);return d,rs,r
 inputs=[[30,32,'right'],[90,92,'down'],[150,152,'a']]
 cfg=dict(state=str(a.battle.resolve()),storage=storage,frames=1100,shots=[60,140,180,300],inputs=inputs+[[n,n+2,'a']for n in range(210,1100,45)],stop_after_npc=True)
 full,fr,rr=run('escape',rp,'unit9_native_escape_probe.lua',cfg)
 assert rr['cleanup']==rr['qualification']==rr['field']==rr['npc']==rr['award']==1 and rr['store']==rr['reset']==0
 fb={x['tag']:x for x in fr};assert rr['frames']==fb['NPC']['frame']+30
 assert fb['RESTORED']['scope']=='5A05'and fb['RESTORED']['herostate']=='0000'and fb['RESTORED']['enemy']=='40000'
 assert fb['FRAME_60']['cursor']=='0041'and fb['FRAME_140']['cursor']=='0043'
 action=[x for x in fr if x['tag']=='WRITE_01373_7D'];assert action and action[0]['frame']==154 and action[0]['pc']=='00:E0E4'and action[0]['vm']=='1D:8377'
 fled=next(x for x in fr if x['tag']=='WRITE_1600D_08');assert fled['vm']=='1D:AF03'and fled['pc']=='00:E0E4'
 assert fb['CLEANUP']['herostate']=='0800'and fb['CLEANUP']['enemy']==fb['CLEANUP']['maxenemy']=='40000'
 assert fb['CLEANUP']['result']=='0100'and fb['FIELD']['scope']=='5A07'and fb['FIELD']['context']==bytes(16).hex().upper()
 assert fb['NPC']['scope']==fb['STOP']['scope']=='0000'and fb['STOP']['context']==bytes(16).hex().upper()
 assert fb['AWARD']['scope']=='5A07'and int(fb['AWARD_RETURN']['a'],16)&255==0
 setup=(full/'setup.ram').read_bytes();final=(full/'final.ram').read_bytes()
 assert setup[0x101d:0x109d]==final[0x101d:0x109d]and setup[0x45:0x63]==final[0x45:0x63]
 assert final[0x10f9]==13 and final[0x1ff00:0x1ff12]==bytes(18)and final[0x1ff41]==0 and final[0x129b]==final[0x1684]==0
 assert 0xe4 not in final[0x101d:0x109d:2]
 print('ACTUAL_ESCAPE_NONAWARD_PASS',flush=True)
 menu={};clean={}
 for variant,rpath in [('target',rp),('original',a.sfc)]:
  d,rs,r=run('menu_'+variant,rpath,'unit9_native_escape_probe.lua',dict(state=str(a.battle.resolve()),storage=storage,frames=300,shots=[60,140],inputs=inputs,stop_first_ai=True))
  assert r['frames']<300 and all(r[k]==0 for k in ('cleanup','qualification','award','store','field','npc','reset'))
  assert any(x['tag']=='WRITE_01373_7D'for x in rs)and rs[-1]['vm']=='1D:8451'
  menu[variant]=(d,rs,r)
  d,rs,r=run('cleanup_'+variant,rpath,'unit9_native_escape_probe.lua',dict(state=str(full/'cleanup_call.mss'),storage=storage,frames=300,shots=[],inputs=[[n,n+2,'a']for n in range(30,300,45)],stop_cleanup_return=True))
  assert r['frames']<300 and r['cleanup']==1 and r['qualification']==(1 if variant=='target'else 0)
  assert r['award']==r['store']==r['reset']==r['field']==r['npc']==0
  assert any(x['tag']=='CLEANUP_RETURN'and x['pc']=='02:8007'for x in rs)
  clean[variant]=(d,rs,r)
 comparisons={}
 td,tr,_=menu['target'];od,orr,_=menu['original'];comparisons['menu']=compare(td,od,tr,orr,'STOP')
 td,tr,_=clean['target'];od,orr,_=clean['original'];comparisons['cleanup']=compare(td,od,tr,orr,'CLEANUP_RETURN',set(range(0x1ff00,0x1ff12)))
 print('ORIGINAL_MENU_AND_CLEANUP_CONTROLS_PASS',flush=True)
 cancel,cr,rc=run('menu_cancel',rp,'unit9_native_escape_probe.lua',dict(state=str(a.battle.resolve()),storage=storage,frames=240,shots=[60,140],inputs=[[30,32,'right'],[90,92,'down'],[150,152,'b']]))
 assert all(rc[k]==0 for k in ('cleanup','qualification','award','store','field','npc','reset'))
 assert rc['frames']==240 and cr[-1]['scope']=='5A05'and not any(x['tag']=='WRITE_01373_7D'for x in cr)
 assert (cancel/'final.ram').read_bytes()[0x101d:0x109d]==setup[0x101d:0x109d]
 re,er,rre=run('fresh_cancel',rp,'unit9_native_load_reentry_probe.lua',dict(state=str(full/'final.mss'),stage=0,storage=storage),'RS1_UNIT9_NATIVE_LOAD_JOB')
 assert rre['result']=='FRESH_CONVERSATION_END'and rre['wrappers']==rre['branches']==rre['awards']==1 and rre['stores']==rre['battles']==0
 assert rre['flagbyte']==13 and rre['scope']=='0000'and rre['depth']==rre['mode']==0
 assert next(x for x in er if x['tag']=='NEW_WRAPPER')['scope']=='0000'
 assert any(x['tag']=='NEW_ROOT_22:BA'for x in er)
 assert int(next(x for x in er if x['tag']=='AWARD_RETURN')['a'],16)&255==0
 assert (re/'setup.ram').read_bytes()[0x101d:0x109d]==(re/'final.ram').read_bytes()[0x101d:0x109d]==final[0x101d:0x109d]
 legacy=[l.split('\t')for l in(full/'legacy.tsv').read_text().splitlines()]
 private={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p))for p in sorted(a.work.rglob('*'))if p.is_file()and'home'not in p.relative_to(a.work).parts and p.suffix!='.sfc'and p.name!='report.json'}
 report=dict(status='PASS bounded actual native escape non-award/lifetime; official normal-escape suppression NOT implemented',base_commit=BASE,inputs=ids,rom=dict(sha256=DIAMOND,bytes=len(rom),changes_for_this_task=0,additional_allocation=0,reproducible_builds=2),unchanged_native_blocks=blocks,
  full_escape=dict(runtime=rr,native_action_selection=action[0],native_escape_state_write=fled,native_cleanup=fb['CLEANUP'],native_cleanup_return=fb['CLEANUP_RETURN'],award_authorization=fb['AWARD'],award_return=fb['AWARD_RETURN'],field=fb['FIELD'],npc=fb['NPC'],final=fb['STOP'],inventory_equipment_progress_preserved=True,no_e4=True),
  original_comparisons=comparisons,controls={k:v[2]for k,v in menu.items()}|{'cleanup_'+k:v[2]for k,v in clean.items()},menu_cancel=rc,fresh_cancel=rre,
  legacy=dict(accesses=len(legacy),reads=sum(l[1]=='read'for l in legacy),writes=sum(l[1]=='write'for l in legacy),read_pcs=sorted(set(l[4]for l in legacy if l[1]=='read')),write_pcs=sorted(set(l[4]for l in legacy if l[1]=='write')),parent_payload_retained=True,final_ff41=0),
  verification=dict(runtime_processes=7,all_exits_zero=True),private_files=private,tools={p.name:digest(p)for p in sorted(tool.glob('unit9_native_escape*'))if p.is_file()},
  compatibility_gap='The current SFC historical fixture allows ordinary ID7D escape; confirmed WSC F7 normal-state path suppresses it. Non-award here does not establish official behavior parity.',
  limitations=['One recorded map02/one-member battle source; no HP/stats/RNG/result/action/progress/context write after restore. Native combat changes HP.','Original menu control stops before the deliberately patched enemy selector; this is not a full original-ROM Sheraha battle comparison.','Cleanup control restores unchanged 02:8004 JSR C001 call entry and stops at 02:8007 before overlay caller continuation. Context/used-stack differences are explicitly recorded.','Historical FF20..FF41 parent restoration remains used in this PoC; not approved Unit7 production RAM.','No WSC dynamic battle, special-state/bug/item escape exceptions, other interruptions, production conversion or Unit9 closure.'])
 if a.verify_only:assert saved==report,'Recorded report/payload identity mismatch'
 else:(a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report['status'],flush=True)
if __name__=='__main__':main()
