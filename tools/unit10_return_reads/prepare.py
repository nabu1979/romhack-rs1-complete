#!/usr/bin/env python3
"""Prepare one diagnostic continuation or one short original/candidate upload pair.

Private input paths are supplied locally. Preparation does not launch a runtime.
Use the existing runner with RS1_MAGIC_JOB pointing to each emitted job.lua.
The emitted preflight pins all supplied inputs and the fixed execution caps.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PINS={'candidate':'4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0','original':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','capture_helper':'450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7','base_observer':'21949c8f604b8a3b38593049b9a40dafb592c9dcdba9ad3347c3f3da8a9f7026','base_job':'231cbbe65ffa466f6f62f49e2ec4a8806f435ea2f4920572163e86efee64107d'}
STATE_PINS={'diagnostic':('6c8e00da0a34003918b40574b2b7e5d1fb8e6dc81a6d86c30657512e9bd35b99','333d670ea2ab5c0d1cff39c5cd71d392e259f8c557e3693138ce00ce05b54427'),'pair':('85f2a93253b6061d5aff8699a8ec1f32e961e7e77e5d63090c3e7cfd6febfd6d','db3bbb20e44c263561a4358aeac3f9a26aa6d4c079f5d0d8b9b8cd5f49d8fd0f')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=STATE_PINS)
 for n in ['output','candidate','state','ram','core','runner','capture-helper']:p.add_argument('--'+n,type=Path,required=True)
 for n in ['original','state-tsv','base-observer','base-job']:p.add_argument('--'+n,type=Path)
 a=p.parse_args();inputs={}
 for k,h in PINS.items():
  v=getattr(a,k,None)
  if v is not None:need(sha(v)==h,k+' identity');inputs[k]={'path':str(v.resolve()),'sha256':h}
 for k,h in zip(['state','ram'],STATE_PINS[a.mode]):
  v=getattr(a,k);need(sha(v)==h,k+' identity');inputs[k]={'path':str(v.resolve()),'sha256':h}
 a.output.mkdir(parents=True,exist_ok=False)
 if a.mode=='diagnostic':
  inputs['diagnostic_helper']={'path':str(ROOT/'diagnostic.lua'),'sha256':sha(ROOT/'diagnostic.lua')}
  need(a.base_observer and a.base_job,'diagnostic requires the pinned prior observer/job')
  source=a.base_observer.read_text()
  changes=[('local H={prefix=', 'local diagnostic=dofile(config.diagnostic_helper).start(config)\nlocal H={prefix='),('record(tag);local s=emu.getState();local keys={}', 'record(tag);diagnostic.finish(tag);local s=emu.getState();local keys={}'),(' H.fail=finish\n',' H.fail=finish\n diagnostic.before_load()\n'),("if not need(restored,'RESTORE_ACTUAL_WAIT')then return end\n", "if not need(restored,'RESTORE_ACTUAL_WAIT')then return end\n diagnostic.after_load()\n")]
  for old,new in changes:need(source.count(old)==1,'unique wrapper anchor');source=source.replace(old,new)
  need(hashlib.sha256(source.encode()).hexdigest()=='eb7f588059fdb80c7db56c286eda097a11a5d01f25c52314fbd00f95e38fc87a','executed observer identity')
  (a.output/'observe.lua').write_text(source)
  job='local c=dofile('+json.dumps(str(a.base_job.resolve()))+')\n'
  for k,v in {'output':a.output.resolve(),'diagnostic_helper':ROOT/'diagnostic.lua','state':a.state.resolve(),'reference_ram':a.ram.resolve(),'capture_helper':a.capture_helper.resolve()}.items():job+='c.'+k+'='+json.dumps(str(v))+'\n'
  (a.output/'job.lua').write_text(job+'return c\n')
  cases=[(a.output,a.candidate,a.output/'observe.lua',{'tail_total':768,'total':1565,'runner_seconds':180,'process_seconds':190})]
 else:
  need(a.original and a.state_tsv,'pair requires original ROM and captured full-state TSV')
  h='863a16eb712802055c16ac63609d0c745070cb99c64e4015c31238370ea13d90';need(sha(a.state_tsv)==h,'state TSV identity');inputs['state_tsv']={'path':str(a.state_tsv.resolve()),'sha256':h}
  cases=[]
  for name in ['candidate','original']:
   d=a.output/name;d.mkdir();cfg={'state':a.state.resolve(),'ram':a.ram.resolve(),'state_tsv':a.state_tsv.resolve(),'capture_helper':a.capture_helper.resolve(),'output':d.resolve()}
   (d/'job.lua').write_text('return {\n'+''.join(k+'='+json.dumps(str(v))+',\n'for k,v in cfg.items())+'}\n');cases.append((d,getattr(a,name),ROOT/'upload_pair.lua',{'frames':8,'runner_seconds':25,'process_seconds':30}))
 for d,rom,observer,caps in cases:
  for x in [observer,d/'job.lua']:subprocess.run(['texluac','-p',str(x)],check=True)
  pre={'inputs':inputs,'rom':{'path':str(rom.resolve()),'sha256':sha(rom),'bytes':rom.stat().st_size},'observer':{'path':str(observer),'sha256':sha(observer)},'job_sha256':sha(d/'job.lua'),'limits':caps,'game_writes':0,'input_pulses':0,'runtime_executed':False}
  (d/'preflight.json').write_text(json.dumps(pre,indent=2)+'\n')
  print(d.name,sha(d/'preflight.json'))
if __name__=='__main__':main()
