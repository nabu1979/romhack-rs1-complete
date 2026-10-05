#!/usr/bin/env python3
"""Saved-artifact semantic checks only. No emulator import, ROM build, or native execution."""
import argparse, json
from pathlib import Path
from run import PINS, CASES, RESTORE, IDLE, STONES, need, sha, identity, limits, setup, validate_metadata, artifacts, SIDE_ROUTE_SHA, SIDE_STEPS, ROUTES, DIRECTIONS, POSITIONS, FACES
EXPECTED_COUNTS=dict(npc_calls=1,npc_returns=1,gate_entries=1,proposals=1,common15=8,cue_entries=1,cue_driver=1,cue_returns=1,loss_native12_release=1,pulse_dark=1,pulse_restored=1,op10=2,layout_handler=1,layout_resumed=1,op13=1,window_select=1,explicit_construct=1,glyph_render=18,op12=1,native12_nonzero_input=1,departure_publications=22,six_empty_positive=1,b8_writes=1,ROOT1A=1,ROOT_RTS=1,ROOT_CALLER=1,OUTER_RTL=1)
ACCEPT_ORDER=['RESTORED','SETUP','NATIVE_FIELD_READY','INPUT_y','INPUT_b','NPC_CALL','CHOICE_1','MAGIC_GATE','PROPOSAL_ENTRY','CHOICE_2']+['REMOVE_STONE_'+str(i) for i in range(1,9)]+['CUE_ENTRY_NATIVE_LOSS_COMPLETE','NATIVE96_DRIVER_CALL','NATIVE96_DRIVER_RETURN','CUE_ABI_RESTORED','PULSE_DARK_DISPATCH','PULSE_RESTORED','LOSS_NATIVE12_WAIT','LOSS_NATIVE12_A_RELEASE','WAKE_ENTRY','ALL_SIX_EMPTY_336','SPEECH_DISPATCH_AFTER_337','LAYOUT_ENTRY','LAYOUT_ABI_RESTORED','HELD_NATIVE12','NATIVE12_A_RELEASE','NATIVE15_DISPATCH','QUEUES_AFTER_NATIVE15','DEPARTURE_ENTRY','MIDDLE_FORMATION','SIX_EMPTY_PREDICATES','DEPARTURE_LOCAL_RETURN','RESUME_EXISTING_LATE_TAIL','LATE_B8_SETTER_DISPATCH','EXISTING_FINAL_00FF','ORIGINAL_ROOT_00FF_LOAD','ROOT1A','ROOT_RTS','ROOT_CALLER','OUTER_RTL','ORIGINAL_CALLER_RETURN','PASS_PREPARED_ENTRY_CASE']
SIDE_ORDER=['RESTORED','SETUP','NATIVE_FIELD_READY']+[tag for i in range(1,7) for tag in ['SIDE_STEP_'+str(i),'SIDE_WAYPOINT_'+str(i)]]+['SIDE_FACE_RIGHT','NPC_CALL','CHOICE_1','MAGIC_GATE','RESOLVE_03FA','ORIGINAL_CALLER_RETURN','PASS_PREPARED_ENTRY_CASE']
def read(p):return json.loads(p.read_text())
def parse_boundaries(p):return [(line.split('\t')[0],dict(x.split('=',1) for x in line.split('\t')[1:])) for line in p.read_text().splitlines()]
def rows(p):
 lines=p.read_text().splitlines();keys=lines[0].split('\t');return [dict(zip(keys,line.split('\t'),strict=True)) for line in lines[1:]]
