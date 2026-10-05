#!/usr/bin/env python3
import argparse,json,re,os,subprocess
from pathlib import Path
from build import build
from prefix_fixture import sha,need

def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,(list,tuple)):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['base','stable','original','wsc','acceptance-job','core','runner','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--side',choices=['candidate','control'],required=True);p.add_argument('--prepare-only',action='store_true');a=p.parse_args()
 need(sha(a.core.read_bytes())=='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','core pin');need(sha(a.runner.read_bytes())=='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','runner pin')
 b,m=build(*(getattr(a,n).read_bytes()for n in ['base','stable','original','wsc']),a.side)
 # Existing job supplies only the established input/config, never additional writes.
 old=a.acceptance_job.read_text();need(sha(a.acceptance_job.read_bytes())=='f568a212a368243971bd567579b3fc9f890044b3682dbf17a9751339cf0468a8','established acceptance job pin')
 inputs={}
 for k in ['state','setup','inputs','choices']:
  value=re.search(r'\["'+k+r'"\]=(.*?)(?:,\[|}$)',old).group(1)
  inputs[k]=json.loads(value.replace('{','[').replace('}',']'))
 need(len(inputs['setup'])==130,'established130writes');need(sha(Path(inputs['state']).read_bytes())=='8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4','state pin')
 d=a.out.resolve();d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir();(d/'probe.sfc').write_bytes(b);(d/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 cfg={k:m[k]for k in ['labels','gateway_labels','counts','publications','script_end','sentinel','speech_start','speech_wait','speech_close','queue_start','late_setter','final_sentinel','cue_labels','cue_sentinel','cue_dark','cue_restored','side']}
 cfg.update(inputs);cfg.update(output=str(d),capture_helper=str(d/'capture.lua'),bridge_labels=m['prefix_metadata']['bridge_labels'],prefix_labels=m['prefix_metadata']['scene_labels'],transform=m['prefix_metadata']['transform'])
 for name in ['observer.lua','capture.lua']:(d/name).write_bytes(Path(__file__).with_name(name).read_bytes())
 (d/'job.lua').write_text('return '+lua(cfg)+'\n')
 for name in ['observer.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/name)],check=True)
 ids={'inputs':{n:sha(getattr(a,n).read_bytes())for n in ['base','stable','original','wsc','acceptance_job','core','runner']},'executed_files':{n:sha((d/n).read_bytes())for n in ['probe.sfc','observer.lua','capture.lua','job.lua']},'source_files':{p.name:sha(p.read_bytes())for p in Path(__file__).parent.glob('*.py')},'frame_cap':2100,'runner_seconds':600,'process_seconds':620,'setup_writes':130}
 (d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
 if a.prepare_only:print('PREPARED',m['sha256']);return
 try:q=subprocess.run([str(a.runner.resolve()),str(d/'probe.sfc'),str(d/'observer.lua'),'600'],env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua')),capture_output=True,text=True,timeout=620);stdout,stderr=q.stdout,q.stderr;ids['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
  stdout,stderr=txt(e.stdout),txt(e.stderr);ids.update(exit_code=124,timeout=True)
 ids['diagnostic_count']=(stdout+stderr).count('Uninitialized memory read')
 for n,t in [('runner.stdout.log',stdout),('runner.stderr.log',stderr),('identity.json',json.dumps(ids,indent=2)+'\n')]: (d/n).write_text(t)
 need(ids['exit_code']==ids['diagnostic_count']==0,'process diagnostics or timeout');need(not(d/'FAIL.json').exists(),'persisted callback failure');need((d/'result.json').exists(),'missing positive terminal');print((d/'result.json').read_text())
if __name__=='__main__':main()
