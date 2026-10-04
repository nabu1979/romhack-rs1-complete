#!/usr/bin/env python3
"""Replay/check one declared Magic mage endpoint; never walk the dungeon.

The portable wrapper was prepared after the recorded native experiment. Its
--verify-only path validates existing evidence without starting the runtime.
Only Python's standard library and the adjacent observer are required.
"""
from pathlib import Path
import argparse,collections,hashlib,json,os,re,subprocess

BASE='a1a34692c104a25ec0db17c0df3aef2548209e5d'
STONES=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9]
PINS={
 'rom':'2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7',
 'mage_state':'8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4',
 'mage_ram':'63aa91337cedd90e794ccc09ca72d2c4dc7fb3edb527a65fa8400b1db6a28cf9',
 'parked_ram':'9676ed3afd85eb67e7897e5c6b9ae3889d44f6d9e87a1c43653d1c74e9cdb9ba',
 'return_input_ram':'60140b46a3cc79f1dd5b4c4becbd14e5853776d01583d3a51aac229df6ed253d',
 'return_final_ram':'8c935ca5f867c0b755d2e89c45088f742321b4de44850fcbfb970cc281a9d2f7',
 'return_trace':'8380b458ec6da8c31e2c52974beb349a504c780ab6e25295bba6dec47b1d6f2f',
 'save_evidence':'ed757d5cb383dae7e9481b08df0a8a9bb2a97daa93e552773c73970a1007375f',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
 'observer':'a39620baa1bd92936b62c54db18c835b15612b8907afdec30d8a34224a80f641'}
RECORDED_WRAPPER='de3e1fbb402bcc08b5403e1e876858b40dc0aeb985787916903f7be401eb665f'
RECORDED_CHECKER='86af4e2a3795b5483f4f3592e8d09ecc0bee608d9ec4d7de1a19d5fb1d446989'
ORIGINAL_OBSERVER='dc992232113ba9cfd835566e8a41ed84dc21ed5500ffa0fb0718ed9ac31e7cbf'
PAYLOADS=[('acceptance_gate',0x10e000,148,'77f5d55551ffee14572751d7f7fd2c528cc291edf9af09a5e06119d8323ce184'),('native_boat_gate',0x10e700,201,'be7b4c04a28333070f3031383c6dcffbb7eddf52f01512f6aa615ea2952ee816'),('return_resolver',0x10e400,344,'76c8384bf22ed59e776881dab6dd572a34346eb8621446864c1cab030550d65b')]

def bsha(b):return hashlib.sha256(b).hexdigest()
def sha(p):return bsha(p.read_bytes())
def lua(o):
 if isinstance(o,dict):return '{'+','.join(k+'='+lua(v)for k,v in o.items())+'}'
 if isinstance(o,list):return '{'+','.join(lua(v)for v in o)+'}'
 if isinstance(o,bool):return 'true'if o else'false'
 if isinstance(o,str):return json.dumps(o)
 return str(o)
def job_bytes(cfg):return ('return '+lua(cfg)+'\n').encode()
def config(a,out):
 r=a.mage_ram.read_bytes();park=a.parked_ram.read_bytes()[0x1015:0x1019]
 assert len(r)==131072 and park==bytes.fromhex('e5061d30')
 assert r[0x100b:0x100d]==bytes.fromhex('7555') and r[0x15e0]==0xf9
 assert r[0x180a:0x180c]==bytes(2)and r[0x18f6:0x18f8]==bytes(2)
 assert r[0x1ff10:0x1ff12]==bytes(2)and r[0x1ff20:0x1ff42]==bytes(34)
 bag=sum(([s,1]for s in STONES),[])+[255,255]*54
 setup=[[0x10f2,r[0x10f2]&15],[0x10f9,0x1d]]+[[0x101d+i,v]for i,v in enumerate(bag)]+[[0x1015+i,v]for i,v in enumerate(park)]
 return dict(output=str(out),state=str(a.mage_state),frames=1800,inputs=[[30,208,'up']],dialogue=True,choices=[2,1],stop_return=True,setup=setup,event_snap=True)