def validate_terminal(pre,run,res):
 case=pre['case'];need(case in CASES and res['case']==case,'case identity')
 need(pre['limits']==limits(case) and pre['setup_writes']==setup(case),'exact setup and finite limits')
 need(pre['restore_cpu']==RESTORE and pre['native_idle_cpu']==IDLE,'exact saved frame ABI')
 need(res['result']=='PASS_PREPARED_ENTRY_CASE' and run['exit_code']==0 and not run['process_timeout'],'successful bounded terminal')
 need(0<=res['ready_frame']<=res['returned_frame']<res['frames']<limits(case)['frame_cap'],'bounded native frames')
 need(res['frames']-res['returned_frame']>=60 and res['counts'].get('field_idle',0)>0,'native field after return60')
 need(res['counts'].get('setup_writes',0)==len(setup(case)),'only declared setup writes')
 if case=='side_fallback':
  need(res['waits']==1 and res['wake_updates']==res['departure_updates']==0,'side no accepted scene')
  need(res['counts'].get('side_waypoints')==6,'six exact drained side waypoints')
  for k in ['npc_calls','npc_returns','gate_entries','fallback03FA']:need(res['counts'].get(k)==1,'side count '+k)
  for k in ['proposals','common15','cue_entries','cue_driver','b8_writes','departure_publications']:need(not res['counts'].get(k),'side forbidden '+k)
 else:
  need(res['waits']==2 and res['wake_updates']==337 and res['departure_updates']==344 and res['zero_input_waits']>=4,'accepted sequence and native wait')
  for k,v in EXPECTED_COUNTS.items():need(res['counts'].get(k)==v,'accepted count '+k)
  need(not res['counts'].get('automatic_construct') and not res['counts'].get('fallback03FA'),'no unexpected scene path')
  need(res['counts'].get('non_target_gates',0)>0,'natural non-target delegate ABI control')
  need(res['counts'].get('loss_zero_input_waits',0)>=1,'observed zero-input original loss-text wait')
def validate_order(tags,order):
 positions=[]
 for tag in order:need(tags.count(tag)==1,'one exact boundary '+tag);positions.append(tags.index(tag))
 need(positions==sorted(positions),'complete boundary order')
def validate_b9_boundaries(boundary,reference_b8,initial_b8):
 applied=False
 for tag,f in boundary:
  value=int(f['B8B9'],16)
  if tag=='RESTORED':need(not applied and value==reference_b8,'RESTORED B8/B9 equals pinned pre-setup lineage')
  elif tag=='SETUP':
   need(not applied and value==initial_b8,'SETUP B8/B9 equals declared applied setup');applied=True
  else:need(applied and value&15==initial_b8&15,'B9 retained after declared setup')
 need(applied,'declared setup boundary observed')

def fields(b):return dict(B8B9=b[0x10f9],AAAB=b[0x10f2],index=b[0x10f5],counter=int.from_bytes(b[0x1125:0x1127],'little'),party=b[0x119d],equipment=b[0x45:0x63].hex(),flags=b[0x10bc:0x10ed].hex(),bag=b[0x101d:0x1099].hex())
def background_differences(before,after):
 changes=[]
 for actor in range(13,31):
  spans=[(0x1127+2*actor,2),(0x1165+actor,1),(0x1400+actor,1),(0x143e+actor,1),(0x145d+actor,1),(0x147c+2*actor,2),(0x14ba+2*actor,2),(0x14f8+2*actor,2),(0xa400+16*actor,16)]
  for address,n in spans:
   x,y=before[address:address+n],after[address:address+n]
   if x!=y:changes.append(dict(actor=f'{actor:02X}',address=f'{address:05X}',before=x.hex(),after=y.hex()))
 return changes

