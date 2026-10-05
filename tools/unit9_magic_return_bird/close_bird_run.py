#!/usr/bin/env python3
"""Finish existing positive one-bird captures without replaying their controller."""
from pathlib import Path
import argparse,concurrent.futures,json,os,subprocess
from one_bird_fixture import sha,need
from one_bird_run import lua,syntax
def main():
 p=argparse.ArgumentParser()
 for n in ['lineage','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();root=a.work.resolve();root.mkdir(exist_ok=False)
 def run(side):
  prior=a.lineage/side;rom=prior/'probe.sfc';m=json.loads((prior/'build.json').read_text());need(sha(rom.read_bytes())==m['sha256'],'ownROM identity')
  trace=(prior/'trace.tsv').read_text();need('\t32\tPOSITIVE\t'in trace and '\t32\tBODY_RETURN\t'in trace,'positive original capture');need('FAIL_'not in trace,'no observed guard failure')
  out=root/side;out.mkdir();(out/'home').mkdir();observer=out/'observer.lua';observer.write_bytes(Path(__file__).with_name('close_bird.lua').read_bytes())
  helper=out/'capture.lua';helper.write_bytes(Path(__file__).with_name('capture.lua').read_bytes())
  state=prior/'body_return.mss';ram=prior/'body_return.ram';cfg=dict(output=str(out),state=str(state.resolve()),reference_ram=str(ram.resolve()),capture_helper=str(helper),side=side)
  job=out/'job.lua';job.write_text('return '+lua(cfg)+'\n');syntax(observer);syntax(job);syntax(helper)
  inputs=dict(rom=rom,state=state,reference_ram=ram,observer=observer,capture_helper=helper,job=job,core=a.core,runner=a.runner)
  ident=dict(inputs={k:dict(sha256=sha(v.read_bytes()),bytes=v.stat().st_size)for k,v in inputs.items()},setup_game_writes=0)
  env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
  try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(observer),'30'],env=env,text=True,capture_output=True,timeout=40);log=q.stdout+q.stderr;ident['exit_code']=q.returncode
  except subprocess.TimeoutExpired as e:log='PROCESS_TIMEOUT\n'+str(e);ident['exit_code']=124
  (out/'runner.log').write_text(log);ident['diagnostics_total']=log.count('Uninitialized memory read');ident['diagnostics_after_script_load']=log.split('Loading script...')[-1].count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(ident,indent=2)+'\n')
  need(ident['exit_code']==0 and(out/'result.json').exists(),'native close failed');r=json.loads((out/'result.json').read_text());print(side,json.dumps(r),flush=True);need(r['result']=='PASS_NATIVE_DESTINATION_RECONSTRUCTION','native close did not pass');return r
 results={}
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
  tasks={s:pool.submit(run,s)for s in ['candidate','control']}
  for s,f in tasks.items():
   try:results[s]=f.result()
   except Exception as e:results[s]={'error':str(e)}
 (root/'run-results.json').write_text(json.dumps(results,indent=2)+'\n');need(all('error'not in r for r in results.values()),'close pair failed')
if __name__=='__main__':main()