def details(b):
 return dict(bag62=b[0x101d:0x1099].hex(),B8=b[0x10f9]>>4,B9=b[0x10f9]&15,AA=b[0x10f2]>>4,AB=b[0x10f2]&15,AD=b[0x10f3]&15,BF=b[0x10fc]&15,BEBF=f'{b[0x10fc]:02X}',scope=b[0x1ff10:0x1ff12].hex(),context=b[0x1ff20:0x1ff42].hex(),boat_record=b[0x1015:0x1019].hex(),reserved4=b[0x1099:0x109d].hex(),party_count=b[0x119d],equipment=[b[0x45+i*0x80:0x63+i*0x80].hex()for i in range(b[0x119d])],map_raw=b[0x15e0:0x15e2].hex(),map=int.from_bytes(b[0x15e0:0x15e2],'little')&0xfff,position=b[0x100b:0x100d].hex(),depth=b[0x129b],mode=b[0x1684],request_mode=b[0x180a:0x180c].hex(),request_id=b[0x18f0:0x18f2].hex(),request_flags=b[0x18f6:0x18f8].hex())
def trace(p):
 rows=[]
 for line in p.read_text().splitlines():
  c=line.split('\t');rows.append(dict(frame=int(c[0]),tag=c[1],**dict(x.split('=',1)for x in c[2:])))
 return rows

