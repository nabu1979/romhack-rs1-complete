#!/usr/bin/env python3
"""Single same-ROM native12 blink-on continuation, max5frames/30s; no body replay."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import sha,need,SFC
from replay import PINS,lua

def main():
 p=argparse.ArgumentParser()
 for n in ['lineage','original','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();src=a.lineage.resolve();ids=json.loads((src/'identity.json').read_text());res=json.loads((src/'result.json').read_text());meta=json.loads((src/'build.json').read_text())
 need(ids['exit_code']==ids['diagnostic_count']==0 and res['result']=='HELD_NATIVE12_FULL_TEXT','successful own parent wait');b=(src/'probe.sfc').read_bytes();need(sha(b)==ids['rom']['sha256']==meta['sha256'],'own ROM bytes');need(sha(a.original.read_bytes())==SFC,'original SFC identity')
 for k in PINS:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' pin')
 d=a.work.resolve();d.mkdir(parents=True);(d/'home').mkdir();(d/'probe.sfc').write_bytes(b);(d/'build.json').write_bytes((src/'build.json').read_bytes())
 for source,target in [('on.lua','observer.lua'),('capture.lua','capture.lua')]: (d/target).write_bytes(Path(__file__).with_name(source).read_bytes())
 cfg=dict(output=str(d),state=str(src/'final.mss'),reference_ram=str(src/'final.ram'),wait=meta['wait'],capture_helper=str(d/'capture.lua'));(d/'job.lua').write_text('return '+lua(cfg)+'\n')
 for n in ['observer.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
 out={k:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for k,f in {'rom':d/'probe.sfc','parent_state':src/'final.mss','parent_ram':src/'final.ram','parent_result':src/'result.json','original':a.original,'core':a.core,'runner':a.runner,'observer':d/'observer.lua','capture_helper':d/'capture.lua','job':d/'job.lua'}.items()};out.update(side=ids['side'],runner_timeout_seconds=30,process_timeout_seconds=50,frame_and_pump_cap=5,setup_game_writes=0,same_ROM_parent_continuation=True)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'))
 try:q=subprocess.run([str(a.runner.resolve()),str(d/'probe.sfc'),str(d/'observer.lua'),'30'],env=env,capture_output=True,text=True,timeout=50);stdout=q.stdout;stderr=q.stderr;out['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def dec(x):return x.decode('utf-8','replace')if isinstance(x,bytes)else(x or'')
  stdout=dec(e.stdout);stderr=dec(e.stderr);out.update(exit_code=124,process_timeout=True)
 out['diagnostic_count']=(stdout+stderr).count('Uninitialized memory read');(d/'runner.stdout.log').write_text(stdout);(d/'runner.stderr.log').write_text(stderr);(d/'identity.json').write_text(json.dumps(out,indent=2)+'\n');print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT',flush=True)
 need(out['exit_code']==out['diagnostic_count']==0,'runtime fail/timeout/diagnostic');need((d/'result.json').exists()and json.loads((d/'result.json').read_text())['result']=='NATIVE12_BLINK_ON_DELIVERED','visible on terminal')
if __name__=='__main__':main()
