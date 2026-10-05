#!/usr/bin/env python3
"""Read saved native segment artifacts and verify their exact continuation chain."""
import argparse,hashlib,json
from pathlib import Path
ROM='4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0'
STATE='9547021871d0039186af178b5b271f32ea4c610086b0de6bc0db3bbf91d24004'
RAM='982c3887b49de3e1d2d370439e3a42b3f879d137f481a8ac5b09af350896b36b'
CORE='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
CAPTURE='450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7'
NAMES=['01_north','02_east_south','03_native_drain','04_exit_settle','05_stairs','06_stair_plane','07_shore_approach','08_escape_menu','09_escape_once','10_escape_brief','11_shore_detour','12_shore_south']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def check(root):
 previous={'state':STATE,'ram':RAM};previous_cpu=None;stages=[]
 for name in NAMES:
  d=root/name;pre=json.loads((d/'preflight.json').read_text());res=json.loads((d/'result.json').read_text());run=json.loads((d/'runtime.json').read_text());checked=json.loads((d/'checked.json').read_text())
  for k,h in dict(previous,rom=ROM,core=CORE,runner=RUNNER,capture=CAPTURE).items():need(pre['inputs'][k]['sha256']==h,name+' input '+k)
  if previous_cpu:need(pre['config']['restore_cpu']==previous_cpu,name+' exact prior CPU')
  need(pre['setup_writes']==[] and res['setup_writes']==0,name+' zero setup')
  need(run['exit_code']==0 and not run['process_timeout'],name+' process result')
  need(run['diagnostics']==(3094 if name=='11_shore_detour'else 0),name+' recorded diagnostic count;11 remains unresolved')
  for n,h in pre['prepared'].items():need(sha(d/n)==h,name+' prepared '+n)
  for n,h in run['files'].items():need(sha(d/n)==h,name+' executed artifact '+n)
  source=(d/'walk.lua').read_text();need('emu.write('not in source and 'emu.setState('not in source,name+' read-only observer')
  trace=(d/'trace.tsv').read_text();need('RESTORE_VERIFIED_ZERO_SETUP' in trace,name+' complete restore guard passed')
  r=(d/'final.ram').read_bytes();need(len(r)==0x20000,name+' full WRAM')
  need(r[0x10f9]==0x20 and r[0x10f2]==0x2d,name+' progression')
  need(r[0x101d:0x1099]==b'\xff'*124,name+' empty bag')
  need(r[0x1015:0x1019]==bytes.fromhex('e5061d30') and r[0x1099:0x109d]==b'\xff'*4,name+' boat records')
  need(r[0x1ff00:0x1ff42]==bytes(66),name+' context/scope')
  need(res['frames']<=pre['config']['frame_cap'],name+' frame cap')
  inp=[]
  for line in(d/'inputs.tsv').read_text().splitlines()[1:]:
   row=line.split('\t')
   if len(row)==4:i,f,k,pos=row;inp.append(dict(index=int(i),frame=int(f),key=k,position=pos))
   else:f,k=row;inp.append(dict(frame=int(f),key=k))
  permitted=['none','right','a']if name=='10_escape_brief'else ['none','a']if name=='09_escape_once'else ['none','up','down','left','right']
  need(all(row['key'] in permitted for row in inp),name+' only declared native inputs')
  if name=='09_escape_once':need([(v['frame'],v['key'])for v in inp]==[(1,'none'),(10,'a'),(12,'none')],name+' exactly one A pulse')
  if name=='10_escape_brief':need([(v['frame'],v['key'])for v in inp]==[(1,'none'),(10,'right'),(12,'none'),(70,'a'),(72,'none')],name+' right then exactly one A pulse')
  previous={'state':sha(d/'final.mss'),'ram':sha(d/'final.ram')};previous_cpu=res['restore_cpu']
  stages.append(dict(name=name,inputs={k:v['sha256']for k,v in pre['inputs'].items()},output=previous.copy(),image_sha256=sha(d/'final.png'),observer_sha256=sha(d/'walk.lua'),job_sha256=sha(d/'job.lua'),preflight_sha256=sha(d/'preflight.json'),runtime_sha256=sha(d/'runtime.json'),result=res,checked_status=checked['status'],runtime_summary=dict(exit_code=run['exit_code'],process_timeout=run['process_timeout'],diagnostics=run['diagnostics']),caps=dict(frames=pre['config']['frame_cap'],runner_seconds=pre['runner_seconds'],process_seconds=pre['process_seconds']),inputs_supplied=inp,final=dict(xy=f'{r[0x100b]:02X}:{r[0x100c]:02X}',map=f'{int.from_bytes(r[0x15e0:0x15e2],"little")&0xfff:03X}',raw11A0=f'{r[0x11a0]:02X}',plane_bit80=bool(r[0x11a0]&0x80),mode1804=f'{r[0x1804]:02X}',B8B9='20',AAAB='2D',bag_empty=True,scope='0000',boat1015='E5061D30',boat1099='FFFFFFFF')))
 return dict(schema='rs1-native-return-chain-v1',status='EXACT_ACCEPTED_STATE_CHAIN_TO_NEAR_SHORE_OCCUPANCY_STOP_RETURN_UNPROVEN_DIAGNOSTICS_RETAINED',rom_sha256=ROM,initial_accepted_state_sha256=STATE,initial_accepted_ram_sha256=RAM,additional_setup_writes=0,stages=stages,retained_caveats=['Initial accepted state retains its previously documented prepared-field lineage; this is not proof of full natural-story entry.','02 preserved its per-tile observer STOP when native tunnel movement continued after input release.','03 preserved its black capture at first new-map idle;04 verified60actual field frames and drawn chamber.','07 ordinary battle entry was missed by1684/1880guards, so fixed2800frame cap ended it. No battle command was supplied in07.','08 selected the existing escape menu without A.09 confirmed action7D once, native escape word0800/raw0008 occurred, cleanup returned to field, but an automatic reencounter occurred during stationary field60wait. No second battle command was supplied;1200frame cap saved that new battle.','10 used the existing reopened escape menu and one A confirmation, then saved the first input-ready field plus2frames.11 and12 withheld directional input when a live actor occupied the next tile.','11 has3094 unresolved uninitialized-read diagnostics beginning before directional input;12 has0, which does not resolve11. No claim of clean overall runtime.','Current fieldF4/22:31 is before intended shore approach1F:30. Boat02 remainsC0; contact eligibility and actual return entry were not exercised.','Boat contact, recovery, original port return, B8=3, Unit9-wide completion and Unit10 are unproven.'])
def main():
 p=argparse.ArgumentParser();p.add_argument('--private-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=check(a.private_root.resolve());a.out.write_text(json.dumps(r,indent=2)+'\n');print(r['status'])
if __name__=='__main__':main()
