#!/usr/bin/env python3
"""Verify the single saved continuous run; export metadata only, no runtime."""
from pathlib import Path
import argparse,json
from run_continuous import combine,ROM,NINE_OBSERVER,TAIL_OBSERVER
from capture_seam import syntax,PINS
from tail_fixture import sha,need
def read(p):return json.loads(p.read_text())
def identity(p):return dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
def word(b,a):return int.from_bytes(b[a:a+2],'little')
def main():
 p=argparse.ArgumentParser()
 for n in ['run','component','rom','state','entry_ram','destination_reference','core','runner','nine_observer','nine_build','tail_build','output']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=p.parse_args();d=a.run;here=Path(__file__).parent;i=read(d/'identity.json');n=read(d/'prefix-result.json');t=read(d/'result.json')
 need(sha(a.rom.read_bytes())==ROM and(d/'probe.sfc').read_bytes()==a.rom.read_bytes(),'same unchanged ROM')
 for key,path in [('state',a.state),('reference_ram',a.entry_ram),('core',a.core),('runner',a.runner)]:need(sha(path.read_bytes())==PINS[key],'pinned '+key)
 files={'rom':a.rom,'state':a.state,'reference_ram':a.entry_ram,'destination_reference':a.destination_reference,'core':a.core,'runner':a.runner,'nine_observer':a.nine_observer,'nine_build':a.nine_build,'tail_build':a.tail_build,'tail_observer':here/'observe_tail.lua','runner_source':here/'run_continuous.py','observer':d/'observe.lua','job':d/'job.lua','helper':d/'capture.lua'}
 for key,path in files.items():need(identity(path)==i['inputs'][key],'executed input '+key)
 need((d/'observe.lua').read_text()==combine(a.nine_observer.read_text(),(here/'observe_tail.lua').read_text()),'exact reused observer composition')
 for f in ['observe.lua','job.lua','capture.lua']:syntax(d/f)
 for key,value in {'exit_code':0,'diagnostics':0,'ROM_edits':0,'state_loads':1,'intermediate_state_swaps':0,'observer_game_writes':0,'prefix_frame_cap':128,'nine_update_cap':667,'nine_frame_cap':669,'tail_frame_cap':768,'total_frame_cap':1565,'runner_seconds':180,'process_seconds':190}.items():need(i[key]==value,'process '+key)
 need('Uninitialized memory read' not in(d/'runner.log').read_text(),'no diagnostic output')
 need(n['result']=='PASS_CONTINUOUS_NINE_PREFIX' and t['result']=='PASS_CONTINUOUS_RETURN_VISUAL_REVIEW_PENDING','functional results')
 for key,value in {'frames':516,'pumps':480,'sweeps':480,'nmi':480,'rti':480,'irq':0,'native47':108,'native4a':9,'boarding_calls':1,'pre_move_calls':1,'terrain_suffix_calls':1,'logical08':9,'sound_requests':9,'driver_returns':9,'SPC_acceptances':9,'grant_writes':18,'player_coordinate_writes':2}.items():need(n[key]==value,'nine '+key)
 need(sum(n['actor_tile_writes'].values())==175 and len(n['actor_completions'])==9 and max(n['actor_completions'].values())==480,'all nine route completions')
 for key,value in {'total_frames':952,'frames':436,'actor_updates':13,'sweeps':13,'nmi':13,'rti':13,'native47':12,'native4a':1,'outward_calls':1,'player_coordinate_writes':1,'new86_requests':0,'record_loads':1,'oam_clears':1,'motion_initializations':1,'destination_draws':19,'map':21,'hero':0x4e42,'B8B9':0x3d,'scope':0,'setup_game_writes':0,'continuous':True}.items():need(t[key]==value,'later actor '+key)
 need(t['total_frames']==n['frames']+t['frames'],'one continuous frame count')
 trace=(d/'prefix.trace.tsv').read_text();tags=['LEGACY_NPC_CALL_RESTORED','ORDINARY_HIDDEN_BEFORE_BOARDING','NATIVE_BOARDING','TERRAIN_RECOMPUTED','PREMOVE_DRAINED','NINE_RECORDS_READY','NINE_HIDDEN_EMPTY_BEFORE_GRANT','GRANT_BEGIN','EXISTING_TEXT_EXIT_TAIL','CONTINUOUS_PREFIX_HANDOFF'];pos=[trace.index(tag)for tag in tags];need(pos==sorted(pos)and'FAIL_'not in trace,'prefix order')
 tail=(d/'tail.trace.tsv').read_text();tags=['CONTINUOUS_POST_NINE_TAIL_ENTRY','CPU_TRANSITION_FROM_UNFETCHED_SEAM','ACTOR06_VISIBLE_LEFT_FACING','NATIVE30_B8_APPLIED','LATER_DIALOGUE_IMAGE','NATIVE_FINAL_OUTWARD_STEP','OUTWARD_FINISHED_BEFORE0072','PASS_CONTINUOUS_RETURN_VISUAL_REVIEW_PENDING'];pos=[tail.index(tag)for tag in tags];need(pos==sorted(pos)and'FAIL_'not in tail,'tail order')
 need('516\t480\tCONTINUOUS_PREFIX_HANDOFF\t00:A0A5' in trace and tail.startswith('0\t0\tCONTINUOUS_POST_NINE_TAIL_ENTRY\t00:A0A5'),'same live handoff')
 comparison={}
 for f in ['actor_ready.png','later_dialogue.png','final.png','final.ram','final.oam']:
  comparison[f]=(d/f).read_bytes()==(a.component/f).read_bytes();need(comparison[f],'reviewed component endpoint '+f)
 review=read(a.component/'visual-review.json');need(review['result']=='PASS_WEST_SPEAKER_TARGET_AND_READABLE_TEXT'and review['image_sha256']==sha((d/'later_dialogue.png').read_bytes()),'reviewed same actual dialogue image')
 final=(d/'final.ram').read_bytes();need(len(final)==0x20000 and word(final,0x1702)==0x4f0f and word(final,0x1706)==0x4f0f,'final native BGM parameter pair/cache')
 need(word(final,0x100b)==0x4e42 and word(final,0x15e0)==0x15 and final[0x10f9]==0x3d and word(final,0x1ff10)==0 and final[0x129b]==0 and word(final,0x180a)==0 and word(final,0x18f6)==0,'native endpoint and cleanup')
 for index,sid in enumerate([0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]):need(final[0x101d+2*index:0x101f+2*index]==bytes([sid,1]),'nine granted items retained')
 artifacts=['identity.json','prefix-result.json','result.json','prefix.trace.tsv','tail.trace.tsv','birds_first_transfer.png','actor_ready.png','later_dialogue.png','final.png','final.ram','final.mss','final.oam','final.state.tsv']
 result=dict(status='PASS_CONTINUOUS_WEST_RETURN_ON_OWN_UNCHANGED_ROM',ROM_sha256=ROM,lineage='One initial verified historical pre-grant NPC_CALL state with artificial B8=2 and empty bag. The latest speaker ROM runs continuously; no intermediate state swap or observer PC/RAM write.',measured_total_frames=952,nine_prefix=n,later_actor_tail=t,process=dict(exit_code=0,diagnostics=0,runner_seconds=180,outer_seconds=190,total_frame_cap=1565),visual_review=dict(status='PASS_READABLE_TEXT_AND_SEMANTIC_SPEAKER_TARGET',method='Actual continuous screenshot inspected; pixel-identical to the reviewed corrected component image.',dialogue_sha256=review['image_sha256']),identical_component_artifacts=comparison,inputs=i['inputs'],artifacts={f:identity(d/f)for f in artifacts},checker=identity(Path(__file__)),limits=['West-entry artificial legacy lineage only; no long normal-story traversal or east-side runtime.','Accepted six-scene integration remains separate from this return fixture.','Blue particles and separate EF/flash are omitted; native86 remains at the nine transfer beats.','No new common hook, persistent RAM, stable adoption, Unit7/refusal/B8 semantics change or Unit10 work.','No complete device/audio waveform identity claim.'])
 a.output.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':result['status'],'sha256':sha(a.output.read_bytes())}))
if __name__=='__main__':main()
