#!/usr/bin/env python3
"""Finite legacy-contact restore/advance comparison; no setup RAM writes."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,os,subprocess
from one_bird_run import syntax
PINS={'old':'2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7','current':'4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def lua(x):
 if isinstance(x,dict):return '{'+','.join('['+json.dumps(k)+']='+lua(v)for k,v in x.items())+'}'
 if isinstance(x,list):return '{'+','.join(map(lua,x))+'}'
 if isinstance(x,str):return json.dumps(x)
 return str(x).lower()
def main():
 ap=argparse.ArgumentParser()
 for n in ['old_rom','current_rom','state','reference_ram','core','runner','work']:ap.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 ap.add_argument('--mode',choices=['restore','advance'],required=True);ap.add_argument('--label',default='');a=ap.parse_args()
 mode=a.mode;label=mode+('_'+a.label if a.label else'');ROOT=a.work.resolve();ROOT.mkdir(exist_ok=True,parents=True)
 files={'old':a.old_rom,'current':a.current_rom,'core':a.core,'runner':a.runner}
 for k,p in files.items():need(sha(p.read_bytes())==PINS[k],k+' identity')
 old=a.old_rom.read_bytes();current=a.current_rom.read_bytes();diff=[i for i,(a,b)in enumerate(zip(old,current))if a!=b];spans=[]
 for i in diff:
  if not spans or i>spans[-1][1]+1:spans.append([i,i])
  else:spans[-1][1]=i
 bus=[]
 for a,z in spans:
  lo=(a//0x8000)*0x10000+0x8000+a%0x8000;hi=lo+z-a;bus.extend([[lo,hi],[lo|0x800000,hi|0x800000]])
 state=a.state.resolve();reference=a.reference_ram.resolve()
 need(reference.read_bytes()[0x100b:0x100d]==bytes.fromhex('1e30'),'source position')
 def execute(side):
  output=ROOT/(label+'_'+side);output.mkdir(exist_ok=False);(output/'home').mkdir()
  observer=output/'observer.lua';observer.write_bytes(Path(__file__).with_name('legacy_entry.lua').read_bytes())
  helper=output/'capture.lua';helper.write_bytes(Path(__file__).with_name('capture.lua').read_bytes())
  cfg=dict(output=str(output),state=str(state),reference_ram=str(reference),capture_helper=str(helper),mode=mode,changed_bus_spans=bus)
  job=output/'job.lua';job.write_text('return '+lua(cfg)+'\n')
  syntax(observer);syntax(job);syntax(helper)
  inputs=files|{'state':state,'reference_ram':reference,'observer':observer,'capture_helper':helper,'job':job}
  identity={'mode':mode,'side':side,'setup_game_writes':0,'inputs':{k:{'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}for k,p in inputs.items()}}
  env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(output/'home'),RS1_MAGIC_JOB=str(job))
  try:
   p=subprocess.run([str(files['runner']),str(files[side]),str(observer),'30'],env=env,text=True,capture_output=True,timeout=40)
   log=p.stdout+p.stderr;identity['exit_code']=p.returncode
  except subprocess.TimeoutExpired as e:
   log='PROCESS_TIMEOUT\n'+str(e);identity['exit_code']=124
  (output/'runner.log').write_text(log);identity['diagnostics']=log.count('Uninitialized memory read');(output/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
  need(identity['exit_code']==0,side+' runner failure');need(not any(t in log for t in ['LuaException','stack traceback','Script failed','assertion failed']),side+' observer failure')
  need((output/'result.json').exists(),side+' missing result');result=json.loads((output/'result.json').read_text());need(not result['result'].startswith('FAIL'),'finite source boundary failure');need(result['forbidden_reads']==0,'changed ROM reached');need(result['frames']<=8,'entry frame bound');return result
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:results=dict(zip(['old','current'],ex.map(execute,['old','current'])))
 equality={ext:(ROOT/(label+'_old')/('entry.'+ext)).read_bytes()==(ROOT/(label+'_current')/('entry.'+ext)).read_bytes()for ext in ['state.tsv','ram','vram','cgram','oam','png']}
 need(all(equality.values()),'restored/advanced state differs')
 report=dict(status='PASS_COMPATIBLE_LEGACY_CONTACT_'+mode.upper(),source_state_sha256=sha(state.read_bytes()),source_reference_ram_sha256=sha(reference.read_bytes()),old_rom=PINS['old'],current_rom=PINS['current'],changed_rom_bytes=len(diff),changed_rom_ranges=[[f'{a:06X}',f'{z+1:06X}']for a,z in spans],changed_region_exec_and_reads_observed=False,equality=equality,results=results,limits=['Compatible legacy-entry primitive proof, not a current-ROM full-story or native-LOAD lineage.','Source follows historical landed-state preparation and explicit B8=2/B9=D and empty inventory setup, then native movement/A contact.','No observer RAM/CPU/VRAM changes.'])
 (ROOT/(label+'-report.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
