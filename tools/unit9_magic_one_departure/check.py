#!/usr/bin/env python3
"""Portable numerical verifier. Private ROM/state/RAM/images are inputs, never public output."""
import argparse,csv,json,re,hashlib
from pathlib import Path
from fixture import sha,need,build,BASE_SHA,STATE_SHA
from semantics import check as offline

def get(p):return json.loads(p.read_text())
def ledger(path,initial,legacy=False):
 ram=bytearray(initial);bad=[];writes=[]
 with path.open()as f:
  for row in csv.DictReader(f,delimiter='\t'):
   a=int(row['address'],16)
   if 0x7e0000<=a<=0x7fffff:a-=0x7e0000
   elif a&65535<0x2000:a&=0x1fff
   need(0<=a<len(ram),'ledger normalized bounds')
   old=int(row['before'],16);v=int(row['value'],16)
   if old!=ram[a]:bad.append({'ordinal':len(writes)+1,'address':f'{a:05X}','raw_before':f'{old:02X}','derived_before':f'{ram[a]:02X}'})
   if not legacy:need(old==ram[a],'exact active beforevalue')
   row['normalized_address']=a;row['derived_before']=ram[a];ram[a]=v;writes.append(row)
 return bytes(ram),writes,bad

def main():
 p=argparse.ArgumentParser()
 for n in ['base','legacy-state','legacy-ram','baseline','candidate-seam','control-seam','candidate','control','candidate-close','control-close','failed-close','source-contract','original','wsc','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(sha(a.base.read_bytes())==BASE_SHA and sha(a.legacy_state.read_bytes())==STATE_SHA,'start identities')
 legacy=a.legacy_ram.read_bytes();seams={};out={'status':'UNVERIFIED'}
 source=get(a.source_contract);need(sha(a.source_contract.read_bytes())=='76331cc76994e297018fa4e525582c8e6fe7533ed5e4544639106e949b42af2a','authoritative source contract')
 original=a.original.read_bytes();wsc=a.wsc.read_bytes();need(sha(original)==source['original_sha256']and sha(wsc)==source['wsc_sha256'],'original SFC/WSC identities')
 source_hashes=[]
 for span in source['source_spans']:
  data=original if span['name']in ['dispatch','native02','native1n','down_motion_gate','visibility_motion','offscreen_OAM']else wsc
  lo=int(span['file_start'],16);hi=int(span['file_end_exclusive'],16);need(sha(data[lo:hi])==span['sha256'],'authoritative source span '+span['name']);source_hashes.append(span)
 for side,d in [('candidate',a.candidate_seam),('control',a.control_seam)]:
  ident=get(d/'identity.json');need(ident['exit_code']==0 and ident['diagnostic_count']==0,'seam runtime clean');need(get(d/'result.json')=={'result':'OWN_ROM_ROUTE_ENTRY_BEFORE_FIRST_PUMP','frames':0,'writes':259,'native4a':1,'native47':1},'native seam evidence')
  need((d/'restored_state.tsv').read_bytes()==(a.baseline/'restored_state.tsv').read_bytes(),'all restored scalar hardware state equal')
  after,writes,bad=ledger(d/'seam_writes.tsv',legacy,True);need(after==(d/'entry.ram').read_bytes(),'seam aftervalue full WRAM reconstruction')
  need(len(bad)==8 and all(0xa4a0<=int(x['address'],16)<=0xa4a8 for x in bad),'known eight bad legacy beforevalue reads only')
  b,m=build(a.base.read_bytes(),side);need((d/'probe.sfc').read_bytes()==b,'seam own ROM identity')
  seams[side]={'zero_frames':True,'writes':len(writes),'restored_state_scalar_lines':len((d/'restored_state.tsv').read_text().splitlines()),'WRAM_equal_at_legacy_boundary':True,'derived_before_corrections':bad,'raw_ledger_unchanged':True,'route_entry_RAM_sha256':sha(after),'rom_sha256':sha(b)}
 need((a.candidate_seam/'entry.ram').read_bytes()==(a.control_seam/'entry.ram').read_bytes(),'paired route entry RAM equality')
 results={};ram={};last={};allwrites={}
 for side,d,seam in [('candidate',a.candidate,a.candidate_seam),('control',a.control,a.control_seam)]:
  ids=get(d/'identity.json');need(ids['exit_code']==0 and ids['diagnostic_count']==0,'active clean process');need(ids['setup_game_writes']==0,'observer no game writes');need((d/'probe.sfc').read_bytes()==(seam/'probe.sfc').read_bytes(),'own ROM continuation')
  result=get(d/'result.json');need(not result['result'].startswith('FAIL'),'native positive');need(result['pumps']<=164 and result['nmi']==result['pumps']==result['rti']==result['after_rti'] and result['irq']==0,'bounded complete interrupts')
  need(result['calls']==8*result['pumps']and result['returns']==14*result['pumps']and result['owned_calls']==6*result['pumps'],'ordinary plus selected service counts')
  entry=(d/'entry.ram').read_bytes();need(entry==(seam/'entry.ram').read_bytes(),'captured own entry equality');final,writes,bad=ledger(d/'all_writes.tsv',entry);need(final==(d/'final.ram').read_bytes(),'full active WRAM replay');need(len(writes)==result['writes'],'write count')
  txt=(d/'abi.tsv').read_text();snaps=re.findall(r'^SNAPSHOT\t([^\t]+)\ttick=(\d+)\twrites=(\d+)$',txt,re.M)
  cursors=re.findall(r'^CURSOR_WRITE\ttick=(\d+)\t([0-9A-F]+)->([0-9A-F]+)\tpc=([0-9A-F]+)$',txt,re.M)
  inc=re.findall(r'^NATIVE_INCREMENT\tn=(\d+)\ttick=(\d+)\taddress=([0-9A-F]+)\t([0-9A-F]+)->([0-9A-F]+)\tpc=([0-9A-F]+)$',txt,re.M)
  pubs=re.findall(r'^PUBLICATION\t(\d+)\ttick=(\d+)\txy=([0-9A-F]+)\tcommand=([0-9A-F]+)\tcursor=([0-9A-F]+)$',txt,re.M)
  rti=[int(x)for x in re.findall(r'^NMI_AFTER_RTI\t[^\n]*duration=(\d+)',txt,re.M)]
  need(len(rti)==result['pumps'],'NMI complete duration ledger');need(result['min_sp']>=0x1ea2,'conditional54byte bound')
  if side=='candidate':
   need(result['publications']==5 and result['increments']==10 and result['hide_writes']==2 and result['oam_f0_writes']>=8 and result['hide_dma']>=1,'route positive evidence')
   need([x[2]for x in pubs]==['714A','734A','734C','754C','7550']and[x[3]for x in pubs]==['42','12','42','14','02'],'four official drained corners and hide')
   need([x[2]for x in inc]==['113B']*2+['113C']*2+['113B']*2+['113C']*4,'ten native increments in source order')
   need(any(x[1:] == ('05','08','01C455')for x in cursors),'native02 consumes cursor5to8')
   oam_pcs={0x1aa0:0x01e3f7,0x1aa1:0x01e3fa,0x1aa4:0x01e3ff,0x1aa5:0x01e402,0x1aa8:0x01e407,0x1aa9:0x01e40a,0x1aac:0x01e40f,0x1aad:0x01e412}
   oh=re.findall(r'^OAM_HIDE\ttick=(\d+)\taddress=([0-9A-F]+)\tpc=([0-9A-F]+)$',txt,re.M)
   need({int(x[1],16)for x in oh}==set(oam_pcs)and all(int(x[2],16)==oam_pcs[int(x[1],16)]for x in oh),'native offscreen renderer OAM writers')
   hd=re.findall(r'^HIDE_NMI_DMA\ttick=(\d+)\tchannel=(\d+)\tsource=([0-9A-F]+)\tbytes=(\d+)$',txt,re.M)
   need(hd and all(ch=='6'and src=='001A00'and n=='544'for tick,ch,src,n in hd),'exact OAM delivery DMA')
   channels=re.findall(r'^DMA_CHANNEL\tSTART_\d+\tchannel=6\tcontrol=([0-9A-F]+)\tbaddr=([0-9A-F]+)\tsource=([^\t]+)\tcount_raw=([0-9A-F]+)\tbytes=(\d+)$',txt,re.M)
   need(channels and all(x==('00','04','00:1A00','0220','544')for x in channels),'native OAM DMA control mode')
   need(final[0x113b:0x113d]==bytes.fromhex('8080')and final[0x116f]==8 and final[0xa4a0:0xa4a9]==bytes.fromhex('084010401002808000'),'exact selected terminal')
  else:need(result['publications']==0 and result['increments']==0 and final[0x113b:0x113d]==bytes.fromhex('714a')and final[0x116f]==1,'held control')
  results[side]=result|{'snapshots':[{'name':x[0],'update':int(x[1]),'writes':int(x[2])}for x in snaps],'cursor_writes':cursors,'publications':pubs,'native_increments':inc,'NMI_duration_max':max(rti),'active_raw_before_errors':len(bad),'observer_sha256':ids['observer']['sha256']};ram[side]=final;allwrites[side]=writes;last[side]={row['normalized_address']:row for row in writes}
 need(results['candidate']['pumps']==results['control']['pumps'],'equal update window')
 closures={}
 for side,d,parent in [('candidate',a.candidate_close,a.candidate),('control',a.control_close,a.control)]:
  ids=get(d/'identity.json');z=get(d/'result.json');need(ids['exit_code']==0 and ids['diagnostic_count']==0,'closure process accepted');need(ids['mode']=='close'and ids['state']['sha256']==sha((parent/'final.mss').read_bytes()),'same successful final state closure')
  need((d/'probe.sfc').read_bytes()==(parent/'probe.sfc').read_bytes(),'same ROM closure');need((d/'final.ram').read_bytes()==(parent/'final.ram').read_bytes(),'no closure WRAM delta')
  entry=(parent/'entry.ram').read_bytes();need(z['result']=='NATIVE_CALLER_EPILOGUE_CLOSED_ZERO_PUMPS'and z['frames']==0 and z['writes']==0 and z['sp']==0x1f0d,'zero-pump native epilogue')
  need(z['a']==int.from_bytes(entry[0x1f0b:0x1f0d],'little')and z['x']==int.from_bytes(entry[0x1f09:0x1f0b],'little')and z['y']==int.from_bytes(entry[0x1f07:0x1f09],'little')and z['p']==entry[0x1f0d],'actual saved caller register recovery')
  closures[side]=z|{'exit_code':ids['exit_code'],'diagnostic_count':ids['diagnostic_count'],'same_rom_sha256':ids['rom']['sha256'],'successful_route_final_state_sha256':ids['state']['sha256'],'closure_final_state_sha256':sha((d/'final.mss').read_bytes()),'closure_observer_sha256':ids['observer']['sha256']}
 failed=get(a.failed_close/'identity.json');need(failed['mode']=='close'and failed['exit_code']==124 and failed['state']['sha256']==sha((a.candidate/'final.mss').read_bytes()),'retain first closure timeout failure')
 failure={'mode':'candidate closure only','accepted':False,'exit_code':124,'runner_timeout_seconds':failed['runner_timeout_seconds'],'process_timeout_seconds':failed['process_timeout_seconds'],'partial_stdout_preserved':False,'native_result_is_not_process_success':True,'hypothesis':'An active callback at the final self-loop could re-enter after stop; original trace does not establish causality.','repair':'Set active=false and remove terminal callback before capture/stop; preserve partial timeout stdout/stderr for future failures.','retry_scope':'One authorized same-ROM/same-final-state zero-frame auxiliary retry; no repeated route window.'}
 dif=[i for i,(x,y)in enumerate(zip(ram['candidate'],ram['control']))if x!=y]
 attribution=[]
 for a0 in dif:
  cs=last['candidate'].get(a0);ct=last['control'].get(a0);need(cs is not None or ct is not None,'paired difference has actual writer')
  attribution.append({'address':f'{a0:05X}','candidate':f'{ram["candidate"][a0]:02X}','control':f'{ram["control"][a0]:02X}','candidate_last_pc':cs['nextpc']if cs else None,'control_last_pc':ct['nextpc']if ct else None})
 allowed={0x113b,0x113c,0x116f,0x1aa0,0x1aa1,0x1aa4,0x1aa5,0x1aa8,0x1aa9,0x1aac,0x1aad,0x1ec1,0x1ec2,*range(0xa4a1,0xa4a6)}
 need(set(dif)==allowed,'exact18byte attributed domain')
 classification={'selected_coordinates':2,'selected_native_cursor':1,'native_OAM_coordinates':8,'dead_stack_return_address_bytes':2,'selected_route_payload_bytes':5}
 protected=[(0x101d,0x1099),(0x10f0,0x1100),(0x129b,0x12a1),(0x1883,0x1888),(0xa300,0xa310),(0x1ff00,0x1ff42)]
 need(all(not any(lo<=a0<hi for lo,hi in protected)for a0 in dif),'protected paired state')
 out={'status':'ONE_OFFICIAL_DEPARTURE_ROUTE_AND_HELD_CONTROL_VERIFIED','compatibility_seam':seams,'offline':offline(a.base.read_bytes(),legacy),'runtime':results,'native_caller_closure':closures,'retained_failed_closure':failure,'source_contract_sha256':sha(a.source_contract.read_bytes()),'source_span_checks':source_hashes,'input_sha256':{'base':BASE_SHA,'legacy_state':STATE_SHA,'legacy_RAM':sha(legacy),'original':sha(original),'wsc':sha(wsc)},'difference_classification':classification,'paired_differences':len(dif),'actual_writer_attribution':attribution,'limits':['Temporary Unit9 artificial endpoint probe; not041F/text/full story integration.','The legacy savestate seam is explicitly cross-ROM compatibility, not same-ROM prefix provenance.','Eight raw seam-ledger beforevalues are invalid due original long-address reads; derived correction uses baseline and prior actual writes. Native aftervalue ledger reconstructs all128KiB.','164 is a finite cap, not the success predicate or real-time/pixel-equivalence claim.','No stable-ROM adoption, common hook change, new persistent RAM, Unit10, or FF contract change.']}
 a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'candidate':results['candidate']['pumps'],'control':results['control']['pumps'],'diff':len(dif)}))
if __name__=='__main__':main()
