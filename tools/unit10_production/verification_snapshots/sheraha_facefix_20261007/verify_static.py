#!/usr/bin/env python3
"""Independent read-only proof against original unscaled WSC and approved B ROMs."""
from pathlib import Path
import hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
ASSET=Path('/workspace/shared/rs1-boss-art-20261006/revision-wsc-4to3')
NEW=BASE/'rs1-sheraha-facefix-integration/builds/facefix-v1/candidate.sfc'
B=BASE/'rs1-sheraha-wsc-b-integration/builds/wsc-b-v1/candidate.sfc'
INITIAL=BASE/'rs1-unit10-sheryl/build-v4/candidate.sfc'

def digest(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def decode(raw,w,h):
 tiles=np.frombuffer(raw,dtype=np.uint8).reshape(h,w,32)
 pixels=np.zeros((h*8,w*8),dtype=np.uint8)
 for p in range(4):
  planar=tiles[:,:,(p//2)*16+p%2:(p//2+1)*16:2]
  for x in range(8):pixels[:,x::8]|=((planar>>(7-x))&1).transpose(0,2,1).reshape(h*8,w)<<p
 return pixels

def main():
 rom=NEW.read_bytes();brom=B.read_bytes();initial=INITIAL.read_bytes()
 need(digest(rom)=='6a8caedbcdf551e7cdb6c0e76574f32384b8f5f18517637ffc49d5e94267970c','expected corrected ROM')
 need(digest(brom)=='3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b','expected B ROM')
 need(digest(initial)=='ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b','expected initial unscaled ROM')
 original=np.frombuffer((ASSET/'wsc_original.indices').read_bytes(),dtype=np.uint8).reshape(111,87)
 approved=np.frombuffer((ASSET/'vertical_precomp.indices').read_bytes(),dtype=np.uint8).reshape(130,87)
 pix=decode(rom[0x111000:0x112b00],12,18)
 bpix=decode(brom[0x111000:0x112b00],12,18)
 firstpix=decode(initial[0x111000:0x112500],12,14)
 need(np.array_equal(original,firstpix[:111,:87]),'all original visible indices equal initial unscaled ROM')
 firstrest=firstpix.copy();firstrest[:111,:87]=0
 need(not firstrest.any(),'initial unscaled ROM has only transparent padding')
 expected_b=np.zeros((144,96),dtype=np.uint8);expected_b[13:143,:87]=approved
 need(np.array_equal(bpix,expected_b),'prior ROM equals approved B with known padding')
 rows=[19,19]+list(range(20,33))+[33,33,33]
 expected=expected_b.copy();expected[35:53,35:47]=original[rows,35:47]
 need(np.array_equal(pix,expected),'entire corrected ROM equals independent exact patch construction')
 need(np.array_equal(pix[37:50,35:47],firstpix[20:33,35:47]),'all 156 face pixels equal initial unscaled WSC face one-to-one')
 mask=np.zeros_like(pix,dtype=bool);mask[35:53,35:47]=True
 need(np.array_equal(pix[~mask],bpix[~mask]),'every canvas pixel outside correction is unchanged B')
 diff=pix!=bpix;yy,xx=np.nonzero(diff)
 need(len(xx)==86,'exact 86 palette-index changes')
 need(len(rom)==len(brom),'ROM size unchanged')
 diffs=[i for i,(x,y) in enumerate(zip(rom,brom)) if x!=y]
 outside=[i for i in diffs if not (0x111000<=i<0x112b00 or 0x7fdc<=i<0x7fe0)]
 need(not outside,'all loader/code/data outside image and checksum unchanged')
 need(rom[0x112b00:0x112b20]==brom[0x112b00:0x112b20],'palette bytes unchanged')
 need(rom[0x112b00:0x112b20]==(BASE/'rs1-sheraha-art-integration/art/unchanged_palette.bgr555').read_bytes(),'palette unchanged from WSC-derived SNES source')
 report={'status':'PASS_ORIGINAL_FACE_AND_B_BODY','rom_sha256':digest(rom),'b_rom_sha256':digest(brom),'initial_unscaled_rom_sha256':digest(initial),'image_offset':'0x111000','image_bytes':6912,'image_sha256':digest(rom[0x111000:0x112b00]),'canvas_size':[96,144],'tile_count':216,'palette_offset':'0x112b00','palette_bytes':32,'palette_unchanged':True,'all_code_and_other_rom_bytes_unchanged_except_checksum':True,'changed_rom_byte_count':len(diffs),'changed_checksum_bytes':[hex(i)for i in diffs if 0x7fdc<=i<0x7fe0],'changed_rom_bytes_outside_image_and_checksum':outside,'source':{'initial_unscaled_rom_entire_source_indices_exact':True,'original_source_size':[87,111],'b_body_size':[87,130],'face_source_rect_exclusive':[35,20,47,33],'face_dest_body_rect_exclusive':[35,24,47,37],'face_dest_canvas_rect_exclusive':[35,37,47,50],'face_pixels_exact':156,'face_size':[12,13],'face_scaling':'none; 1:1 source rows and columns','patch_body_rect_exclusive':[35,22,47,40],'patch_canvas_rect_exclusive':[35,35,47,53],'patch_source_rows':rows,'patch_source_columns':list(range(35,47)),'changed_palette_indices':len(xx),'changed_canvas_bbox_exclusive':[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1],'entire_canvas_matches_independent_construction':True,'every_B_pixel_outside_patch_unchanged':True,'new_colors':0,'redrawn_pixels':0}}
 (ROOT/'static-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
