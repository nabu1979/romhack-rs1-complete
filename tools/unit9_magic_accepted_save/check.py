#!/usr/bin/env python3
"""Portable saved-only checker; revised after the historical native run.
Historical evidence stays private and immutable. Output has labels/hashes only.
Never start an emulator or modify any game input.
"""
import argparse,hashlib,json,re
from pathlib import Path
from run import PINS

def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def word(b,a):return int.from_bytes(b[a:a+2],'little')
def actors(b):
 return [dict(actor=i,xy=b[0x1127+2*i:0x1129+2*i].hex().upper(),settings=b[0x143e+i],kind=b[0x145d+i],event=word(b,0x147c+2*i))for i in range(6,19)]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--prepared',type=Path,required=True);ap.add_argument('--historical-evidence',type=Path,required=True)
 for k in PINS:ap.add_argument('--'+k,type=Path,help='Optional relocated private input; otherwise use the run manifest')
 for k in ['old_slot1_target','old_slot1_original','canonical_reset_load']:ap.add_argument('--'+k.replace('_','-')+'-log',type=Path,required=True)
 a=ap.parse_args();d=a.run.resolve();prepared=a.prepared.resolve()
 ids=json.loads((d/'identity.json').read_text());r=json.loads((d/'result.json').read_text())
 inputs={k:(getattr(a,k)or Path(ids['inputs'][k]['path'])).resolve()for k in PINS}
 for k,h in PINS.items():need(ids['inputs'][k]['sha256']==h and sha(inputs[k].read_bytes())==h,'Pinned input '+k)
 for n,h in ids['source'].items():need(sha((d/n).read_bytes())==h,'Executed source '+n)
 for n,h in ids['artifacts'].items():need(sha((d/n).read_bytes())==h,'Saved artifact '+n)
 need(ids['exit_code']==0 and not ids['process_timeout'],'Native process exit')
 need(ids['caps']==dict(frames=1700,initial_field=120,stable_field_frames=30,reset_frame=900,post_load_frames=180,runner_seconds=240,process_seconds=250),'Finite caps')
 need(r==dict(result='PASS_CURRENT_ACCEPTED_SIX_SAVE_LOAD',phase='field_after_load',frames=1537,saves=1,save_returns=1,loads=10,load_returns=10,title_loads=4,reset_requested=True,actual_load_frame=1357,menu_return_frame=783,stable_frames=109,first_visible_frame=-1,visible_original_six=0,map_calls=1,record_loads=2,menu_calls=1,sram_writes=5094,flag_writes=6,observer_game_writes=0,map=0x10f9,position=0x4a75,B8B9=0x2d,scope=0,depth=0,mode=0),'Exact terminal result')
 need((d/'launch.once').read_text()=='One bounded current accepted-scene persistence continuation. No rerun.\n','One-shot launch')
 obs=(d/'observer.lua').read_text()
 for bad in ['emu.write','emu.setState']:need(bad not in obs,'No game writes '+bad)
 need(obs.count('emu.loadSavestate(')==1 and obs.count('emu.reset(')==1,'Only one initial restore and one requested reset')
 need('if current_capture then capture.write' in obs and "assert(inside_exec" in obs,'Exec-only shared captures and same-boundary aliases')
 need('if terminal then return end' in obs and 'capture.finish' in obs,'First failure terminal path')
 ram={n:(d/(n+'.ram')).read_bytes()for n in ['entry','caller_return','field_before_save','save_entry','save_return','menu_return','field_after_menu','actual_load_entry','actual_load_return','load_field_return','final']}
 need(all(len(b)==0x20000 for b in ram.values()),'Whole WRAM snapshots')
 need(ram['entry']==inputs['ram'].read_bytes(),'Restored exact latest scene RAM')
 need([i for i,(x,y)in enumerate(zip(ram['entry'],ram['caller_return']))if x!=y]==[0x18fd],'Native epilogue only changes facing byte')
 need(ram['entry'][0x18fd]==0xc0 and ram['caller_return'][0x18fd]==0,'Native facing cleanup')
 for n in ['entry','caller_return','field_before_save','save_entry','save_return','menu_return','field_after_menu','actual_load_return','load_field_return','final']:
  b=ram[n];need(b[0x1135:0x1141]==b'\x80'*12,'Six remain hidden '+n)
  need(b[0x10f9]==0x2d and b[0x100b:0x100d]==bytes.fromhex('754a'),'Progress and position '+n)
  need(b[0x101d:0x1099]==b'\xff'*124,'Empty post-loss bag '+n)
 for n in ['entry','caller_return','field_before_save','save_entry','save_return','menu_return','field_after_menu']:
  b=ram[n];need(b[0x1445:0x144b]==b'\x08'*6 and b[0x1464:0x146a]==b'\x0a'*6 and b[0x148a:0x1496]==bytes.fromhex('ff00')*6,'Scene-created definition persists '+n)
 for n in ['load_field_return','final']:
  b=ram[n];need(b[0x1445:0x144b]==bytes(6) and b[0x1464:0x146a]==b'\x68'*6 and b[0x148a:0x1496]==bytes.fromhex('a802')*6,'Native sleeping definitions restored '+n)
  need(b[0x1133:0x1135]==bytes.fromhex('7f7f'),'Mage saved hidden position '+n)
 need(ram['load_field_return'][0x1880]==0x82,'Post-record-load mode snapshot')
 for n in ['field_before_save','field_after_menu','final']:
  b=ram[n];need(b[0x15e0]==0xf9 and b[0x129b]==b[0x1684]==0 and b[0x1ff10:0x1ff12]==bytes(2),'Stable field context '+n)
 saved=(d/'save_return.sram').read_bytes();initial=(d/'entry.sram').read_bytes();need(len(saved)==8192,'SRAM length')
 checksum=sum(word(saved,i)for i in range(0,0x9fc,2))&65535
 need(checksum==word(saved,0x9fc) and saved[0x9fe:0xa00]==bytes.fromhex('cdcd'),'Slot1 checksum and terminator')
 need(saved[0x800:0x9fc]==ram['save_entry'][0x1000:0x11fc]==ram['actual_load_return'][0x1000:0x11fc],'Exact persistent block native SAVE and LOAD')
 need(saved[0xa00:0x1e00]==initial[0xa00:0x1e00],'Unselected save slots unchanged')
 diff=[i for i,(x,y)in enumerate(zip(initial,saved))if x!=y];need(all(i<0xa00 or 0x1e00<=i<0x1e02 for i in diff),'Only selected slot and native header changed')
 for n in ['save_return','menu_return','field_after_menu','actual_load_entry','actual_load_return','load_field_return','final']:need((d/(n+'.sram')).read_bytes()==saved,'Saved SRAM retained '+n)
 need((d/'home/Saves/probe.srm').read_bytes()==saved,'Native backing SRAM retained')
 rows=[]
 for line in(d/'trace.tsv').read_text().splitlines():
  v=line.split('\t');rows.append(dict(frame=int(v[0]),tag=v[1],**dict(x.split('=',1)for x in v[2:])))
 bytag={x['tag']:x for x in rows};tags=[x['tag']for x in rows]
 order=['RESTORED_CURRENT_SCENE','NATIVE_CALLER_EPILOGUE_RETURN','STABLE_FIELD_BEFORE_SAVE','SAVE_ENTRY','SAVE_RETURN','FIELD_RETURN_AFTER_MENU','MENU_GFX_CALL','STABLE_FIELD_AFTER_MENU','CONSOLE_RESET_REQUEST','LOAD_10_ENTRY','LOAD_10_RETURN','NATIVE_RECORD_LOADER_FRESH','NATIVE_RECORD_LOADER_RESTORE','MAP_GFX_CALL','PASS_CURRENT_ACCEPTED_SIX_SAVE_LOAD']
 need([tags.index(x)for x in order]==sorted(tags.index(x)for x in order),'Native stage ordering')
 for i in range(1,11):need(bytag[f'LOAD_{i}_ENTRY']['a']==('0E00'if i==10 else f'{(i-1)%3:04X}'),'Preview and actual selector '+str(i))
 need(bytag['LOAD_10_RETURN']['frame']==1357 and bytag['PASS_CURRENT_ACCEPTED_SIX_SAVE_LOAD']['frame']-1357==180,'Actual LOAD plus180frames')
 need(bytag['PASS_CURRENT_ACCEPTED_SIX_SAVE_LOAD']['pc']=='00:893E','Final settled field input-loop CPU boundary')
 need(ram['actual_load_return'][0x15e0:0x15e2]==bytes(2),'LOAD restoration precedes map construction')
 writes=[l.split('\t')for l in(d/'sram_writes.tsv').read_text().splitlines()]
 need(len(writes)==5094 and all(607<=int(x[0])<=609 for x in writes),'Only native SAVE writes SRAM')
 need(all(int(x[1],16)<0x700a00 or 0x701e00<=int(x[1],16)<0x701e02 for x in writes),'SRAM write range')
 writers={'00:865B','00:8675','00:868D','00:8697','00:86A8','00:86C2','00:86D3','00:86EF','00:86F8','00:86FF','00:8728','00:872F','00:8736'}
 need({x[3]for x in writes}==writers,'Known native SAVE callback PCs')
 rom=(d/'probe.sfc').read_bytes();original=inputs['original'].read_bytes();need(sha(rom)==PINS['rom'],'ROM unchanged')
 source=[]
 for start,end,meaning in [(0x850,0x853,'Native SRAM-to-WRAM MVN instruction at00:8850; write callback reports following00:8853.'),(0xcfbd,0xcfd5,'Full-record DP80 test and BMI skip of native coordinate stores.'),(0xd0bf,0xd0d8,'Compressed FE-record DP80 test and BMI skip of native coordinate stores.'),(0xcf0d,0xcf23,'CF0D is common stream entry; CF1B is the FF terminator path, not a second reload.'),(0xc770c,0xc7729,'Original six universal00/0F and FE0F map records remain unfiltered.')]:
  need(rom[start:end]==original[start:end],'Original source '+hex(start));source.append(dict(file_start=f'{start:06X}',file_end=f'{end:06X}',sha256=sha(rom[start:end]),meaning=meaning))
 need(rom[0x850:0x853]==bytes.fromhex('540070'),'Native MVN bytes')
 need(rom[0xcfbd:0xcfc1]==bytes.fromhex('a5803010') and rom[0xd0bf:0xd0c3]==bytes.fromhex('a5803010'),'Restore coordinate skip branches')
 actorwrites=[l.split('\t')for l in(d/'actor_writes.tsv').read_text().splitlines()]
 loadxy=[x for x in actorwrites if int(x[0])==1357 and 0x1135<=int(x[3],16)<=0x1140]
 need(len(loadxy)==12 and {int(x[3],16)for x in loadxy}==set(range(0x1135,0x1141)) and all(x[4]=='00'and x[5]=='80'and x[6]=='00:8853'for x in loadxy),'Actual native LOAD copies all hidden coordinate bytes')
 log=(d/'stdout.log').read_text()+(d/'stderr.log').read_text();diagnostics=re.findall(r'Uninitialized memory read: \$(\w+)',log)
 need(len(diagnostics)==ids['diagnostics']==30,'Diagnostic count')
 need(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),'No observer error')
 comparison=[]
 for name in ['old_slot1_target','old_slot1_original','canonical_reset_load']:
  b=getattr(a,name+'_log').read_bytes();seq=re.findall(r'Uninitialized memory read: \$(\w+)',b.decode(errors='replace'));comparison.append(dict(name=name,sha256=sha(b),bytes=len(b),count=len(seq),addresses_in_order=seq,same_address_order=seq==diagnostics,byte_identical_log=b==log.encode()))
 need(all(x['same_address_order']and x['byte_identical_log']for x in comparison[:2]),'Two historical SAVE diagnostic log matches')
 need(comparison[2]['count']==16 and not comparison[2]['same_address_order'],'Canonical different diagnostic sequence')
 # Compare the newly prepared source to the immutable historical execution.
 need(prepared!=d and not(prepared/'launch.once').exists() and not(prepared/'result.json').exists(),'Preparation only, no second native run')
 prepids=json.loads((prepared/'identity.json').read_text())
 need(prepids['inputs']==ids['inputs'] and prepids['prior_source']==ids['prior_source'] and prepids['caps']==ids['caps'] and prepids['native_anchors']==ids['native_anchors'],'Prepared inputs/source/caps exactly reproduce historical preparation')
 for n in ['probe.sfc','observer.lua','capture.lua']:need((prepared/n).read_bytes()==(d/n).read_bytes(),'Prepared byte identity '+n)
 def normalized_config(path):
  text=path.read_text();match=re.search(r'\boutput=("(?:[^"\\]|\\.)*")',text);need(match is not None,'Config output field')
  output=json.loads(match.group(1));text=text.replace('output='+json.dumps(output),'output="<OUTPUT>"',1)
  old='capture_helper='+json.dumps(str(Path(output)/'capture.lua'));need(old in text,'Config helper under output')
  return text.replace(old,'capture_helper="<OUTPUT>/capture.lua"',1)
 normalized=normalized_config(d/'job.lua');need(normalized_config(prepared/'job.lua')==normalized,'Config equality after output-path-only normalization')
 historical=a.historical_evidence.read_bytes();need(sha(historical)=='49389fb2709a1807479e33d9e0bdeec0e8c6e53312ef8df75fe32e407abc1ac2','Original private evidence retained')
 need(a.output.resolve() not in {a.historical_evidence.resolve(),d/'identity.json'},'Do not overwrite historical evidence or run manifest')
 selected=['entry.ram','caller_return.ram','field_before_save.png','field_before_save.ram','save_entry.ram','save_return.sram','field_after_menu.png','field_after_menu.ram','actual_load_return.ram','load_field_return.ram','final.png','final.ram','final.mss','final.sram','trace.tsv','actor_writes.tsv','sram_writes.tsv','stdout.log','stderr.log']
 report=dict(status='BOUNDED_CURRENT_SCENE_SAVE_LOAD_HIDDEN_COORDINATES_PASS',runtime=r,inputs={k:{f:v[f]for f in ['sha256','bytes']}for k,v in ids['inputs'].items()},executed_source=ids['source'],caps=ids['caps'],saved_sram_sha256=sha(saved),slot1_checksum=f'{checksum:04X}',slot1_terminator='CDCD',selected_slot_changes=len(diff),persistent_block_exact=True,unselected_slots_unchanged=True,source=source,stages={n:dict(actors=actors(ram[n])[:7],map=f'{word(ram[n],0x15e0):04X}',position=ram[n][0x100b:0x100d].hex().upper(),B8B9=f'{ram[n][0x10f9]:02X}')for n in ['field_before_save','field_after_menu','actual_load_return','load_field_return','final']},stage_frames={n:bytag[n]['frame']for n in order},diagnostics=dict(count=30,addresses_in_order=diagnostics,historical_comparison=comparison,interpretation='Two historical SAVE logs match byte-for-byte; this does not establish a shared cause. Canonical reset-load differs. No additional runtime diagnostic investigation.'),artifacts={n:sha((d/n).read_bytes())for n in selected},interpretation='New native SAVE from the latest six-departure endpoint preserves8080 actor coordinates through menu return and title LOAD. Native LOAD reconstructs original sleeper definitions while retaining saved hidden coordinates. This is saved-state continuation, not proof of fresh-map flag filtering.',limits=['Historical130-write/Y/B entry lineage remains; this is not a new-game story path.','The current ROM still has universal original six map records; no Unit7/refusal/new flag/filter edits.','Trace labels NATIVE_RECORD_LOADER_FRESH and NATIVE_RECORD_LOADER_RESTORE name common entryCF0D and terminatorCF1B. record_loads2 is two observation points in one loader pass, not two map reloads.','FIELD_RETURN_AFTER_LOAD at1429 is data/context readiness during graphics MVN; final1537 at00:893E and its screenshot are the settled field evidence.','The actor-write journal retains matching raw callback addresses only and is not a complete mirror-normalized game-write audit. Saved RAM, native source and exact actualLOAD coordinate writes establish the stated result.','30 uninitialized-read diagnostics remain; no diagnostic-free/global regression claim.','No adjacent-map entry, route walking, Unit9 completion, stable fixture adoption, or Unit10 approval.'],checker_source_sha256=sha(Path(__file__).read_bytes()))
 report['post_run_portability']=dict(description='Only wrapper/checker portability changed after the completed native run. Observer/config/helper and all historical runtime artifacts remain unchanged.',additional_native_runs=0,historical_private_evidence_sha256=sha(historical),historical_run_manifest_sha256=sha((d/'identity.json').read_bytes()),prepared_only=True,prepared_rom_observer_helper_identical=True,config_output_path_only_normalization=True,normalized_config_sha256=sha(normalized.encode()),portable_tools={n:sha(Path(__file__).with_name(n).read_bytes())for n in ['run.py','check.py','observer.lua']})
 serialized=json.dumps(report,indent=2)+'\n'
 private_paths=[d,prepared,a.historical_evidence,*inputs.values(),*[getattr(a,k+'_log')for k in ['old_slot1_target','old_slot1_original','canonical_reset_load']]]
 for path in private_paths:need(str(path.resolve())not in serialized,'Public metadata contains private input location')
 need('"path":'not in serialized and re.search(r'"[^"\n]*":\s*"/',serialized)is None,'Public metadata contains a path field or absolute value')
 a.output.write_text(serialized);print(report['status'],r['frames'],'frames; diagnostics',len(diagnostics),'; SRAM',sha(saved),'; portable preparation verified')
if __name__=='__main__':main()
