#!/usr/bin/env python3
"""Native mapAA pub approach/counter A, original controls, victory/return/walk."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,os,subprocess
from unit9_sheryl_mapaa_fixture import build,original_control
from unit9_sheryl_counter_fixture import build as predecessor
from unit9_sheryl_reward_connection_replay import lua,EQUIPMENT
from unit9_sheryl_choice_replay import rows,CORE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA
BASE='65a1347c344c41091a22a7fc5053a98a08b245e9'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
PATH_INPUTS=[[30,32,'up'],[70,72,'up'],[110,112,'up'],[150,152,'right'],[190,192,'right'],[230,232,'right'],[270,272,'right'],[310,312,'down']]
def main():
 ap=argparse.ArgumentParser()
 for n in ('poc','wsc','sfc','state','map02-walk','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
 a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
 saved=json.loads((a.work/'report.json').read_text())if a.verify_only else None
 ids={n:dict(bytes=getattr(a,n).stat().st_size,sha256=digest(getattr(a,n)))for n in ('poc','wsc','sfc','state','map02_walk','core','runner')}
 for n,h in [('poc',POC_SHA),('wsc',WSC_SHA),('core',CORE),('sfc','c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b')]:assert ids[n]['sha256']==h,n
 sfc=a.sfc.read_bytes();assert sfc[0xcef34:0xcef38]==bytes.fromhex('AA105E08')
 rom,bm=build(a.poc.read_bytes(),a.wsc.read_bytes());rom2,bm2=build(a.poc.read_bytes(),a.wsc.read_bytes());assert rom==rom2 and bm==bm2
 old,_=predecessor(a.poc.read_bytes(),a.wsc.read_bytes());control=original_control(sfc)
 if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
 paths={}
 for n,b in [('mapaa',rom),('predecessor',old),('original_counter',control)]:
  paths[n]=a.work/(n+'.sfc')
  if a.verify_only or(a.resume and paths[n].exists()):assert paths[n].read_bytes()==b
  else:paths[n].write_bytes(b)
 executions={};results={};logs={};storage=0x21BE56
 def run(name,cfg,rp=paths['mapaa'],observer='unit9_native_pub_probe.lua',var='RS1_UNIT9_APPROACH_JOB'):
  d=a.work/name;cfg=dict(output=str(d),**cfg);obs=tool/observer;job='return '+lua(cfg)+'\n'
  identity=dict(exit_code=0,observer_sha256=digest(obs),rom_sha256=digest(rp),core_sha256=ids['core']['sha256'],runner_sha256=ids['runner']['sha256'],state_sha256=digest(cfg['state']),job_sha256=hashlib.sha256(job.encode()).hexdigest())
  if a.verify_only or(a.resume and(d/'result.json').exists()):
   assert(d/'job.lua').read_text()==job;assert json.loads((d/'execution.json').read_text())==identity,name
  else:
   d.mkdir(exist_ok=True);(d/'home').mkdir(exist_ok=True);(d/'job.lua').write_text(job)
   env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'))|{var:str(d/'job.lua')}
   p=subprocess.run([str(a.runner.resolve()),str(rp.resolve()),str(obs),'120'],env=env,capture_output=True,text=True,timeout=135)
   (d/'runner.log').write_text(p.stdout+p.stderr);(d/'execution.json').write_text(json.dumps(identity|dict(exit_code=p.returncode),indent=2)+'\n');assert p.returncode==0,(name,p.returncode)
  text=(d/'runner.log').read_text();assert not any(s in text for s in ('stack traceback','LuaException','Script failed','assertion failed','No such file','must be called')),(name,text[-1000:])
  res=json.loads((d/'result.json').read_text());rs=rows(d/'trace.tsv');executions[name]=identity;results[name]=res;logs[name]=rs
  print(name,res['result'],res['frames'],res.get('pos',''),flush=True);return d,rs,res
 def parallel(cases):
  with ThreadPoolExecutor(max_workers=2)as pool:return dict(pool.map(lambda c:(c[0],run(c[0],c[1],c[2])),cases))
 warped=parallel([(n,dict(state=str(a.state.resolve()),storage=storage,frames=180,native_warp=0x6CD,ignore_return=True),rp)for n,rp in [('warp_target',paths['mapaa']),('warp_original',a.sfc)]])
 for n,(d,rs,r)in warped.items():
  b=(d/'final.ram').read_bytes();assert r['pos']=='5E08'and b[0x15e0:0x15e2]==bytes.fromhex('AA10')and b[0x187c]==25
  assert b[0x145d+24]==0x48 and b[0x147c+48:0x147e+48]==bytes.fromhex('FF00')and b[0x1165+24]&0x40==0
 assert(warped['warp_target'][0]/'final.png').read_bytes()==(warped['warp_original'][0]/'final.png').read_bytes()
 approached=parallel([(n,dict(state=str(warped[src][0]/'final.mss'),storage=storage,frames=400,inputs=PATH_INPUTS,ignore_return=True,shots=[290]),rp)for n,src,rp in [('approach_target','warp_target',paths['mapaa']),('approach_original','warp_original',a.sfc)]])
 for n,(d,rs,r)in approached.items():
  assert r['pos']=='6205'and r['wrappers']==r['battles']==0
  b=(d/'final.ram').read_bytes();assert b[0x11a0]&0x30==0
  assert [x['pos']for x in rs if x['tag']=='POSITION']==['5E08','5E07','5E06','5E05','5F05','6005','6105','6205']
 assert(approached['approach_target'][0]/'final.png').read_bytes()==(approached['approach_original'][0]/'final.png').read_bytes()
 field=approached['approach_target'][0]/'final.mss'
 def cfg(dialogue,**extra):return dict(state=str(field),storage=storage,frames=700,counter_talk='a',counter_facing='down',dialogue=dialogue,capture_call=True,**extra)
 cases=[('accept',cfg('accept'),paths['mapaa']),('decline',cfg('decline'),paths['mapaa']),('idle',cfg('idle'),paths['mapaa']),('off_front',cfg('idle',talk_alignment='away'),paths['mapaa']),('direction_only',dict(state=str(field),storage=storage,frames=320,inputs=[[30,90,'down']],ignore_return=True),paths['mapaa']),('predecessor_a',cfg('idle'),paths['predecessor']),('original_a',cfg('idle'),a.sfc)]
 played=parallel(cases)
 assert results['accept']['result']=='NATIVE_BATTLE_ENTRY'and results['accept']['battles']==1 and results['accept']['pos']=='6205'and results['accept']['scope']=='5A04'
 assert results['idle']['result']=='CHOICE_IDLE_WAIT'and results['idle']['scope']=='5A01'and results['idle']['battles']==0
 for n in ('off_front','direction_only','predecessor_a','original_a'):assert results[n]['battles']==results[n]['wrappers']==0 and results[n]['pos']=='6205'and results[n]['scope']=='0000'
 assert results['decline']['result']=='NPC_FIELD_RETURN'and results['decline']['battles']==results['decline']['stores']==0 and results['decline']['scope']=='0000'
 for n in ('decline','idle','off_front','direction_only','predecessor_a','original_a'):
  b=(played[n][0]/'setup.ram').read_bytes();f=(played[n][0]/'final.ram').read_bytes();assert b[0x101d:0x109d]==f[0x101d:0x109d]and b[0x10f9]==f[0x10f9]==13
 assert {'6207','6307'}<=set(x['sherylxy']for x in logs['direction_only']if x['tag']=='SHERYL_POSITION')
 for n in ('accept','decline','idle'):
  front=next(x for x in logs[n]if x['tag']=='COUNTER_FRONT_INPUT');call=next(x for x in logs[n]if x['tag']=='NPC_CALL')
  assert front['pos']=='6205'and front['sherylxy']=='6207'and call['npc']=='18'and call['kind']=='48'and call['event']=='00FF'
 for n in ('predecessor_a','original_a'):assert any(x['tag']=='NPC_QUERY'and x['query']=='6206'for x in logs[n])
 inv=list((approached['approach_target'][0]/'final.ram').read_bytes()[0x101d:0x109d]);i=next(i for i in range(62)if inv[i*2]==0xe9);inv[i*2:i*2+2]=[255,0]
 controls=[]
 for variant,rp in [('target',paths['mapaa']),('original',paths['original_counter'])]:
  controls.append(('missing_'+variant,cfg('accept',inventory=inv,dialogue_all=True),rp))
  controls.append(('nearest_'+variant,dict(state=str(field),storage=storage,frames=600,inputs=[[30,32,'right']],dialogue='accept',dialogue_all=True,capture_call=True),rp))
 paired=parallel(controls);comparisons={}
 for key in ('missing','nearest'):
  td,tr,tres=paired[key+'_target'];od,orr,ores=paired[key+'_original'];assert tres['battles']==ores['battles']==0
  t=next(x for x in tr if x['tag']=='NATIVE_DIALOGUE');o=next(x for x in orr if x['tag']=='NATIVE_DIALOGUE')
  assert all(t[k]==o[k]for k in ('pc','a','x','y','p','d','db','sp')),(key,t,o)
  tb=(td/'native_dialogue.ram').read_bytes();ob=(od/'native_dialogue.ram').read_bytes();sp=int(t['sp'],16);diff=[i for i,(x,y)in enumerate(zip(tb,ob))if x!=y]
  assert all(0x1e00<=i<=sp for i in diff),(key,diff);assert tb[sp+1:0x2000]==ob[sp+1:0x2000]
  comparisons[key]=dict(native_entry_cpu_equal=True,live_stack_equal=True,other_wram_equal=True,used_stack_differences=[dict(address=f'7E:{i:04X}',target=tb[i],original=ob[i])for i in diff])
 reg=parallel([(n,dict(state=str(a.map02_walk.resolve()),storage=storage,frames=500,inputs=[[30,32,'up']],counter_talk='a',dialogue=dia,**extra),paths['mapaa'])for n,dia,extra in [('map02_accept','accept',{}),('map02_off_front','idle',dict(talk_alignment='away'))]])
 assert results['map02_accept']['result']=='NATIVE_BATTLE_ENTRY'and results['map02_accept']['pos']=='4256'and results['map02_accept']['scope']=='5A04'
 assert results['map02_off_front']['wrappers']==results['map02_off_front']['battles']==0
 arm=0x21B600+rom[0x10B600:0x10B640].index(bytes.fromhex('2200C021'))+4
 prep,_,pres=run('victory_prepare',dict(state=str(played['accept'][0]/'final.mss'),mode='prepare',frames=180,equipment=EQUIPMENT,arm_return=arm),observer='unit9_sheryl_reward_connection_probe.lua',var='RS1_UNIT9_REWARD_JOB');assert pres['result']=='PREPARED_BATTLE'
 win,wr,wres=run('victory_field',dict(state=str(prep/'final.mss'),mode='victory',setup=True,frames=1800,arm_return=arm),observer='unit9_sheryl_reward_connection_probe.lua',var='RS1_UNIT9_REWARD_JOB')
 assert wres['result']=='FIELD_RETURN'and wres['awards']==1 and wres['flagbyte']==29 and wres['scope']=='0000'
 wb=(win/'final.ram').read_bytes();assert wb[0x100b:0x100d]==bytes.fromhex('6205')and wb[0x1ff00:0x1ff12]==bytes(18)
 assert sum(wb[0x101d+i*2]==0xe4 and wb[0x101e+i*2]==1 for i in range(62))==1
 walk,_,mres=run('victory_walk',dict(state=str(win/'final.mss'),storage=storage,frames=180,ignore_return=True,inputs=[[90,94,'up']]));assert mres['pos']=='6204'and mres['flagbyte']==29 and mres['scope']=='0000'and mres['battles']==mres['stores']==0
 rv,rr,rres=run('victory_revisit',dict(state=str(walk/'final.mss'),storage=storage,frames=700,inputs=[[30,32,'down']],counter_talk='a',counter_facing='down',dialogue='accept',capture_call=True))
 assert rres['result']=='NPC_FIELD_RETURN'and rres['pos']=='6205'and rres['flagbyte']==29 and rres['stores']==rres['battles']==0 and any(x['tag']=='ROOT_22:BC'for x in rr)
 for n in ('victory_walk','victory_revisit'):assert(a.work/n/'final.ram').read_bytes()[0x101d:0x109d]==wb[0x101d:0x109d]
 private={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p))for p in sorted(a.work.rglob('*'))if p.is_file()and'home'not in p.relative_to(a.work).parts and p.suffix!='.sfc'and p.name!='report.json'}
 names=['unit9_sheryl_mapaa_replay.py','unit9_sheryl_mapaa_fixture.py','unit9_native_pub_probe.lua','unit9_sheryl_counter_fixture.py','unit9_sheryl_reward_connection_probe.lua']
 report=dict(status='BOUNDED_MAPAA_NATIVE_APPROACH_COUNTER_A_VICTORY_RETURN_WALK_PASS',base_commit=BASE,inputs=ids,build=bm,warp_fixture=dict(command='06CD',rom_offset='0CEF34',native_descriptor='AA105E08',method='one native warp request at restore; original field builds mapAA/5E08; subsequent movement/A only',writes=['18F0..18F1','18F6..18F7','180A..180B']),placement=dict(map='00AA',sheryl_native_index=24,kind='48',event='00FF',hero_conversation='6205',facing='down',native_query='6206',sheryl_at_A='6207',field_return='6205',after_walk='6204',path=['5E08','5E07','5E06','5E05','5F05','6005','6105','6205']),executions=executions,results=results,comparisons=comparisons,tools={n:digest(tool/n)for n in names},diagnostics={n:(a.work/n/'runner.log').read_text().count('Uninitialized memory read')for n in executions},private_files=private,limits=['One-member/mapAA final pub plus bounded map02 regression; other pubs/parties/world access remain unverified.','Native warp is explicit setup, not a full-world/story route. Native NPC data/placement retained; no actor or query relocation.','Victory uses approved current50/max40000 equipment/stats/RNG fixture; not full40000 HP depletion/balance.','Historical parent context retained; not production Unit7 architecture or Unit9 overall closure.','Ordinary ID7D escape specification remains adopted; no escape-spec research or WSC F7 suppression.'])
 if a.verify_only:assert report==saved;print('VERIFY_ONLY_COMPLETE_REPORT_AND_PAYLOAD_PASS',flush=True)
 else:(a.work/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(report['status'],flush=True)
if __name__=='__main__':main()