def check(d,reference):
 d=Path(d);pre=read(d/'preflight.json');run=read(d/'runtime.json');res=read(d/'result.json');m=read(d/'build.json');rom=(d/'probe.sfc').read_bytes();case=pre['case'];accept=case!='side_fallback'
 need(not(d/'failure.json').exists(),'reject preserved first failure');need((d/'launch.once').is_file(),'one-shot launch marker');validate_terminal(pre,run,res)
 need(sha(reference)==PINS['ram'] and pre['inputs']['ram']==identity(reference),'reference RAM lineage')
 for k,h in PINS.items():need(pre['inputs'][k]['sha256']==h,'pinned input '+k)
 validate_metadata(m,rom,pre['inputs']['rom']['sha256']);need(pre['inputs']['build']==identity((d/'build.json').read_bytes()),'metadata input identity')
 for n,x in pre['prepared_files'].items():need(identity((d/n).read_bytes())==x,'prepared identity '+n)
 for n,x in run['files'].items():need(identity((d/n).read_bytes())==x,'complete runtime identity '+n)
 expected_files=set(artifacts(d,exclude=['runtime.json','checked.json']));need(set(run['files'])==expected_files,'all original runtime artifacts accounted for')
 logs=(d/'stdout.log').read_bytes()+(d/'stderr.log').read_bytes();need(run['diagnostics']==logs.count(b'Uninitialized memory read'),'diagnostic count exact')
 need(run['diagnostics']==0,'diagnostics must be zero; otherwise preserve FAIL')
 need(not any(x in logs for x in [b'LuaException',b'stack traceback',b'Script failed',b'assertion failed']),'no observer errors')
 background_changes=[];pulse_frames=None;loss_wait_frames=None
 before=bytearray(reference)
 for a,old,new in setup(case):need(before[a]==old,'setup old');before[a]=new
 initial=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes();ret=(d/'npc_return.ram').read_bytes()
 need(initial==bytes(before),'full WRAM setup equals reference plus declared byte');need(len(final)==len(ret)==0x20000,'full native snapshots')
 sw=rows(d/'setup_writes.tsv');need([[int(w[k],16) for k in ['address','before','after']] for w in sw]==setup(case),'exact setup journal')
 for a,n in [(0x45,30),(0x10bc,49),(0x10f2,1),(0x10f5,1),(0x1125,2),(0x119d,1),(0x1ff00,16),(0x1ff20,34),(0x1015,4),(0x1099,4)]:need(initial[a:a+n]==ret[a:a+n]==final[a:a+n],f'protected progression {a:04X}')
 finalb8=(0x20|(initial[0x10f9]&15)) if accept else initial[0x10f9]
 need(ret[0x10f9]==final[0x10f9]==finalb8,'B8 advances once and B9 preserved')
 need(final[0x129b]==final[0x1684]==0 and final[0x1ff10:0x1ff12]==final[0x180a:0x180c]==final[0x18f6:0x18f8]==bytes(2),'quiescent final native field')
 need(int.from_bytes(final[0x15e0:0x15e2],'little')&0xfff==0xf9 and final[0x100b:0x100d]==POSITIONS[case].to_bytes(2,'little'),'final map and exact position')
 boundary=parse_boundaries(d/'boundaries.tsv');tags=[t for t,_ in boundary];validate_order(tags,ACCEPT_ORDER if accept else SIDE_ORDER);by={t:f for t,f in boundary}
 need(by['NPC_CALL']['pc']=='01C0D6' and by['NPC_CALL']['x']=='02D0' and by['NPC_CALL']['selected']=='06' and by['NPC_CALL']['position']==POSITIONS[case].to_bytes(2,'little').hex().upper(),'native actor06 exact entry')
 need(by['MAGIC_GATE']['slot']=='005DCF1BD2CF','exact original second choice source')
 validate_b9_boundaries(boundary,reference[0x10f9],initial[0x10f9])
 writes=rows(d/'writes.tsv');b8=[w for w in writes if w['address']=='010F9' and w['before']!=w['value']]
 if accept:
  need(len(b8)==1 and [b8[0][k] for k in ['before','value','reported_next_pc','phase']]==[f'{initial[0x10f9]:02X}',f'{finalb8:02X}','00C7DE','return'],'one original late B8 setter')
  need(final[0x101d:0x1099]==ret[0x101d:0x1099]==b'\xff'*124,'all stones removed without reward')
  cue=(d/'cue_entry.ram').read_bytes();wake=(d/'wake_entry.ram').read_bytes()
  background_changes=background_differences(wake,(d/'all_hidden.ram').read_bytes())
  need(cue[0x101d:0x1099]==b'\xff'*124 and by['NATIVE96_DRIVER_CALL']['audio'].startswith('01960F2F'),'native eight removals before exact96 cue')
  need(by['CUE_ENTRY_NATIVE_LOSS_COMPLETE']['audio'][4:8]==by['CUE_ABI_RESTORED']['audio'][4:8] and by['CUE_ENTRY_NATIVE_LOSS_COMPLETE']['audio'][10:]==by['CUE_ABI_RESTORED']['audio'][10:],'audio parameters and BGM/cache restored')
  pulse_frames=int(by['PULSE_RESTORED']['frame'])-int(by['PULSE_DARK_DISPATCH']['frame'])
  loss_wait_frames=int(by['LOSS_NATIVE12_A_RELEASE']['frame'])-int(by['LOSS_NATIVE12_WAIT']['frame'])
  need(pulse_frames==39 and loss_wait_frames>=0,'native39-frame pulse separate from loss-text wait')
  need(by['LOSS_NATIVE12_WAIT']['slot']==by['LOSS_NATIVE12_A_RELEASE']['slot']=='00B4C222D7C3' and by['LOSS_NATIVE12_WAIT']['pc']==by['LOSS_NATIVE12_A_RELEASE']['pc']=='00DD14','exact native loss-text opcode12 source')
  need(int(by['LOSS_NATIVE12_WAIT']['a'],16)&255==0 and int(by['LOSS_NATIVE12_A_RELEASE']['a'],16)&255!=0,'zero native wait then nonzero ordinary A release')
  need(int(by['ALL_SIX_EMPTY_336']['wake'])==336 and int(by['SPEECH_DISPATCH_AFTER_337']['wake'])==337 and int(by['SPEECH_DISPATCH_AFTER_337']['frame'])>int(by['ALL_SIX_EMPTY_336']['frame']),'next eligible speech opportunity337')
  need(by['ORIGINAL_CALLER_RETURN']['sp']=='1F14' and by['ORIGINAL_CALLER_RETURN']['slot']=='004EE01A4FE0' and by['ORIGINAL_CALLER_RETURN']['scope']=='0000','exact NPC return ABI')
  for a,n in [(0x101d,124),(0x1883,5),(0xa300,16),(0x18f0,8),(0x180a,2),(0x15f9,2),(0x15fd,1),(0x11ad,1),(0x1832,1),(0x1f15,0xeb),(0x1127,12)]:need(wake[a:a+n]==ret[a:a+n],f'protected scene return {a:04X}')
  for a in range(7,13):
   for b in [ret,final]:need(b[0x1127+2*a:0x1129+2*a]==bytes.fromhex('8080') and b[0x1165+a]==m['counts'][str(a)] and b[0x1400+a]==0 and b[0x14ba+2*a:0x14bc+2*a]==b[0x14f8+2*a:0x14fa+2*a]==bytes(2),'drained actor '+str(a))
  pubs=[dict(x.split('=',1) for x in line.split('\t')) for line in (d/'departures.tsv').read_text().splitlines()]
  need(len(pubs)==22 and [(p['actor'],int(p['update'])) for p in pubs if p['slot']=='1']==[('0A',2),('08',38),('0C',74),('09',110),('0B',146),('07',182)],'all22 publications and official release order')
  snapshots=['setup','field_ready','npc_call','choice_1','choice_2','cue_entry','pulse_restored','wake_entry','speech','formation','all_hidden','npc_return','final']
 else:
  need(not b8 and final[0x101d:0x1099]==initial[0x101d:0x1099],'fallback unchanged inventory and B8')
  route_source=(d/'side_route_source.json').read_bytes();need(sha(route_source)==SIDE_ROUTE_SHA and pre['inputs']['side_route_source']==identity(route_source),'approved route source identity')
  need(pre['side_route']['source']==identity(route_source) and pre['side_route']['per_step_frame_cap']==64 and pre['side_route']['final_contact_frame_cap']==128 and pre['side_route']['no_alternate_route'],'bounded approved route')
  points=rows(d/'waypoints.tsv');inputs=rows(d/'route_inputs.tsv');need(len(points)==len(inputs)==6,'six coordinate/drain and actual-input records')
  previous=-1
  for i,((key,target),point,inp,step) in enumerate(zip(SIDE_STEPS,points,inputs,pre['side_route']['steps'],strict=True),1):
   need(int(point['index'])==int(inp['index'])==step['index']==i and point['position']==f'{target:04X}' and point['movement1805']=='00','exact drained waypoint '+str(i))
   need(step['key']==inp['key']==key and step['word']==target and step['confirm_pc']=='0180CE' and step['drain_address']=='01805' and step['drain_value']==0,'approved waypoint/input contract '+str(i))
   start=by['SIDE_STEP_'+str(i)];finish=by['SIDE_WAYPOINT_'+str(i)];startframe=int(start['frame']);endframe=int(finish['frame'])
   need(start['pc']==finish['pc']=='0180CE' and finish['position']==target.to_bytes(2,'little').hex().upper(),'native field waypoint boundary '+str(i))
   need(previous<startframe<=int(inp['frame'])<=endframe==int(point['frame']) and 2<=endframe-startframe<=64,'drain before next bounded step '+str(i));previous=endframe
  need(int(by['SIDE_FACE_RIGHT']['frame'])>previous and int(by['NPC_CALL']['frame'])>=int(by['SIDE_FACE_RIGHT']['frame']),'final native contact after all six waypoints')
  snapshots=['setup','side_landing','npc_call','choice_1','npc_return','final']
 for w in writes:
  a=int(w['address'],16)
  if a==0x10f9:need(int(w['value'],16)&15==initial[a]&15,'journal B9 preserved')
  elif 0x101d<=a<=0x1098:need(accept and w['phase']=='approach','no later inventory writes')
  elif 0x45<=a<=0x62 or 0x10bc<=a<=0x10ec or a in [0x10f2,0x10f5,0x1125,0x1126]:need(w['before']==w['value'],'protected journal state')
  elif (0x18f0<=a<=0x18f7 or a in [0x180a,0x180b]) and w['phase'] in ['wake','speech','departure','return']:need(w['before']==w['value'],'protected pending journal')
 need(pre['route']['direction']==DIRECTIONS[case] and pre['route']['position']==POSITIONS[case] and pre['route']['face']==FACES[case],'direction route identity')
 need(not res['counts'].get('op30'),'native layout via one exact marker only')
 need(by['LAYOUT_ENTRY']['slot']=='0061C322D7C3' and by['LAYOUT_ABI_RESTORED']['slot']=='0063C322D7C3','exact layout source and continuation')
 need(by['NPC_CALL']['direction']==f'{DIRECTIONS[case]:02X}' and by['NPC_CALL']['camera']=='0000','native contact direction and drained camera')
 for tag,f in boundary:
  if tags.index('NPC_CALL')<=tags.index(tag)<=tags.index('ORIGINAL_CALLER_RETURN'):
   need(f['direction']==f'{DIRECTIONS[case]:02X}' and f['position']==POSITIONS[case].to_bytes(2,'little').hex().upper() and f['camera']=='0000','contact lifetime boundary '+tag)
 for w in writes:
  if w['phase'] in ['wake','speech','departure','return'] and int(w['address'],16) in [0x100b,0x100c,0x15f9,0x15fa,0x1805,0x1806]:need(w['before']==w['value'],'contact lifetime write')
 pts=rows(d/'waypoints.tsv');inp=rows(d/'route_inputs.tsv');need(len(pts)==len(inp)==len(ROUTES[case]),'route exactly observed')
 for i,((key,pos),point,pressed) in enumerate(zip(ROUTES[case],pts,inp,strict=True),1):
  need(int(point['index'])==int(pressed['index'])==i and point['position']==f'{pos:04X}' and point['camera1805']=='0000' and pressed['key']==key,'route waypoint/input')
  begin=by['ROUTE_STEP_'+str(i)];end=by['ROUTE_WAYPOINT_'+str(i)];need(begin['pc']==end['pc']=='0180CE' and 2<=int(end['frame'])-int(begin['frame'])<=64,'bounded native drained step')
 speech=(d/'speech.ram').read_bytes();operand=m['layout_operands'][DIRECTIONS[case]];need(speech[0x1293]==operand>>4 and speech[0x1294]==operand&15,'saved native layout operand')
 for name in snapshots:
  for ext in ['ram','png','mss']:need((d/(name+'.'+ext)).is_file() and ((name=='setup' and ext=='png') or (d/(name+'.'+ext)).stat().st_size>0),'complete named snapshot '+name+'.'+ext)
 return dict(status='PASS_BOUNDED_PREPARED_ENTRY_ONLY',case=case,rom_sha256=sha(rom),result=res,setup_writes=setup(case),before=fields(initial),after=fields(final),boundary_order=ACCEPT_ORDER if accept else SIDE_ORDER,diagnostics=run['diagnostics'],background_actor_changes_wake_to_all_hidden=background_changes,pulse_frames=pulse_frames,loss_text_wait_frames=loss_wait_frames,artifacts=artifacts(d,exclude=['checked.json']),scope=pre['scope'],limitations=['Targeted WRAM journal, not an all-mirror write audit.','No fresh-map, natural-story, whole Unit9, or Unit10 claim.','Background actors0D..1E may advance under existing native field services; no unchanged-all-actors claim. Actors00..05 positions are protected during the scene; Mage06 is intentionally hidden.'])
