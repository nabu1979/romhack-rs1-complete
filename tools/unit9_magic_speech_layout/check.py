#!/usr/bin/env python3
"""Saved-artifact/source checker. No emulator launch; safe under python -O."""
import argparse,csv,json
from collections import Counter
from pathlib import Path
from PIL import Image,ImageChops
from fixture import *
from replay import PINS

def get(p):return json.loads(p.read_text())
def trace_rows(p):
 return [(z[0],dict(x.split('=',1)for x in z[1:]))for line in p.read_text().splitlines()if(z:=line.split('\t'))]
def replay_ledger(p,initial):
 r=bytearray(initial);counts=Counter();last={};writes=0
 with p.open()as f:
  for x in csv.DictReader(f,delimiter='\t'):
   a=int(x['address'],16);v=int(x['value'],16);old=int(x['before'],16);pc=int(x['pc'],16)
   need(0<=a<len(r)and 0<=v<=255 and old==r[a],'normalized raw-before exact WRAM replay')
   
   if old!=v:
    need(not any(lo<=a<hi for lo,hi,_ in protected_ranges()),'protected domain has no transient mutation')
   r[a]=v;last[a]=pc;counts[pc]+=1;writes+=1
 return bytes(r),last,counts,writes

def protected_ranges():
 out=[(0x100b,0x100d,'playerXY'),(0x1015,0x1019,'currency'),(0x101d,0x1099,'inventory'),(0x10f0,0x1100,'progress_flags'),(0x129b,0x129c,'native_pending'),(0x129e,0x12a1,'script_bank_and_root_end'),(0x1883,0x1888,'original_pending'),(0xa300,0xa310,'original_pending_aux'),(0x1ff00,0x1ff42,'private_existing_flags')]
 for i in range(7,13):
  for start,size,name in [(0x1127+2*i,2,'XY'),(0x1165+i,1,'cursor'),(0x1400+i,1,'motion'),(0x143e+i,1,'facing'),(0x145d+i,1,'graphics'),(0x147c+2*i,2,'definition'),(0x14ba+2*i,2,'move'),(0x14f8+2*i,2,'interpolation'),(0xa400+16*i,16,'queue')]:out.append((start,start+size,f'actor{i:02X}_{name}'))
 return out

