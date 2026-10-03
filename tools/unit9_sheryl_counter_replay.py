#!/usr/bin/env python3
"""Native map02 counter A entry, branches, original controls, victory/walk."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,os,subprocess
from unit9_sheryl_counter_fixture import build,original_control
from unit9_diamond_definition_fixture import build as predecessor
from unit9_sheryl_reward_connection_replay import lua,EQUIPMENT
from unit9_sheryl_choice_replay import rows,CORE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA
BASE='d6dd3c79e42237e67c6b0a5b523bf27072f28b0b'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser()
 for n in ('poc','wsc','sfc','state','sram','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
 a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
 saved=json.loads((a.work/'report.json').read_text())if a.verify_only else None
 ids={n:dict(bytes=getattr(a,n).stat().st_size,sha256=digest(getattr(a,n)))for n in ('poc','wsc','sfc','state','sram','core','runner')}
 assert ids['poc']['sha256']==POC_SHA and ids['wsc']['sha256']==WSC_SHA and ids['core']['sha256']==CORE
 assert ids['sfc']['sha256']=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
 rom,bm=build(a.poc.read_bytes(),a.wsc.read_bytes());rom2,bm2=build(a.poc.read_bytes(),a.wsc.read_bytes());assert rom==rom2 and bm==bm2
 old,_=predecessor(a.poc.read_bytes(),a.wsc.read_bytes());control=original_control(a.sfc.read_bytes())
 if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
 def persist(path,data):
  if a.verify_only or(a.resume and path.exists()):assert path.read_bytes()==data,str(path)
  else:path.write_bytes(data)
 paths={}
 for n,b in [('counter',rom),('predecessor',old),('original_counter',control)]:paths[n]=a.work/(n+'.sfc');persist(paths[n],b)
 sram=bytearray(a.sram.read_bytes());assert len(sram)==8192 and sram[0x80b:0x80d]==bytes.fromhex('4354')
 sram[0x80b:0x80d]=bytes.fromhex('4256');sram[0x9fc:0x9fe]=(sum(int.from_bytes(sram[i:i+2],'little')for i in range(0,0x9fc,2))&65535).to_bytes(2,'little')
 sr=a.work/'counter_position.sram';persist(sr,sram)
 position=dict(source='actual native-menu SAVE image, slot1 B8=0/B9=D',source_sha256=ids['sram']['sha256'],output_sha256=digest(sr),before='4354',after='4256',changed_offsets=[f'{i:04X}'for i,(x,y)in enumerate(zip(a.sram.read_bytes(),sram))if x!=y],method='one-time saved-position fixture/checksum; normal console-reset/title LOAD rebuilds field; no CPU or live position write in subsequent approach/battle/return/walk')
 executions={};results={};logs={}
 def run(name,cfg,rompath=paths['counter'],observer='unit9_native_approach_probe.lua',var='RS1_UNIT9_APPROACH_JOB'):
  d=a.work/name;cfg=dict(output=str(d),**cfg);obs=tool/observer;job='return '+lua(cfg)+'\n'
  identity=dict(exit_code=0,observer_sha256=digest(obs),rom_sha256=digest(rompath),core_sha256=ids['core']['sha256'],runner_sha256=ids['runner']['sha256'],state_sha256=digest(cfg['state']),job_sha256=hashlib.sha256(job.encode()).hexdigest())
  if a.verify_only or(a.resume and(d/'result.json').exists()):
   assert(d/'job.lua').read_text()==job;assert json.loads((d/'execution.json').read_text())==identity,name
  else:
   d.mkdir(exist_ok=True);(d/'home').mkdir(exist_ok=True);(d/'job.lua').write_text(job)
   env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'))|{var:str(d/'job.lua')}
   p=subprocess.run([str(a.runner.resolve()),str(rompath.resolve()),str(obs),'120'],env=env,capture_output=True,text=True,timeout=135)
   (d/'runner.log').write_text(p.stdout+p.stderr);(d/'execution.json').write_text(json.dumps(identity|dict(exit_code=p.returncode),indent=2)+'\n');assert p.returncode==0,(name,p.returncode)
  text=(d/'runner.log').read_text();assert not any(s in text for s in ('stack traceback','LuaException','Script failed','assertion failed','No such file','must be called')),(name,text[-1000:])
  res=json.loads((d/'result.json').read_text());rs=rows(d/'trace.tsv');executions[name]=identity;results[name]=res;logs[name]=rs
  print(name,res['result'],res['frames'],res.get('pos',''),flush=True);return d,rs,res
 storage=0x21BE56
 # Correct saved position is instantiated through real title LOAD in both ROMs.
 defs=[('load_target',paths['counter']),('load_original',a.sfc)]
 with ThreadPoolExecutor(max_workers=2)as pool:
  loaded=dict(pool.map(lambda c:(c[0],run(c[0],dict(state=str(a.state.resolve()),sram=str(sr),storage=storage),c[1],'unit9_native_load_probe.lua','RS1_UNIT9_NATIVE_LOAD_JOB')),defs))
 for n,(d,rs,r)in loaded.items():
  assert r['result']=='NATIVE_LOAD_FIELD_RETURN'and r['loads']==4 and r['scope']=='0000'
  b=(d/'final.ram').read_bytes();assert b[0x100b:0x100d]==bytes.fromhex('4256')and b[0x10f9]==13
 with ThreadPoolExecutor(max_workers=2)as pool:
  walked=dict(pool.map(lambda c:(c[0],run(c[0],dict(state=str(loaded[c[1]][0]/'final.mss'),storage=storage,frames=240,ignore_return=True,shots=[120],inputs=[[90,94,'down']]),c[2])),[('walk_target','load_target',paths['counter']),('walk_original','load_original',a.sfc)]))
 for n,(d,rs,r)in walked.items():assert r['pos']=='4257'and r['wrappers']==r['battles']==0
 assert(walked['walk_target'][0]/'final.png').read_bytes()==(walked['walk_original'][0]/'final.png').read_bytes()
 field=walked['walk_target'][0]/'final.mss'
 def cfg(dialogue,**extra):return dict(state=str(field),storage=storage,frames=500,shots=[50],inputs=[[30,32,'up']],counter_talk='a',dialogue=dialogue,capture_call=True,**extra)
 cases=[('accept',cfg('accept'),paths['counter']),('decline',cfg('decline'),paths['counter']),('idle',cfg('idle'),paths['counter']),('off_front',cfg('idle',talk_alignment='away'),paths['counter']),('direction_only',dict(state=str(field),storage=storage,frames=320,inputs=[[30,90,'up']],stop_input_on_talk=True,dialogue='idle'),paths['counter']),('predecessor_a',cfg('idle'),paths['predecessor'])]
 with ThreadPoolExecutor(max_workers=2)as pool:played=dict(pool.map(lambda c:(c[0],run(c[0],c[1],c[2])),cases))
 assert results['accept']['result']=='NATIVE_BATTLE_ENTRY'and results['accept']['battles']==1 and results['accept']['pos']=='4256'and results['accept']['scope']=='5A04'
 assert results['idle']['result']=='CHOICE_IDLE_WAIT'and results['idle']['scope']=='5A01'and results['idle']['battles']==0
 for n in ('off_front','direction_only','predecessor_a'):assert results[n]['battles']==results[n]['wrappers']==0 and results[n]['pos']=='4256'and results[n]['scope']=='0000'
 assert results['decline']['result']=='NPC_FIELD_RETURN'and results['decline']['battles']==results['decline']['stores']==0 and results['decline']['scope']=='0000'
 for n in ('decline','idle','off_front','direction_only','predecessor_a'):
  d=played[n][0];b=(d/'setup.ram').read_bytes();f=(d/'final.ram').read_bytes();assert b[0x101d:0x109d]==f[0x101d:0x109d]and b[0x10f9]==f[0x10f9]==13
 assert {x['sherylxy']for x in logs['direction_only']if x['tag']=='SHERYL_POSITION'}>={'4254','4354'}
 # Original scripts with the identical counter lookup, excluding target event wrapper.
 inv=list((walked['walk_target'][0]/'final.ram').read_bytes()[0x101d:0x109d]);i=next(i for i in range(62)if inv[i*2]==0xe9);inv[i*2:i*2+2]=[255,0]
 controls=[]
 for variant,rp in [('target',paths['counter']),('original',paths['original_counter'])]:
  controls.append(('missing_'+variant,cfg('accept',inventory=inv,dialogue_all=True),rp))
  controls.append(('hawk_'+variant,dict(state=str(field),storage=storage,frames=600,inputs=[[30,32,'up'],[70,72,'right']],dialogue='accept',dialogue_all=True,capture_call=True),rp))
 with ThreadPoolExecutor(max_workers=2)as pool:paired=dict(pool.map(lambda c:(c[0],run(c[0],c[1],c[2])),controls))
 comparisons={}
 for key in ('missing','hawk'):
  td,tr,tres=paired[key+'_target'];od,orr,ores=paired[key+'_original']
  assert tres['battles']==ores['battles']==0
  t=next(x for x in tr if x['tag']=='NATIVE_DIALOGUE');o=next(x for x in orr if x['tag']=='NATIVE_DIALOGUE')
  assert all(t[k]==o[k]for k in ('pc','a','x','y','p','d','db','sp')),(key,t,o)
  tb=(td/'native_dialogue.ram').read_bytes();ob=(od/'native_dialogue.ram').read_bytes();sp=int(t['sp'],16);diff=[i for i,(x,y)in enumerate(zip(tb,ob))if x!=y]
  assert all(0x1e00<=i<=sp for i in diff),(key,diff)
  assert tb[sp+1:0x2000]==ob[sp+1:0x2000]
  comparisons[key]=dict(native_entry_cpu_equal=True,live_stack_equal=True,other_wram_equal=True,used_stack_differences=[dict(address=f'7E:{i:04X}',target=tb[i],original=ob[i])for i in diff])
 # Current50/max40000 is the approved combat fixture; no HP0/result/B8/E4 seed.
 arm=0x21B600+rom[0x10B600:0x10B640].index(bytes.fromhex('2200C021'))+4
 prep,_,pres=run('victory_prepare',dict(state=str(played['accept'][0]/'final.mss'),mode='prepare',frames=180,equipment=EQUIPMENT,arm_return=arm),observer='unit9_sheryl_reward_connection_probe.lua',var='RS1_UNIT9_REWARD_JOB')
 assert pres['result']=='PREPARED_BATTLE'
 win,wr,wres=run('victory_field',dict(state=str(prep/'final.mss'),mode='victory',setup=True,frames=1800,arm_return=arm),observer='unit9_sheryl_reward_connection_probe.lua',var='RS1_UNIT9_REWARD_JOB')
 assert wres['result']=='FIELD_RETURN'and wres['awards']==1 and wres['flagbyte']==29 and wres['scope']=='0000'
 wb=(win/'final.ram').read_bytes();assert wb[0x100b:0x100d]==bytes.fromhex('4256')and wb[0x1ff00:0x1ff12]==bytes(18)
 assert sum(wb[0x101d+i*2]==0xe4 and wb[0x101e+i*2]==1 for i in range(62))==1
 mw,mr,mres=run('victory_walk',dict(state=str(win/'final.mss'),storage=storage,frames=180,ignore_return=True,shots=[120],inputs=[[90,94,'down']]))
 assert mres['pos']=='4257'and mres['flagbyte']==29 and mres['scope']=='0000'and mres['battles']==mres['stores']==0
 rv,rr,rres=run('victory_revisit',dict(state=str(mw/'final.mss'),storage=storage,frames=500,inputs=[[30,32,'up']],counter_talk='a',dialogue='accept',capture_call=True))
 assert rres['result']=='NPC_FIELD_RETURN'and rres['pos']=='4256'and rres['flagbyte']==29 and rres['stores']==rres['battles']==0
 assert any(x['tag']=='ROOT_22:BC'for x in rr)
 private={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p))for p in sorted(a.work.rglob('*'))if p.is_file()and'home'not in p.relative_to(a.work).parts and p.suffix!='.sfc'and p.name!='report.json'}
 tool_names=['unit9_sheryl_counter_replay.py','unit9_sheryl_counter_fixture.py','unit9_native_approach_probe.lua','unit9_native_load_probe.lua','unit9_sheryl_reward_connection_probe.lua']
 report=dict(status='BOUNDED_MAP02_COUNTER_A_VICTORY_RETURN_WALK_PASS',base_commit=BASE,inputs=ids,build=bm,position_fixture=position,executions=executions,results=results,comparisons=comparisons,tools={n:digest(tool/n)for n in tool_names},diagnostics={n:(a.work/n/'runner.log').read_text().count('Uninitialized memory read')for n in executions},private_files=private,limits=['One-member/map02 counter example, hero42:56 and moving Sheryl row54. MapAA/other pubs/party breadth remain unverified.','Starting position is a one-time saved-fixture adjustment followed by native title LOAD; not an all-story/all-world route.','Victory is nonzero current50/max40000 seeded combat, not natural40000 HP depletion/balance.','Historical parent-context PoC retained; not final Unit7 RAM/hook placement or Unit9 overall completion.','User-adopted ordinary escape is retained. No WSC F7 suppression or further escape-specification research.'])
 if a.verify_only:assert report==saved;print('VERIFY_ONLY_COMPLETE_REPORT_AND_PAYLOAD_PASS',flush=True)
 else:(a.work/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(report['status'],flush=True)
if __name__=='__main__':main()
