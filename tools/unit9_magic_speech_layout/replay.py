#!/usr/bin/env python3
"""Finite explicit-argument native dialogue invocation; --prepare-only never emulates."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import *
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,(list,tuple)):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 if v is None:return 'nil'
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['base','stable','original','wsc','contract','state','reference-ram','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--side',choices=['candidate','control'],required=True);p.add_argument('--prepare-only',action='store_true');a=p.parse_args()
 for k in PINS:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' identity')
 need(sha(a.state.read_bytes())==STATE,'pinned cross-ROM entry state')
 r=a.reference_ram.read_bytes();report=source_check(a.original.read_bytes(),a.wsc.read_bytes(),a.stable.read_bytes(),a.contract.read_bytes(),r)
 b,m=build(a.base.read_bytes(),a.stable.read_bytes(),a.side);d=a.work.resolve();d.mkdir(parents=True);(d/'home').mkdir();(d/'probe.sfc').write_bytes(b)
 for name,data in [('build.json',m),('source-check.json',report)]: (d/name).write_text(json.dumps(data,indent=2)+'\n')
 cfg=dict(output=str(d),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),side=a.side,wait=m['wait'],close=m['close'],start=START,script_end=END,frame_cap=FRAME_CAP,capture_helper=str(d/'capture.lua'))
 for name in ['observer.lua','capture.lua']:(d/name).write_bytes(Path(__file__).with_name(name).read_bytes())
 job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n')
 for name in ['job.lua','observer.lua','capture.lua']:subprocess.run(['texluac','-p',str(d/name)],check=True)
 ids={k:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for k,f in {'rom':d/'probe.sfc','base':a.base,'stable':a.stable,'original':a.original,'wsc':a.wsc,'contract':a.contract,'state':a.state,'reference_ram':a.reference_ram,'core':a.core,'runner':a.runner,'observer':d/'observer.lua','capture_helper':d/'capture.lua','job':job}.items()};ids.update(side=a.side,runner_timeout_seconds=RUNNER_SECONDS,process_timeout_seconds=PROCESS_SECONDS,setup_game_writes=0,cross_ROM_unused_tail_compatibility=True,own_ROM_prefix_claim=False)
 if a.prepare_only:
  ids.update(status='PREFLIGHT_PASSED_EMULATOR_NOT_LAUNCHED');(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print(json.dumps(m));return
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
 try:
  q=subprocess.run([str(a.runner.resolve()),str(d/'probe.sfc'),str(d/'observer.lua'),str(RUNNER_SECONDS)],env=env,capture_output=True,text=True,timeout=PROCESS_SECONDS);stdout=q.stdout;stderr=q.stderr;ids.update(exit_code=q.returncode)
 except subprocess.TimeoutExpired as e:
  def decode(x):return x.decode('utf-8','replace')if isinstance(x,bytes)else(x or'')
  stdout=decode(e.stdout);stderr=decode(e.stderr);ids.update(exit_code=124,process_timeout=True)
 log=stdout+stderr;ids.update(diagnostic_count=log.count('Uninitialized memory read'))
 (d/'runner.stdout.log').write_text(stdout);(d/'runner.stderr.log').write_text(stderr);(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
 print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT',flush=True)
 need(ids['exit_code']==0 and ids['diagnostic_count']==0,'runtime failure/timeout/diagnostic')
 need(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),'observer failure')
 need((d/'result.json').exists()and json.loads((d/'result.json').read_text())['result']=='HELD_NATIVE12_FULL_TEXT','native12 positive')
if __name__=='__main__':main()
