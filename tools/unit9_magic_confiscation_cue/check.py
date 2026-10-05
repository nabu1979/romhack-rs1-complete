#!/usr/bin/env python3
"""Saved-evidence check; no emulator execution and no private payload export."""
import argparse,copy,json
from pathlib import Path
from PIL import Image,ImageChops
from build import build,BASE
from prefix_fixture import sha,need

def positive(result,audio,side):
 need(result['result']=='ACCEPTED_SCENE_CONNECTED_RETURN','positive return')
 need(result['wake_updates']==337 and result['departure_updates']==344 and result['counts']['b8_writes']==1 and result['counts']['cue_verified']==1,'required scene')
 need(0<result['frames']<=2100,'frame cap');need(result['non_target_gates']>0 and result['counts']['departure_publications']==22,'actual delegation/publications')
 n=int(side=='candidate');need(audio['requests']==audio['accepted']==n,'selected cue once')
 need(audio['parameter_pair']==audio['BGM_cache']==0x4f0f and audio['BGM']==0x10 and audio['music_kon']>0 and audio['cgram_writes']==0,'audio/display cleanup')
 need(not n or audio['effect_mask']==0xc0 and 0<audio['effect_events'] and audio['last_effect_frame']<audio['final_frame']-600,'selected effect evidence')

