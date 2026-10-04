#!/usr/bin/env python3
"""Hash-pinned, local-only scoped FF11 guard diagnostic reproduction."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
PINS={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'37ce7f939c0bd27bdeb0b23bcf233728a83e424528e33fe43aab3de00ba3040f','base_observer':'1a5026ae04c841eca4dcdd6aa2cbb45cce342d174d75b9f0f48422ac8fb5f503'}
ROMS={'target':'737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248','predecessor':'8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x) for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['rom','core','runner','state','base-observer','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--variant',choices=ROMS,required=True);a=p.parse_args()
 for k,h in PINS.items():
  if sha(getattr(a,k))!=h:raise ValueError(k+' identity')
 if sha(a.rom)!=ROMS[a.variant]:raise ValueError('ROM identity')
 a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False);(a.out/'home').mkdir()
 obs=Path(__file__).with_name('unit9_guard_diagnostic_probe.lua');(a.out/'observer.lua').write_bytes(obs.read_bytes())
 cfg={'mode':'guard','frames':4,'guard_at_stub':[[0x1ff11,5]],'stop_native':True,'output':str(a.out),'state':str(a.state.resolve()),'base_observer':str(a.base_observer.resolve())}
 if a.variant=='target':cfg['wrapper']=0x248004
 (a.out/'job.lua').write_text('return '+lua(cfg)+'\n')
 paths={k:getattr(a,k) for k in ['rom','core','runner','state','base_observer']};paths|={'observer.lua':obs,'runner.py':Path(__file__),'job.lua':a.out/'job.lua'}
 ident={'variant':a.variant,'inputs':{k:{'sha256':sha(v),'bytes':v.stat().st_size}for k,v in paths.items()},'config':cfg,'timeout_seconds':30}
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(a.out/'home'),RS1_SHERAHA_MUSIC_JOB=str(a.out/'job.lua'))
 q=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(a.out/'observer.lua'),'30'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=50)
 log=q.stdout;(a.out/'runner.log').write_text(log);ident.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'),artifacts={x.name:sha(x)for x in a.out.iterdir()if x.is_file()})
 (a.out/'identity.json').write_text(json.dumps(ident,indent=2)+'\n');print(a.out.name,q.returncode,ident['diagnostic_count'],flush=True)
 if q.returncode or any(x in log for x in ['stack traceback','LuaException','Script failed','assertion failed']):raise ValueError(log[-2000:])
if __name__=='__main__':main()
