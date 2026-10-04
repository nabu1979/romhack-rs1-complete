#!/usr/bin/env python3
"""Verify saved evidence for the one FF11-mismatch diagnostic investigation.

Private artifacts are required. Produces only sanitized aggregate identities,
read attribution, and qualified conclusions; never modifies runtime or ROM.
"""
import argparse, collections, copy, hashlib, json, re
from pathlib import Path
PINS={'target':'737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248','predecessor':'8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'37ce7f939c0bd27bdeb0b23bcf233728a83e424528e33fe43aab3de00ba3040f','base_observer':'1a5026ae04c841eca4dcdd6aa2cbb45cce342d174d75b9f0f48422ac8fb5f503'}
SAMPLES=[0x126f,0x1270,0x1271,0x1ff00,0x1ff02,0x1ff03,0x1ff07,0x1ff10,0x1ff11,0x10000,0x10001,0x10002]
def require(v,msg):
 if not v:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def state(p):return dict(x.split('=',1)for x in p.read_text().splitlines())
def counters(p):
 d={}
 for l in p.read_text().splitlines():k,a,v=l.split('\t');d[(k,int(a,16))]=int(v)
 require(len(d)==48,'counter geometry');return d

def case(p,variant,expected_diag):
 i=json.loads((p/'identity.json').read_text())
 require(i['exit_code']==0 and i['diagnostic_count']==expected_diag,'run result '+p.name)
 for k,h in [('rom',PINS[variant]),('core',PINS['core']),('runner',PINS['runner']),('state',PINS['state'])]:require(i['inputs'][k]['sha256']==h,'input pin '+k)
 require(i['config']['guard_at_stub']==[[0x1ff11,5]] and i['config']['stop_native'] is True and i['config']['mode']=='guard','fixed guard setup')
 require(i['config'].get('wrapper')==(0x248004 if variant=='target'else None),'wrapper config')
 log=(p/'runner.log').read_text();require(log.count('Uninitialized memory read')==expected_diag,'diagnostic count')
 for n,h in i['artifacts'].items():require(sha(p/n)==h,'artifact '+p.name+'/'+n)
 require(json.loads((p/'result.json').read_text())['result']=='NATIVE_SERVICE_ENTRY','saved boundary')
 require((p/'setup.tsv').read_text()=='0\tisolated_guard_after_dispatch\t1FF11\t04\t05\n','actual setup')
 return i

def validate_summary(e):
 require(e['status']=='BOUNDED_DIAGNOSTIC_ATTRIBUTION_WITH_HISTORICAL_CAUSE_UNPROVED','status')
 require(e['new_completed_runs']==6 and len(e['cases'])==6,'case count')
 require(all(x['diagnostics']==0 and x['historical_boundary_artifacts_equal'] for x in e['cases']),'new result')
 a=e['historical_address_attribution'];require(a['historical_unique_diagnostics']==1377 and a['matched_first_read_addresses']==1377 and a['ordered_match'] is True,'historical address match')
 require(a['before_wrapper']==3 and a['wrapper']==6 and a['after_stop_callback']==1368,'stage attribution')
 require(a['initial_reads'][0]['last_exec_pc']=='00E4D0' and a['initial_reads'][2]['last_exec_pc']=='00DFD9','initial PC')
 require(all(x['boot_master_clock']==306910 and x['sampled_counter_entries']==48 and x['boot_loaded_counter_equality'] and x['all_sampled_counters_zero_after_load'] for x in e['metadata']),'metadata')
 require(e['rom_modified'] is False and e['historical_cause_proved'] is False and e['unit9_wide_pass'] is False,'limits')

def summarize(work,music):
 old={v:case(music/('guard_v2_accepted_'+v),v,1377 if v=='target'else 0)for v in ['target','predecessor']}
 require(sha(music/'predecessor_approach/native_dispatch.mss')==PINS['state'],'actual source state')
 require(sha(music/'tools/unit9_sheraha_music_probe.lua')==PINS['base_observer'],'frozen base observer')
 runs=[];metadata=[];proofs=[];verified=sum(len(i['artifacts'])for i in old.values())
 for label in ['original','traced']:
  for n in ([1]if label=='original'else[1,2]):
   for v in ['target','predecessor']:
    p=work/f'{label}_{v}_{n}';i=case(p,v,0);verified+=len(i['artifacts'])
    names=sorted(set(old[v]['artifacts'])-{'job.lua','observer.lua','runner.log','final.png'})
    require(all(i['artifacts'].get(k)==old[v]['artifacts'][k]for k in names),'historical boundary equality '+p.name)
    require(i['inputs']['observer.lua']['sha256']==sha(p/'observer.lua'),'observer identity')
    if label=='traced':require(i['inputs']['base_observer']['sha256']==PINS['base_observer'],'base observer identity')
    if label=='traced'and n==2:
     require(i['inputs']['observer.lua']['sha256']==sha(work/'tools/unit9_guard_diagnostic_probe.lua'),'final tested observer')
     require(i['inputs']['runner.py']['sha256']==sha(work/'tools/run_guard_diagnostic.py'),'final tested runner')
     b=state(p/'boot.state');l=state(p/'loaded.state');bc=counters(p/'boot_counters.tsv');lc=counters(p/'loaded_counters.tsv');sc=counters(p/'service_counters.tsv')
     require(bc==lc and all(x==0 for x in lc.values()),'counter load behavior')
     require(int(l['cpu.cycleCount'])==61383128,'loaded source cycle')
     for a,count in [(0x126f,6),(0x1270,6),(0x1271,2)]:require(sc['readCount',a]==count,'VM counter observations')
     for a in [0x1ff00,0x1ff02,0x1ff03,0x1ff07,0x1ff10,0x1ff11]:require(sc['readCount',a]==(1 if v=='target'else 0)and sc['lastWriteClock',a]==0,'guard metadata observations')
     metadata.append({'case':p.name,'boot_master_clock':int(b['masterClock']),'boot_pc':f"{int(b['cpu.k']):02X}{int(b['cpu.pc']):04X}",'loaded_master_clock':int(l['masterClock']),'sampled_counter_entries':len(lc),'boot_loaded_counter_equality':bc==lc,'all_sampled_counters_zero_after_load':all(x==0 for x in lc.values()),'service_guard_read_counts':[sc['readCount',a]for a in SAMPLES[3:9]],'service_guard_last_write_clocks':[sc['lastWriteClock',a]for a in SAMPLES[3:9]]})
    runs.append({'case':p.name,'variant':v,'exit_code':0,'diagnostics':0,'historical_boundary_artifacts_equal':True,'equal_artifacts':len(names),'artifact_directory_digest':digest(i['artifacts']),'artifact_count':len(i['artifacts']),'observer_sha256':i['inputs']['observer.lua']['sha256'],'runner_source_sha256':i['inputs']['runner.py']['sha256']})
 hist=re.findall(r'Uninitialized memory read: \$([0-9A-F]{6})',(music/'guard_v2_accepted_target/runner.log').read_text());require(len(hist)==len(set(hist))==1377,'historical unique set')
 lines=(work/'traced_target_2/read_trace.tsv').read_text().splitlines();marker=lines.index('AFTER_SERVICE_STOP_CALLBACK');first={};order=[];postexec=postreads=0
 for lineno,line in enumerate(lines):
  f=line.split('\t')
  if lineno>marker:postexec+=f[0]=='EXEC';postreads+=f[0]=='READ'
  if f[0]!='READ':continue
  a=f[2]
  if a not in first:
   first[a]={'address':a,'value':f[3],'last_exec_pc':f[4],'read_callback_cpu_pc':f[5],'cpu_cycle':int(f[6]),'after_stop':lineno>marker};order.append(a)
 require([x for x in order if x in set(hist)]==hist,'historic diagnostic/first-read order')
 staged=collections.Counter('after_stop_callback'if first[a]['after_stop']else('wrapper'if first[a]['last_exec_pc'].startswith('24')else'before_wrapper')for a in hist)
 hist_summary={'historical_unique_diagnostics':len(hist),'matched_first_read_addresses':sum(x in first for x in hist),'ordered_match':True,**staged,'initial_reads':[first[x]for x in hist[:15]],'address_sequence_sha256':digest(hist),'post_stop_exec_callbacks':postexec,'post_stop_read_callbacks':postreads,'read_pc_warning':'last_exec_pc is CPU context; read callbacks include DMA/HDMA and are not necessarily data reads by that opcode'}
 st=state(work/'traced_target_2/loaded.state');hdma=[]
 for ch in [0,1]:hdma.append({k:st[f'dmaController.channel[{ch}].{k}']for k in ['srcBank','srcAddress','hdmaBank','hdmaIndirectAddressing','transferMode']})
 tools={p.name:sha(p)for p in sorted((work/'tools').glob('*'))if p.is_file()}
 e={'status':'BOUNDED_DIAGNOSTIC_ATTRIBUTION_WITH_HISTORICAL_CAUSE_UNPROVED','scope':'one existing FF11=05 synthetic mismatch; same saved source and ROMs; no 59-case rerun','input_pins':PINS,'source_hashes':tools,'new_completed_runs':6,'cases':runs,'historical_address_attribution':hist_summary,'metadata':metadata,'loaded_hdma_channels':hdma,'verified_artifact_hashes':verified,'rom_modified':False,'historical_cause_proved':False,'unit9_wide_pass':False,'residual':'Historical debugger-construction clock and private detector flag were not captured. Startup-dependent metadata is a supported explanation, not established cause. No wrapper fix or diagnostic suppression is justified.'}
 e['diagnostic_implementation']={
  'evidence_level':'Official source plus targeted local-binary corroboration; complete source-to-binary provenance unproved',
  'detector_condition':'Enabled only if debugger counter construction/reset sees masterClock <1000; volatile RAM with no recorded WriteStamp; log emitted on first uninitialized read',
  'lua_load_behavior':'Lua stream state load restores console state without carrying access-counter history; distinct from filepath StateLoaded debugger reset',
  'lua_read_behavior':'Physical WRAM inspection reads buffer directly; bus Read callbacks combine CPU, DMA/HDMA and dummy reads without an operation discriminator',
  'historical_cause_limit':'Historical boot clock and private enable flag were not captured; fresh boot snapshot is later than counter construction',
  'core_static_offsets':{'constructor':'0xDB1F1E','constructor_compare_999':'0xDB1FB2','private_flag_offset':'0x890','reset_counts':'0xDB2100','reset_compare_999':'0xDB21E5','read_flag_test':'0xDB2593','lua_stream_load_call':'0xDB9A00','filepath_process_event_call':'0x10A40A8','get_access_counters':'0xDB8802'},
  'static_reproduction':'readelf --use-dynamic -sW CORE; readelf --use-dynamic -rW CORE; objdump -D -b binary -m i386:x86-64 --start-address=0xdb1f1e --stop-address=0xdb2252 CORE; executable segment file offsets equal virtual addresses',
  'official_source_urls':['https://raw.githubusercontent.com/SourMesen/Mesen2/master/'+x for x in ['Core/Debugger/MemoryAccessCounter.cpp','Core/SNES/Debugger/SnesDebugger.cpp','Core/Debugger/LuaApi.cpp','Core/Shared/SaveStateManager.cpp','Core/Debugger/Debugger.cpp','Core/Shared/Emulator.cpp','Core/Debugger/MemoryDumper.cpp','Core/SNES/SnesMemoryManager.cpp','Core/Debugger/ScriptManager.h','Core/Debugger/ScriptingContext.cpp','Core/SNES/SnesCpu.cpp','Core/SNES/SnesDmaController.cpp']],
  'source_retrieval_date':'2026-10-04',
  'source_reference_limit':'URLs are upstream master source references at retrieval, not a claimed runtime build identity'
 }
 validate_summary(e)
 negatives=[]
 mutations=[lambda x:x.update(historical_cause_proved=True),lambda x:x.update(rom_modified=True),lambda x:x.update(unit9_wide_pass=True),lambda x:x['cases'][0].update(diagnostics=1),lambda x:x['cases'][0].update(historical_boundary_artifacts_equal=False),lambda x:x['historical_address_attribution'].update(after_stop_callback=1367),lambda x:x['historical_address_attribution']['initial_reads'][0].update(last_exec_pc='24800C'),lambda x:x['metadata'][0].update(boot_loaded_counter_equality=False)]
 for n,m in enumerate(mutations,1):
  altered=copy.deepcopy(e);m(altered)
  try:validate_summary(altered)
  except ValueError:negatives.append(n)
  else:raise ValueError('semantic negative accepted '+str(n))
 e['rejected_semantic_negatives']=len(negatives);return e

def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--music-work',type=Path,required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args();e=summarize(a.work,a.music_work);path=a.work/'diagnostic_evidence.json'
 if a.verify_only:require(json.loads(path.read_text())==e,'saved aggregate equality')
 else:
  require(not path.exists(),'refuse to overwrite aggregate');path.write_text(json.dumps(e,indent=2)+'\n')
 print(json.dumps({'status':e['status'],'new_runs':e['new_completed_runs'],'verified_hashes':e['verified_artifact_hashes'],'negative_tests':e['rejected_semantic_negatives']}))
if __name__=='__main__':main()
