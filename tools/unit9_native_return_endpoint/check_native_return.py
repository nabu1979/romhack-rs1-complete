#!/usr/bin/env python3
"""Read existing continuous-state segments; preserve runtime FAIL receipts verbatim."""
import argparse,hashlib,json
from pathlib import Path
ROM='4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0'
RAM_PINS=['d675f09f41c906cff4004ec7510c0adda5973bc0dab92761686a98052e8dbb44','40ad7ce52f43da767e1e22f2ddf71424a3ccb9786f43e46ee77409f7f749c4e1','333d670ea2ab5c0d1cff39c5cd71d392e259f8c557e3693138ce00ce05b54427','81db07b5872c674e78789c2d2447d4cbbc9325346d9386cbc80abc154cd3e98b']
PARTY=[0xE,0xF,0x10,0x11,0x16,0x18,0x1E,0x20,0x53,0x54]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def load(p):return json.loads(p.read_text())
def artifact(p):return dict(name=p.name,sha256=sha(p.read_bytes()))
def state(p):
 d={}
 for line in p.read_text().splitlines():
  k,v=line.split('\t',1);d[k]=v=='true' if v in ['true','false'] else int(v) if v.lstrip('-').isdigit() else v
 return d
def main():
 p=argparse.ArgumentParser();p.add_argument('--entry',type=Path,required=True);p.add_argument('--runs',type=Path,required=True);p.add_argument('--rom',type=Path,required=True);p.add_argument('--transition',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 rom=a.rom.read_bytes();need(sha(rom)==ROM,'same4a77 target');dirs=[a.entry]+[a.runs/n for n in ['no-helper-prepared','native-wait-tail','held-A-tail']];rams=[(d/'final.ram').read_bytes() for d in dirs]
 for r,h in zip(rams,RAM_PINS):need(len(r)==0x20000 and sha(r)==h,'actual recorded RAM pin')
 rs=[load(d/'result.json')for d in dirs[1:]];runtime=[load(d/'runtime.json')for d in dirs[1:]];prefix=load(dirs[1]/'prefix-result.json');transition=load(a.transition)
 need(transition['target_ROM_sha256']==ROM and transition['drain_helper_never_executed'] is True and transition['additional_RAM_setup_writes']==0,'explicit ROM switch without executed helper')
 need(transition['input_ram_sha256']==RAM_PINS[0] and transition['input_state_sha256']==sha((dirs[0]/'final.mss').read_bytes()),'switch actual entry')
 expected_fails=['FAIL_EXACT_RETURN_NATIVE12_WAIT','FAIL_UNEXPECTED_NON_A_WAIT_EXIT','FAIL_NATIVE_RECONSTRUCTION_AUDIO']
 need([r['result']for r in rs]==expected_fails,'retain three original observer FAIL results')
 need([r['total_frames']for r in rs]==[527,532,937] and [r['frames']for r in rs]==[11,16,421],'monotonic elapsed budgets')
 need(prefix['frames']==516 and prefix['result']=='PASS_CONTINUOUS_NINE_PREFIX','actual prefix receipt')
 for k in ['logical08','sound_requests','driver_returns','SPC_acceptances']:need(prefix[k]==9,'nine '+k)
 need(prefix['grant_writes']==18 and prefix['pumps']==prefix['sweeps']==480 and prefix['nmi']==prefix['rti']==480 and prefix['irq']==0,'nine body and one delayed nine-item insertion')
 need(prefix['setup_game_writes']==0 and prefix['boarding_calls']==1 and prefix['pre_move_calls']==1,'native prefix setup/input')
 for i in [1,2]:
  need(rs[i]['input_wait_state_sha256']==sha((dirs[i]/'final.mss').read_bytes()) and rs[i]['input_wait_ram_sha256']==RAM_PINS[i],'actual saved-state segment lineage')
 need(rs[0]['input_native_contact_state_sha256']==sha((dirs[0]/'final.mss').read_bytes()),'native entry lineage')
 need(all(r['setup_game_writes']==0 and r['helper_executed'] is False and r['helper_adopted'] is False for r in rs),'no setup writes or helper execution')
 need(all(rt['exit_code']==0 and rt['process_timeout'] is False for rt in runtime),'process completion only')
 for d,rt in zip(dirs[1:],runtime):
  for name in ['final.ram','final.mss','result.json','observe.lua','job.lua','final.state.tsv']:
   need(rt['files'][name]==sha((d/name).read_bytes()),'runtime artifact hash '+name)
  need(sha((d/'probe.sfc').read_bytes())==ROM,'all return segments same4a77')
  need(load(d/'party_compare.json')['all_preserved'] is True,'runtime party comparison')
 need(all(bytes(r[x]for x in PARTY)==bytes(rams[0][x]for x in PARTY)for r in rams),'actual ten player bytes preserved')
 bag=bytes.fromhex('2601e001e101e201e301e401e601e801e901')+bytes([255])*106
 need(rams[0][0x101d:0x1099]==bytes([255])*124 and all(r[0x101d:0x1099]==bag for r in rams[1:]),'nine distinct items once; granted bag preserved through continuations')
 rw=lambda r,p:int.from_bytes(r[p:p+2],'little');f=rams[-1];s=state(dirs[-1]/'final.state.tsv');t=rs[-1]
 need(s['cpu.k']==1 and s['cpu.pc']==0xc0da and s['cpu.sp']==0x1f14,'actual native return CPU boundary')
 need(rw(f,0x15e0)==0x15 and rw(f,0x100b)==0x4e42 and f[0x10f9]==0x30 and f[0x10fc]==0 and rw(f,0x1ff10)==0 and f[0x129b]==0 and rw(f,0x180a)==0 and rw(f,0x18f6)==0,'harbor/gameplay/context endpoint')
 need(t['actor_updates']==t['sweeps']==t['nmi']==t['rti']==13 and t['native47']==12 and t['native4a']==1 and t['outward_calls']==t['player_coordinate_writes']==1,'actor speaker and one native outward step')
 need(t['normal_A_acknowledgments']==1 and t['additional_A_pulses']==0 and t['prior_A_pulses']==1 and t['wait_advanced'] is True and t['new86_requests']==0,'one prior A acknowledged, no replay or extra SE86')
 need(t['record_loads']==t['oam_clears']==t['motion_initializations']==1 and t['destination_draws']==35,'native harbor reconstruction')
 # Corroborate the loader count with the preceding saved flags; the runtime
 # observer evaluated actual flags at CF0D and checked the loaded count at BCDE.
 # Final AD=8 differs from pre-return AD=0, so final flags must not refilter actors.
 need(rom[0xc002a:0xc002c]==bytes.fromhex('7d8c'),'original map15 pointer');at=0xc0c8e;template=None;count=6;records=0
 while rom[at]!=255:
  if rom[at]==254:
   need(template is not None,'compressed map template');v=bytearray(template);v[1:4]=rom[at+1:at+4];at+=4
  else:
   n=9+rom[at+8];v=bytearray(rom[at:at+n]);template=bytes(v);at+=n
  b=rams[-2][0x109d+(v[0]>>1)];flag=(b&15)if v[0]&1 else(b>>4);count+=int(v[1]>>4<=flag<=v[1]&15);records+=1
 need(at==0xc0ce3 and records==10 and count==t['expected_destination_actor_count']==f[0x187c]==14,'preceding-state corroboration plus actual runtime loader count')
 need(f[0x1133:0x1135]+f[0x1444:0x1445]+f[0x1463:0x1464]+f[0x1488:0x148a]==bytes.fromhex('43481112ff00'),'original harbor actor06 rebuilt')
 pairs=[(rw(r,0x1702),rw(r,0x1706))for r in rams];need(all(x==pairs[0]for x in pairs)and pairs[0]==(0x6f0f,0x6f0f),'actual entry BGM parameter/cache maintained')
 native=rom[0x201b8:0x201bf];need(native==bytes.fromhex('a6028e42218606'),'native driver sends/caches incoming parameter pair')
 traces=[(d/'tail.trace.tsv').read_text()for d in dirs[1:]]
 need(traces[1].count('NORMAL_A_ARMED_AFTER_TEXT_WAIT')==1 and 'PRIOR_A_ACKNOWLEDGED_HELD_PATH' in traces[2] and 'NATIVE12_ADVANCED_TO_CLOSE' in traces[2],'recorded ordinary A lineage')
 ordered=['PRIOR_A_ACKNOWLEDGED_HELD_PATH','NATIVE12_ADVANCED_TO_CLOSE','ACTOR06_NATIVE_RECORD_READY','ACTOR06_VISIBLE_LEFT_FACING','LATER_DIALOGUE_IMAGE','NATIVE_FINAL_OUTWARD_STEP','OUTWARD_FINISHED_BEFORE0072','ORIGINAL_HARBOR_RECORD_CONDITIONS','ORIGINAL_HARBOR_RECORDS_LOADED','ORIGINAL_NATIVE11_CONTROL','FAIL_NATIVE_RECONSTRUCTION_AUDIO']
 need([traces[2].index(x)for x in ordered]==sorted(traces[2].index(x)for x in ordered),'observed tail event order')
 need([x['diagnostics']for x in runtime]==[0,0,8075],'diagnostic residual explicitly retained')
 report=dict(status='GAMEPLAY_ENDPOINT_CONFIRMED_RUNTIME_DIAGNOSTICS_UNRESOLVED',checker_sha256=sha(Path(__file__).read_bytes()),target_ROM_sha256=ROM,whole_path_same_ROM=False,ROM_transition=artifact(a.transition),helper_executed=False,helper_adopted=False,original_FAIL_results=expected_fails,elapsed=dict(prefix=516,first_tail_stop=11,second_tail_additional=5,last_tail_additional=405,tail_total=421,total=937,tail_cap=768,total_cap=1565),confirmed=dict(nine_birds=9,logical08=9,selected86_requests=9,SPC_acceptances=9,grant_writes=18,nine_item_quantities_each=1,ordinary_A_pulses=1,extra_A_pulses=0,speaker_actor=6,actor_updates=13,outward_steps=1,original0072_return=True,map='0015',hero='42:4E',B8B9='30',scope=0,context=0,original_harbor_actor_count=count,harbor_count_basis='actual CF0D evaluation and BCDE check; preceding saved flags corroborate; final flags do not refilter',AD_before=rams[-2][0x10f3]&15,AD_final=f[0x10f3]&15,party_ten_bytes_preserved=True),observer_corrections=[dict(original='CB1F required at DD14',actual='CB1E is opcode12; CB1F is following opcode10; A3C6 fetch does not increment, A3D3 does'),dict(original='DD14 nonzero treated as non-A',actual='Saved A0180 and Z clear fall through DD16; original held-input A path, no added A'),dict(original='1702/1706 fixed4F0F',actual='Both actual input values6F0F preserved across every recorded segment and nine per-effect restore checks')],audio=dict(pair='6F0F',cache='6F0F',native_source='04:81B8..81BE',native_bytes=native.hex(),native_sha256=sha(native),native_meaning='LDX $02; STX $2142; STX $06 sends and caches incoming 16-bit parameters',bit_identical_audio_claimed=False),runtime=dict(exit_codes=[x['exit_code']for x in runtime],diagnostic_counts=[x['diagnostics']for x in runtime],diagnostics_resolved=False,clean_overall_runtime_claimed=False),segments=[dict(name=d.name,artifacts={n:artifact(d/n)for n in ['final.ram','final.mss','result.json']})for d in dirs],prefix_receipt=artifact(dirs[1]/'prefix-result.json'),images={n:artifact(dirs[-1]/n)for n in ['actor_ready.png','later_dialogue.png','final.png']},limits=['Existing FAIL receipts remain unchanged. This read-only reconciliation confirms gameplay endpoint, not clean runtime.','8075 diagnostics in the final segment remain unresolved.','Same-state path was segmented at observer stops; prefix, grant, and A were not replayed.','One explicit compatible0f11-to4a77 switch preceded the return body; helper was never executed.'])
 a.out.parent.mkdir(parents=True,exist_ok=True);need(not a.out.exists(),'new evidence only');a.out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(status=report['status'],evidence=str(a.out),sha256=sha(a.out.read_bytes()),checker_sha256=report['checker_sha256'])))
if __name__=='__main__':main()
