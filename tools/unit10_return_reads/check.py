#!/usr/bin/env python3
"""Recheck the one read diagnostic and two short native uploads; never emulate.

Private directories are local CLI inputs. Output contains hashes and observations,
not ROM/state/read-stream bytes or machine-specific paths. Old observer failures
and the unreproduced 8075 diagnostics remain explicit.
"""
import argparse,csv,hashlib,json
from pathlib import Path
SAMPLES=['10000','10010','10200','10B48','11B48','1A800','01A00','01F06','1FF00']
KINDS=['readCount','writeCount','lastReadClock','lastWriteClock']
PARTY=[0xe,0xf,0x10,0x11,0x16,0x18,0x1e,0x20,0x53,0x54]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def js(p):return json.loads(p.read_text())
def tsv(p):return list(csv.DictReader(p.open(),delimiter='\t'))
def state(p):return dict(line.split('\t',1)for line in p.read_text().splitlines())
def verified_inputs(pre):
 for k,v in pre['inputs'].items():need(sha(Path(v['path']))==v['sha256'],'input '+k)
 return {k:{x:y for x,y in v.items()if x!='path'}for k,v in pre['inputs'].items()}
def runtime(d):
 r=js(d/'runtime.json');need(r['exit_code']==0 and not r.get('timeout',r.get('process_timeout',False)),'runtime exit/timeout')
 for n,h in r['files'].items():need(sha(d/n)==h,'runtime file '+n)
 need(r['diagnostics']==sum((d/n).read_bytes().count(b'Uninitialized memory read')for n in ['stdout.log','stderr.log']),'diagnostic count')
 return r
