#!/usr/bin/env python3
"""No-emulation batch preflight before bounded native invocation."""
import argparse,json,subprocess
from pathlib import Path
from fixture import build,need,sha,END,SENTINEL
from replay import lua

def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','out']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.out.mkdir(exist_ok=True);tools=Path(__file__).resolve().parent;rows={}
 for side in ['candidate','control']:
  rom,m=build(a.stable.read_bytes(),a.original.read_bytes(),side)
  cfg={k:m[k]for k in ['labels','gateway_labels','frame_words','exposure_cap','script_end','sentinel','prefix_counts','routes','counts','publications','local_writers']};f=a.out/(side+'_job.lua');f.write_text('return '+lua(cfg)+'\n');subprocess.run(['texluac','-p',str(f)],check=True)
  g=m['gateway_labels'];l=m['labels'];need(m['script_end']==0xc3cb and m['sentinel']==0xc3a6,'new end+sentinel');need(g['gateway']==0x21f6e0 and l['scene_entry']==0x21fc00 and l['controller_begin']==0x21d200,'code sections');need(rom[(g['route_entry']>>16)*0x8000+(g['route_entry']&0x7fff):][:4]==bytes.fromhex('2200fc21'),'gateway native JSL');need(rom[(g['final_stop']>>16)*0x8000+(g['final_stop']&0x7fff):][:2]==bytes.fromhex('80fe'),'bounded stop')
  need(m['exposure_cap']==344 and m['prefix_metadata']['pump_iterations']==336,'separate update caps');need(m['local_bytes']==40 and m['new_persistent_RAM']==0,'frame contract')
  rows[side]=dict(rom_sha256=sha(rom),gateway={k:f'{v:06X}'for k,v in g.items()},scene={k:f'{l[k]:06X}'for k in ['scene_entry','locals_ready','pump','controller_begin','controller_done','sweep_restored','locals_done','scene_return','fail']},native_fragment_bytes=82,genuine_end=f'{END:04X}',departure_sentinel=f'{SENTINEL:04X}',controller_bytes=m['controller_bytes'],gateway_bytes=m['gateway_bytes'],scene_bytes=m['scene_bytes'])
 for name in ['prefix.lua','active.lua','close.lua','capture.lua']:subprocess.run(['texluac','-p',str(tools/name)],check=True)
 prefix=(tools/'prefix.lua').read_text();active=(tools/'active.lua').read_text();close=(tools/'close.lua').read_text()
 need('elseif frame>=1200'in prefix and'prefix_frames>337'in prefix and'prefix_pumps<=336'in prefix,'separateprefixapproachcaps');need("if phase=='done'then return end;phase='done'"in prefix,'prefixstopdisablescallback');need("active=false\n if phase"in active,'activestopdisabledbeforecapture');need('active=false;emu.removeMemoryCallback(terminal_token'in close,'closureterminalcallbackremovedbeforecapture');need(all(x in active for x in ['pc==0x01c57d','pc==0x01c591','pc==0x01c5bc']),'sourceproven3nwriterPCs');need('isinstance(v,(list,tuple))'in(tools/'replay.py').read_text(),'Lua tuple serialization')
 result=dict(status='BATCH_PREFLIGHT_PASSED_NO_EMULATION',builds=rows,approach_frame_ceiling=1200,prefix_update_ceiling=336,prefix_frame_ceiling=337,combined_frame_ceiling=1537,observed_approach_entry_frame=985,predicted_combined_frames=1321,prefix_runner_seconds=180,prefix_process_seconds=200,prefix_cap_basis='1200 approach plus337 prefix; observed combined observer reached1200 within original180second runner cap; no perwrite observer in prefix',route_update_ceiling=344,route_runner_seconds=600,route_process_seconds=620,route_cap_basis='344*1.1seconds observed instrumentation cost, with about58percent margin; timeout remains FAIL',zero_frame_smoke_required_before_route=True)
 (a.out/'preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
