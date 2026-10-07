#!/usr/bin/env python3
"""Read-only validation of original-size WSC face and unchanged B-body runtime evidence."""
from pathlib import Path
import argparse, hashlib, json, re
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'rs1-sprite-runtime-20261006'
BROOT = ROOT.parent / 'rs1-wsc-b-runtime-20261007'
SAVE = ROOT.parent / 'rs1-personal-sheraha-savefix-v2/delivery/RS1_Complete_Sheraha_Trial.srm'

def digest(b): return hashlib.sha256(b).hexdigest()
def readj(p): return json.loads(p.read_text())
def need(ok, text):
    if not ok: raise AssertionError(text)

def decode(b, w, h):
    pix = np.zeros((h * 8, w * 8), dtype=np.uint8)
    for ty in range(h):
        for tx in range(w):
            tile = b[(ty*w+tx)*32:(ty*w+tx+1)*32]
            for yy in range(8):
                for xx in range(8):
                    pix[ty*8+yy,tx*8+xx] = sum(((tile[(p//2)*16+yy*2+p%2]>>(7-xx))&1)<<p for p in range(4))
    return pix

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--cold', default='facefix_cold')
    ap.add_argument('--restore', default='facefix_same_rom_restore')
    ap.add_argument('--palette-offset', type=lambda s:int(s,0), required=True)
    args=ap.parse_args()
    cold=ROOT/args.cold; restore=ROOT/args.restore
    pf=readj(cold/'preflight.json'); cfg=pf['config']
    rom=Path(pf['inputs']['rom']['path']).read_bytes()
    n=cfg['image_bytes']; off=cfg['image_offset']; w=cfg['width_tiles']; h=cfg['height_tiles']
    image=rom[off:off+n]; pix=decode(image,w,h)
    static=readj(ROOT/'static-validation.json')
    need(static['status']=='PASS_ORIGINAL_FACE_AND_B_BODY' and static['rom_sha256']==digest(rom),'independent static face identity and B preservation proof')
    bp=readj(BROOT/'wsc_b_cold/preflight.json')
    brom=Path(bp['inputs']['rom']['path']).read_bytes()
    bpix=decode(brom[off:off+n],w,h)
    pixel_diff=pix!=bpix
    positions=[[0,13]]
    palette=rom[args.palette_offset:args.palette_offset+32]
    need(off+n<=args.palette_offset,'sprite image must not overlap relocated palette')
    need(palette==(ROOT.parent/'rs1-sheraha-art-integration/art/unchanged_palette.bgr555').read_bytes(),'palette unchanged from WSC-derived SNES palette')

    runs={}
    for name,d in [('cold',cold),('same_rom_restore',restore)]:
        vr=readj(d/'validation.json'); rt=readj(d/'runtime.json')
        need(vr['status']=='PASS_FRESH_BATTLE_SPRITE_RUNTIME' and rt['diagnostics']==0,'clean runtime required')
        need(vr['rom_sha256']==digest(rom),'all evidence must use the same exact ROM')
        live_palette=(d/'final.cgram').read_bytes()[128:160]
        need(live_palette[2:]==palette[2:],'all opaque live CGRAM palette entries must exactly equal ROM palette')
        need(live_palette==(OLD/'approved_art_v1_cold/final.cgram').read_bytes()[128:160],'complete live palette including transparent color must remain unchanged from baseline')
        need((d/'final.sram').read_bytes()==SAVE.read_bytes(),'delivered savefix-v2 SRAM must remain unchanged')
        need('emu.write' not in (d/'observer.lua').read_text(),'observer must not mutate memory')
        trace=(d/'sprite_trace.tsv').read_text()
        entry=re.search(r'BITMAP_ENTRY[^\n]*\ty=([0-9A-F]+)[^\n]*\tactor_dest=([0-9A-F]+)',trace)
        returned=re.search(r'BITMAP_RETURN[^\n]*\ty=([0-9A-F]+)[^\n]*\tactor_dest=([0-9A-F]+)',trace)
        need(entry is not None and returned is not None,'native allocation entry/return registers must be logged')
        allocation_end,allocation_start=(int(x,16) for x in entry.groups())
        need(allocation_end-allocation_start==n and returned.groups()==entry.groups(),'native allocator endpoint must cover exactly the full sprite and survive copy')
        state=dict(line.split('=',1) for line in (d/'final.state.txt').read_text().splitlines())
        need(state['ppu.rangeOver']=='false' and state['ppu.timeOver']=='false','no PPU OBJ range/time overflow')
        # All live OAM pieces in this scene belong to the six visible party actors.
        # Their 8x8 tile rectangles are conservatively larger than opaque content.
        oam=(d/'final.oam').read_bytes(); rects=[]
        need(state['ppu.oamMode']=='0','8/16-pixel OBJ size mode expected')
        for i in range(128):
            x,y,t,a=oam[4*i:4*i+4]; ex=(oam[512+i//4]>>((i%4)*2))&3
            x+=256*(ex&1); x=x-512 if x>255 else x; size=16 if ex&2 else 8
            if x+size>0 and x<256 and y<224: rects.append([i,x,y,x+size,y+size])
        need(len(rects)==36 and all(80<=r[0]<=125 for r in rects),'expected six-party 36-piece OAM layout')
        minx=min(r[1] for r in rects)
        bounds=vr['pixel_match']['visible_bounds_exclusive']
        need(bounds[2]<=minx,'boss silhouette must not overlap party sprite rectangles')
        native=np.asarray(Image.open(d/'battle_native_256x224.png').convert('RGB'))
        comparisons={}
        for label,baseline in [('previous_B',BROOT/'wsc_b_cold'),('previous_main',OLD/'approved_art_v1_cold'),('original_wsc',OLD/'baseline_cold')]:
            base=np.asarray(Image.open(baseline/'battle_native_256x224.png').convert('RGB'))
            need(np.array_equal(native[:,minx:],base[:,minx:]),'entire party/UI screen region must remain pixel-identical')
            ram=(d/'final.ram').read_bytes(); bram=(baseline/'final.ram').read_bytes()
            ranges=[('persistent_party',0,0x1000),('party_battle_records',0x16000,0x17000),('battle_context',0x1ff00,0x1ff10),('music',0x1700,0x170c)]
            equality={k:ram[s:e]==bram[s:e] for k,s,e in ranges}
            need(all(equality.values()),'party, context and music must remain identical to baseline')
            geometry_diff=[hex(i) for i in range(0x17000,0x17100) if ram[i]!=bram[i]]
            need(set(geometry_diff)<=set(['0x1706d','0x1706f']),'only allowed boss geometry bytes may change')
            if label=='previous_B':
                need(not geometry_diff,'all B boss geometry bytes must remain exact')
                need(vr['pixel_match']['canvas_origin']==[56,39],'canvas origin unchanged from B')
                screen_allowed=np.zeros((224,256),dtype=bool)
                screen_allowed[39:183,56:152]=pixel_diff
                screen_diff=np.any(native!=base,axis=2)
                need(not screen_diff[~screen_allowed].any(),'every screenshot pixel outside corrected palette-index positions is exact B')
                need(int(screen_diff.sum())==int(pixel_diff.sum()),'all 86 changed source pixels produce the expected changed screen pixels')
            comparisons[label]={'baseline_rom_sha256':readj(baseline/'validation.json')['rom_sha256'],'unchanged_regions':equality,'sheraha_record_changed_offsets':geometry_diff,'party_ui_region':[minx,0,256,224],'party_ui_region_exact':True,'baseline_visible_bounds':readj(baseline/'validation.json').get('pixel_match',{}).get('visible_bounds_exclusive')}
        vbase=int(vr['vram']['base_byte_offset'],16)
        vranges=[[hex(vbase+row*512),hex(vbase+row*512+w*32-1)] for row in range(h)]
        need(vbase+(h-1)*512+w*32<=0x4000,'sprite VRAM must end before BG tilemaps')
        runs[name]={'diagnostics':0,'native_allocation_observation':{'actor_buffer_start':hex(allocation_start),'native_Y_endpoint_exclusive':hex(allocation_end),'observed_allocation_bytes':allocation_end-allocation_start,'entry_and_return_match':True},'palette_opaque_live_cgram_exact':True,'palette_complete_live_cgram_equals_baseline':True,'transparent_palette_entry_note':'Native engine makes transparent index 0 black; all opaque entries 1 through 15 equal ROM, and all 16 live entries equal the prior baseline.','vram_row_byte_ranges_inclusive':vranges,'last_sprite_vram_byte':vranges[-1][1],'next_bg_tilemap_byte':'0x4000','party_oam_rectangles':rects,'party_min_x':minx,'boss_max_x_exclusive':bounds[2],'horizontal_gap_pixels':minx-bounds[2],'no_ppu_obj_overflow':True,'baseline_comparisons':comparisons,'pixel_match':vr['pixel_match'],'screen_outside_86_corrected_pixels_exact_B':True,'screen_corrected_pixels':int(pixel_diff.sum())}
    cold_before=(cold/'before_conversation.ram').read_bytes(); restored=(restore/'continuation.ram').read_bytes()
    original_before=(OLD/'baseline_mss/continuation.ram').read_bytes()
    checks={'same_rom_restore_all_wram_exact':cold_before==restored,
            'persistent_save_region_0000_11FB_matches_v2':cold_before[:0x11fc]==original_before[:0x11fc],
            'native_field_vm_1200_16FF_matches_v2':cold_before[0x1200:0x1700]==original_before[0x1200:0x1700],
            'private_event_region_1FF00_1FF41_matches_v2':cold_before[0x1ff00:0x1ff42]==original_before[0x1ff00:0x1ff42],
            'sram_at_restore_exact_v2':(restore/'continuation.sram').read_bytes()==SAVE.read_bytes(),
            'cold_and_restored_battle_screens_pixel_exact':Image.open(cold/'battle_native_256x224.png').tobytes()==Image.open(restore/'battle_native_256x224.png').tobytes(),
            'before_conversation_pub_screen_matches_B_cold':Image.open(cold/'before_conversation.png').tobytes()==Image.open(BROOT/'wsc_b_cold/before_conversation.png').tobytes(),
            'before_conversation_pub_screen_matches_prior_cold':Image.open(cold/'before_conversation.png').tobytes()==Image.open(OLD/'approved_art_v1_cold/before_conversation.png').tobytes(),
            'before_conversation_pub_screen_matches_original_wsc_cold':Image.open(cold/'before_conversation.png').tobytes()==Image.open(OLD/'baseline_cold/before_conversation.png').tobytes()}
    need(all(checks.values()),'all paired-state and unchanged pub/save checks must pass')
    result={'status':'PASS_WSC_FACEFIX_COLD_AND_SAME_ROM_RESTORE','rom_sha256':digest(rom),'paired_state_sha256':digest((cold/'before_conversation.mss').read_bytes()),'sram_sha256':digest(SAVE.read_bytes()),'original_face_and_unchanged_B_body':static['source'],'image_offset':hex(off),'image_bytes':n,'palette_offset':hex(args.palette_offset),'palette_bytes':32,'pairing_checks':checks,'runs':runs,'limits':['Initial battle and read-only sprite load verification; no full combat or victory regression.','Only a state newly saved under this exact ROM is certified as the paired state; old-ROM cross-ROM restores are not certified.']}
    (ROOT/'paired-state-validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
