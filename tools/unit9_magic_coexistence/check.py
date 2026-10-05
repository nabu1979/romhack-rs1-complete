#!/usr/bin/env python3
"""Saved checks for the connection boundary only; no component-matrix replay."""
import argparse,json
from pathlib import Path
from fixture import build,need,sha

def validate(stable,original,wsc,work):
 m=json.loads((work/'build.json').read_text());ids=json.loads((work/'identity.json').read_text());r=json.loads((work/'result.json').read_text());rom,rebuilt=build(stable,original,'candidate')
 need((work/'probe.sfc').read_bytes()==rom and m==json.loads(json.dumps(rebuilt)),'deterministic exact own ROM');need(ids['rom']['sha256']==sha(rom) and ids['stable']['sha256']==sha(stable)and ids['original']['sha256']==sha(original)and ids['wsc']['sha256']==sha(wsc),'input identities')
 for key,name in [('observer','observer.lua'),('capture','capture.lua'),('job','job.lua')]:need(ids[key]['sha256']==sha((work/name).read_bytes()),key+' identity')
 need(ids['exit_code']==0 and ids['diagnostic_count']==0,'clean native execution')
 log=(work/'runner.stdout.log').read_text()+(work/'runner.stderr.log').read_text();need(not any(x in log for x in ['Uninitialized memory read','LuaException','stack traceback','Script failed','assertion failed','CONNECTION_','EMITTED_']),'native diagnostic scan')
 need(r['result']=='ACCEPTED_SCENE_CONNECTED_RETURN'and r['wake_updates']==337 and r['departure_updates']==344 and r['frames']<=2100,'bounded connection result')
 need(r['zero_input_waits']>=4 and r['non_target_gates']>0,'normal input and natural non-target control')
 for k,v in dict(op10=2,op30=1,op13=1,window_select=1,explicit_construct=1,glyph_render=18,op12=1,native12_nonzero_input=1,departure_publications=22,six_empty_positive=1,b8_writes=1,ROOT1A=1,ROOT_RTS=1,ROOT_CALLER=1,OUTER_RTL=1).items():need(r['counts'].get(k)==v,'count '+k)
 need(not r['counts'].get('automatic_construct'),'no unexpected native autolayout')
 lines=(work/'boundaries.tsv').read_text().splitlines();tags=[l.split('\t')[0]for l in lines]
 required=['ARTIFICIAL_B8_1_EIGHT_STONE_ENDPOINT','WAKE_ENTRY_NATIVE_LOSS_COMPLETE','ALL_SIX_EMPTY_336','SPEECH_DISPATCH_AFTER_337','HELD_NATIVE12','NATIVE12_A_RELEASE','NATIVE15_DISPATCH','QUEUES_AFTER_NATIVE15','DEPARTURE_ENTRY','MIDDLE_FORMATION','SIX_EMPTY_PREDICATES','DEPARTURE_LOCAL_RETURN','RESUME_EXISTING_LATE_TAIL','LATE_B8_SETTER_DISPATCH','EXISTING_FINAL_00FF','ORIGINAL_ROOT_00FF_LOAD','ROOT1A','ROOT_RTS','ROOT_CALLER','OUTER_RTL','ORIGINAL_CALLER_RETURN','ACCEPTED_SCENE_CONNECTED_RETURN']
 positions=[]
 for tag in required:need(tags.count(tag)==1,'one exact boundary '+tag);positions.append(tags.index(tag))
 need(positions==sorted(positions),'complete boundary order')
 def fields(tag):return dict(x.split('=',1)for x in lines[tags.index(tag)].split('\t')[1:])
 f=fields('ALL_SIX_EMPTY_336');g=fields('SPEECH_DISPATCH_AFTER_337');need(f['wake']=='336'and g['wake']=='337'and int(g['frame'])>int(f['frame']),'one next eligible opportunity before text')
 need(fields('QUEUES_AFTER_NATIVE15')['window'].startswith('00'),'native15 window clear')
 f=fields('ORIGINAL_CALLER_RETURN');need(f['pc']=='01C0DA'and f['sp']=='1F14'and f['slot']=='004EE01A4FE0'and f['B8']=='2D'and f['scope']=='0000','original exact return boundary')
 b8=[];later_inventory=[];pending_writes=[]
 for line in(work/'targeted_writes.tsv').read_text().splitlines():
  aa,before,value,pc,phase,frame=line.split('\t');a=int(aa,16)
  if a==0x10f9 and phase!='approach'and before!=value:b8.append(line)
  if 0x101d<=a<=0x1098 and phase!='approach':later_inventory.append(line)
  if a in list(range(0x18f0,0x18f8))+[0x180a,0x180b]and phase!='approach':pending_writes.append(line)
 need(len(b8)==1 and b8[0].split('\t')[1:5]==['1D','2D','00C7DE','return'],'exact original late native setter')
 need(not later_inventory and not pending_writes,'no late inventory/pending writes')
 need(len((work/'setup_writes.tsv').read_text().splitlines())==131,'exact declared130 setup writes')
 entry=(work/'wake_entry.ram').read_bytes();final=(work/'final.ram').read_bytes()
 for a,n in [(0x101d,124),(0x1883,5),(0xa300,16),(0x18f0,8),(0x180a,2),(0x15f9,1),(0x15fd,1),(0x11ad,1),(0x1832,1),(0x1f15,0x2000-0x1f15)]:need(entry[a:a+n]==final[a:a+n],f'protected final range {a:X}')
 need(entry[0x18f0:0x18f2]==bytes.fromhex('d002'),'original pending02D0 was not zero')
 need(final[0x10f9]==0x2d and final[0x1ff10:0x1ff12]==bytes(2),'B8 and scope')
 for a in range(7,13):need(final[0x1127+2*a:0x1129+2*a]==bytes.fromhex('8080')and final[0x1165+a]==m['counts'][str(a)]and final[0x1400+a]==0 and final[0x14ba+2*a:0x14bc+2*a]==bytes(2)and final[0x14f8+2*a:0x14fa+2*a]==bytes(2),'all six final actor states')
 pubs=[]
 for line in(work/'departures.tsv').read_text().splitlines():pubs.append(dict(x.split('=',1)for x in line.split('\t')))
 first=[(x['actor'],int(x['update']))for x in pubs if x['slot']=='1'];need(first==[('0A',2),('08',38),('0C',74),('09',110),('0B',146),('07',182)],'official staggered release order')
 # Snapshot-scoped background continuity supplements the already accepted cut/source proof.
 snapshots={name:(work/(name+'.ram')).read_bytes()for name in ['wake_entry','speech','formation','all_hidden','final']}
 cut=bytes.fromhex('0303030303010100000000000000000000000000000000000000000003030303')
 for name,ram in snapshots.items():
  need(bytes(ram[0x6000+y*128+0x67]for y in range(0x48,0x68))==cut and ram[0x18e4:0x18e6]==bytes.fromhex('000f'),'snapshot terrain cut '+name)
  for actor in range(13,19):need(ram[0x1127+2*actor]<=0x66,'background confined at '+name)
 need(entry[0x114b:0x114d]!=final[0x114b:0x114d],'native background actor12 remained active')
 artifacts={}
 for name in ['wake_entry','speech','formation','all_hidden','final']:
  artifacts[name]={}
  for ext in ['ram','png','mss']:
   f=work/(name+'.'+ext);need(f.is_file()and f.stat().st_size>0,'actual '+f.name);artifacts[name][ext]=sha(f.read_bytes())
 return dict(status='PASS_BOUNDED_ACCEPTED_SCENE_CONNECTION_ONLY',rom_sha256=sha(rom),result=r,boundary_order=required,first_departures=first,native_late_B8_write=b8[0],pending02D0_preserved=True,background_snapshot_continuity=dict(actor12_initial=entry[0x114b:0x114d].hex(),actor12_final=final[0x114b:0x114d].hex(),cut_unchanged_at_all_five_captures=True,limit='snapshot/source support; no new whole-runtime background write matrix'),natural_non_target_gate_controls=r['non_target_gates'],artifacts=artifacts,not_claimed=['whole natural story','refusal','revisit','final Unit7 B8 contract','Unit9 whole PASS','Unit10'],provenance='Fresh own-ROM run from established artificial B8=1/eight-stone endpoint, native acceptance/removal, no old endstate compatibility seam',source_tool_hashes={p.name:sha(p.read_bytes())for p in [Path(__file__),Path(__file__).with_name('fixture.py'),Path(__file__).with_name('prefix_fixture.py'),Path(__file__).with_name('replay.py')]})

def main():
 p=argparse.ArgumentParser()
 for k in ['stable','original','wsc','work','output']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();r=validate(a.stable.read_bytes(),a.original.read_bytes(),a.wsc.read_bytes(),a.work);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k]for k in ['status','rom_sha256','result']}))
if __name__=='__main__':main()
