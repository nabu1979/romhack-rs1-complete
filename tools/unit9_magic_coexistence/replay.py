#!/usr/bin/env python3
"""Fresh own-ROM accepted endpoint connection, explicit inputs, finite native run."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import sha,need
from integrate import build
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4','state_ram':'63aa91337cedd90e794ccc09ca72d2c4dc7fb3edb527a65fa8400b1db6a28cf9','wsc':'82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'}
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,(list,tuple)):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for k in ['stable','original','base','wsc','state','state-ram','core','runner','work']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--prepare-only',action='store_true');a=p.parse_args()
 for k,h in PINS.items():need(sha(getattr(a,k).read_bytes())==h,k+' identity')
 b,m=build(a.stable.read_bytes(),a.original.read_bytes(),a.base.read_bytes(),a.wsc.read_bytes());d=a.work.resolve();d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir();(d/'probe.sfc').write_bytes(b);(d/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 r=a.state_ram.read_bytes();bag=sum(([i,1]for i in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9]),[])+[255]*108
 setup=[[0x10f2,r[0x10f2]&15],[0x10f9,0x1d]]+[[0x101d+i,v]for i,v in enumerate(bag)]+[[0x1015+i,v]for i,v in enumerate(bytes.fromhex('e5061d30'))]
 need(len(setup)==130,'only established artificial endpoint setup')
 cfg={k:m[k]for k in ['labels','gateway_labels','counts','publications','script_end','sentinel','speech_start','speech_wait','speech_close','queue_start','late_setter','final_sentinel']}
 cfg.update(output=str(d),state=str(a.state.resolve()),capture_helper=str(d/'capture.lua'),setup=setup,inputs=[[30,32,'y'],[100,102,'b'],[160,338,'up']],choices=[2,1],bridge_labels=m['prefix_metadata']['bridge_labels'],prefix_labels=m['prefix_metadata']['scene_labels'],transform=m['prefix_metadata']['transform'])
 for f in ['observer.lua','capture.lua']:(d/f).write_bytes(Path(__file__).with_name(f).read_bytes())
 (d/'job.lua').write_text('return '+lua(cfg)+'\n')
 for f in ['observer.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/f)],check=True)
 ids={k:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for k,f in {'rom':d/'probe.sfc','stable':a.stable,'original':a.original,'wsc':a.wsc,'state':a.state,'state_ram':a.state_ram,'core':a.core,'runner':a.runner,'observer':d/'observer.lua','capture':d/'capture.lua','job':d/'job.lua'}.items()}
 seconds=600;ids.update(setup_game_writes=130,overall_frame_cap=2100,runner_timeout_seconds=seconds,process_timeout_seconds=seconds+20,argv=[str(a.runner.resolve()),str(d/'probe.sfc'),str(d/'observer.lua'),str(seconds)])
 if a.prepare_only:ids.update(status='PREFLIGHT_ONLY_NO_NATIVE_RUN');(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print(json.dumps(m['sha256']));return
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'))
 try:q=subprocess.run(ids['argv'],env=env,capture_output=True,text=True,timeout=seconds+20);stdout=q.stdout;stderr=q.stderr;ids.update(exit_code=q.returncode)
 except subprocess.TimeoutExpired as e:
  def decode(x):return x.decode('utf-8','replace')if isinstance(x,bytes)else(x or'')
  stdout=decode(e.stdout);stderr=decode(e.stderr);ids.update(exit_code=124,process_timeout=True)
 log=stdout+stderr;ids.update(diagnostic_count=log.count('Uninitialized memory read'))
 (d/'runner.stdout.log').write_text(stdout);(d/'runner.stderr.log').write_text(stderr);(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
 print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT',flush=True)
 need(ids['exit_code']==0 and ids['diagnostic_count']==0,'runtime failure/timeout/diagnostic')
 need(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed','CONNECTION_','EMITTED_']),'observer failure')
 need((d/'result.json').exists()and json.loads((d/'result.json').read_text())['result']=='ACCEPTED_SCENE_CONNECTED_RETURN','connection positive')
if __name__=='__main__':main()