def selftest():
 import copy
 pre=dict(case='front',limits=limits('front'),setup_writes=setup('front'),restore_cpu=RESTORE,native_idle_cpu=IDLE)
 runtime=dict(exit_code=0,process_timeout=False)
 result=dict(case='front',result='PASS_PREPARED_ENTRY_CASE',ready_frame=0,returned_frame=900,frames=960,waits=2,wake_updates=337,departure_updates=344,zero_input_waits=4,counts=EXPECTED_COUNTS|dict(field_idle=60,non_target_gates=1,loss_zero_input_waits=1,setup_writes=1))
 validate_terminal(pre,runtime,result);validate_order(ACCEPT_ORDER,ACCEPT_ORDER);rejected=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError):rejected.append(name)
  else:raise ValueError('semantic negative accepted: '+name)
 for key,value in [('wake_updates',336),('departure_updates',343),('waits',1),('zero_input_waits',0),('returned_frame',950)]:
  bad=copy.deepcopy(result);bad[key]=value;reject(key,lambda bad=bad:validate_terminal(pre,runtime,bad))
 for key,value in [('common15',7),('cue_driver',2),('b8_writes',0),('npc_returns',2),('automatic_construct',1),('loss_zero_input_waits',0),('loss_native12_release',0)]:
  bad=copy.deepcopy(result);bad['counts'][key]=value;reject(key,lambda bad=bad:validate_terminal(pre,runtime,bad))
 bad=copy.deepcopy(pre);bad['setup_writes']=[[0x100b,0x75,0x74]];reject('undeclared_coordinates',lambda:validate_terminal(bad,runtime,result))
 swapped=ACCEPT_ORDER.copy();a,b=swapped.index('CUE_ENTRY_NATIVE_LOSS_COMPLETE'),swapped.index('REMOVE_STONE_8');swapped[a],swapped[b]=swapped[b],swapped[a];reject('cue_before_eighth_removal',lambda:validate_order(swapped,ACCEPT_ORDER))
 reject('duplicate_cue',lambda:validate_order(ACCEPT_ORDER+['CUE_ENTRY_NATIVE_LOSS_COMPLETE'],ACCEPT_ORDER))
 lineage=[('RESTORED',{'B8B9':'1D'}),('SETUP',{'B8B9':'10'}),('NATIVE_FIELD_READY',{'B8B9':'10'}),('ORIGINAL_CALLER_RETURN',{'B8B9':'20'})]
 validate_b9_boundaries(lineage,0x1d,0x10)
 bad_lineage=copy.deepcopy(lineage);bad_lineage[0][1]['B8B9']='1C';reject('wrong_restored_lineage',lambda:validate_b9_boundaries(bad_lineage,0x1d,0x10))
 bad_applied=copy.deepcopy(lineage);bad_applied[2][1]['B8B9']='1D';reject('wrong_postsetup_B9',lambda:validate_b9_boundaries(bad_applied,0x1d,0x10))
 bad_setup=copy.deepcopy(lineage);bad_setup[1][1]['B8B9']='1D';reject('wrong_applied_setup_byte',lambda:validate_b9_boundaries(bad_setup,0x1d,0x10))
 return dict(status='PASS_CHECKER_SEMANTIC_SELFTEST',rejected=rejected,count=len(rejected),native_execution=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path);p.add_argument('--reference-ram',type=Path);p.add_argument('--output',type=Path);p.add_argument('--selftest',action='store_true');a=p.parse_args()
 if a.selftest:report=selftest()
 else:need(a.run and a.reference_ram and a.output,'run, reference RAM and output required');report=check(a.run,a.reference_ram.read_bytes())
 if a.output:a.output.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['status','case','count'] if k in report}))
if __name__=='__main__':main()
