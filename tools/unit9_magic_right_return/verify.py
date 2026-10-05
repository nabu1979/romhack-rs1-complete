#!/usr/bin/env python3
"""Check the saved east return without another emulator invocation."""
from pathlib import Path
import argparse, importlib.util, json, subprocess, sys
sys.dont_write_bytecode=True
from run import PINS, compose, need, sha

def read(p):return json.loads(p.read_text())
def word(b,a):return int.from_bytes(b[a:a+2],'little')
def file_id(p):return {'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}
def main():
 p=argparse.ArgumentParser()
 for name in [*PINS,'return_tools','run','output']:p.add_argument('--'+name.replace('_','-'),type=Path,required=True)
 a=p.parse_args();d=a.run;i=read(d/'identity.json');n=read(d/'prefix-result.json');t=read(d/'result.json')
 for name,h in PINS.items():need(file_id(getattr(a,name))==i['inputs'][name]and i['inputs'][name]['sha256']==h,'input identity '+name)
 for name,h in i['executed_files'].items():need(sha((d/name).read_bytes())==h,'executed '+name)
 need(sha(Path(__file__).with_name('run.py').read_bytes())==i['runner_source_sha256'],'executed composition source')
 need(sha((a.return_tools/'run_continuous.py').read_bytes())=='85c77e7484c690b306664acb38d47a8d1daa47793dc745e0500f136e237056bd','inherited composer')
 sys.path.insert(0,str(a.return_tools.resolve()));spec=importlib.util.spec_from_file_location('saved_continuous',a.return_tools/'run_continuous.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 need((d/'observe.lua').read_text()==compose(old,a.nine_observer.read_text(),(a.return_tools/'observe_tail.lua').read_text()),'exact inherited observer composition')
 for name in ['observe.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/name)],check=True)
 for k,v in {'exit_code':0,'diagnostics':0,'ROM_edits':0,'observer_game_writes':0,'state_loads':1,'route_rerun':False,'prefix_frame_cap':128,'nine_update_cap':667,'nine_frame_cap':669,'tail_frame_cap':768,'total_frame_cap':1565,'runner_seconds':180,'process_seconds':190}.items():need(i[k]==v,'process '+k)
 need(not(d/'FAIL.json').exists(),'first-failure file absent')
 need('Uninitialized memory read'not in(d/'runner.stdout.log').read_text()+(d/'runner.stderr.log').read_text(),'saved logs diagnostics')
 rom=a.rom.read_bytes()
 for span in i['source_spans']:need(sha(rom[int(span['start'],16):int(span['end'],16)])==span['sha256'],'executed return source span')
 for k,v in {'result':'PASS_CONTINUOUS_NINE_PREFIX','frames':516,'pumps':480,'sweeps':480,'nmi':480,'rti':480,'irq':0,'native47':108,'native4a':9,'boarding_calls':1,'pre_move_calls':1,'terrain_suffix_calls':1,'logical08':9,'sound_requests':9,'driver_returns':9,'SPC_acceptances':9,'grant_writes':18,'player_coordinate_writes':2,'hero':0x3044,'B8B9':0x2d,'scope':0x215a,'setup_game_writes':0}.items():need(n[k]==v,'nine prefix '+k)
 nb=read(a.nine_build);frame=bytes.fromhex(nb['frame_hex']);routes=[]
 for actor in nb['actors']:
  aid=actor['actor'];key=str(aid);tiles=sum(c&15 for c in actor['approach']+actor['departure']);offset=7+3*(aid-7);delay=int.from_bytes(frame[offset:offset+2],'little');cap=delay+16*tiles+len(actor['approach'])+len(actor['departure'])+7
  need(n['actor_tile_writes'][key]==tiles and n['actor_completions'][key]<=cap,'source-relative native route '+key)
  need(n['publication_counts'][key]==len(actor['publications'])+1,'native queue publications '+key)
  event=[v for v in n['transfer_events'].values()if v['actor']==aid];need(len(event)==1,'one transfer beat per bird '+key)
  routes.append({'actor':aid,'spawn_relative':actor['spawn'],'arrival_relative':actor['arrival'],'approach':actor['approach'],'departure':actor['departure'],'initial_delay':delay,'native_tile_writes':tiles,'empty_update':n['actor_completions'][key],'source_cap':cap,'transfer':event[0]})
 need(sum(n['actor_tile_writes'].values())==175 and max(n['actor_completions'].values())==480,'all9 full-route completion')
 need(n['lower_music_KON']>0 and n['upper_voice_KON']>0,'BGM/effect native activity')
 for k,v in {'result':'PASS_RIGHT_RETURN_VISUAL_REVIEW_PENDING','frames':453,'total_frames':969,'actor_updates':13,'sweeps':13,'nmi':13,'rti':13,'native47':12,'native4a':1,'outward_calls':1,'player_coordinate_writes':1,'new86_requests':0,'record_loads':1,'oam_clears':1,'motion_initializations':1,'destination_draws':28,'map':0x15,'hero':0x4e42,'B8B9':0x3d,'scope':0,'setup_game_writes':0,'continuous':True,'runtime_side':'east','dialogue_image_captured':True}.items():need(t[k]==v,'actor/tail '+k)
 need(t['total_frames']==n['frames']+t['frames']<=1565,'continuous finite frame count')
 prefix=(d/'prefix.trace.tsv').read_text();tail=(d/'tail.trace.tsv').read_text()
 for text,tags in [(prefix,['LEGACY_NPC_CALL_RESTORED','ORDINARY_HIDDEN_BEFORE_BOARDING','NATIVE_BOARDING','TERRAIN_RECOMPUTED','PREMOVE_RIGHT','PREMOVE_DRAINED','NINE_RECORDS_READY','NINE_HIDDEN_EMPTY_BEFORE_GRANT','GRANT_BEGIN','EXISTING_TEXT_EXIT_TAIL','CONTINUOUS_PREFIX_HANDOFF']),(tail,['CONTINUOUS_POST_NINE_TAIL_ENTRY','CPU_TRANSITION_FROM_UNFETCHED_SEAM','ACTOR06_VISIBLE_RIGHT_FACING','EAST_NATIVE_DIALOGUE_BRANCH','NATIVE30_48_APPLIED','LATER_DIALOGUE_IMAGE','NATIVE_FINAL_OUTWARD_STEP','OUTWARD_FINISHED_BEFORE0072','PASS_RIGHT_RETURN_VISUAL_REVIEW_PENDING'])]:
  positions=[text.index(tag)for tag in tags];need(positions==sorted(positions)and'FAIL_'not in text and'LUA_ERROR'not in text,'ordered native phases')
 need('516\t480\tCONTINUOUS_PREFIX_HANDOFF\t00:A0A5'in prefix and tail.startswith('0\t0\tCONTINUOUS_POST_NINE_TAIL_ENTRY\t00:A0A5'),'same unfetched live boundary')
 need('91\t13\tACTOR06_VISIBLE_RIGHT_FACING'in tail and 'actor06=3042/05/07/14'in tail,'right source actor placement/facing')
 need('320\t13\tOUTWARD_FINISHED_BEFORE0072\t21:DF4F\tSP=1F06\thero=3045'in tail,'right native outward drain')
 entry=a.reference_ram.read_bytes();final=(d/'final.ram').read_bytes();need(len(entry)==len(final)==0x20000,'complete128KiB RAM')
 inventory=entry[0x101d:0x1099];expected=bytearray(inventory);writes=[]
 for item in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]:
  slot=next(j for j in range(0,124,2)if expected[j]==255 or expected[j+1]==0);expected[slot:slot+2]=bytes([item,1]);writes.extend([[0x101d+slot,item],[0x101e+slot,1]])
 need(writes==i['expected_grant_writes']and sha(expected)==i['expected_granted_sha256'],'exact expected18 new-record writes')
 need(final[0x101d:0x1099]==expected and final[0x101d:0x102b]==entry[0x101d:0x102b]and final[0x1099:0x109d]==entry[0x1099:0x109d],'old7/new9 and reserved bytes')
 need(sum(expected[j]==255 or expected[j+1]==0 for j in range(0,124,2))==46,'artificial fixture46 free records')
 for addr,value in [(0x100b,0x4e42),(0x15e0,0x15),(0x1ff10,0),(0x180a,0),(0x18f6,0),(0x1702,0x4f0f),(0x1706,0x4f0f)]:need(word(final,addr)==value,f'final native field {addr:04X}')
 need(final[0x10f9]==0x3d and final[0x129b]==0 and final[0x1705]==0x10 and final[0x187c]==0x0e,'native progress, context, BGM and actor count')
 dest=a.destination_reference.read_bytes()
 for addr,count in [(0x1133,2),(0x1444,1),(0x1463,1),(0x1488,2)]:need(final[addr:addr+count]==dest[addr:addr+count],'native destination actor06 rebuilt')
 cpu=dict(row.split('\t',1)for row in(d/'final.state.tsv').read_text().splitlines())
 for k,v in {'cpu.k':1,'cpu.pc':0xc0da,'cpu.sp':0x1f14,'cpu.d':0x1200,'cpu.dbr':0,'cpu.irqSource':0}.items():need(int(cpu[k])==v,'safe terminal '+k)
 need(cpu['cpu.needNmi']=='false'and cpu['cpu.emulationMode']=='false','native terminal interrupt/mode')
 visual={'status':'PASS_EAST_NATIVE_SPEAKER_TARGET_AND_READABLE_TEXT','image_sha256':sha((d/'later_dialogue.png').read_bytes()),'observed':'Actor06 is visibly left of the boat and faces right. The cell48 native speech tail points toward actor06; the line わしのエメラルドをかえせ！！ is readable.','placement':{'actor_tile':'42:30','player_tile':'44:30','native30_operand':'48','cell_x':4,'cell_y':8},'method':'Actual saved actor-ready, later-dialogue and native-destination screenshots inspected; no generated or reconstructed image.'}
 files=['identity.json','prefix-result.json','result.json','prefix.trace.tsv','tail.trace.tsv','birds_first_transfer.png','actor_ready.png','actor06.oam','later_dialogue.png','final.png','final.ram','final.mss','final.oam','final.state.tsv']
 report={'status':'PASS_BOUNDED_CONTINUOUS_RIGHT_RETURN_ON_UNCHANGED_CURRENT_ROM','ROM_sha256':PINS['rom'],'source_state_sha256':PINS['state'],'source_ram_sha256':PINS['reference_ram'],'measured_total_frames':969,'nine_prefix':n,'later_actor_tail':t,'routes':routes,'inventory':{'fixture_only':True,'original_records':7,'added_records':9,'final_occupied_records':16,'final_free_records':46,'original7_preserved':True,'common124_sha256':sha(expected),'reserved4_preserved':True,'exact_new_record_writes':writes},'visual_review':visual,'process':{'executions':1,'exit_code':0,'diagnostics':0,'runner_seconds':180,'process_seconds':190,'total_frame_cap':1565,'state_loads':1,'observer_game_writes':0,'ROM_edits':0},'source_spans':i['source_spans'],'inputs':i['inputs'],'executed_files':i['executed_files'],'artifacts':{name:file_id(d/name)for name in files},'sources':{name:file_id(Path(__file__).with_name(name))for name in ['run.py','verify.py']},'limits':['Historical artificial B8=2 boat lineage; the prior acquisition preserves seven stones. Sixteen final occupied records are this fixture result, not a normal post-confiscation story specification.','One initial current-ROM contact load and continuous right return; no sea-route rerun, intermediate reload, initial RAM setup, or ROM change.','Nine selected86 events, driver/SPC acceptance, saved parameter/cache restoration and bounded native music activity are checked; no waveform/device identity or individual effect-KON isolation claim.','Right actor06 is13 source-protocol updates. Later scene emits no extra86; blue particles and separateEF/flash remain omitted.','Other branches, silent controls, west controls, interruptions, acceptance-to-return story, global regression, stable adoption and Unit10 are not newly tested.','Raw ROM/savestate/RAM/OAM/device-state buffers remain private; report contains hashes and selected gameplay counters only.']}
 text=json.dumps(report,ensure_ascii=False,indent=2)+'\n';need('/workspace/'not in text,'path-free public report');a.output.write_text(text)
 print(json.dumps({'status':report['status'],'frames':969,'report_sha256':sha(text.encode()),'dialogue_sha256':visual['image_sha256']}))
if __name__=='__main__':main()