def selected(rows,tag):return {v.get('physical_offset',v.get('offset')):v for v in rows if v['boundary']==tag}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['diagnostic-root','pair-root','old-tail-root','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();d=a.diagnostic_root;pair=a.pair_root;old=a.old_tail_root
 dr=runtime(d);dp=js(d/'preflight.json');di=verified_inputs(dp);result=js(d/'result.json')
 need(result['result']=='FAIL_NATIVE_RECONSTRUCTION_AUDIO' and result['additional_frames']==405,'preserved old observer failure/path')
 need(result['additional_A_pulses']==0 and result['setup_game_writes']==0 and dr['party_ten_bytes_preserved'],'no added game changes')
 need((d/'final.ram').read_bytes()==(old/'final.ram').read_bytes(),'same old endpoint RAM')
 for n in ['final.state.tsv','final.oam','actor06.oam','actor_ready.png','later_dialogue.png','final.png']:
  need((d/n).read_bytes()==(old/n).read_bytes(),'same old endpoint artifact '+n)
 need(js(old/'result.json')['result']=='FAIL_NATIVE_RECONSTRUCTION_AUDIO','old FAIL retained')
 oldwarnings=sum((old/n).read_bytes().count(b'Uninitialized memory read')for n in ['stdout.log','stderr.log']);need(oldwarnings==8075,'old diagnostics retained')
 need(dr['diagnostics']==0,'bounded non-reproduction')
 first=tsv(d/'first_reads.tsv');need(sorted(x['physical_offset']for x in first)==sorted(SAMPLES),'nine first reads')
 need(all(x['metadata_timing']=='POST_SNESDEBUGGER_PROCESSREAD'for x in first),'postread timing')
 dc=tsv(d/'counters.tsv');source=selected(dc,'BEFORE_UPLOAD_D169');source_ram=(d/'before_upload.ram').read_bytes()
 for tag in ['BEFORE_LOAD','AFTER_LOAD']:
  rows=selected(dc,tag);need(set(rows)==set(SAMPLES),'diagnostic snapshot count')
  need(all(int(row[k])==0 for row in rows.values()for k in KINDS),'diagnostic initial history zero')
 cases={};compared={};restored={};metadata={}
 for name in ['candidate','original']:
  q=pair/name;rt=runtime(q);pre=js(q/'preflight.json');inputs=verified_inputs(pre);v=js(q/'result.json')
  need(sha(Path(pre['observer']['path']))==pre['observer']['sha256'] and sha(q/'job.lua')==pre['job_sha256'],'bound observer/job')
  need(v['result']=='PASS_BOUNDED_NATIVE_UPLOAD' and v['frames']==5 and v['reads']==16384 and v['first_instruction_reads']==8192 and v['second_instruction_reads']==8192,'short upload result')
  need(v['nmi']==v['rti']==v['resumed']==5 and v['restore_fields_checked']==334,'NMI/restore checks')
  need(v['game_writes']==v['input_pulses']==0 and rt['diagnostics']==0,'short changes/diagnostics')
  need((q/'after_load.ram').read_bytes()==source_ram,'full restored RAM')
  need((q/'reads.bin').read_bytes()==source_ram[0x1a000:0x1e000],'source read sequence')
  need((q/'final.vram').read_bytes()[0xc000:]==source_ram[0x1a000:0x1e000],'VRAM bytes')
  s0=state(d/'before_upload.state.tsv');s1=state(q/'after_load.state.tsv');sf=state(q/'final.state.tsv')
  fields=[k for k in s0 if k.startswith(('cpu.','ppu.','dmaController.','internalRegisters.','memoryManager.','controlManager.'))or k in ['masterClock','frameCount','clockRate','region','consoleType']]
  need(len(fields)==334 and all(s0[k]==s1[k]for k in fields),'full required state restore')
  need(sf['cpu.k']=='1'and sf['cpu.pc']==str(0xbd35)and sf['cpu.sp']==str(0x1ef7),'caller not executed')
  need(sf['cpu.x']==str(0x4000)and sf['cpu.d']=='6144'and sf['cpu.dbr']=='1','return ABI')
  final=(q/'final.ram').read_bytes();need(final[0x1ef6:0x2000]==source_ram[0x1ef6:0x2000],'live stack protection')
  need(all(final[i]==source_ram[i]for i in PARTY),'party ten bytes')
  rows=tsv(q/'counters.tsv');before=selected(rows,'BEFORE_LOAD');after=selected(rows,'AFTER_LOAD')
  need(set(before)==set(after)==set(SAMPLES),'pair nine snapshots')
  need(all(int(row[k])==0 for row in list(before.values())+list(after.values())for k in KINDS),'pair before/after zero history')
  need(all(int(after[o]['value'],16)==source_ram[int(o,16)]for o in SAMPLES),'restored sample values')
  restored[name]=after
  cases[name]={'inputs':inputs,'limits':pre['limits'],'result':v,'diagnostics':rt['diagnostics'],'master_clock_before':int(before['10000']['master_clock']),'master_clock_after':int(after['10000']['master_clock']),'master_clock_final':int(sf['masterClock']),'hashes':{n:sha(q/n)for n in ['job.lua','preflight.json','result.json','runtime.json','before_load.state.tsv','after_load.state.tsv','after_load.ram','after_load.vram','final.state.tsv','final.ram','final.vram','reads.bin','events.tsv','counters.tsv']}}
 for n in ['after_load.ram','after_load.state.tsv','after_load.vram','reads.bin','final.ram','final.vram','final.state.tsv','events.tsv']:
  need((pair/'candidate'/n).read_bytes()==(pair/'original'/n).read_bytes(),'pair '+n);compared[n]={'equal':True,'sha256':sha(pair/'candidate'/n)}
 need(restored['candidate']==restored['original'],'after-load counters/value equality')
 for o in ['10B48','11B48','01A00','01F06']:
  s=source[o];need(int(s['writeCount'])>0 and int(s['lastWriteClock'])>0,'observed source write witness')
  need(all(s['value']==restored[n][o]['value']for n in restored),'witness value unchanged')
  metadata[o]={'value_hex':s['value'],'source':{k:int(s[k])for k in KINDS},'both_restores':{k:int(restored['candidate'][o][k])for k in KINDS}}
 need(all(int(source['1A800'][k])==0 for k in KINDS),'A800 initialization not established')
 events=[line.split('\t',5)for line in (d/'diagnostic_events.tsv').read_text().splitlines()[1:]]
 dma=[{'event':x[2],'observed_pc':x[3],'master_clock':int(x[4]),'detail':x[5]}for x in events if x[2]in ['FIRST_DMA_ENABLE_CONFIG','FIRST_HDMA_ENABLE_CONFIG']]
 files=['observe.lua','diagnostic.lua','job.lua','preflight.json','result.json','runtime.json','first_reads.tsv','counters.tsv','diagnostic_events.tsv','before_load.state.tsv','after_load.state.tsv','before_upload.state.tsv','before_upload.ram','before_upload.mss','final.ram','final.state.tsv']
 evidence={'schema':'unit10-return-read-comparison-v1','status':'BOUNDED_NATIVE_UPLOAD_EQUIVALENT_DIAGNOSTIC_NONREPRODUCTION_RETAINED','diagnostic':{'inputs':di,'frames':405,'additional_input_pulses':0,'game_writes':0,'result':result['result'],'prior_diagnostics':oldwarnings,'observed_diagnostics':dr['diagnostics'],'old_endpoint_ram_equal':True,'old_endpoint_state_oam_three_images_equal':True,'first_reads':first,'counter_timing':'First-read counters are post-SnesDebugger ProcessRead; before/after-load are independent snapshots.','dma_hdma_enable_events':dma,'limits':dp['limits'],'hashes':{n:sha(d/n)for n in files}},'short_pair':{'seam':'before 01:D169 through before 01:BD35','cases':cases,'equal_outputs':compared,'cpu_reader_opcodes':['01:D178','01:D180'],'read_range':'7F:A000..DFFF','read_bytes':16384,'nmi_entries_rti_and_actual_returns_each':5,'irq_observed':False,'minimum_stack_write_hex':format(js(pair/'candidate'/'result.json')['min_stack_write'],'04X'),'explicit_rom_size_compatibility_test':True,'counter_boot_values_may_differ':True,'after_load_counter_value_records_equal':True},'metadata_witnesses':metadata,'limits':['Only the saved D169 native upload and its observed 1980=08 NMI closure were compared under the two ROM sizes.','Four bytes had observed positive write history at capture; both fresh-runtime restores preserved game values while the four exposed counter fields remained zero; no counter reset by Lua load is claimed. The private detector-enable flag was not directly sampled; this does not prove the cause or harmlessness of every old warning.','A800 had no observed prior writes at capture. Its initialization is not proved. Both ROMs read its saved value through the identical native upload.','The old 8075 diagnostics were not reproduced by the one instrumented continuation or the two short comparisons. Their original logs and observer failures remain; no global diagnostic resolution or zero-warning story is claimed.','The broader story retains its explicit boat setup, strengthened fixture and local ROM switch. This evidence does not change those limits.'],'portable_sources':{x.name:sha(x)for x in Path(__file__).parent.iterdir()if x.suffix in ['.lua','.py']}}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n');print(evidence['status']);print('evidence_sha256',sha(a.output));print('checker_sha256',sha(Path(__file__)))
if __name__=='__main__':main()
