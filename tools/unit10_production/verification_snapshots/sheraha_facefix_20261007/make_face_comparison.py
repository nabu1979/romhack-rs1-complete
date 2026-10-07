from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
R=Path(__file__).resolve().parent
src=Path('/workspace/shared/rs1-boss-art-20261006/revision-wsc-4to3/wsc_original.indices').read_bytes()
b=Path('/workspace/shared/rs1-boss-art-20261006/revision-wsc-4to3/vertical_precomp.indices').read_bytes()
fixed=bytearray(b)
rows=(19,19)+tuple(range(20,33))+(33,33,33)
assert len(rows)==18
for i,sy in enumerate(rows):fixed[(22+i)*87+35:(22+i)*87+47]=src[sy*87+35:sy*87+47]
(R/'facefix.indices').write_bytes(fixed)
rom=Path('/workspace/scratch/879b949cdddc/rs1-unit10-sheryl/build-v4/candidate.sfc').read_bytes();pal=[]
for i in range(16):
 v=int.from_bytes(rom[0x112500+2*i:0x112502+2*i],'little');pal.append(tuple((((v>>j)&31)<<3)|(((v>>j)&31)>>2) for j in (0,5,10)))
def native(ids,h):
 im=Image.new('RGBA',(87,h));im.putdata([pal[v]+(255 if v else 0,) for v in ids]);return im
ims=[native(src,111),native(b,130),native(fixed,130)]
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';f=lambda s:ImageFont.truetype(font,s)
board=Image.new('RGB',(2010,1260),(240,241,245));d=ImageDraw.Draw(board)
labels=['最初のWSCそのまま移植','B案（顔も縦補正）','顔だけ初期版に復元']
for i,(im,label) in enumerate(zip(ims,labels)):
 x=40+i*660;d.text((x,20),label,font=f(30),fill=(25,30,45));draw=im.resize((609,im.height*6),Image.Resampling.NEAREST);board.paste(draw,(x,870-draw.height),draw)
 # Put the identical face source window at the same zoom below each sprite.
 box=(31,17,50,37) if i==0 else (31,20,50,44)
 crop=im.crop(box);vis=crop.resize((crop.width*14,crop.height*12),Image.Resampling.NEAREST);board.paste(vis,(x+110,915),vis)
 d.text((x,875),'顔の拡大（4:3比率）',font=f(23),fill=(25,30,45))
board.save(R/'FaceFix_original_B_restored_4to3.png')
for im,name in zip(ims,['initial_wsc','b','facefix']):im.save(R/(name+'.png'))
diffs=[(i%87,i//87) for i,(a,z) in enumerate(zip(b,fixed)) if a!=z]
proof=dict(source_face=[35,20,47,33],target_face=[35,24,47,37],source_edge_rows=list(rows),target_patch=[35,22,47,40],changed_pixels=len(diffs),changed_bbox=[min(x for x,y in diffs),min(y for x,y in diffs),max(x for x,y in diffs)+1,max(y for x,y in diffs)+1],all_outside_patch_equal=all(a==z or (35<=i%87<47 and 22<=i//87<40) for i,(a,z) in enumerate(zip(b,fixed))),face_original_exact=all(fixed[(24+y)*87+35:(24+y)*87+47]==src[(20+y)*87+35:(20+y)*87+47] for y in range(13)),facefix_indices_sha256=hashlib.sha256(fixed).hexdigest())
(R/'facefix-verification.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
