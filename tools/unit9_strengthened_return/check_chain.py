#!/usr/bin/env python3
"""Verify the separate player-strength fixture and saved native boat approach."""
import argparse,hashlib,json
from pathlib import Path
ROM='0f11ff9606b5c502491519055787cbcaf8fd606e84ba7b711d922780a10c5393'
STATE='3ce2a529f793ce649a6ae430bd1baa2db8fd388e33c5a0d014204851cc9ba99a'
RAM='a67ddb334a6b24ff4e85b25e829be93f8450fa056c1343018d9a88b5aa0bbb07'
CORE='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
CAPTURE='450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7'
SOURCE_CPU=dict(k=1,pc=0x80ce,a=16,x=0,y=41,ps=35,d=0x1800,dbr=1,sp=0x1f1f)
NAMES=['01_weapon_menu','02_weapon_menu_continue','03_weapon_menu_initialize','04_native_attack','05_reward_acknowledge','06_shore_four_steps','07_blocking_enemy_battle','08_blocking_basic_attack','09_blocking_reward','10_boat_approach_contact','11_last_blocking_enemy','12_last_blocking_continue','13_last_blocking_reward','14_boat_native_call']
SETUP={0xe:0xe7,0xf:3,0x10:0xe7,0x11:3,0x16:99,0x18:99,0x1e:99,0x20:99,0x53:4,0x54:15}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def need(v,m):
 if not v:raise ValueError(m)
def lua(v):
 if isinstance(v,bool):return'true'if v else'false'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,list):return'{'+','.join(map(lua,v))+'}'
 if isinstance(v,dict):return'{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 return str(v)