def main():
 p=argparse.ArgumentParser()
 for n in ['work','base','stable','original','wsc','reference','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();inputs=[getattr(a,n).read_bytes()for n in ['base','stable','original','wsc']];need(sha(inputs[0])==BASE,'base pin')
 summary={};artifacts={};frames={};roms={}
 for side in ['candidate','control']:
  d=a.work/side;b,m=build(*inputs,side);need(b==(d/'probe.sfc').read_bytes(),'exact source rebuild '+side);roms[side]=b
  need(not(d/'FAIL.json').exists(),'no failure artifact')
  ids=json.loads((d/'identity.json').read_text());need(ids['exit_code']==ids['diagnostic_count']==0,'native process success')
  need(ids['frame_cap']==2100 and ids['runner_seconds']==600 and ids['process_seconds']==620,'finite run caps')
  for n,h in ids['executed_files'].items():need(sha((d/n).read_bytes())==h,'executed identity '+n)
  need((d/'observer.lua').read_bytes()==Path(__file__).with_name('observer.lua').read_bytes(),'executed observer is current')
  r=json.loads((d/'result.json').read_text());u=json.loads((d/'audio_result.json').read_text());positive(r,u,side)
  lines=(d/'boundaries.tsv').read_text().splitlines();tags=[s.split('\t')[0]for s in lines]
  order=['CUE_ENTRY','CUE_AUDIO_RESTORED','CUE_BLACK','CUE_VISUAL_RESTORED','WAKE_ENTRY_NATIVE_LOSS_COMPLETE','SPEECH_DISPATCH_AFTER_337','QUEUES_AFTER_NATIVE15','LATE_B8_SETTER_DISPATCH','ORIGINAL_CALLER_RETURN'];need([tags.index(k)for k in order]==sorted(tags.index(k)for k in order),'source/runtime order')
  marks={k:dict(v.split('=',1)for v in lines[tags.index(k)].split('\t')[1:])for k in order};need(int(marks['CUE_VISUAL_RESTORED']['frame'])-int(marks['CUE_ENTRY']['frame'])==39,'actual39frame pulse')
  before=Image.open(d/'cue_before.png').convert('RGB');black=Image.open(d/'cue_black.png').convert('RGB');after=Image.open(d/'cue_restored.png').convert('RGB');need(black.getbbox()is None,'entire black image');need(ImageChops.difference(before,after).getbbox()is None,'exact original image restored')
  entry=(d/'cue_before.ram').read_bytes();rest=(d/'cue_restored.ram').read_bytes();final=(d/'final.ram').read_bytes();spc=(d/'final_audio.spcram').read_bytes()
  need(entry[0x101d:0x1099]==bytes([255])*124 and entry[0x1133:0x1135]!=b'\x7f\x7f','removed before cue/hide afterwards');need(rest[0x101d:0x1099]==entry[0x101d:0x1099]and rest[0x1133:0x1135]==entry[0x1133:0x1135],'pulse does not transfer or hide')
  need(final[0x1700]==0 and final[0x1702:0x1704]==entry[0x1702:0x1704] and final[0x1705:0x1708]==entry[0x1705:0x1708],'native audio inactive/parameters/cache')
  need(spc[0x8f]==0,'no active effect voice ownership at final')
  need(final[0x10f9]==0x2d and final[0x1ff10:0x1ff12]==bytes(2),'scope closed/late B8')
  prior_pixels={}
  for n in ['wake_entry','speech','formation','all_hidden','final']:
   x=Image.open(d/(n+'.png')).convert('RGB');y=Image.open(a.reference/(n+'.png')).convert('RGB');prior_pixels[n]={'different_pixels':sum(i!=j for i,j in zip(x.get_flattened_data(),y.get_flattened_data())),'bbox':ImageChops.difference(x,y).getbbox()}
  old=(a.reference/'final.ram').read_bytes()
  for start,end in [(0,0x100),(0x100b,0x100d),(0x101d,0x1099),(0x1127,0x1165),(0x10f9,0x10fa)]:need(final[start:end]==old[start:end],'protected predecessor final state '+hex(start))
  need(len((d/'setup_writes.tsv').read_text().splitlines())==131,'exact established130setup writes')
  need((d/'observer.lua').read_text().count('emu.write(')==1,'only declared endpoint writer')
  summary[side]={'rom_sha256':sha(b),'result':r,'audio':u,'marks':{k:int(v['frame'])for k,v in marks.items()},'SPC_final_effect_mask':spc[0x8f],'cue_before_restored_pixel_identical':True,'predecessor_pixel_differences':prior_pixels,'exit_code':0,'diagnostics':0,'gateway_bytes':m['prefix_metadata']['bridge_bytes'],'helper_bytes':98,'changed_bytes_from_base':m['changed_bytes']}
  artifacts[side]={f.name:sha(f.read_bytes())for f in d.iterdir()if f.is_file()and f.suffix in ['.ram','.png','.mss','.dsp','.spcram','.tsv','.json','.lua','.sfc']}
 # Whole RAM differences are recorded, never silently hidden by stack masks.
 c=(a.work/'candidate'/'final.ram').read_bytes();h=(a.work/'control'/'final.ram').read_bytes();diff=[{'offset':i,'candidate':x,'control':y}for i,(x,y)in enumerate(zip(c,h))if x!=y]
 need(all(i['offset']==0x1701 or 0x1e00<=i['offset']<=0x1f14 for i in diff),'only inactive request ID/dead stack may differ')
 for n in ['cue_before','cue_black','cue_restored','wake_entry','speech','formation','all_hidden','final']:need((a.work/'candidate'/(n+'.png')).read_bytes()==(a.work/'control'/(n+'.png')).read_bytes(),'pair picture '+n)
 rd=[i for i,(x,y)in enumerate(zip(roms['candidate'],roms['control']))if x!=y];need(all(0x7fdc<=i<0x7fe0 or 0x11e32c<=i<0x11e32f for i in rd),'pair differs only checksum/one3byte sound branch')
 negatives=[]
 r=summary['candidate']['result'];u=summary['candidate']['audio']
 for group,key,value in [('r','frames',2101),('r','wake_updates',336),('r','departure_updates',343),('r','non_target_gates',0),('u','requests',2),('u','accepted',0),('u','parameter_pair',0x2f0f),('u','BGM_cache',0x2f0f),('u','cgram_writes',1),('u','last_effect_frame',u['final_frame'])]:
  rr,uu=copy.deepcopy(r),copy.deepcopy(u);(rr if group=='r'else uu)[key]=value
  try:positive(rr,uu,'candidate')
  except ValueError:negatives.append(group+'.'+key)
  else:raise ValueError('negative accepted '+key)
 builder_negatives=[]
 for j,name in enumerate(['base','stable','original','wsc']):
  bad=inputs.copy();x=bytearray(bad[j]);x[0]^=1;bad[j]=bytes(x)
  try:build(*bad,'candidate')
  except ValueError:builder_negatives.append(name)
  else:raise ValueError('builder negative accepted '+name)
 old=(a.reference/'final.ram').read_bytes();baseline_diff=[{'offset':i,'candidate':x,'predecessor':y}for i,(x,y)in enumerate(zip(c,old))if x!=y]
 report={'status':'BOUNDED_SINGLE_CONFISCATION_CUE_PASS','selected_packet_hex':'01960F2F','native_pulse_script_hex':'0FF114010FF01401','cue_placement':'After8native removals, before unchanged Mage hide/0174/loss dialogue','helper_owned_stack_bytes':12,'cue_entry_SP':'1F03','driver_call_SP':'1EF7','new_persistent_RAM':0,'new_common_hook':False,'original_first_MiB_changes':'checksum4bytes only','prior_EE_EF_placeholders':'None: existing accepted subset already omitted both requests','source_after_run_changes':'Only additional FF/nonoverlap/exact-insertion guards and corrected unused continuation metadata; source rebuild matches both executed ROMs. Observer unchanged.','base_sha256':BASE,'runs':summary,'candidate_control_final_WRAM_differences':diff,'candidate_control_ROM_difference_offsets':rd,'semantic_negatives_rejected':negatives,'builder_negatives_rejected':builder_negatives,'candidate_predecessor_final_WRAM_differences':baseline_diff,'source_sha256':{f.name:sha(f.read_bytes())for f in Path(__file__).parent.iterdir()if f.suffix in ['.py','.lua']},'artifact_hashes':artifacts,'limits':['Temporary Unit9 PoC; stable/Unit10 production adoption not performed.','Prepared130write endpoint plus nativeY/B graphics reload; not natural story.','Control keeps the same native dark pulse and skips the selected audio; existing no-fade primitive pair remains historical evidence.','One native SFC dark pulse, not WSC white-flash timing/pixel parity.','No PCM/waveform identity or new subjective sound verdict.','Full scene1725versus predecessor1695frames;5 checkpoint images and50final RAM bytes differ, fully enumerated. Protected equipment/inventory/hero/all actor coordinates/B8 match. The differences are not all causally attributed to elapsed time; no predecessor pixel/device identity claimed.','Fail self-loops are fail-closed debug stops watched by observer/caps, not safe general fallback; no helper fail reached in the canonical pair.','Recovery code unchanged except acceptance-end operands; no new nine-bird runtime matrix.','Final request ID96 and SPC request bytes may remain as inactive residue; command1700 and active effect mask8F are0.']}
 a.output.write_text(json.dumps(report,indent=2)+'\n');public={k:v for k,v in report.items()if k!='artifact_hashes'};public['full_evidence_sha256']=sha(a.output.read_bytes());a.output.with_name('public-evidence.json').write_text(json.dumps(public,indent=2)+'\n');print(json.dumps({'status':report['status'],'candidate_sha256':summary['candidate']['rom_sha256'],'pair_final_WRAM_differences':len(diff),'negatives':len(negatives)},sort_keys=True))
if __name__=='__main__':main()