def main():
 p=argparse.ArgumentParser()
 for n in ['base','stable','original','wsc','contract','state','reference-ram','candidate','control','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--verify-only',action='store_true');a=p.parse_args();base=a.base.read_bytes();stable=a.stable.read_bytes();original=a.original.read_bytes();wsc=a.wsc.read_bytes();ram=a.reference_ram.read_bytes();contract=a.contract.read_bytes()
 need(sha(a.state.read_bytes())==STATE,'source state identity');source=source_check(original,wsc,stable,contract,ram)
 for sp in source['spans']:
  if sp['rom']=='SFC':lo=int(sp['start'],16);hi=int(sp['end_exclusive'],16);need(base[lo:hi]==stable[lo:hi]==original[lo:hi],'unchanged original native source')
 extra={}
 for name,lo,hi in [('A498_clears_explicit_after_generation',0x2498,0x24b9),('native12_sets_blink_and_restores_after_input',0x4634,0x4666),('tail_clear_blink_and_saved_geometry_redraw',0x19f5,0x1a5e),('native13_closes_existing_window',0x4666,0x4680)]:
  need(base[lo:hi]==stable[lo:hi]==original[lo:hi],name+' original source unchanged');extra[name]=dict(file_start=f'{lo:06X}',end_exclusive=f'{hi:06X}',sha256=sha(original[lo:hi]))
 sides={};finals={};lasts={};traces={};artifacts={} 
 for side in ['candidate','control']:
  d=getattr(a,side);b,m=build(base,stable,side);need((d/'probe.sfc').read_bytes()==b and get(d/'build.json')==m,'exact fixture rebuild')
  ids=get(d/'identity.json');res=get(d/'result.json');need(ids['exit_code']==ids['diagnostic_count']==0,'clean process');need(ids['setup_game_writes']==0 and ids['cross_ROM_unused_tail_compatibility']and not ids['own_ROM_prefix_claim'],'explicit cross-ROM lineage')
  for name,pin in PINS.items():need(ids[name]['sha256']==pin,name+' runtime identity')
  for name,data in [('rom',b),('base',base),('stable',stable),('original',original),('wsc',wsc),('contract',contract),('state',a.state.read_bytes()),('reference_ram',ram),('observer',(d/'observer.lua').read_bytes()),('capture_helper',(d/'capture.lua').read_bytes()),('job',(d/'job.lua').read_bytes())]:need(ids[name]==dict(sha256=sha(data),bytes=len(data)),name+' artifact identity')
  need((d/'observer.lua').read_bytes()==Path(__file__).with_name('observer.lua').read_bytes(),'delivered observer exact');need((d/'capture.lua').read_bytes()==Path(__file__).with_name('capture.lua').read_bytes(),'capture helper exact')
  need((d/'entry.ram').read_bytes()==ram,'exact restored128KiB');need(res['result']=='HELD_NATIVE12_FULL_TEXT'and res['stop_pc']==0xdd14 and res['sp']==0x1f05,'native bounded wait')
  need(0<res['frames']<=FRAME_CAP and 0<res['pumps']<=FRAME_CAP,'finite elapsed frames/pumps')
  final,last,writers,n=replay_ledger(d/'writes.tsv',ram);need(final==(d/'final.ram').read_bytes()and n==res['writes'],'entire native WRAM replay')
  tr=trace_rows(d/'trace.tsv');traces[side]=tr;count=Counter(k for k,_ in tr);glyphs=[int(x['a'],16)&255 for k,x in tr if k=='glyph_render'];need(glyphs==[x for x in TEXT if x!=0x10],'same18 native glyphs')
  need(count['op10']==count['op10_clear']==2 and count['window_select']==count['op12']==count['wait_entry']==1,'two lines, one window, one wait')
  dispatch=[int(x['ptr'],16)for k,x in tr if k=='DISPATCH'];need(dispatch[0]==START and dispatch[-1]==m['wait']and max(dispatch)==m['wait'],'no15 or leftovertail dispatch')
  first=[x for k,x in tr if k=='DISPATCH'][0];term=[x for k,x in tr if k=='TERMINAL'][0];need(int(first['sp'],16)==0x1f0d and int(first['d'],16)==0x1200 and int(first['db'],16)==0,'native entry ABI')
  need(int(term['sp'],16)==0x1f05 and int(term['a'],16)&255==0 and int(term['p'],16)&2==2 and int(term['d'],16)==0x1200 and int(term['db'],16)==0,'native input-wait frame and zero-input branch')
  # At native12 wait entry the generated tail remains intact across second10.
  at_wait=int(next(x['writes']for k,x in tr if k=='wait_entry'));reconstructed=bytearray(ram);tail_writes=[];clear_writes=[];phase_writes=[]
  anchor_y=104 if side=='candidate'else 88;anchor_x=168 if side=='candidate'else 136;shape=0 if side=='candidate'else 0x20;tail_start=0x10010+2*anchor_y
  source_pairs=[]
  for i in range(16):
   dx,w=original[0x1e8a+shape+2*i:0x1e8a+shape+2*i+2];source_pairs += [(anchor_x+dx)&255,(anchor_x+dx+w)&255]
  with (d/'writes.tsv').open()as f:
   for ordinal,z in enumerate(csv.DictReader(f,delimiter='\t'),1):
    addr=int(z['address'],16);value=int(z['value'],16);pc=int(z['pc'],16);reconstructed[addr]=value
    if tail_start<=addr<tail_start+32:
     if pc in [0x99e5,0x99ee]:tail_writes.append([ordinal,addr,value,pc])
     if pc==0x9a03:clear_writes.append([ordinal,addr,value,pc])
    if addr==0x160b:phase_writes.append([ordinal,int(z['before'],16),value,pc])
    if ordinal==at_wait:need(reconstructed[tail_start:tail_start+32]==bytes(source_pairs),'tail remains exact across second10 through native12 wait entry')
  need(len(tail_writes)==32 and [x[2]for x in tail_writes]==source_pairs,'actual native99CD tail generation from original source table')
  need(len(clear_writes)==32 and min(x[0]for x in clear_writes)>at_wait and final[tail_start:tail_start+32]==bytes.fromhex('ff00')*16,'tail hidden only during subsequent native12 wait pump')
  need(len(phase_writes)==1 and phase_writes[0][1:]==[0xac,0xad,0x9a28],'native12 blink counter AC to AD off-phase')
  invariants=[]
  for lo,hi,name in protected_ranges():need(final[lo:hi]==ram[lo:hi],name+' preserved');invariants.append(name)
  need(final[0x129c:0x129e]==m['wait'].to_bytes(2,'little'),'held script pointer')
  gen=[x for k,x in tr if k=='window_select'][0];second10=[j for j,(k,x)in enumerate(tr)if k=='op10'][1];need(not any(k in ['window_select','explicit_construct','automatic_construct']for k,x in tr[second10+1:]),'second10 never regenerates existing window')
  if side=='candidate':
   need(count['op30']==count['op13']==count['explicit_construct']==1 and count['automatic_construct']==0,'one explicit construct')
   need(bytes.fromhex(gen['geometry'])[14]==1 and gen['xy']=='0C07','explicit setup survives first10')
   need(final[0x1280:0x1282]==b'\x00\x00'and final[0x1286]==168 and final[0x1288]==104,'native target168:104 shape00')
  else:
   need(count['op30']==count['op13']==count['explicit_construct']==0 and count['automatic_construct']==1,'original automatic construction')
   need(bytes.fromhex(gen['geometry'])[14]==0 and final[0x1280:0x1282]==bytes.fromhex('2000')and final[0x1286]==136 and final[0x1288]==88,'automatic direction0 target136:88 shape20')
  need(final[0x1600]!=0 and final[0x128e]==0,'existing window remains after second10')
  im=Image.open(d/'final.png').convert('RGB');need(im.size==(256,239),'actual screenshot dimensions');color=(214,214,247)
  # Mesen screenshot includes7 vertical overscan rows compared with native OAM/HDMA coordinates.
  y0=(104 if side=='candidate'else 88)+7;rows=[]
  for y in range(y0,y0+12):
   xs=[x for x in range(256)if im.getpixel((x,y))==color];rows.append([y,min(xs)if xs else None,max(xs)if xs else None])
  sides[side]=dict(rom_sha256=sha(b),fragment_bytes=m['body_bytes'],native12_pointer=f'{m["wait"]:04X}',runtime=res,window_geometry=final[0x1280:0x128f].hex(),window=final[0x1600:0x1620].hex(),glyphs=bytes(glyphs).hex(),WRAM_reconstructed_bytes=len(final),protected_domains=len(invariants),glyph_renderer_calls=count['glyph_render'],native_window_generation_calls=count['window_select'],tail_draw_calls=count['tail_draw'],tail_evidence=dict(generated_rows=[source_pairs[i:i+2]for i in range(0,32,2)],survives_second10=True,wait_entry_write_ordinal=at_wait,tail_generation_write_ordinals=[tail_writes[0][0],tail_writes[-1][0]],blink_clear_write_ordinals=[clear_writes[0][0],clear_writes[-1][0]],blink_counter='AC->AD',capture_phase='off; native99F5 at postwritePC9A03 wrote FF00 into16 HDMA rows',visible_tail_claim=False),native_ABI='Entry D1200 DB00 SP1F0D; terminal native12 input-wait frame SP1F05. No caller-return/closure claim.',pixel_scan_rows=rows)
  finals[side]=final;lasts[side]=last
  artifacts[side]={f.name:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for f in sorted(d.iterdir())if f.is_file()and f.name!='probe.sfc'}
 need((a.candidate/'restored_state.tsv').read_bytes()==(a.control/'restored_state.tsv').read_bytes(),'all restored scalar state equal across pair')
 ims=[Image.open(getattr(a,s)/'final.png').convert('RGB')for s in ['candidate','control']];diff=ImageChops.difference(*ims);pixels=sum(p!=(0,0,0)for p in diff.get_flattened_data());bbox=list(diff.getbbox())
 text_pixel_matches=[];body_bounds={}
 for s,im in zip(['candidate','control'],ims):
  pts=[(x,y)for y in range(im.height)for x in range(im.width)if im.getpixel((x,y))==(214,214,247)]
  body_bounds[s]=[min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts)+1,max(y for x,y in pts)+1]
 for line,width in [(0,64),(1,80)]:
  left=ims[0].crop((104,62+16*line,104+width,70+16*line));right=ims[1].crop((32,30+16*line,32+width,38+16*line))
  need(left.tobytes()==right.tobytes(),'two actual rendered text lines match by translation72:32');text_pixel_matches.append(dict(line=line+1,dimensions=[width,8],translation=[72,32],sha256=sha(left.tobytes())))
 need(body_bounds=={'candidate':[96,47,241,111],'control':[17,19,247,95]},'actual visible body extents')
 diffs=[i for i,(x,y)in enumerate(zip(finals['candidate'],finals['control']))if x!=y];need(all(i in lasts['candidate']or i in lasts['control']for i in diffs),'all paired WRAM deltas have actual native writer')
 attribution=Counter()
 for addr in diffs:
  if addr==0x12f5:category='native_frame_clock_two_more_pumps';allowed_pc={0x8567}
  elif addr==0x129c:category='held_script_pointer_four_byte_layout_delta';allowed_pc={0xa3d9}
  elif addr==0x18022:category='native_PRNG_table_cursor_two_more_pumps';allowed_pc={0x2cbcb}
  elif 0x1e00<=addr<=0x1f0d:category='dead_native_PRNG_result_stack';allowed_pc={0x2cbd9}
  elif 0x1200<=addr<0x129b:category='native_dialogue_workspace';allowed_pc={0x8b5e,0x9d62,0x9d67,0x9bd9,0x98f7,0x9c1b,0x99a6,0x9b62,0x9980,0xc676,0x98f2,0x9bf1,0x98fc,0x9a31,0x9a36,0x9b98,0x99bd,0xc59d,0xc595}
  elif 0x1600<=addr<0x1620:category='native_window_geometry';allowed_pc={0x9c43,0x992e,0x9bf7,0x9902,0x9beb,0x9908,0x9c30,0x990e,0x9c37,0x9914,0x9c3e,0x991a,0x8b53,0x8b61,0x9b68,0x9985,0x9b72,0x9973,0x9b83,0x997b}
  elif 0x10010<=addr<0x10400:category='native_window_HDMA_geometry_scroll';allowed_pc={0x9d40,0x9d49,0x9d75,0x9d7c,0x9a03,0x8c5b,0x8c63}
  else:raise ValueError(f'unclassified paired residual {addr:05X}')
  for side in ['candidate','control']:
   if addr in lasts[side]:need(lasts[side][addr]in allowed_pc,'source-attributed paired residual writer')
  attribution[category]+=1
 need(dict(attribution)==dict(native_dialogue_workspace=14,held_script_pointer_four_byte_layout_delta=1,native_frame_clock_two_more_pumps=1,native_window_geometry=11,dead_native_PRNG_result_stack=2,native_window_HDMA_geometry_scroll=458,native_PRNG_table_cursor_two_more_pumps=1),'all488 paired residuals classified')
 for name,lo,hi in [('window_scroll_HDMA_writers',0xb40,0xc6d),('window_body_tail_writers',0x18bc,0x1daa),('native_script_increment',0x23d3,0x23ef),('native_frame_clock',0x560,0x57e),('native_PRNG_and_stack_return',0x14b90,0x14bde)]:
  need(base[lo:hi]==stable[lo:hi]==original[lo:hi],name+' source unchanged');extra[name]=dict(file_start=f'{lo:06X}',end_exclusive=f'{hi:06X}',sha256=sha(original[lo:hi]))
 report=dict(status='NATIVE_LAYOUT_CANDIDATE_CONTROL_SAVED_VERIFIED',source=source,additional_source_spans=extra,actual_pixels=dict(body_bounds=body_bounds,text_line_translation_matches=text_pixel_matches,tail='both off at first native12 waiting pump; not visible-tail evidence'),cross_ROM_unused_tail_compatibility=True,own_ROM_prefix_claim=False,entry_ROM=BASE,entry_state=STATE,entry_RAM=sha(ram),stable_ROM_unchanged=sha(stable),runtime=sides,paired_RAM_differences=len(diffs),paired_RAM_difference_attribution=dict(attribution),paired_image_difference=dict(changed_pixels=pixels,bbox=bbox),limits=['Temporary layout-only probe after six wakes. Not missing337, full041F/story integration, departure or B8 completion.','Native shape/granularity adaptation only; no speaker identity or pixel-equivalence claim.','No common text hook, native source, new persistent RAM, FF contract, font, Unit10 or stable-ROM edits.','Stops inside native12. Native15 and caller return are not executed or claimed.'])
 if a.verify_only:need(get(a.out)==report,'saved report equality')
 else:a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');a.out.with_suffix('.private-artifacts.json').write_text(json.dumps(artifacts,indent=2)+'\n')
 print(json.dumps(dict(status=report['status'],candidate=sides['candidate']['runtime'],control=sides['control']['runtime'],image=report['paired_image_difference'])))
if __name__=='__main__':main()