def check(root):
 stages=[];previous={'state':STATE,'ram':RAM};previous_cpu=SOURCE_CPU;source_ram=None
 for ix,name in enumerate(NAMES):
  d=root/name;pre=read(d/'preflight.json');res=read(d/'result.json');run=read(d/'runtime.json');cfg=pre['config']
  for k,h in dict(previous,rom=ROM,core=CORE,runner=RUNNER).items():need(pre['inputs'][k]['sha256']==h and sha(Path(pre['inputs'][k]['path']))==h,name+' actual exact input '+k)
  for n,h in pre['prepared'].items():need(sha(d/n)==h,name+' prepared '+n)
  for n,h in run['files'].items():need(sha(d/n)==h,name+' executed '+n)
  need(sha(d/'capture.lua')==CAPTURE and sha(d/'probe.sfc')==ROM,name+' helper/same ROM')
  need(cfg['restore_cpu']==previous_cpu,name+' exact prior CPU')
  need((d/'job.lua').read_text()=='return '+lua(cfg)+'\n',name+' actual config matches checked JSON')
  need(run['exit_code']==0 and not run['process_timeout'],name+' process')
  diagnostics=((d/'stdout.log').read_bytes()+(d/'stderr.log').read_bytes()).count(b'Uninitialized memory read')
  need(run['diagnostics']==diagnostics,name+' diagnostics retained')
  need(res['frames']<=cfg['frame_cap'],name+' finite frame cap')
  observer=(d/'walk.lua').read_text();need('emu.setState('not in observer,name+' no CPU edits')
  trace=(d/'trace.tsv').read_text()
  if ix==0:
   source_ram=Path(pre['inputs']['ram']['path']).read_bytes();setup=(d/'setup.ram').read_bytes();expected=bytearray(source_ram)
   for a,v in SETUP.items():expected[a]=v
   need(setup==expected and sha(d/'setup.ram')==pre['expected_setup_ram_sha256'],'exact ten changed player bytes only')
   need(pre['setup_writes']==[[a,source_ram[a],v]for a,v in sorted(SETUP.items())] and res['setup_writes']==10,'declared player setup')
   need(observer.count('emu.write(')==1 and 'DECLARED_FIELD_SETUP_COMPLETE_NO_FURTHER_WRITES'in trace,'single declared initialization path')
  else:
   need(pre['setup_writes']==[] and res['setup_writes']==0 and 'emu.write('not in observer,name+' no later setup/writes')
   need('RESTORE_VERIFIED_ZERO_SETUP'in trace,name+' full RAM/CPU guard completed')
  r=(d/'final.ram').read_bytes();w=lambda a:int.from_bytes(r[a:a+2],'little')
  need(len(r)==0x20000 and r[0x10f9]==0x20 and r[0x10f2]==0x2d,name+' full WRAM/progression')
  need(r[0x101d:0x1099]==bytes([255])*124 and r[0x1015:0x1019]==bytes.fromhex('e5061d30') and r[0x1099:0x109d]==bytes([255])*4 and w(0x11b2)==0xed10,name+' empty bag/coherent boat records')
  need(r[0x1ff00:0x1ff42]==bytes(66),name+' scope/context unset')
  previous={'state':sha(d/'final.mss'),'ram':sha(d/'final.ram')};previous_cpu=res['restore_cpu']
  stages.append(dict(name=name,input_hashes={k:v['sha256']for k,v in pre['inputs'].items()},output_hashes=previous.copy(),image_sha256=sha(d/'final.png'),observer_sha256=sha(d/'walk.lua'),job_sha256=sha(d/'job.lua'),preflight_sha256=sha(d/'preflight.json'),runtime_sha256=sha(d/'runtime.json'),result=res,limits=pre['limits'],diagnostics=diagnostics,inputs=(d/'inputs.tsv').read_text().splitlines(),final=dict(hero=f'{r[0x100b]:02X}:{r[0x100c]:02X}',map=f'{w(0x15e0):04X}',raw11A0=f'{r[0x11a0]:02X}',B8B9='20',bag_empty=True,boat_record='E5061D30',boat_cache_word='ED10',party_bytes={f'{a:05X}':r[a]for a in SETUP},gold=w(0x1006),battle_count=w(0x1125),pending={f'{a:04X}':f'{w(a):04X}'for a in [0x180a,0x18f0,0x18f6]})))
 end=root/NAMES[-1];entry=read(end/'entry.json');need(previous_cpu==entry['cpu'] and previous_cpu['k']==1 and previous_cpu['pc']==0xc0d6 and previous_cpu['x']==0x72,'genuine final native boat boundary')
 need(sum(s['result'].get('native_basic_attacks',0)for s in stages)==3,'three native basic attacks')
 need(sum(s['result'].get('cleanup_calls',0)for s in stages)==3,'three original victory cleanups')
 need('EXPECTED_BOAT02_MATCH_RELEASED'in(end/'trace.tsv').read_text(),'native actor02 match observed before0072')
 return dict(schema='rs1-strengthened-native-boat-entry-v1',status='EXACT_SEPARATE_TEN_BYTE_PLAYER_FIXTURE_THREE_NATIVE_VICTORIES_TO_GENUINE_BOAT_NPC_CALL',ROM_sha256=ROM,origin=dict(state_sha256=STATE,ram_sha256=RAM,integrated_evidence_sha256='9aa872dcfe8578579dea199613a5f18a0cb8e0ef5e69a4564c83a68691d1d1f3',initial_setup=[dict(address=f'{a:05X}',before=source_ram[a],after=v)for a,v in sorted(SETUP.items())],later_setup_writes=0,enemy_or_result_setup_writes=0),stages=stages,boat_entry=entry,caveats=['Separate explicitly strengthened fixture, not an unchanged continuation of the earlier non-strengthened chain or fully natural story. CurrentHP/maxHP999, base/current strength and dexterity99, weapon1 IronSword04/proficiency15 were initialized once in the field.', '01 retained the ordinary player-contactC1 boundary;02 retained the normal pending-consumed battle initialization boundary;11 retained a zero-frame field-phase assertion stop. All continued from the actual saved stop, with no rewind or repeated setup.', '07 retained a menu mismatch after two right inputs returned to the general menu. A was withheld.08 used one right after actual menu review;12 conditioned right on the actual current weapon/general window.', '04 reached native victory but its1200frame cap stopped at the8gold result text.05 acknowledged that exact state once; it did not repeat the attack. Subsequent7gold/15gold result texts were captured and acknowledged in09/13.', '03 has2858 unresolved uninitialized-read diagnostics. All other reported stages have0; this does not resolve03 or earlier integrated-chain diagnostics.', 'Actual blocking enemies0D/0B/0A were defeated by original basic action04 with original HP19/17/50. Natural rewards8+7+15 gold and enemy hiding were observed; enemy/result/progress/bag/boat values were not injected.', 'Final native0072 contact hasM=0 for all ordinary actor movement bytes. It does not establish a moving-actor guard failure at natural lookup, or a need for the candidate drain helper.', 'Helper/body execution, nine-item recovery, B8=3, original port return, Unit9-wide completion and Unit10 remain unproven by this evidence.'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--private-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();result=check(a.private_root);a.out.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
