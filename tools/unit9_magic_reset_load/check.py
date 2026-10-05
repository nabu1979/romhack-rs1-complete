#!/usr/bin/env python3
"""Saved-evidence AC, without whole-machine or dead-stack equality claims."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
from prepare import PINS,config

def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def word(b,i):return int.from_bytes(b[i:i+2],'little')
def rows(b):
 out=[]
 for l in b.decode().splitlines():
  x=l.split('\t');out.append({'frame':int(x[0]),'tag':x[1],**dict(t.split('=',1)for t in x[2:])})
 return out
def check(d,overrides=None):
 overrides=overrides or{}
 def read(n):return overrides[n]if n in overrides else(d/n).read_bytes()
 rs=rows(read('trace.tsv'))
 def tagged(n):return [r for r in rs if r['tag']==n]
 def one(n):
  r=tagged(n);need(len(r)==1,'single '+n);return r[0]
 need(not(d/'failures.tsv').exists()or not read('failures.tsv'),'no persisted callback failure')
 result=json.loads(read('result.json'));active=one('ACTIVE_ACTOR10_BANK23_RESET');end=one('ACTIVE_MAGIC_RESET_NATIVE_LOAD_FIELD_RETURN')
 need(result['result']==end['tag'],'positive result')
 need(result['wake_updates']==2 and result['loads']==4 and result['resets']==2 and result['post_load_frames']==180,'required counts')
 console_requests=tagged('ACTIVE_ACTOR10_BANK23_RESET');clear_entries=tagged('RESET_CLEAR_ENTRY')
 need(len(console_requests)==1 and len(clear_entries)==result['resets']==2,'one console reset request, two native clear entries')
 reset_distinction={'console_reset_requests':len(console_requests),'console_reset_request_frames':[r['frame']for r in console_requests],'native_clear_routine_entries':len(clear_entries),'native_clear_entry_frames':[r['frame']for r in clear_entries],'raw_result_resets_meaning':'Native RESET_CLEAR_ENTRY count, not console reset requests. One console reset request is followed by original reset initialization and title LOAD-menu initialization.'}
 need(all(result[k]==0 for k in ['scene_after_clear','late_setter','scene_complete','saves','awards','stores','battles','sram_writes']),'no revival/completion/SAVE/reward')
 need(active['frame']==result['reset_frame']<1200 and result['frames']==end['frame']<1950 and end['frame']-active['frame']<750,'frame caps')
 need({k:active[k]for k in ['pc','d','db','sp','scope','B8B9','wake']}==dict(pc='23:EFA1',d='1800',db='01',sp='1ED8',scope='5A20',B8B9='1D',wake='2'),'active controller boundary')
 ram=read('active.ram');need(len(ram)==131072,'RAM size');base=0x1ed9
 need(ram[base:base+4]==bytes.fromhex('A55A0200')and word(ram,base+16)==53 and ram[base+18:base+20]==bytes.fromhex('01C7'),'live actor10 wait frame')
 need(ram[base+28:base+40]==bytes.fromhex('963CC3695AA5699642BD18E7'),'frame canaries')
 need(ram[0x143e+10]==8 and ram[0x145d+10]==10 and word(ram,0x147c+20)==255 and word(ram,0xa400+160)==1,'standing native actor10')
 need(ram[0x1ff10:0x1ff12]==bytes.fromhex('5A20')and ram[0x10f9]==0x1d,'active scope/progress')
 need(ram[0x101d:0x1099]==bytes([255])*124,'active inventory confiscated')
 saved=read('restored.sram');need(sha(saved)==PINS['sram'],'saved SRAM identity')
 for f in d.glob('*.sram'):need(read(f.name)==saved,'SRAM unchanged '+f.name)
 valid=[]
 for i in range(3):
  q=saved[i*0xa00:(i+1)*0xa00]
  if word(q,0x9fc)==sum(word(q,j)for j in range(0,0x9fc,2))&65535 and q[0x9fe:]==b'\xcd\xcd':valid.append(i)
 need(valid==[0],'one valid slot1')
 setup=[x.split('\t')for x in read('setup_writes.tsv').decode().splitlines()];need(len(setup)==130,'130 established setup writes')
 original=read('restored.ram');initial=bytearray(original)
 for addr,before,after in setup:
  addr=int(addr,16);need(initial[addr]==int(before,16),'setup before byte');initial[addr]=int(after,16)
 need(bytes(initial)==read('setup.ram'),'only declared initial WRAM writes')
 entries=[one('LOAD_'+str(i)+'_ENTRY')for i in range(1,5)];returns=[one('LOAD_'+str(i)+'_RETURN')for i in range(1,5)]
 need([r['a']for r in entries]==['0000','0001','0002','0E00'],'preview/actual distinction')
 need([r['a']for r in returns]==['FFFF','0A01','1401','FFFF'],'native slot outcomes')
 need(all(r['pc']=='00:C8B4'and r['sp']=='1F17'for r in returns),'LOAD return boundary')
 need(end['frame']-returns[3]['frame']==180,'180 postload frames')
 need(len(tagged('PATCH_LOAD_CLEARED'))==len(tagged('ORIGINAL_LOAD_BODY'))==4,'native clear chain')
 for i in range(4):
  clear=tagged('PATCH_LOAD_CLEARED')[i]
  need(all(entries[i][k]==clear[k]for k in ['a','x','y','p','d','db','sp']),'LOAD clear register preservation')
 for i in [1,2]:need(read('reset_exit_'+str(i)+'.ram')[0x1ff00:0x1ff42]==bytes(66),'reset context clearing')
 for n in ['load_4_return','final']:
  b=read(n+'.ram')
  need(b[0x101d:0x109d]==saved[0x81d:0x89d],'saved inventory '+n)
  need(b[0x45:0x63]==original[0x45:0x63],'source equipment '+n)
  need(b[0x10f9]==saved[0x8f9]==13,'saved B8/B9 '+n)
  need(b[0x100b:0x100d]==saved[0x80b:0x80d]==bytes.fromhex('4256'),'saved position '+n)
  need(b[0x1121]==saved[0x921]==16,'saved field BGM '+n)
  need(b[0x1ff00:0x1ff42]==bytes(66),'no saved context revival '+n)
 final=read('final.ram');need(final[0x15e0:0x15e2]==bytes.fromhex('0210'),'saved map02')
 need(final[0x1700]==0 and final[0x1705]==16 and final[0x129b]==final[0x1684]==0,'closed field/song')
 need(final[0x180a:0x180c]==final[0x18f6:0x18f8]==bytes(2),'no pending event')
 clearframe=tagged('RESET_CLEAR_EXIT')[0]['frame']
 need(all(r['scope']=='0000'and r['context']=='00'*16 for r in rs if r['frame']>=clearframe),'trace context never revives')
 writes=[l.split('\t')for l in read('context_writes.tsv').decode().splitlines()]
 need(all(v=='00'for f,a,v,pc in writes if int(f)>=clearframe),'context writes never revive')
 need(not(d/'sram_writes.tsv').exists()or not read('sram_writes.tsv'),'no SRAM writes')
 dispatch=[l.split('\t')for l in read('post_reset_bank23.tsv').decode().splitlines()]
 need(all(x[2]=='0000'for x in dispatch),'fresh dispatch cleared scope')
 need(sum(x[1]=='23E100'for x in dispatch)==result['dispatcher_after_clear']==len(tagged('FRESH_NON_TARGET_GATE')),'fresh dispatcher count')
 # The observed subset is the relocated entry guard/delegate only, not any actor controller.
 need(all(0x23e100<=int(x[1],16)<0x23e1c2 for x in dispatch),'observed postreset dispatcher subset')
 return {'result':result,'reset_distinction':reset_distinction,'active_boundary':active,'actual_load_entry':entries[-1],'actual_load_return':returns[-1],'sram_sha256':sha(saved),'saved_map':'02','saved_position':'42:56','saved_B8_B9':'0/D','saved_field_bgm':'10','inventory_equipment_restored':True,'scope_context_no_revival':True,'cpu_device_or_dead_stack_equality_claim':False,'snapshot_count':len(list(d.glob('*.mss')))}
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--acceptance-job',type=Path,required=True);p.add_argument('--historical-load',type=Path,required=True);p.add_argument('--development-work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=a.work
 ident=json.loads((d/'identity.json').read_text())
 for k,v in ident['inputs'].items():
  need(sha(Path(v['path']).read_bytes())==v['sha256'],'input '+k)
  if k in PINS:need(v['sha256']==PINS[k],'pinned '+k)
 for n,h in ident['artifacts'].items():need(sha((d/n).read_bytes())==h,'artifact '+n)
 for runtime_name,source_name in [('observer.lua','observer_executed.lua'),('capture.lua','capture.lua')]:need((d/runtime_name).read_bytes()==Path(__file__).with_name(source_name).read_bytes(),'executed portable '+runtime_name)
 executed=(d/'observer.lua').read_text();future=Path(__file__).with_name('observer.lua').read_text()
 need(sha(executed.encode())=='1f324fb17c227c235a4290c31d5e52b3a596ae40290ee28f5674ab0010cedc02','preserved executed observer pin')
 old=executed[executed.index('local function need('):executed.index('local function finish(')]
 new=future[future.index('local first_failure=nil'):future.index('local function finish(')]
 need(future==executed.replace(old,new),'only future failure guard changed')
 for name in ['observer.lua','test_guard.lua']:subprocess.run(['texluac','-p',str(Path(__file__).with_name(name))],check=True)
 guard=subprocess.run(['texlua',str(Path(__file__).with_name('test_guard.lua')),str(Path(__file__).with_name('observer.lua'))],capture_output=True,text=True,check=True)
 need((d/'job.lua').read_text()==config(a.acceptance_job.read_text(),d,Path(ident['inputs']['state']['path']),Path(ident['inputs']['sram']['path']),d/'capture.lua'),'config reproduction')
 log=(d/'runner.log').read_text();need(ident['exit_code']==0 and not any(s in log for s in ['LuaException','stack traceback','Script failed','assertion failed']),'runtime exit/exception')
 diagnostics=re.findall(r'Uninitialized memory read[^\n]*',log);need(len(diagnostics)==ident['diagnostic_count'],'diagnostic count')
 report=check(d)
 report['future_failure_guard']={'executed_observer_sha256':sha(executed.encode()),'future_observer_sha256':sha(future.encode()),'only_failure_reporter_changed':True,'first_failure_persist_flush_stop':True,'lua_parse_pass':True,'pure_lua_stub_result':guard.stdout.strip(),'native_runtime_exercised':False,'successful_native_run_source_unchanged':True,'scope':'Future failure-path hardening only. Successful canonical run has no callback-failure file. No third game run.'}
 report.update(diagnostics=diagnostics,artifact_count=len(ident['artifacts']),input_sha256={k:v['sha256']for k,v in ident['inputs'].items()if k in PINS},source_hashes={p.name:sha(p.read_bytes())for p in Path(__file__).parent.glob('*')if p.is_file()},historical_sram_lineage='Existing native-menu slot1 image, historical position4354->4256 and checksum correction; historical mapAA warp; current endpoint130 WRAM writes/Y-B graphics refresh. No new SRAM modification.')
 hist=json.loads((a.historical_load/'identity.json').read_text())
 for n in ['final.ram','final.spcram','runner.log']:
  need(sha((a.historical_load/n).read_bytes())==hist['artifacts'][n],'historical artifact '+n)
 old=(a.historical_load/'final.ram').read_bytes();new=(d/'final.ram').read_bytes()
 report['historical_saved_fields_match']=all(new[lo:hi]==old[lo:hi]for lo,hi in [(0x45,0x63),(0x100b,0x100d),(0x101d,0x109d),(0x10f9,0x10fa),(0x1121,0x1122),(0x15e0,0x15e2)])
 need(report['historical_saved_fields_match'],'historical field identity')
 historical_diagnostics=re.findall(r'Uninitialized memory read[^\n]*',(a.historical_load/'runner.log').read_text())
 report['diagnostics_match_historical_address_order']=diagnostics==historical_diagnostics
 need(report['diagnostics_match_historical_address_order'],'new diagnostic requires attribution control')
 historical_spc=(a.historical_load/'final.spcram').read_bytes();current_spc=(d/'final.spcram').read_bytes()
 report['saved_field_sound_assets_match_historical']={name:current_spc[lo:hi]==historical_spc[lo:hi]for name,lo,hi in [('driver',0x800,0x1b03),('song10_sequence',0x2000,0x2000+911),('fixed_brr',0x3000,0x4800)]}
 need(all(report['saved_field_sound_assets_match_historical'].values()),'field sound assets')
 negative=[]
 for name,file,off in [('stale scope','final.ram',0x1ff10),('inventory','final.ram',0x101d),('equipment','final.ram',0x45),('progress','final.ram',0x10f9),('saved bytes','restored.sram',0x801),('active wait','active.ram',0x1ee9),('pending event','final.ram',0x180a)]:
  b=bytearray((d/file).read_bytes());b[off]^=1
  try:check(d,{file:bytes(b)})
  except ValueError:negative.append(name)
  else:raise ValueError('negative accepted '+name)
 report['semantic_negatives']=negative
 development=json.loads((a.development_work/'identity.json').read_text())
 for n,h in development['artifacts'].items():need(sha((a.development_work/n).read_bytes())==h,'retained development '+n)
 bad=json.loads((a.development_work/'result.json').read_text())
 need(bad['scene_after_clear']==93 and bad['frames']==1615 and development['exit_code']==0 and development['diagnostic_count']==16,'retained observer AC failure')
 report['retained_development_run']={'classification':'OBSERVER_AC_FAIL_NOT_PASS','result':bad,'exit_code':development['exit_code'],'diagnostic_count':16,'observer_sha256':development['inputs']['observer.lua']['sha256'],'cause':'Broad bank23 range included legitimate cleared-scope dispatcher instructions. Canonical observer separately records93 instructions through6 fresh dispatcher calls, and monitors owned controller/continuation ranges. ROM, SRAM, input sequence and caps unchanged. Lua assertion stdout was unreliable; canonical assertions persist and flush failures before error, with no failures recorded. Explicit stop-on-assertion was not executed in this version.'}
 report.update(status='BOUNDED_ACTIVE_MAGIC_RESET_LOAD_PASS',unit9_complete=False,unit10_authorized=False,rom_modified=False,new_sram_modification=False,cold_title_control_needed=False,limits=['Artificial130-WRAM-write accepted endpoint and ordinaryY/Bgraphicsrefresh remain explicit; not natural fullstory.','One active first-wake actor0A interruption, existing slot1/one-party/B8stage only; not all phases, save interruption or LOAD without reset.','Six cleared-scope dispatcher entries are fresh native delegation, not resumed controller ownership.','Existing16 diagnostics remain unresolved; no globallyclean claim.','No CPU/device-clock/dead-stack or broad machine equality claim.','New RAM/common hooks, Unit7 refusal/state decisions, presentation/sound changes, stable adoption and Unit10 remain outside this result.'])
 a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('PASS',report['result'],'diagnostics',len(diagnostics),'artifacts',report['artifact_count'])
if __name__=='__main__':main()
