#!/usr/bin/env python3
"""Finite original-source gate for nine render-derived final pair differences.
Read-only, stdlib-only; checks survive python -O. No runtime or ROM modification.
Source interpretations are conditional on the existing bounded pump guards.
"""
import argparse,hashlib,json
from pathlib import Path
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
ANCHORS=[
 (0xd936,'e220bd281138ed0c10186908c220250dc91100900382c1000a0a0a0a38e9100085b0','Y gate followed by fresh B0 word initializer'),
 (0xda04,'c6b02041da','DEC B0 word then call visible renderer DA41'),
 (0xda41,'daa500c220250d85ceaa','Bind rendered DP00 actor into DPCE and X'),
 (0xdf40,'8a0a0a0a0aaae220','X becomes sixteen times rendered actor'),
 (0xdfc0,'c220a56e1865fa0566057405789d0a1a','Third sprite16-bit tile/attribute store, nextPCDFD0'),
 (0xdfe5,'c220a5701865fa0568057405789d0e1a','Fourth sprite16-bit tile/attribute store, nextPCDFF5'),
 (0xe3e4,'daa500c220250d0a0a0a0aaae220a9f09d001a9d011aa9f09d041a9d051aa9f09d081a9d091aa9f09d0c1a9d0d1afa60','Cull modifies only eight OAM coordinate bytes'),
 (0x8f3,'088b0bc210c22048e220da5aa90048aba20012da2b','Frame service saves context and installsDP1200'),
 (0x488,'08c22048e220c2108b0bda5aa90048aba20012da2b','NMI saves context and installsDP1200'),
 (0x815d,'adad118980f00ea51c8904d006a90285dd800264dde61ba51cc9109003641c60e61c60','Phase/DD service, no B0 access'),
 (0xef64,'25f4','EF27 type6 table entry selectsF425'),
 (0xf425,'2028f4','F425 runs F428 twice through existing return path'),
 (0xfef8,'0e0c0a0806040200','Animation lookup yields offsets0..14 in steps2'),
 (0xf505,'c220a696bd80ff85d0bd40ff85d2e22020def9','First effect source usesFF40 and DMA helperF9DE'),
 (0xf5db,'c220a696bd80ff1869000185d0bd40ff1869000285d2e220821f04','Second effect source adds0200 then branchesFA14'),
]
SPANS=[('actor_scan_and_visibility',0xd836,0xd958),('vertical_workspace_and_cull',0xd958,0xda41),
 ('renderer_actor_binding',0xda41,0xdb2e),('walk_animation_test',0xdb2e,0xdb78),
 ('normal_and_alternate_down_tiles',0xdc3c,0xdcbf),('common_four_sprite_output',0xdf40,0xe005),
 ('offscreen_coordinate_only_output',0xe3e4,0xe414),('player_renderer',0xd2dc,0xd836),
 ('native_movement_and_F4',0xc38d,0xcc35),('phase_service',0x815d,0x8180),
 ('effect_dispatch',0xef27,0xef79),('effect61',0xf425,0xf5f6),('effect61_DMA_helpers',0xf9de,0xfa4c),
 ('effect61_phase_offsets',0xfef8,0xff00),('field_frame_service_DP',0x8f3,0x963),('NMI_DP',0x488,0x4ac)]
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def build(original_sfc_bytes):
 s=original_sfc_bytes;need(len(s)==1048576 and sha(s)==ORIGINAL,'Original SFC identity')
 for off,raw,_ in ANCHORS:need(s[off:off+len(bytes.fromhex(raw))]==bytes.fromhex(raw),f'Anchor{off:06X}')
 return {'status':'BOUNDED_ORIGINAL_RENDER_RETENTION_SOURCE_GATE',
  'original_sha256':ORIGINAL,'runtime_executed':False,'ROM_modified':False,'new_scratch_or_frame':False,
  'anchors':[{'file_offset':f'{off:06X}','raw':raw.upper(),'meaning':meaning}for off,raw,meaning in ANCHORS],
  'source_spans':[{'name':n,'file_start':f'{lo:06X}','file_end_exclusive':f'{hi:06X}','sha256':sha(s[lo:hi])}for n,lo,hi in SPANS],
  'B0_lifetime':{'word':'18B0:18B1','initializer':'01:D956 STA B0 M16; nextPCD958',
   'observed_last_writer':'01:DA04 DEC B0 M16; nextPCDA06',
   'adjustment_readers':['01:D969 ADC B0','01:D977 ADC B0','01:D9E3 ADC B0','01:D9EE LDA B0','01:D9F7 LDA B0','01:DA04 DEC B0'],
   'down_common_render_readers':['01:DF5E LDA B0','01:DF94 LDA B0','01:DFB5 LDA B0','01:DFDD LDA B0'],
   'dominance':'Each D850 invocation reaching the visible renderer overwrites B0 atD956 before these reads. Horizontal/cursor culls and vertical gate culls branchDA0F before initializer and readers.',
   'next_overwriter':'The next actor accepted by X and Y bounds executesD956. If none qualifies, offscreenDA0F/E3E4 paths neither read nor writeB0. The present candidate has no later overwrite before the stopped return.',
   'candidate_expected':{'rendered_actor':7,'last_update':342,'hero_y':74,'actor_y':80,'initialized_word':208,'final_word':207},
   'control_expected':{'rendered_actor':12,'last_update':344,'hero_y':74,'actor_y':76,'initialized_word':144,'final_word':143},
   'formula_without_camera_or_interpolation_offset':'((actorY-heroY+8)&255)*16-16, followed by DEC before drawing',
   'post_render_services':{'D836_return':'Restores AE and returns without consumingB0',
    'D2DC':'Player-renderer path does not accessB0',
    'C38D_and_selected_C397':'Bounded native movements/F4 paths do not accessB0; selected scratch remains the original11-byte set',
    '815D':'Touches phase1B/1C andDD only; noB0 access',
    'EF27':'Zero effect descriptors return; the sole permitted nonzero descriptor61 dispatchesF425, detailed below',
    '008003_and_NMI':'Save caller DP, install1200 and restoreDP; their direct-page scratch is not physical18B0',
    'private_controller_and_epilogue':'Existing emitted controller accesses declared locals/actor fields only; pull-only stopped epilogue has noB0 use'}},
  'effect61_nonconsumption':{'required_live_guards':{'FF00':'61','other_even_descriptor_bytes_FF02_through_FF0E':'00','FF40_word':'B580','FF80_word':'02C0','configuration_other_than_FF01':'unchanged'},
   'dispatch':'EF27 masks high nibble6; indexed tableEF64 selectsF425',
   'phase':'FF01 increments modulo8; ROM01:FEF8 table returns00,02,...,0E',
   'CPU_WRAM_reads':['7E:B580..B5BF','7E:B780..B7BF','7E:FE00..FE03','guarded effect descriptor/pointer bytes'],
   'CPU_ROM_reads':['01:FEF8..FEFF phase lookup','01:FF00..FFFF byte-transform lookup'],
   'DMA_helpers':'F9DE/FA14 consumeDPD0/D2, use sources7E:B580/7E:B780 and length64, and program channels4/5. Neither reads18B0.',
   'condition':'These bounds require the exact descriptor/pointer guards; arbitrary effects or changed pointers are not covered.'},
  'OAM_retention':{'actor_binding':'D836 tracks rendered actor inDP00;DA41 copies it intoDPCE/X;DF40 scalesX by16. Destinations1A9x identifyactor09 and1ACx identifyactor0C. The ordinary ledger actor column is the scheduler, not this renderer identity.',
   'third_word':{'store':'01:DFCD','next_pc':'01:DFD0','bytes':'9D0A1A','width':2,'formula':'(DP6E+DPFA)|DP66|DP74|DP78'},
   'fourth_word':{'store':'01:DFF2','next_pc':'01:DFF5','bytes':'9D0E1A','width':2,'formula':'(DP70+DPFA)|DP68|DP74|DP78'},
   'animation':'DC69..DC92 supplies lower tiles2/3 and flip0000;DC96..DCBF supplies3/2 and flip4000. Candidate retains the latter, while control redraws the former.',
   'hide_coordinate_offsets':[0,1,4,5,8,9,12,13],'untouched_tile_attribute_offsets':[2,3,6,7,10,11,14,15],
   'extra_exact_addresses':['01A9A','01A9B','01A9E','01A9F','01ACA','01ACB','01ACE','01ACF'],
   'candidate_exact_values':['03','6B','02','6B','03','6B','02','6B'],'control_exact_values':['02','2B','03','2B','02','2B','03','2B'],
   'candidate_last_visible_updates':{'09':269,'0C':233},'control_last_visible_update':344,
   'reason':'E3E4..E414 only overwrites the eight coordinate bytes withF0. It deliberately retains tile/attribute words from the last visible render.'},
  'acceptance_conditions':['Allow exactly18B0 plus the eight listed OAM bytes only after exact last-writer, DP00-derived actor, source-span and full-ledger validation.',
   '18B1 must remain00 on both sides; do not widen the direct-page exception.',
   'Require all hidden coordinatesF0, actual native OAM DMA, route completion and existing protected-state checks independently.',
   'Do not normalize residual values, add B0 to selected-sweep saves, or modify RAM/frame/controller/ROM contracts.',
   'This covers the guarded344-update pair and stopped caller return. Future unexecuted scene behavior and other effect configurations remain outside scope.']}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sfc',type=Path,required=True);p.add_argument('--output',type=Path);p.add_argument('--check',type=Path);a=p.parse_args()
 r=build(a.sfc.read_bytes());out=json.dumps(r,indent=2,sort_keys=True)+'\n'
 if a.check:need(a.check.read_text()==out,'Deterministic saved source manifest')
 if a.output:a.output.write_text(out)
 print(json.dumps({'status':r['status'],'manifest_sha256':sha(out.encode())},sort_keys=True))
if __name__=='__main__':main()