def verify(a,out,cfg,obs,inputs):
 identity=json.loads((out/'identity.json').read_text());assert identity['exit_code']==0
 hashes=set(identity['inputs'].values())
 for name in ['rom','mage_state','mage_ram','parked_ram','core','runner']:
  assert sha(inputs[name])in hashes,(name,'missing original execution identity')
 assert sha(out/'observer.lua')in hashes and sha(out/'job.lua')in hashes
 assert (out/'observer.lua').read_bytes()==obs
 original_execution=RECORDED_WRAPPER in hashes
 if original_execution:assert ORIGINAL_OBSERVER in hashes
 # A moved evidence directory is supported: verify the exact recorded path pair,
 # then bind those logical inputs to current CLI files through SHA-256 above.
 stored=(out/'job.lua').read_bytes();text=stored.decode()
 matched=re.match(r'return \{output=("(?:[^"\\]|\\.)*"),state=("(?:[^"\\]|\\.)*"),',text)
 assert matched,'unsupported saved job format'
 recorded_cfg=cfg|dict(output=json.loads(matched.group(1)),state=json.loads(matched.group(2)))
 assert job_bytes(recorded_cfg)==stored,'generated job differs beyond relocated paths'
 current_paths_match=job_bytes(cfg)==stored
 r=(out/'restored.ram').read_bytes();s=(out/'setup.ram').read_bytes();b=(out/'final.ram').read_bytes()
 assert len(r)==len(s)==len(b)==131072 and r==a.mage_ram.read_bytes()
 expected=bytearray(r)
 for addr,value in cfg['setup']:expected[addr]=value
 assert bytes(expected)==s
 changes=[dict(address=f'{i:05X}',before=f'{x:02X}',after=f'{y:02X}')for i,(x,y)in enumerate(zip(r,s))if x!=y]
 assert len(changes)==9
 writes=[x.split('\t')for x in (out/'setup_writes.tsv').read_text().splitlines()[1:]]
 assert len(writes)==len(cfg['setup'])==130
 expected=bytearray(r)
 for fields,(wanted_addr,wanted_value)in zip(writes,cfg['setup']):
  addr,before,after=map(lambda x:int(x,16),fields)
  assert (addr,after)==(wanted_addr,wanted_value)and expected[addr]==before
  expected[addr]=after
 assert bytes(expected)==s
 A=details(s);B=details(b)
 assert A['AA']==0 and A['B8']==1 and A['B9']==13 and A['boat_record']=='e5061d30'
 assert A['bag62']==bytes(sum(([x,1]for x in STONES),[])+[255,255]*54).hex()
 assert B['bag62']=='ff'*124 and B['B8']==2 and B['B9']==13 and B['AA']==2 and B['AB']==A['AB']
 for k in ['BF','BEBF','boat_record','reserved4','party_count','equipment','AD','context']:assert B[k]==A[k],k
 assert B['scope']=='0000'and B['depth']==0 and B['mode']==0 and B['request_mode']=='0000'and B['request_flags']=='0000'
 assert B['position']=='754a'and B['map']==0xf9
 T=trace(out/'trace.tsv');by=collections.defaultdict(list)
 for row in T:by[row['tag']].append(row)
 assert len(by['NPC_CALL'])==len(by['NPC_RETURN'])==len(by['EVENT_ENTRY'])==1
 assert by['NPC_CALL'][0]['x']=='02D0'and by['NPC_CALL'][0]['frame']==223 and by['EVENT_ENTRY'][0]['x']=='02D0'
 assert len(by['MAGIC_GATE'])==1 and by['MAGIC_GATE'][0]['slot']=='1B:CF5D-CFD2'
 assert by['MAGIC_GATE'][0]['frame']==653 and by['MAGIC_GATE'][0]['AAAB']=='2D'
 assert len(by['CHOICE_WAIT_1'])==len(by['CHOICE_WAIT_2'])==1
 assert by['CHOICE_WAIT_1'][0]['frame']==625 and by['CHOICE_WAIT_2'][0]['frame']==715
 removals=[x for x in T if x['tag'].startswith('COMMON_15_PTR_')]
 assert [x['tag']for x in removals]==[f'COMMON_15_PTR_{0x101d+2*i:04X}'for i in range(8)]and all(x['frame']==795 for x in removals)
 assert len(by['STAGE_WRITE'])==1 and by['STAGE_WRITE'][0]['frame']==855
 assert by['STAGE_WRITE'][0]['pc']=='00:C7DE'and by['STAGE_WRITE'][0]['a']=='FF2D'
 end=by['NPC_RETURN'][0]['frame'];assert end==867 and T[-1]['frame']==end+60
 inp=[x for x in T if x['tag'].startswith('INPUT_')]
 assert inp[-1]['tag']=='INPUT_none'and inp[-1]['frame']<end
 assert not any(x['tag']!='INPUT_none'for x in inp if x['frame']>=end)
 assert [(x['frame'],x['tag'])for x in inp if 625<=x['frame']<=655]==[(633,'INPUT_down'),(635,'INPUT_none'),(653,'INPUT_a'),(655,'INPUT_none')]
 assert any(x['frame']==743 and x['tag']=='INPUT_a'for x in inp)
 assert all(x['AAAB'][0]in '02'and x['boat']=='E5061D30'for x in T)
 positions=[x['pos']for x in by['POSITION']]
 assert positions==[f'75{v:02X}'for v in range(0x55,0x49,-1)]and all(x['map']=='F910'for x in by['POSITION'])
 log=(out/'runner.log').read_text();assert not any(x in log for x in ['Uninitialized memory read','LuaException','stack traceback','Script failed','assertion failed'])
 R=details(a.return_input_ram.read_bytes());keys=['bag62','B8','B9','BF','BEBF','scope','context','boat_record','reserved4','party_count','equipment','AD','depth','mode','request_mode','request_flags']
 comparison={k:dict(acceptance_output=B[k],native_return_input=R[k],equal=B[k]==R[k])for k in keys}
 assert all(x['equal']for x in comparison.values())and R['AA']==0 and B['AA']==2
 returning=dict(input=R,input_pinned=True,new_execution=False)
 if a.return_final_ram:
  RF=details(a.return_final_ram.read_bytes());RT=trace(a.return_trace)
  assert RF['B8']==3 and RF['B9']==13 and RF['AD']&8 and RF['map']==0x15 and RF['position']=='424e'
  assert RF['bag62']==bytes(sum(([x,1]for x in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]),[])+[255,255]*53).hex()
  assert RF['boat_record']==R['boat_record']and any(x['tag']=='NPC_CALL'and x['x']=='0072'for x in RT)
  returning['output']=RF;returning['recorded_output_trace_checked']=True
 persistence={}
 if a.save_evidence:
  P=json.loads(a.save_evidence.read_text());assert P['status']=='BOUNDED_MAGIC_MENU_SAVE_LOAD_PASS'
  for stage in (2,3):
   c=P['cases'][f'stage{stage}_slot1_target'];f=c['final'];assert c['complete_persistent_block_1000_11FC_serialized']and c['saved_sram_retained']
   persistence[f'stage{stage}']=dict(case=f'stage{stage}_slot1_target',B8=f['B8'],B9=f['B9'],BF=f['BF'],bag62=f['bag62'],boat_record=f['vehicle_records'][16:24],source_is_new_endpoint=False,complete_persistent_block_serialized=True,new_execution=False)
  assert persistence['stage2']['boat_record']=='f4003056'and persistence['stage3']['boat_record']=='e5061d30'
 static=[];rom=a.rom.read_bytes()
 for name,offset,length,h in PAYLOADS:
  assert bsha(rom[offset:offset+length])==h
  static.append(dict(name=name,file_offset=f'{offset:06X}',bytes=length,sha256=h,matches_previously_source_verified_payload=True))
 files={'acceptance/'+p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in sorted(out.iterdir())if p.is_file()}
 input_info={name:dict(logical_file={'rom':'target.sfc','mage_state':'mage_approach.mss','mage_ram':'mage_approach.ram','parked_ram':'clear_green_land/final.ram','return_input_ram':'return_held_a/setup.ram','return_final_ram':'return_held_a/final.ram','return_trace':'return_held_a/trace.tsv','save_evidence':'MAGIC_MENU_SAVE/report.json','core':'MesenCore.so','runner':'mesen_sfc_input_runner','observer':'unit9_magic_endpoint_probe.lua'}[name],bytes=p.stat().st_size,sha256=sha(p))for name,p in inputs.items()}
 return dict(status='BOUNDED_PREPARED_ENDPOINT_ACCEPTANCE_AND_COMPONENT_CONTRACT_PASS',base_commit=BASE,recorded_endpoint_native_runs=1,invocation_native_runs=0 if a.verify_only else 1,old_return_or_save_runs=0,portable_tool=dict(prepared_after_recorded_execution=True,mode='verify-only'if a.verify_only else'replay',sha256=sha(Path(__file__)),recorded_run_used_original_wrapper=original_execution,original_execution_wrapper_sha256=RECORDED_WRAPPER if original_execution else None,original_read_only_checker_sha256=RECORDED_CHECKER if original_execution else None,observer_bytes_match_executed=True,generated_job_bytes_match_executed_for_recorded_paths=True,generated_job_bytes_match_executed_for_current_paths=current_paths_match,recorded_job_sha256=sha(out/'job.lua'),relocated_paths_only=not current_paths_match),identities=input_info,rom_changes=0,setup=dict(description='Artificial prepared existing mapF9/75:55 endpoint; declared initialization only; no coordinate/CPU/event/result changes',source_ram_restored_exactly=True,explicit_setup_writes=130,changed_bytes=9,changes=changes,all_setup_writes_recorded=True,post_initialization_observer_writes_prohibited=True),initial=A,final=B,native_trace=dict(npc_call_frame=223,original_choice_frame=625,original_second_choice_gate_frame=653,added_choice_frame=715,accept_input_frame=743,eight_removal_frame=795,stage_write_frame=855,npc_return_frame=867,final_frame=927,post_return_idle_frames=60,positions=positions,input_transitions=[dict(frame=x['frame'],input=x['tag'][6:])for x in inp],removal_pointers=[x['tag'].split('_')[-1]for x in removals]),quiescence=dict(active_request_mode_zero=True,request_flags_zero=True,depth_mode_scope_context_zero=True,stale_request_id='02D0',no_second_npc_call_during_60_idle_frames=True),component_contract=comparison,nonmatching_state_fields={k:dict(acceptance_output=B[k],native_return_input=R[k])for k in ['AA','map','map_raw','position','request_id']},existing_native_return=returning,existing_persistence=persistence,static_payload_hash_checks=static,diagnostics=dict(endpoint_uninitialized_reads=0,endpoint_exit_code=0),files=files,limits=['One artificial prepared endpoint; not normal dungeon traversal or a continuous story.','Authentic parked record E5061D30 was copied during initialization, not propagated here by normal travel.','Only the17 listed component fields match; AA2 versus0 and different map/position/request IDs remain.','The three added payloads have no AA predicate in the original source audit; global original AA use and dungeon reachability are unproved.','Normal F9-to-F4 propagation and vehicle actor reconstruction remain untested.','Existing stage2 SAVE uses historical F4003056; stage3 uses E5061D30 with53filler+9stones. This new endpoint itself was neither saved nor returned.','No new return/SAVE runs; old SAVE diagnostic limits remain in its original report.','No full choreography, other entrances/parties/interruptions, production conversion, Unit10 or overall regression claim.'])

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for n in ['rom','mage-state','mage-ram','parked-ram','return-input-ram','core','runner','work']:ap.add_argument('--'+n,type=Path,required=True)
 for n in ['return-final-ram','return-trace','save-evidence','report']:ap.add_argument('--'+n,type=Path)
 ap.add_argument('--verify-only',action='store_true',help='Check existing work/acceptance files; never invoke core/runner')
 a=ap.parse_args()
 if bool(a.return_final_ram)!=bool(a.return_trace):ap.error('--return-final-ram and --return-trace must be supplied together')
 for k,v in vars(a).items():
  if isinstance(v,Path):setattr(a,k,v.resolve())
 observer=Path(__file__).with_name('unit9_magic_endpoint_probe.lua')
 inputs={name:getattr(a,name)for name in PINS if name!='observer'and getattr(a,name,None) is not None};inputs['observer']=observer
 for name,p in inputs.items():assert sha(p)==PINS[name],name+' identity mismatch'
 out=a.work/'acceptance';cfg=config(a,out);obs=observer.read_bytes()
 if not a.verify_only:
  out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir()
  (out/'observer.lua').write_bytes(obs);(out/'job.lua').write_bytes(job_bytes(cfg))
  ident=dict(inputs={k:sha(p)for k,p in inputs.items()}|dict(portable_wrapper=sha(Path(__file__)),job=sha(out/'job.lua')),exit_code=None)
  (out/'identity.json').write_text(json.dumps(ident,indent=2)+'\n')
  env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(out/'job.lua'))
  p=subprocess.run([str(a.runner),str(a.rom),str(out/'observer.lua'),'180'],env=env,capture_output=True,text=True,timeout=195)
  (out/'runner.log').write_text(p.stdout+p.stderr);ident['exit_code']=p.returncode;(out/'identity.json').write_text(json.dumps(ident,indent=2)+'\n');assert p.returncode==0
 report=verify(a,out,cfg,obs,inputs)
 payload=json.dumps(report,indent=2)+'\n'
 assert '/workspace/'not in payload,'public evidence contains private absolute paths'
 dst=a.report or a.work/'portable_endpoint_contract_report.json';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(payload)
 print(json.dumps(dict(status=report['status'],mode=report['portable_tool']['mode'],invocation_native_runs=report['invocation_native_runs'],observer_exact=True,job_exact_recorded_paths=True,job_exact_current_paths=report['portable_tool']['generated_job_bytes_match_executed_for_current_paths'],report_sha256=sha(dst))))
if __name__=='__main__':main()
