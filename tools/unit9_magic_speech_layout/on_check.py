#!/usr/bin/env python3
"""Check one saved same-ROM native12 blink-on pair. Does not emulate."""
import argparse,csv,json
from pathlib import Path
from PIL import Image,ImageChops
from fixture import sha,need,SFC
from replay import PINS
from check import get,replay_ledger,trace_rows,protected_ranges

def main():
 p=argparse.ArgumentParser()
 for n in ['original','candidate','control','on-candidate','on-control','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--verify-only',action='store_true');a=p.parse_args();original=a.original.read_bytes();need(sha(original)==SFC,'original SFC pin');result={};private={}
 for side in ['candidate','control']:
  off=getattr(a,side);on=getattr(a,'on_'+side);before=(off/'final.ram').read_bytes();after=(on/'final.ram').read_bytes();ids=get(on/'identity.json');res=get(on/'result.json');meta=get(off/'build.json')
  need(ids['exit_code']==ids['diagnostic_count']==0 and ids['setup_game_writes']==0 and ids['same_ROM_parent_continuation'],'clean same-ROM zero-setup run')
  need(ids['frame_and_pump_cap']==5 and ids['runner_timeout_seconds']==30 and ids['process_timeout_seconds']==50,'authorized fixed caps')
  need((on/'probe.sfc').read_bytes()==(off/'probe.sfc').read_bytes()and sha((on/'probe.sfc').read_bytes())==meta['sha256'],'exact same-ROM continuation')
  inputs={'rom':on/'probe.sfc','parent_state':off/'final.mss','parent_ram':off/'final.ram','parent_result':off/'result.json','original':a.original,'observer':on/'observer.lua','capture_helper':on/'capture.lua','job':on/'job.lua'}
  for k,f in inputs.items():need(ids[k]==dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size),k+' exact input identity')
  for k,v in PINS.items():need(ids[k]['sha256']==v,k+' runtime pin')
  need((on/'observer.lua').read_bytes()==Path(__file__).with_name('on.lua').read_bytes(),'delivered observer exact')
  expected=dict(result='NATIVE12_BLINK_ON_DELIVERED',frames=4,pumps=4,nmi=4,rti=4,after_rti=4,tail_redraws=2,first_redraw_frame=2,writes=5098,phase=177,glyphs=0,window_generations=0,input_progress=0,stop_pc=0xdd14,sp=0x1f05)
  need(res==expected,'four delivered native12-only updates')
  reconstructed,last,writers,n=replay_ledger(on/'writes.tsv',before);need(reconstructed==after and n==5098,'entire auxiliary128KiB WRAM replay')
  need(after[0x129b:0x12a1]==before[0x129b:0x12a1]and after[0x1280:0x128f]==before[0x1280:0x128f],'same held script pointer/end and native window geometry')
  for lo,hi,name in protected_ranges():need(after[lo:hi]==before[lo:hi],name+' preserved')
  tr=trace_rows(on/'trace.tsv');redraw=[x for k,x in tr if k=='TAIL_REDRAW'];need([int(x['phase'],16)for x in redraw]==[0xb0,0xb1]and[int(x['nmi'])for x in redraw]==[2,3]and all(x['depth']=='0'for x in redraw),'native blink-on drawn before actual third/fourth NMI')
  need(len([x for k,x in tr if k=='NMI_AFTER_RTI'])==4,'actual NMI return boundaries')
  phase=[]
  with (on/'writes.tsv').open()as f:
   for x in csv.DictReader(f,delimiter='\t'):
    if x['address']=='0160B':phase.append([int(x['before'],16),int(x['value'],16),int(x['pc'],16)])
  need(phase==[[0xad+i,0xae+i,0x9a28]for i in range(4)],'exact AD->AE->AF->B0->B1 source-derived blink phase')
  im0=Image.open(off/'final.png').convert('RGB');im=Image.open(on/'final.png').convert('RGB');need(im.size==im0.size==(256,239),'actual PNGs')
  ax,ay,shape=(168,104,0)if side=='candidate'else(136,88,0x20);rows=[];expected_pixels=set();pairs=[]
  for i in range(16):
   dx,w=original[0x1e8a+shape+2*i:0x1e8a+shape+2*i+2];left=(ax+dx)&255;right=(ax+dx+w)&255;pairs +=[left,right]
   if left<=right:
    y=ay+i+7;rows.append([y,left,right]);expected_pixels.update((x,y)for x in range(left,right+1))
  start=0x10010+2*ay;need(after[start:start+32]==bytes(pairs),'visible on HDMA row bounds match unchanged source table')
  need(all(im.getpixel(p)==(214,214,247)for p in expected_pixels),'all actual tail pixels delivered')
  actual_pixels={(x,y)for y in range(239)for x in range(256)if im.getpixel((x,y))!=im0.getpixel((x,y))};need(actual_pixels==expected_pixels,'off-to-on image delta is exactly predicted tail; text/body/world remain pixel-identical')
  diff=ImageChops.difference(im,im0);need(rows[-1]==([122,179,183]if side=='candidate'else[106,136,140]),'source-native tailtip rendered at screenshot overscan+7')
  rom=(on/'probe.sfc').read_bytes();spans={}
  for name,lo,hi in [('original_tail_shapes',0x1e8a,0x1eca),('native_blink_loop',0x19f5,0x1a5e),('native_NMI_entry_RTI',0x488,0x4ac)]:need(rom[lo:hi]==original[lo:hi],name+' unchanged');spans[name]=dict(start=f'{lo:06X}',end_exclusive=f'{hi:06X}',sha256=sha(original[lo:hi]))
  result[side]=dict(runtime=res,own_ROM_sha256=ids['rom']['sha256'],parent_state_sha256=ids['parent_state']['sha256'],full_WRAM_reconstructed=True,zero_protected_transient_writes=True,actual_tail_pixel_rows=rows,off_to_on_changed_pixels=len(actual_pixels),off_to_on_difference_bbox=list(diff.getbbox()),body_text_world_pixels_unchanged=True,source_spans=spans,final_png_sha256=sha((on/'final.png').read_bytes()),native_HDMA='Channel0 enabled, indirect7F0000 table, indirect bank7F, mode1 toWH0/WH1(2126/2127); tail redrawn beforeNMI3/4, each following NMI and RTI actually completed before screenshot.')
  private[side]={f.name:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for f in sorted(on.iterdir())if f.is_file()and f.name!='probe.sfc'}
 report=dict(status='NATIVE12_BLINK_ON_VISIBLE_TAIL_PAIR_VERIFIED',sides=result,limits=['Own-ROM continuation of each successful layout-only first native12 off-phase saved state; no earlier story/body rerun.','No dialogue input, close15, B8, departures,337th interpreter opportunity, full041F integration or named-speaker claim.','Candidate adapts official direction0 geometric region using original native granularity; not pixel-perfect WSC equivalence.'])
 if a.verify_only:need(get(a.out)==report,'saved blink-on report equality')
 else:a.out.write_text(json.dumps(report,indent=2)+'\n');a.out.with_suffix('.private-artifacts.json').write_text(json.dumps(private,indent=2)+'\n')
 print(json.dumps(dict(status=report['status'],pixels={s:result[s]['off_to_on_changed_pixels']for s in result},tip={s:result[s]['actual_tail_pixel_rows'][-1]for s in result})))
if __name__=='__main__':main()
