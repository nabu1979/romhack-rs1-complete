#!/usr/bin/env python3
"""Run one prepared, hash-pinned finite case once. No retry or budget extension."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--prepared',type=Path,required=True);a=p.parse_args();d=a.prepared.resolve();pre=json.loads((d/'preflight.json').read_text())
 for k,v in pre['inputs'].items():
  if sha(Path(v['path']))!=v['sha256']:raise ValueError('Input changed: '+k)
 rom=pre['rom'];observer=pre['observer'];caps=pre['limits']
 if sha(Path(rom['path']))!=rom['sha256'] or sha(Path(observer['path']))!=observer['sha256'] or sha(d/'job.lua')!=pre['job_sha256']:raise ValueError('Prepared identity changed')
 if pre['game_writes'] or pre['input_pulses']:raise ValueError('Zero game writes and zero inputs required')
 if (caps.get('frames'),caps['runner_seconds'],caps['process_seconds'])not in [(8,25,30),(None,180,190)]:raise ValueError('Unrecognized fixed caps')
 for path in [observer['path'],str(d/'job.lua')]:subprocess.run(['texluac','-p',path],check=True)
 (d/'home').mkdir(exist_ok=False)
 with(d/'launch.once').open('x')as f:f.write('One bounded approved case; no automatic retries.\n')
 env=os.environ|{'LD_LIBRARY_PATH':str(Path(pre['inputs']['core']['path']).parent),'RS1_MESEN_HOME':str(d/'home'),'RS1_MAGIC_JOB':str(d/'job.lua')}
 try:
  r=subprocess.run([pre['inputs']['runner']['path'],rom['path'],observer['path'],str(caps['runner_seconds'])],env=env,capture_output=True,timeout=caps['process_seconds']);out,err,code,timed=r.stdout,r.stderr,r.returncode,False
 except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
 party=[0xe,0xf,0x10,0x11,0x16,0x18,0x1e,0x20,0x53,0x54]
 preserved=False
 if (d/'final.ram').exists():
  before=Path(pre['inputs']['ram']['path']).read_bytes();after=(d/'final.ram').read_bytes()
  preserved=len(before)==len(after)==0x20000 and all(before[x]==after[x]for x in party)
 result={'party_ten_bytes_preserved':preserved,'exit_code':code,'process_timeout':timed,'diagnostics':(out+err).count(b'Uninitialized memory read'),'files':{x.name:sha(x)for x in d.iterdir()if x.is_file()}}
 (d/'runtime.json').write_text(json.dumps(result,indent=2)+'\n')
 print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT')
 print(json.dumps({k:result[k]for k in ['exit_code','process_timeout','diagnostics']}))
if __name__=='__main__':main()
