"""Read-only final ROM/face source boundary verifier. No emulation or writes."""
from pathlib import Path
import argparse,hashlib,json,struct
import sheraha_wsc_facefix_sprite as f
BASE='3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b'
FINAL='6a8caedbcdf551e7cdb6c0e76574f32384b8f5f18517637ffc49d5e94267970c'
INITIAL='ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b'
def need(v,m):
    if not v:raise ValueError(m)
def sha(v):return hashlib.sha256(v).hexdigest()
def decode(data,w,h):
    out=bytearray(w*8*h*8)
    for ty in range(h):
        for tx in range(w):
            tile=data[(ty*w+tx)*32:(ty*w+tx+1)*32]
            for y in range(8):
                for x in range(8):out[(ty*8+y)*w*8+tx*8+x]=sum(((tile[p//2*16+y*2+p%2]>>(7-x))&1)<<p for p in range(4))
    return bytes(out)
def check(b,rom,initial,manifest,wsc):
    need(sha(b)==BASE and sha(rom)==FINAL and sha(initial)==INITIAL,'Input identity')
    need(len(rom)==0x200000 and manifest['sha256']==FINAL,'2MiB and manifest')
    changed=[i for i,(x,y) in enumerate(zip(b,rom)) if x!=y]
    need(all(0x111000<=i<0x112b00 or 0x7fdc<=i<0x7fe0 for i in changed),'Only image/checksum changes')
    need(rom[0x111000:0x112b00]==f.encode(wsc),'Canonical image')
    need(rom[0x112b00:0x112b20]==b[0x112b00:0x112b20]==initial[0x112500:0x112520],'Original palette')
    old=decode(b[0x111000:0x112b00],12,18);new=decode(rom[0x111000:0x112b00],12,18);orig=decode(initial[0x111000:0x112500],12,14)
    changed_pixels=[i for i,(x,y) in enumerate(zip(old,new)) if x!=y]
    need(len(changed_pixels)==86 and all(35<=i%96<47 and 35<=i//96<53 for i in changed_pixels),'Only narrow face edge window')
    for y in range(13):need(new[(37+y)*96+35:(37+y)*96+47]==orig[(20+y)*96+35:(20+y)*96+47],'Actual initial-ROM face exact')
    cs=struct.unpack('<HH',rom[0x7fdc:0x7fe0]);need(cs[0]^cs[1]==65535 and sum(rom)&65535==cs[1],'Header checksum')
    rows=sorted(manifest['owned_ranges'],key=lambda p:p['start'])
    need(all(a['end']<=z['start'] for a,z in zip(rows,rows[1:])),'No allocation overlap')
    need(all(sha(rom[x['start']:x['end']])==x['data_sha256'] for x in rows),'Owner hashes')
    return dict(status='PASS_ORIGINAL_FACE_ONLY_BUILD',baseline_sha256=BASE,rom_sha256=FINAL,initial_trial_sha256=INITIAL,changed_rom_bytes=len(changed),changed_indexed_pixels=86,all_code_and_palette_unchanged=True,all_outside_face_patch_exact_b=True,initial_trial_face_12x13_exact=True,canvas=[96,144],image_bytes=6912,source_face=[35,20,47,33],canvas_face=[35,37,47,50],canvas_patch=[35,35,47,53],whole_regression=False)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ['baseline','candidate','initial-trial','manifest','wsc']:p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--output',type=Path);a=p.parse_args();r=check(a.baseline.read_bytes(),a.candidate.read_bytes(),a.initial_trial.read_bytes(),json.loads(a.manifest.read_text()),a.wsc.read_bytes());text=json.dumps(r,indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text,end='')
