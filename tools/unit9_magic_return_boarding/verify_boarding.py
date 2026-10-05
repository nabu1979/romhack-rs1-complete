#!/usr/bin/env python3
"""Verify saved boarding/display artifacts without emulation; emit metadata only."""
from pathlib import Path
import argparse,json,struct
from boarding_run import sha,need,build,PINS,syntax
from display_run import build as display_build
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
def state(p):return dict(s.split('\t',1)for s in p.read_text().splitlines())
def artifact(p):return dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
def main():
 ap=argparse.ArgumentParser()
 for n in ['base','wsc','original_sfc','source_state','source_ram','native_control_ram','work','output']:ap.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=ap.parse_args();base=a.base.read_bytes();wsc=a.wsc.read_bytes();native=a.original_sfc.read_bytes();src=a.source_ram.read_bytes();control=a.native_control_ram.read_bytes();root=a.work
 need(sha(base)==PINS['base']and sha(wsc)==WSC and sha(native)==SFC,'ROM identities')
 need(sha(a.source_state.read_bytes())==PINS['state']and sha(src)==PINS['reference_ram'],'legacy source identity')
 r1=root/'run1';d1=root/'display1';candidate,m=build(base);display,dm=display_build(candidate)
 need((r1/'probe.sfc').read_bytes()==candidate and(d1/'probe.sfc').read_bytes()==display,'rebuild equality')
 records={name:json.loads((p/'result.json').read_text())for name,p in [('boarding',r1),('display',d1)]}
 identities={name:json.loads((p/'identity.json').read_text())for name,p in [('boarding',r1),('display',d1)]}
 for name,v in identities.items():need(v['exit_code']==0 and v['diagnostics']==0,name+' clean process')
 x=records['boarding'];y=records['display']
 need(x['result']=='FAIL_VISIBLE_FINISH'and x['frames']==30 and x['boarding_entries']==x['native_move_entries']==x['boarding_returns']==1 and x['coordinate_writes']==1 and x['BF_writes']==2 and x['draw_calls_after_boarding']==0,'retained boarding status')
 need(y['result']=='FAIL_FRESH_OAM_OWNERSHIP'and y['frames']==9 and y['native_actor_draws']==y['native_player_draws']==1 and y['display_frames_after_draw']==8 and not y['boat_WRAM_group_preserved'],'retained display status')
 before=(r1/'final.ram').read_bytes();after=(d1/'final.ram').read_bytes();oam=(d1/'final.oam').read_bytes()
 for r in [before,after]:
  need(r[0x101d:0x1099]==src[0x101d:0x1099]and r[0x10f9]==0x2d and r[0x100b:0x100d]==bytes.fromhex('1d30')and r[0x10fb:0x10fd]==b'\3\3'and r[0x1805]==0,'protected fields and drained boarding')
 need(before[0x1a20:0x1a30]==control[0x1a20:0x1a30],'historical native boat control')
 delta=[i for i in range(16)if before[0x1a20+i]!=after[0x1a20+i]];need(delta==[2,6,10,14],'only boat tile phase changed')
 need([after[0x1a20+i]for i in delta]==[0x26,0x26,0x27,0x27]and[before[0x1a20+i]for i in delta]==[0x24,0x24,0x25,0x25],'native alternate tiles')
 need(after[0x1a20:0x1a30]==oam[0x20:0x30],'fresh boat hardware OAM')
 for a0 in [0x50,0x1f0]:
  need(all(after[0x1a00+a0+1+i*4]==oam[a0+1+i*4]==0xf0 for i in range(4)),'hero OAM ownership hidden')
 for path,pc in [(r1,0xc404),(d1,0xc408)]:
  r=(path/'final.ram').read_bytes();s=state(path/'final.state.tsv');need((int(s['cpu.k']),int(s['cpu.pc']),int(s['cpu.sp']),int(s['cpu.d']),int(s['cpu.dbr']))==(0,0xa0a5,0x1f0d,0x1200,0),'safe exec boundary')
  need(int.from_bytes(r[0x129c:0x129e],'little')==pc and r[0x129e]==0x22 and int.from_bytes(r[0x129f:0x12a1],'little')==0xc442,'unfetched private tail')
  syntax(path/('boarding.lua'if path==r1 else'display.lua'));syntax(path/'job.lua');syntax(path/'capture.lua')
 need(wsc[0x382520:0x38253c]==bytes.fromhex('b13fb0009a94260080833e3df0307609b13fb0019a94260080e95401'),'operation81 exact source')
 need(wsc[0x383f75:0x383fa4]==bytes.fromhex('268a4f019a9f260080268a57028af2c0ea0480e60f830694f10383c3033ad0770b3ac67707830694f102eb00e9c009'),'opcode28 exact source')
 event_facts={}
 for eid,expected in [(0x408,'1e81283f110409040a'),(0x409,'28c02200ff4a2001310f01040b'),(0x40a,'28c02200ff4a2001410f01040b')]:
  p,b,_,n=struct.unpack_from('<HBBH',wsc,0x4b000+eid*8);off=(b&63)*65536+p;data=wsc[off:off+n];need(data==bytes.fromhex(expected),f'event{eid:04X}')
  event_facts[f'{eid:04X}']=dict(file_offset=f'{off:06X}',bytes=n,sha256=sha(data))
 spans=[('native_boarding',0xc056,0xc0aa),('native_display_loop',0x82e2,0x837f),('hero_draw_and_hide',0xd2dc,0xd30a),('boat_animation_phase',0xdb2e,0xdb38),('boat_native_tile_choices',0xde19,0xde91),('OAM_writer',0xdf40,0xdf78),('boarding_coordinate_instruction',0x8bf9,0x8bfc),('bird_coordinate_instruction',0xc5ec,0xc5ef)]
 source_ranges=[]
 for name,lo,hi in spans:
  need(base[lo:hi]==native[lo:hi],name+' unchanged native source');source_ranges.append(dict(name=name,file_start=f'{lo:06X}',file_end_exclusive=f'{hi:06X}',sha256=sha(native[lo:hi])))
 for name,lo,hi in [('WSC_operation81',0x382520,0x38253c),('WSC_opcode28',0x383f75,0x383fa4)]:source_ranges.append(dict(name=name,file_start=f'{lo:06X}',file_end_exclusive=f'{hi:06X}',sha256=sha(wsc[lo:hi])))
 report=dict(status='BOARDING_AND_DISPLAY_COMPONENT_EVIDENCE_WITH_RETAINED_OBSERVER_FAILURES',base_sha256=sha(base),original_sfc_sha256=SFC,wsc_sha256=WSC,probe_sha256=sha(candidate),display_probe_sha256=sha(display),original_runtime_records=records,process_status={k:{'exit_code':v['exit_code'],'diagnostics':v['diagnostics']}for k,v in identities.items()},checks=dict(native_boarding_position_and_BF=True,inventory_B8_B9_unchanged=True,native_render_pipeline_observed=True,boat_geometry_and_attributes_preserved=True,boat_tile_only_animation_delta=delta,hardware_boat_matches_WRAM=True,hero_WRAM_and_hardware_hidden=True,both_terminal_captures_safe_exec=True,boarding_replay_in_display=False),source_ranges=source_ranges,wsc_events=event_facts,entry_direction=dict(previous_claim='The previous X>30→0409/left statement was incorrect.',opcode28='Advance3; skip the following2 bytes only when the flag lies inside the inclusive nibble range.',operation81='3F=0 for playerX<=30hex;3F=1 for playerX>30hex.',selection=['X<=30hex:0409/player31 left','X>30hex:040A/player41 right'],legacy_input='After boardingX=1Dhex selects0409/left; no coordinate adaptation needed.',runtime_pre_move_tested=False),source_label_corrections=[{'instruction':'01:8BF9 DEC $100B','callback_next_PC':'01:8BFC'},{'instruction':'01:C5EC STA $1127,X','callback_next_PC':'01:C5EF'}],later_actor06='F4 kind14 is not identified as F9 kind09 mage; reserve hidden until its later speaker identity/layout is mapped.',artifacts={name:{f.name:artifact(f)for f in path.iterdir()if f.is_file()and f.name!='runner.log'}for name,path in [('boarding',r1),('display',d1)]},source_control_RAM=artifact(a.native_control_ram),limits=['Compatible legacy entry with historical artificial B8=2/B9=D and empty inventory; not a current-ROM full-story journey.','Both original observer FAIL results remain unchanged. The display failure was an overstrict full-OAM byte-identity condition; source-proven animation changes only tile numbers.','Native displayed boat/hidden hero ownership is established for this bounded component. No nine birds, WSC pre-move, recovery sound, grant timing or destination cleanup was executed here.','Normal-contact postamble terrain flags are not reproduced by the direct0F93 primitive; the actual visual and logical boarding checks have the stated narrower scope.','Raw ROM, savestates, RAM and audio state remain private; this export contains statuses, selected gameplay fields and hashes only.'])
 a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'output_sha256':sha(a.output.read_bytes())}))
if __name__=='__main__':main()
