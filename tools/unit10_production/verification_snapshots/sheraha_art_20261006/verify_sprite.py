#!/usr/bin/env python3
from pathlib import Path
import argparse,hashlib,json,re
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent

def sha(x):return hashlib.sha256(x).hexdigest()
def need(ok,msg):
 if not ok: raise AssertionError(msg)
def main():
 p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--baseline',default='baseline_mss');p.add_argument('--native-width',type=int,default=11);p.add_argument('--allow-diagnostics',action='store_true');a=p.parse_args();d=R/a.name
 pf=json.loads((d/'preflight.json').read_text());cfg=pf['config'];rt=json.loads((d/'runtime.json').read_text());result=json.loads((d/'result.json').read_text());counts=json.loads((d/'sprite_counts.json').read_text());rom=Path(pf['inputs']['rom']['path']).read_bytes();image=rom[cfg['image_offset']:cfg['image_offset']+cfg['image_bytes']];copy=(d/'copied_image.bin').read_bytes();vram=(d/'final.vram').read_bytes();wram=(d/'final.ram').read_bytes();before=(d/'continuation.ram').read_bytes() if 'state' in cfg else (d/'before_conversation.ram').read_bytes()
 need(rt['exit_code']==0 and (rt['diagnostics']==0 or a.allow_diagnostics) and rt['rom_unchanged'],'runtime exit/diagnostics/ROM integrity')
 need(sha(rom)==pf['inputs']['rom']['sha256'],'ROM identity')
 need(result['result']=='OWNED_BATTLE_STARTED' and result['counts']['BATTLE']==1,'fresh battle')
 need(result['counts']['SHERYL']==1 and result['counts']['NPC_CONTACT']==1,'one native conversation')
 need(counts['hooks']['DIMENSIONS_ENTRY']==counts['hooks']['BITMAP_ENTRY']==counts['hooks']['BITMAP_RETURN']==1,'exactly one sprite load')
 n=cfg['image_bytes'];offset=cfg['image_offset'];bus=((offset//0x8000)<<16)|0x8000|(offset%0x8000)
 need(counts['source_read_count']==counts['source_unique']==n,'exact source byte count')
 need(counts['source_min']==bus and counts['source_max']==bus+n-1,'exact source range')
 need(counts['copy_loop_count']==n//2,'16-bit copy iterations')
 dest=0x7f0000+counts['copy_destination']
 need(counts['copy_write_count']==counts['copy_write_unique']==n,'exact destination byte count')
 need(counts['copy_write_min']==dest and counts['copy_write_max']==dest+n-1,'exact destination range')
 need(copy==image,'WRAM sprite equals ROM source')
 final_buffer_still_matches=wram[dest-0x7e0000:dest-0x7e0000+n]==image
 trace=(d/'sprite_trace.tsv').read_text();dims=re.search(r'DIMENSIONS_RETURN[^\n]*\ty=([0-9A-F]+)',trace);expected_dims=(cfg['height_tiles']<<8)|a.native_width
 need(int(dims.group(1),16)==expected_dims,'returned native dimensions')
 # Native DMA uses 16 tiles per VRAM row, consuming padded source width.
 matches=[]
 for base in range(0,0x10000,32):
  if all(vram[base+ty*512+tx*32:base+ty*512+tx*32+32]==image[(ty*cfg['width_tiles']+tx)*32:(ty*cfg['width_tiles']+tx+1)*32] for ty in range(cfg['height_tiles']) for tx in range(cfg['width_tiles'])):
   matches.append(base)
 need(len(matches)==1,'unique exact entire sprite in native VRAM layout')
 width=cfg['width_tiles'];height=cfg['height_tiles'];native=Image.open(d/'battle_native_256x224.png').convert('RGB');raw=Image.open(d/'final.png').convert('RGB')
 need(raw.size==(256,239) and native.size==(256,224),'raw/native image sizes')
 need(raw.crop((0,0,256,7)).getbbox() is None,'top overscan blank')
 need(raw.crop((0,231,256,239)).getbbox() is None,'bottom overscan blank')
 need(native.tobytes()==raw.crop((0,7,256,231)).tobytes(),'native exactly preserves every active pixel')
 need(Image.open(d/'battle_4x3_896x672.png').size==(896,672),'4:3 display size')
 need(wram[:0x1000]==before[:0x1000],'all persistent party/off-party records unchanged')
 baseline=R/a.baseline; b=(baseline/'final.ram').read_bytes() if (baseline/'final.ram').exists() else None
 eq={}
 if b is not None:
  for label,start,end in [('persistent_party_records',0,0x1000),('party_battle_records',0x16000,0x17000),('sheraha_battle_record',0x17000,0x17100),('battle_context',0x1ff00,0x1ff10),('music_state',0x1700,0x170c)]:
   eq[label]={'equal':wram[start:end]==b[start:end],'start':hex(start),'end_exclusive':hex(end),'baseline_sha256':sha(b[start:end]),'candidate_sha256':sha(wram[start:end])}
 report={'status':'PASS_FRESH_BATTLE_SPRITE_RUNTIME','rom_sha256':sha(rom),'start':'savefix_v2_pre_conversation_mss' if 'state' in cfg else 'savefix_v2_cold_sram','counts':result,'sprite_counts':counts,'copy':{'bytes':n,'source_bus_range_inclusive':[hex(bus),hex(bus+n-1)],'destination_bus_range_inclusive':[hex(dest),hex(dest+n-1)],'source_sha256':sha(image),'copied_sha256':sha(copy),'final_staging_buffer_still_matches':final_buffer_still_matches,'staging_note':'Copy-return bytes are authoritative; native game reuses the WRAM staging buffer after VRAM upload.','native_dimensions_hex':f'{expected_dims:04X}'},'vram':{'base_byte_offset':hex(matches[0]),'row_stride_bytes':512,'source_width_tiles':width,'source_height_tiles':height,'exact_tiles_matched':width*height},'gameplay_comparison_to_baseline':eq,'persistent_party_records_unchanged_from_input':True,'runtime_mutation':'Only native controller inputs and declared state restore; observer has no emu.write or callback replacement return values','screenshots':{'native':str(d/'battle_native_256x224.png'),'4x3':str(d/'battle_4x3_896x672.png'),'raw':str(d/'final.png'),'native_crop':[0,7,256,231]},'limits':['Focused sprite-load and initial battle display test; no complete combat/victory regression.']}
 # Independently locate all opaque source pixels in the actual screenshot.
 vals=np.frombuffer((d/'final.cgram').read_bytes()[128:160],dtype='<u2')
 colors=np.array([tuple(((int(v)>>shift)&31)*8+(((int(v)>>shift)&31)>>2)for shift in [0,5,10])for v in vals],dtype=np.uint8)
 pix=np.zeros((height*8,width*8),dtype=np.uint8)
 for ty in range(height):
  for tx in range(width):
   tile=image[(ty*width+tx)*32:(ty*width+tx+1)*32]
   for yy in range(8):
    for xx in range(8):pix[ty*8+yy,tx*8+xx]=sum(((tile[(plane//2)*16+yy*2+plane%2]>>(7-xx))&1)<<plane for plane in range(4))
 screen=np.array(native);yy,xx=np.nonzero(pix);samples=np.linspace(0,len(xx)-1,80,dtype=int);origins=[]
 for y in range(225-height*8):
  for x in range(257-width*8):
   if (screen[y+yy[samples],x+xx[samples]]==colors[pix[yy[samples],xx[samples]]]).all() and (screen[y+yy,x+xx]==colors[pix[yy,xx]]).all():origins.append((x,y))
 need(len(origins)==1,'exact entire opaque sprite matches screenshot uniquely without clipping')
 x,y=origins[0];pixel_match={'canvas_origin':[x,y],'opaque_pixels_exactly_matched':len(xx),'total_opaque_source_pixels':len(xx),'visible_bounds_exclusive':[x+int(xx.min()),y+int(yy.min()),x+int(xx.max())+1,y+int(yy.max())+1],'palette':'live CGRAM bytes128..159, RGB5 expanded by bit replication'}
 (d/'screen_sprite_match.json').write_text(json.dumps(pixel_match,indent=2)+'\n')
 report['pixel_match']=pixel_match
 report['uninitialized_read_diagnostics']=rt['diagnostics']
 report['state_path']=cfg.get('state')
 if 'state' in cfg:report['start']='pre_conversation_mss'
 if rt['diagnostics']:report['status']='SPRITE_PIXELS_PASS_CROSS_ROM_DIAGNOSTICS_PRESENT'
 if b is not None:
  for item in eq.values():item['changed_offsets']=[hex(i)for i in range(int(item['start'],16),int(item['end_exclusive'],16))if wram[i]!=b[i]]
 (d/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
