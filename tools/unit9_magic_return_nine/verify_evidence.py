#!/usr/bin/env python3
"""Saved-artifact verification and metadata export. No emulation or raw-state export."""
from pathlib import Path
import argparse,json
from fixture import build,sha,need,BASE,WSC
from run import syntax,PINS

def load(p):return json.loads(p.read_text())
def artifact(p):return {'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}
def fields(p):return dict(x.split('\t',1)for x in p.read_text().splitlines())
def main():
 ap=argparse.ArgumentParser()
 for n in ['work','base','wsc','output']:ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();root=a.work;base=a.base.read_bytes();wsc=a.wsc.read_bytes();need(sha(base)==BASE and sha(wsc)==WSC,'ROM inputs')
 runs={};rams={};devices={};builds={}
 for side in ['candidate','control']:
  p=root/('run3-'+side);r=load(p/'result.json');identity=load(p/'identity.json');rom,m=build(base,wsc,side)
  need((p/'probe.sfc').read_bytes()==rom,'exact reproducible '+side+' ROM');builds[side]=m
  need(r['result']=='PASS_UNIFIED_NINE_RETURN_COMPONENTS'and identity['exit_code']==identity['diagnostics']==0,'runtime terminal/process status')
  need(r['frames']==708 and r['pumps']==r['sweeps']==r['nmi']==r['rti']==480 and r['irq']==0,'observed counters')
  need(r['boarding_calls']==r['pre_move_calls']==r['terrain_suffix_calls']==1 and r['player_coordinate_writes']==2,'native entry protocol')
  need(r['native47']==108 and r['native4a']==9 and r['logical08']==9 and sum(r['actor_tile_writes'].values())==175,'native routes')
  need(r['grant_writes']==18 and r['map']==0x15 and r['hero']==0x4e42 and r['B8B9']==0x3d and r['scope']==0,'late grant/native exit')
  need(r['record_loads']==r['motion_initializations']==r['oam_clears']==1 and r['destination_draws']==25,'destination reconstruction')
  count=9 if side=='candidate'else 0;need(r['sound_requests']==r['driver_returns']==r['SPC_acceptances']==count and r['lower_music_KON']==9,'selected sound/control/music evidence')
  need(not r['later_actor06_staged']and r['setup_game_writes']==0,'scope limits')
  need(identity['inputs']['state']['sha256']==PINS['state']and identity['inputs']['reference_ram']['sha256']==PINS['reference_ram'],'legacy input lineage')
  for name in ['observe.lua','capture.lua','job.lua']:syntax(p/name)
  need(sha((p/'observe.lua').read_bytes())==identity['inputs']['observer']['sha256']and sha((p/'capture.lua').read_bytes())==identity['inputs']['helper']['sha256'],'observer/helper identity')
  ram=(p/'final.ram').read_bytes();need(len(ram)==0x20000 and ram[0x101d:0x102f]==bytes.fromhex('2601e001e101e201e301e401e601e801e901'),'nine item records')
  need(ram[0x187c]==0x0e and ram[0x1135:0x1137]==bytes.fromhex('3f44')and ram[0x1445]==0x11 and ram[0x1464]==0x12,'rebuilt native actor07')
  d=fields(p/'final.state.tsv');need((int(d['cpu.k']),int(d['cpu.pc']),int(d['cpu.sp']))==(1,0xc0da,0x1f14),'safe native terminal exec')
  trace=(p/'trace.tsv').read_text().splitlines();timing={}
  for label in ['NINE_HIDDEN_EMPTY_BEFORE_GRANT','GRANT_BEGIN','EXISTING_TEXT_EXIT_TAIL','DESTINATION_RECORDS']:
   row=[x.split('\t')for x in trace if '\t'+label+'\t'in x];need(len(row)==1,'unique '+label);timing[label]={'frame':int(row[0][0]),'update':int(row[0][1])}
  need(timing['NINE_HIDDEN_EMPTY_BEFORE_GRANT']==timing['GRANT_BEGIN']==timing['EXISTING_TEXT_EXIT_TAIL']=={'frame':516,'update':480},'grant ordered after completion')
  need(trace.index(next(x for x in trace if '\tNINE_HIDDEN_EMPTY_BEFORE_GRANT\t'in x))<trace.index(next(x for x in trace if '\tGRANT_BEGIN\t'in x)),'completion precedes grant')
  runs[side]={'result':r,'process_exit':identity['exit_code'],'diagnostics':identity['diagnostics'],'input_identity':identity['inputs'],'timing':timing,'artifacts':{n:artifact(p/n)for n in ['result.json','identity.json','trace.tsv','final.ram','final.mss','final.png','final.oam','final.state.tsv','birds_first_transfer.png']}}
  rams[side]=ram;devices[side]=d
 for key in ['actor_completions','actor_tile_writes','publication_counts','transfer_events','frames','pumps','grant_writes']:
  need(runs['candidate']['result'][key]==runs['control']['result'][key],'matching pair '+key)
 delta=[i for i,(x,y)in enumerate(zip(rams['candidate'],rams['control']))if x!=y];need(delta==[],'whole final WRAM equality')
 need(all(r[0x1702:0x1704]==bytes.fromhex('0f4f')and r[0x1706:0x1708]==bytes.fromhex('0f4f')for r in rams.values()),'restored destination BGM parameters')
 equal={n:(root/'run3-candidate'/n).read_bytes()==(root/'run3-control'/n).read_bytes()for n in ['final.png','final.oam','birds_first_transfer.png']};need(all(equal.values()),'render equality')
 device_delta=sorted(k for k in devices['candidate']if devices['candidate'][k]!=devices['control'][k]);non_spc=[k for k in device_delta if not k.startswith('spc.')]
 need(non_spc==['cpu.cycleCount','internalRegisters.aluMulDiv.prevCpuCycle'],'only cumulative non-SPC timing differs')
 historical=load(root/'run1-candidate/result.json');old_identity=load(root/'run1-candidate/identity.json');need(historical['result']=='FAIL_AUDIO_ABI_ps'and historical['frames']==104 and historical['pumps']==68 and historical['grant_writes']==0,'historical failure retained')
 need(old_identity['exit_code']==old_identity['diagnostics']==0,'historical safe terminal')
 offline=load(root/'offline-check-parameters-fixed.json');need((root/'offline-check-parameters-fixed.json').read_bytes()==(root/'offline-check-parameters-fixed.optimized.json').read_bytes(),'normal/O offline equality')
 need(all(v['model_updates']==663 for v in offline['results'].values())and offline['negative_checks']==90,'offline evidence')
 need(base[0x201b8:0x201bf]==bytes.fromhex('a6028e42218606'),'native audio parameter send/cache source')
 previous_rams={side:(root/('run2-'+side)/'final.ram').read_bytes()for side in ['candidate','control']}
 previous_delta=[i for i,(x,y)in enumerate(zip(previous_rams['candidate'],previous_rams['control']))if x!=y]
 need(previous_delta==[0x1703,0x1707],'run2 residual remains preserved')
 previous={'status':'FUNCTIONAL_PAIR_PASS_WITH_DESTINATION_BGM_PARAMETER_DIFFERENCE','difference_addresses':[f'{i:05X}'for i in previous_delta],'candidate_values':[previous_rams['candidate'][i]for i in previous_delta],'control_values':[previous_rams['control'][i]for i in previous_delta],'metadata_before_fix':artifact(root/'verified-evidence.before-parameter-restore.json'),'results':{side:load(root/('run2-'+side)/'result.json')for side in ['candidate','control']},'final_RAM_hashes':{side:sha(data)for side,data in previous_rams.items()}}
 report={'status':'PASS_NINE_RETURN_COMPONENTS_AND_NATIVE_AUDIO_PARAMETER_RESTORATION','base_sha256':BASE,'wsc_sha256':WSC,'builds':{k:v['sha256']for k,v in builds.items()},'runs':runs,'pair_checks':{'route_and_grant_timings_equal':True,'render_artifacts_equal':equal,'whole_WRAM_equal':True,'WRAM_difference_count':len(delta),'WRAM_difference_addresses':[f'{i:05X}'for i in delta],'destination_BGM_parameter_equal':True,'main_CPU_logical_state_equal':True,'device_difference_count':len(device_delta),'device_difference_fields':device_delta,'device_difference_values_exported':False},'audio_parameter_finding':{'observed':'Corrected candidate/control both end with request pair$1702/$1703=0F4F, cached pair$1706/$1707=0F4F and BGM ID10.','source':{'file_start':'0201B8','file_end_exclusive':'0201BF','sha256':sha(base[0x201b8:0x201bf]),'meaning':'Native LDX $02; STX $2142; STX $06 sends and caches the 16-bit parameters from $1702/$1703 when starting BGM.'},'classification':'The caller saves the incoming pair on two temporary stack bytes and restores it after the native driver acknowledges the unchanged018611F8 packet. Native cache/APU ports are not directly changed by the restoration.','limit':'Destination music parameters now match; bit-identical audio is not claimed. Upper-voice KON also includes BGM reuse; counts are not isolated effect counts.'},'previous_audio_parameter_residual':previous,'historical_failure':{'result':historical,'identity':old_identity,'diagnosis':load(root/'audio-status-diagnosis.json')},'offline':{'sha256':sha((root/'offline-check-parameters-fixed.json').read_bytes()),'model_updates':663,'source_conservative_update_cap':667,'actual_updates':480,'negative_checks':90},'pre_output_failures':load(root/'preparation-history.json')['failures'],'verified_FF_windows':load(root/'preparation-history.json')['verified_FF_windows'],'stack_contract':{'controller_local_bytes':40,'native_sweep_saved_bytes':21,'audio_parameter_temporary_bytes':2,'audio_existing_status_bytes':1,'conditional_audio_plus_NMI_floor':'1EAC','guarded_field_floor':'1EA8','minimum_observed_callback_SP':'1EBC'},'audio_parameters_restored_after_each_effect':True,'tools':{f.name:sha(f.read_bytes())for f in Path(__file__).parent.iterdir()if f.is_file()},'limits':['Historical compatible legacy NPC_CALL with artificial B8=2/B9=D and empty bag; no current-ROM full-story claim.','Normal native boarding and its exact terrain suffix were measured before the official left pre-move; both sides preserve player/boat state through birds.','Later F4 actor06 speaker/staging remains unfinished. Blue particles are omitted by user choice.','Runtime processes and component AC, including destination music parameter equality, passed. No stable adoption is claimed.','Raw ROM/state/SPC/audio buffers remain private. This export contains hashes, counters, selected gameplay/command fields and difference field names only.','Only the supplied west-side legacy entry was run; the source-selected right branch was not runtime-tested. No further runtime followed the final corrected pair.']}
 a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'sha256':sha(a.output.read_bytes()),'WRAM_differences':report['pair_checks']['WRAM_difference_addresses']}))
if __name__=='__main__':main()
