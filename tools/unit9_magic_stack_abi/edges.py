#!/usr/bin/env python3
"""One live-frame console reset and eight isolated rejection tests."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import sha,need,build
from run import lua,PINS
CASES={'scope':(0x1ff10,0),'phase':(0x1ff11,0x21),'depth':(0x129b,1),'bank':(0x129e,0x1b),'source':(0x129c,0xad),'end':(0x129f,0xd4),'map':(0x15e0,0xf4),'stage':(0x10f9,0x2d)}
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','state','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--cases',default='reset,'+','.join(CASES));a=p.parse_args()
 need(sha(a.state.read_bytes())=='45cdbaff77a484855e50eadf4c17265b13e8865b0052a80226d9737715c062c4','natural entry state');need(sha(a.state.with_suffix('.ram').read_bytes())=='d0c6693994857c175fb4c6ad899a9c760c0f57fd022a8dc5ebe8bb6afaf42636','entry RAM')
 for k in ['core','runner']:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' identity')
 b,m=build(a.stable.read_bytes(),a.original.read_bytes());need(sha(b)=='ea179ddfe44f1f0279f89426530138831c8ac9b31681f18a83612ae13c9d44b9','same isolated v2 ROM')
 for name in a.cases.split(','):
  need(name=='reset'or name in CASES,'bounded cases');d=(a.work/('edge_'+name)).resolve();d.mkdir();(d/'home').mkdir();rom=d/'probe.sfc';rom.write_bytes(b);obs=d/'observer.lua';obs.write_bytes(Path(__file__).with_name('reset.lua'if name=='reset'else'negative.lua').read_bytes())
  cfg=dict(output=str(d),state=str(a.state.resolve()),labels=m['scene_labels'],words=m['local_words'],resume=m['bridge_labels']['resume_jump'])if name=='reset'else dict(output=str(d),state=str(a.state.resolve()),name=name,address=CASES[name][0],value=CASES[name][1]);job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n')
  ids={k:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for k,f in {'rom':rom,'state':a.state,'state_ram':a.state.with_suffix('.ram'),'core':a.core,'runner':a.runner,'observer':obs,'job':job}.items()}
  env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job));q=subprocess.run([str(a.runner.resolve()),str(rom),str(obs),'45'],env=env,capture_output=True,text=True,timeout=60);log=q.stdout+q.stderr;(d/'runner.log').write_text(log);ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'));(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print(name,(d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT',flush=True);need(q.returncode==0,'runtime FAIL/timeout');need((d/'result.json').exists(),'no result');need(not json.loads((d/'result.json').read_text())['result'].startswith('FAIL'),'case failure')
if __name__=='__main__':main()
