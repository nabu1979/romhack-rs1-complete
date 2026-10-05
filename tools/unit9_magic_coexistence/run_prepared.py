#!/usr/bin/env python3
import argparse,json,os,subprocess
from pathlib import Path
from fixture import sha,need
p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--seconds',type=int,required=True);p.add_argument('--runner',type=Path,required=True);p.add_argument('--core',type=Path,required=True);p.add_argument('--observer',default='observer.lua');a=p.parse_args();d=a.work
need(sha((d/'probe.sfc').read_bytes())=='2096b6b17a66c508ab5f309811c22620d76ab3a1a39634990dba59f54272a802','candidate identity')
need(sha(a.runner.read_bytes())=='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'and sha(a.core.read_bytes())=='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runtime pins')
for f in [a.observer,'capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/f)],check=True)
ids=json.loads((d/'identity.json').read_text())if(d/'identity.json').exists()else{}
ids['executed_files']={f:sha((d/f).read_bytes())for f in ['probe.sfc',a.observer,'capture.lua','job.lua']}
try:
 q=subprocess.run([str(a.runner),str(d/'probe.sfc'),str(d/a.observer),str(a.seconds)],env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua')),capture_output=True,text=True,timeout=a.seconds+(10 if a.seconds==180 else 20));stdout,stderr=q.stdout,q.stderr;ids['exit_code']=q.returncode
except subprocess.TimeoutExpired as e:
 def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
 stdout,stderr=txt(e.stdout),txt(e.stderr);ids.update(exit_code=124,timeout=True)
ids['diagnostic_count']=(stdout+stderr).count('Uninitialized memory read');ids.update(runner_seconds=a.seconds,process_seconds=a.seconds+(10 if a.seconds==180 else 20))
for name,text in [('runner.stdout.log',stdout),('runner.stderr.log',stderr),('runner.log',stdout+stderr),('identity.json',json.dumps(ids,indent=2)+'\n')]: (d/name).write_text(text)
print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT')
need(ids['exit_code']==0 and ids['diagnostic_count']==0,'runtime exit/diagnostics')
need((d/'result.json').exists()and 'FAIL'not in(d/'result.json').read_text(),'positive terminal')
