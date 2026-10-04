#!/usr/bin/env python3
"""Pinned console-reset/native-title-LOAD observer; no external operations."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['rom','core','runner','state','out','config']:p.add_argument('--'+n,type=Path,required=True)
 for n in ['rom','state']:p.add_argument('--'+n+'-sha256',required=True)
 p.add_argument('--timeout',type=int,default=180);a=p.parse_args()
 for k,h in PINS.items():
  if sha(getattr(a,k))!=h:raise ValueError(k+' identity')
 for k in ['rom','state']:
  if sha(getattr(a,k))!=getattr(a,k+'_sha256'):raise ValueError(k+' identity')
 cfg=json.loads(a.config.read_text());a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False);(a.out/'home').mkdir()
 obs=Path(__file__).with_name('unit9_song30_reset_load.lua');(a.out/'observer.lua').write_bytes(obs.read_bytes())
 cfg.update(output=str(a.out),state=str(a.state.resolve()));(a.out/'job.lua').write_text('return '+lua(cfg)+'\n')
 paths={k:getattr(a,k)for k in ['rom','core','runner','state','config']};paths|={'observer.lua':obs,'runner.py':Path(__file__),'job.lua':a.out/'job.lua'}
 ident={'inputs':{k:{'sha256':sha(v),'bytes':v.stat().st_size}for k,v in paths.items()},'config':cfg,'timeout_seconds':a.timeout}
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(a.out/'home'),RS1_SONG30_RESET_LOAD_JOB=str(a.out/'job.lua'))
 q=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(a.out/'observer.lua'),str(a.timeout)],env=env,capture_output=True,text=True,timeout=a.timeout+20)
 log=q.stdout+q.stderr;(a.out/'runner.log').write_text(log);ident.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'),artifacts={x.name:sha(x)for x in a.out.iterdir()if x.is_file()})
 (a.out/'identity.json').write_text(json.dumps(ident,indent=2)+'\n');print(a.out.name,q.returncode,ident['diagnostic_count'],flush=True)
 if q.returncode or any(x in log for x in ['stack traceback','LuaException','Script failed','assertion failed']):raise ValueError(log[-2000:])
if __name__=='__main__':main()
