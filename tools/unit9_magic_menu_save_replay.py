#!/usr/bin/env python3
"""Unit9 bounded Magic stage2/3 native menu SAVE / reset / title LOAD.

No ROM, state-field, PC, VM, progress, inventory, SRAM or result injection.
The accepted_field source is NOT quiescent: its original 02D0 NPC request
is closed by normal dialogue input before the stage2 persistence comparison.
The separate stage3 source retains its documented artificial boat-test lineage.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
BASE='8bc8472e01ea08d03080cac01747c3a9b5d6cd56'
PINS={
 'target':'2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7',
 'sfc':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
 'source2':'fd5d1ddb48b13f96486ab589bd879c0263011fcfd60bfc270a6a148013791638',
 'source3':'32225d10a182429006be63ac849ed53b3e52b81afade01360148acc05e6b2951',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
OBSERVER_SHA='d2cc9638bbd8abdce9a8e995a509ec5b6221ed15bb2ed8ee00f6f2036a407bf8'
MENU=[[30,32,'y'],[180,182,'right'],[240,242,'a']]
SAVE=MENU+[[420,422,'a'],[480,482,'a'],[540,542,'a'],[600,602,'b'],[660,662,'b']]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def lua(v):
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return 'true'if v else'false'
 if isinstance(v,list):return '{'+','.join(lua(x)for x in v)+'}'
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
 return str(v)
def rows(p):
 out=[]
 for line in p.read_text().splitlines():
  x=line.split('\t');out.append(dict(frame=int(x[0]),tag=x[1],**dict(z.split('=',1)for z in x[2:])))
 return out
def slots(b):
 out=[]
 for i in range(3):
  s=b[i*0xa00:(i+1)*0xa00];calc=sum(int.from_bytes(s[j:j+2],'little')for j in range(0,0x9fc,2))&65535
  out.append(dict(slot=i+1,calculated=calc,stored=int.from_bytes(s[0x9fc:0x9fe],'little'),terminator=s[0x9fe:].hex().upper(),valid=calc==int.from_bytes(s[0x9fc:0x9fe],'little')and s[0x9fe:]==b'\xcd\xcd'))
 return out
def summary(r):
 return dict(B8=r[0x10f9]>>4,B9=r[0x10f9]&15,AD=r[0x10f3]&15,BF=r[0x10fc]&15,map=int.from_bytes(r[0x15e0:0x15e2],'little')&0xfff,position=r[0x100b:0x100d].hex().upper(),party_count=r[0x119d],bag62=r[0x101d:0x1099].hex(),reserved4=r[0x1099:0x109d].hex(),equipment=[r[0x45+0x80*i:0x63+0x80*i].hex()for i in range(r[0x119d])],vehicle_records=r[0x100d:0x101d].hex(),runtime_vehicle_positions=r[0x1127:0x112f].hex(),runtime_vehicle_flags=r[0x1165:0x1169].hex(),request180A=r[0x180a:0x180c].hex(),request18F0=r[0x18f0:0x18f2].hex(),request18F6=r[0x18f6],request18F7=r[0x18f7],scope=r[0x1ff10:0x1ff12].hex(),depth=r[0x129b],mode=r[0x1684])
def preserved(s,f,stage):
 ss,fs=summary(s),summary(f)
 for k in ['B8','B9','AD','BF','map','position','party_count','bag62','reserved4','equipment','vehicle_records']:
  assert ss[k]==fs[k],(k,ss[k],fs[k])
 assert fs['B8']==stage and fs['B9']==13 and fs['AD']==(0 if stage==2 else 8)and fs['BF']==0
 return fs

def observer_variant(base,kind):
 if kind=='base':return base
 s=base.replace("local phase='restore';", "local npc_return_frame=nil;local phase='restore';")
 s=s.replace("local function later(fn)","emu.addMemoryCallback(function() if phase=='run' then npc_return_frame=frame;log('NPC_RETURN') end end,emu.callbackType.exec,0x01c0da,0x01c0da,emu.cpuType.snes,emu.memType.snesMemory)\nlocal function later(fn)")
 s=s.replace("for _,p in ipairs(cfg.inputs or {})do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end", "if not npc_return_frame then inp.b=frame>=30 and frame%60<2 end")
 s=s.replace("local done=frame>=cfg.frames or completed and frame-completed>=95", "local done=frame>=cfg.frames or npc_return_frame and frame-npc_return_frame>=60")
 if kind.startswith('choice'):
  s=s.replace("if not npc_return_frame then inp.b=frame>=30 and frame%60<2 end", "if not npc_return_frame then inp.down=frame>=30 and frame<32;inp.a=frame>=90 and frame<92;inp.b=frame>=150 and frame%60>=30 and frame%60<32 end")
 if kind.endswith('writes'):
  s+="\nfor _,addr in ipairs({0x1133,0x1134,0x116b,0x119e}) do emu.addMemoryCallback(function(a,v) if phase=='run' then log(string.format('NORM_WRITE_%04X_%02X',a,v)) end end,emu.callbackType.write,addr,addr,emu.cpuType.snes,emu.memType.snesWorkRam) end\n"
 return s

def main():
 ap=argparse.ArgumentParser()
 for k in [*PINS,'work']:ap.add_argument('--'+k,type=Path,required=True)
 ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true');a=ap.parse_args()
 for k in [*PINS,'work']:setattr(a,k,getattr(a,k).resolve())
 assert all(sha(getattr(a,k))==v for k,v in PINS.items()),'input identity'
 a.work.mkdir(parents=True,exist_ok=True);tool=Path(__file__).resolve().parent
 base=(tool/'unit9_native_menu_save_probe.lua').read_text()
 # Recorded execution copy has one additional trailing LF, no semantic changes.
 if bsha(base.encode())=='eca3f57c6c5fb66693c6a42b331d749a1eb2c0ec507f21822e73b7e7a790df14':base+='\n'
 assert bsha(base.encode())==OBSERVER_SHA
 assert 'emu.write('not in base and 'emu.setState('not in base
 original=a.sfc.read_bytes();target=a.target.read_bytes()
 assert target[0x652:0x797]==original[0x652:0x797]
 assert target[0x797:0x79c]==bytes.fromhex('5C008620EA')and original[0x797:0x79c]==bytes.fromhex('C220290300')
 assert target[0x79c:0x879]==original[0x79c:0x879]
 identities={k:dict(bytes=getattr(a,k).stat().st_size,sha256=sha(getattr(a,k)))for k in PINS}
 done={};specs={}
 def run(name,state,data,original=False,kind='base',storage=0x21be56):
  d=a.work/name;rp=a.sfc if original else a.target;obsdata=observer_variant(base,kind);cfg=dict(output=str(d),state=str(state),storage=storage,**data);job='return '+lua(cfg)+'\n'
  specs[name]=dict(state_sha256=sha(state),rom_sha256=sha(rp),observer_kind=kind,observer_sha256=bsha(obsdata.encode()),config=data,storage=storage)
  if a.verify_only or a.resume and(d/'identity.json').exists():
   assert(d/'job.lua').read_text()==job,name
   ident=json.loads((d/'identity.json').read_text());assert ident['exit_code']==0,name
   # Historical local paths are identities, not a presumed complete clone.
   for p,h in ident['inputs'].items():assert sha(p)==h,(name,p)
   expected=[sha(rp),bsha(obsdata.encode()),bsha(job.encode()),sha(state),identities['core']['sha256'],identities['runner']['sha256']]
   assert sorted(ident['inputs'].values())==sorted(expected),(name,ident,expected)
  else:
   assert not d.exists(),name;d.mkdir();(d/'home').mkdir();obs=d/'observer.lua';obs.write_text(obsdata);jp=d/'job.lua';jp.write_text(job)
   ident=dict(inputs={str(p):sha(p)for p in [rp,obs,jp,state,a.core,a.runner]})
   env=os.environ|dict(RS1_MESEN_HOME=str(d/'home'),LD_LIBRARY_PATH=str(a.core.parent),RS1_UNIT9_MENU_SAVE_JOB=str(jp))
   p=subprocess.run([str(a.runner),str(rp),str(obs),'180'],env=env,capture_output=True,text=True,timeout=195)
   (d/'runner.log').write_text(p.stdout+p.stderr);ident['exit_code']=p.returncode;(d/'identity.json').write_text(json.dumps(ident,indent=2)+'\n');assert p.returncode==0,(name,p.returncode)
  log=(d/'runner.log').read_text();assert not any(x in log for x in ['stack traceback','LuaException','Script failed','assertion failed','must be called'])
  result=json.loads((d/'result.json').read_text());rs=rows(d/'trace.tsv');done[name]=(d,result,rs);print(name,'EXIT0',flush=True);return d
 # Recorded discovery/normalization. The first preflights used an obsolete unused
 # Sheryl store address; they cannot establish grant absence. Main cases use BE56.
 p2=run('preflight_stage2',a.source2,dict(frames=75,shots=[20,60],inputs=[[30,32,'y']]),storage=0x21be46)
 p3=run('preflight_stage3',a.source3,dict(frames=75,shots=[20,60],inputs=[[30,32,'y']]),storage=0x21be46)
 c2=run('stage2_close_settle',p2/'final.mss',dict(frames=300,shots=[60,120,180,240],inputs=[[30,32,'b'],[90,92,'b'],[210,212,'y']]))
 run('stage3_menu_settle',p3/'final.mss',dict(frames=150,shots=[60,100],inputs=[]))
 menu2=run('stage2_native_dialogue_close',c2/'final.mss',dict(frames=960,shots=[150,300,450,600,750,900]),kind='settle')
 run('stage3_file_preflight',a.source3,dict(frames=350,shots=[160,230,340],inputs=MENU))
 field2=run('stage2_close_known_choice',menu2/'final.mss',dict(frames=420,shots=[60,140,220,300]),kind='choice')
 run('stage2_close_choice_original',menu2/'final.mss',dict(frames=420,shots=[60,140,220,300]),original=True,kind='choice')
 run('stage2_dialogue_original_writes',c2/'final.mss',dict(frames=960,shots=[150,300,450,600,750,900]),original=True,kind='settle_writes')
 run('stage2_choice_original_writes',menu2/'final.mss',dict(frames=420,shots=[60,140,220,300]),original=True,kind='choice_writes')
 run('stage2_menu_preflight',field2/'final.mss',dict(frames=180,shots=[20,160],inputs=[[30,32,'y']]))
 sources={2:field2/'final.mss',3:a.source3}
 cases=[(stage,variant)for stage in [2,3]for variant in ['target','original']]
 def save(c):
  s,v=c;return run(f'stage{s}_slot1_{v}',sources[s],dict(frames=1550,reset_frame=750,slot=0,shots=[160,350,460,590,710],inputs=SAVE),original=v=='original')
 with ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(save,cases))
 for s in [2,3]:
  run(f'stage{s}_file_cancel',sources[s],dict(frames=740,shots=[350,460,710],inputs=MENU+[[420,422,'b'],[480,482,'b']]))
  run(f'stage{s}_confirm_no',sources[s],dict(frames=740,shots=[350,460,590,710],inputs=MENU+[[420,422,'a'],[480,482,'down'],[540,542,'a'],[600,602,'b'],[660,662,'b']]))
  run(f'stage{s}_postload_reopen',a.work/f'stage{s}_slot1_target/final.mss',dict(frames=280,shots=[160,270],inputs=[[30,32,'y'],[210,212,'b']]))
 run('stage2_postload_settled_reopen',a.work/'stage2_slot1_target/final.mss',dict(frames=440,shots=[120,280,420],inputs=[[150,152,'y'],[360,362,'b']]))
 # Strict persistence checks, including actual chosen-slot load, not previews.
 checks={};pairs={};cancels={};postloads={}
 for stage,variant in cases:
  name=f'stage{stage}_slot1_{variant}';d,res,rs=done[name];sb=(d/'setup.ram').read_bytes();fb=(d/'final.ram').read_bytes();er=(d/'save_1_entry.ram').read_bytes();lr=(d/'load_10_return.ram').read_bytes()
  before=(d/'setup.sram').read_bytes();saved=(d/'save_1_return.sram').read_bytes();finalsr=(d/'final.sram').read_bytes();assert len(saved)==8192
  assert [x['slot']for x in slots(before)if x['valid']]==[1]
  assert res==dict(frames=1302,saves=1,save_returns=1,loads=10,title_loads=4,reset_requested=True,awards=0,stores=0,flagbyte=stage*16+13,scope='0000',depth=0,mode=0)
  ps=preserved(sb,fb,stage);assert fb[0x1ff00:0x1ff42]==bytes(66)
  sr=slots(saved)[0];assert sr['valid']and sr['terminator']=='CDCD'
  assert saved[0x800:0x9fc]==er[0x1000:0x11fc]==lr[0x1000:0x11fc]
  assert saved[0x81d:0x89d]==sb[0x101d:0x109d]
  assert saved[0x8f9]==stage*16+13 and saved[0x8f3]&15==ps['AD']and saved[0x8fc]&15==0
  assert saved==finalsr and saved==(d/'load_10_return.sram').read_bytes()
  assert before[0xa00:0x1e00]==saved[0xa00:0x1e00]
  dif=[i for i in range(8192)if before[i]!=saved[i]];assert all(i<0xa00 or 0x1e00<=i<0x1e02 for i in dif)
  saveentry=next(x for x in rs if x['tag']=='SAVE_ENTRY');loads=[x for x in rs if x['tag']=='LOAD_ENTRY'];actual=next(x for x in rs if x['tag']=='LOAD_10_RETURN')
  assert int(saveentry['a'],16)&255==0 and int(loads[-1]['a'],16)&255==0 and int(actual['a'],16)&255==255
  reset=next(x for x in rs if x['tag']=='CONSOLE_RESET_REQUEST')['frame'];save_ret=next(x for x in rs if x['tag']=='SAVE_1_RETURN')['frame'];assert save_ret<reset<loads[-1]['frame']
  writes=[x.split('\t')for x in(d/'sram_writes.tsv').read_text().splitlines()];assert writes and all(int(x[0])<reset for x in writes)
  assert all(int(x[1],16)<0x700a00 or 0x701e00<=int(x[1],16)<0x701e02 for x in writes)
  assert set(x[3]for x in writes)=={'00:865B','00:8675','00:868D','00:8697','00:86A8','00:86C2','00:86D3','00:86EF','00:86F8','00:86FF','00:8728','00:872F','00:8736'}
  checks[name]=dict(result=res,initial_slots=slots(before),saved_slot=sr,final=ps,complete_persistent_block_1000_11FC_serialized=True,saved_sram_retained=True,unselected_slots_unchanged=True,sram_writes=len(writes),sram_changed_addresses=[f'{i:04X}'for i in dif],save_entry=saveentry,actual_load_entry=loads[-1],actual_load_return=actual)
 for stage in [2,3]:
  td,_,tr=done[f'stage{stage}_slot1_target'];od,_,orr=done[f'stage{stage}_slot1_original'];paired={}
  for tag in ['SAVE_1_RETURN']+[f'LOAD_{n}_RETURN'for n in range(1,11)]:
   t=next(x for x in tr if x['tag']==tag);o=next(x for x in orr if x['tag']==tag)
   assert all(t[k]==o[k]for k in ['pc','a','x','y','p','d','db','sp']),(stage,tag,t,o)
   tb=(td/(tag.lower()+'.ram')).read_bytes();ob=(od/(tag.lower()+'.ram')).read_bytes();sp=int(t['sp'],16);ds=[i for i in range(0x20000)if tb[i]!=ob[i]]
   assert all(0x1e00<=i<=sp for i in ds),(stage,tag,ds)
   assert tb[sp+1:0x2000]==ob[sp+1:0x2000]
   assert(td/(tag.lower()+'.sram')).read_bytes()==(od/(tag.lower()+'.sram')).read_bytes()
   paired[tag]=dict(cpu_equal=True,live_stack_equal=True,other_wram_equal=True,sram_equal=True,used_stack_differences=[dict(address=f'7E:{i:04X}',target=tb[i],original=ob[i])for i in ds])
  pairs[f'stage{stage}']=paired
  for kind,nloads in [('file_cancel',3),('confirm_no',6)]:
   name=f'stage{stage}_{kind}';d,res,rs=done[name]
   assert res['saves']==res['save_returns']==res['title_loads']==res['awards']==res['stores']==0 and not res['reset_requested']and res['loads']==nloads
   assert res['flagbyte']==stage*16+13 and res['scope']=='0000'and res['depth']==res['mode']==0
   assert not(d/'sram_writes.tsv').read_text()and(d/'setup.sram').read_bytes()==(d/'final.sram').read_bytes()
   preserved((d/'setup.ram').read_bytes(),(d/'final.ram').read_bytes(),stage)
   cancels[name]=dict(result=res,no_save_no_sram_write=True)
  name='stage2_postload_settled_reopen'if stage==2 else'stage3_postload_reopen';d,res,rs=done[name];mid=(d/('frame_280.ram'if stage==2 else'frame_160.ram')).read_bytes();fin=(d/'final.ram').read_bytes()
  assert mid[0x1684]==1 and mid[0x129b]==1 and fin[0x1684]==fin[0x129b]==0
  assert res['saves']==res['loads']==res['awards']==res['stores']==0
  preserved((d/'setup.ram').read_bytes(),fin,stage);assert not(d/'sram_writes.tsv').read_text()
  assert(d/'setup.sram').read_bytes()==(d/'final.sram').read_bytes();postloads[name]=dict(result=res,native_Y_menu_and_B_close=True,inventory_progress_equipment_unchanged=True,early_Y_at30_was_ignored=(stage==2))
 # Source normalization is original dialogue with explicit observed side effects.
 initial=(p2/'setup.ram').read_bytes();normal=(field2/'final.ram').read_bytes();beforechoice=(menu2/'final.ram').read_bytes()
 assert initial[0x180a:0x180c]==bytes.fromhex('0400')and initial[0x18f0:0x18f2]==bytes.fromhex('D002')and initial[0x18f6:0x18f8]==bytes.fromhex('C103')
 preserved(initial,normal,2);assert normal[0x180a:0x180c]==bytes(2)and normal[0x18f6:0x18f8]==bytes(2)
 assert any(x['tag']=='NPC_RETURN'and x['frame']==210 for x in done['stage2_close_known_choice'][2])
 effects=[dict(address=f'7E:{i:04X}',before=initial[i],after=normal[i])for i in range(0x1000,0x11fc)if initial[i]!=normal[i]]
 assert [x['address']for x in effects]==['7E:1133','7E:1134','7E:116B','7E:119E']
 for targetname,originalname in [('stage2_native_dialogue_close','stage2_dialogue_original_writes'),('stage2_close_known_choice','stage2_close_choice_original'),('stage2_close_known_choice','stage2_choice_original_writes')]:
  t=(a.work/targetname/'final.ram').read_bytes();o=(a.work/originalname/'final.ram').read_bytes();assert t[0x1000:0x11fc]==o[0x1000:0x11fc],(targetname,originalname)
 writerrows=[r for name in ['stage2_dialogue_original_writes','stage2_choice_original_writes']for r in done[name][2]if r['tag'].startswith('NORM_WRITE_')]
 for n in ['preflight_stage2','stage2_close_settle','stage2_native_dialogue_close','stage2_close_known_choice','stage2_close_choice_original','stage2_dialogue_original_writes','stage2_choice_original_writes']:
  d,_,_=done[n];assert not(d/'sram_writes.tsv').read_text();assert(d/'setup.sram').read_bytes()==(d/'final.sram').read_bytes()
 normalization=dict(initial=summary(initial),final=summary(normal),normal_state_sha256=sha(field2/'final.mss'),effects=effects,original_SFC_persistent_effects_match=True,original_writer_observations=writerrows,stale_request_reason='Initial clear pixels/scope0/depth0/mode0 did not imply quiescence; original event02D0 request was pending.',choice='Normal Down then A selects second original mage option; native NPC_RETURN210 then60frames idle.',inventory_and_progress_unchanged=True,not_a_continuous_storyline_to_stage3=True)
 diagnostics={name:(d/'runner.log').read_text().count('Uninitialized memory read')for name,(d,_,_)in sorted(done.items())}
 private={}
 for name,(d,_,_)in sorted(done.items()):
  for p in sorted(d.iterdir()):
   if p.is_file():private[str(p.relative_to(a.work))]=dict(bytes=p.stat().st_size,sha256=sha(p))
 report=dict(status='BOUNDED_MAGIC_MENU_SAVE_LOAD_PASS',base_commit=BASE,identities=identities,tools=dict(replay_sha256=sha(Path(__file__)),native_observer_sha256=bsha(base.encode()),upstream_observer_git_blob='bba9c7b2f85fdccdb979e3dfab7f975eb5d70bd2',upstream_observer_sha256='eca3f57c6c5fb66693c6a42b331d749a1eb2c0ec507f21822e73b7e7a790df14',execution_copy_delta='one extra trailing LF only'),rom=dict(bytes=len(target),sha256=PINS['target'],changed_bytes=0,additional_allocation=0,native_save_code_unchanged=True,existing_load_entry_hook='00:8797 JML20:8600 + NOP, five existing bytes; rest through00:8878 unchanged'),normalization=normalization,cases=checks,comparisons=pairs,cancel_controls=cancels,postload_checks=postloads,diagnostics=diagnostics,execution_count=len(done),execution_specs=specs,private_files=private,limits=['Two declared one-member source states; slot1 at stages2/3 only.','Stage2 source is actual accepted_field from4164eb; normalize pending original02D0 with ordinary dialogue, retaining its original effects.','Stage3 source has native return but began with artificialB8=2 and53filler inventory; no accepted_field-to-return story proof.','No-extra-Magic-award claim is bounded to demonstrated complete inventory/progress equality; old observer counters cover Sheryl helpers only, not21:E473 Magic grant-start.','Target/original diagnostics remain; counts are disclosed and are not a diagnosis or clean full regression.','Historical PoC RAM and existing LOAD hook remain; no production conversion, corrupt/failed LOAD, power-cut SAVE or interruption proof.'])
 rp=a.work/'report.json'
 if a.verify_only:assert json.loads(rp.read_text())==report;print('VERIFY_ONLY_COMPLETE_REPORT_AND_PAYLOAD_PASS')
 else:rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(report['status'],len(done),'processes')
if __name__=='__main__':main()
