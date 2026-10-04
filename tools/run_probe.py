#!/usr/bin/env python3
import argparse,os,json,hashlib,subprocess
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
 if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 for n in ['rom','core','runner','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--state',type=Path);p.add_argument('--songs',default='30');p.add_argument('--frames',type=int,default=700);p.add_argument('--timeout',type=int,default=180);a=p.parse_args()
 pins={'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'2c5d7a1c638786836556b25a6a46a77c9526d28fdd0817e77315fd595909b7ac'}
 for k,h in pins.items():
  f=getattr(a,k)
  if f is not None and sha(f)!=h:raise ValueError(k+' identity mismatch')
 if sha(a.rom) not in {'2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7','8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77'}:raise ValueError('ROM identity mismatch')
 songs=[int(n,16)for n in a.songs.split(',')]
 if not songs or any(n not in (0,0x15,0x23,0xd,0x30)for n in songs):raise ValueError('unsupported requested song')
 a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False);(a.out/'home').mkdir()
 obs=Path(__file__).with_name('unit9_song30_transfer_probe.lua');(a.out/'observer.lua').write_bytes(obs.read_bytes())
 cfg=dict(output=str(a.out),songs=[int(n,16)for n in a.songs.split(',')],frames=a.frames)
 if a.state:cfg['state']=str(a.state.resolve())
 (a.out/'job.lua').write_text('return '+lua(cfg)+'\n')
 paths={'rom':a.rom,'core':a.core,'runner':a.runner,'observer.lua':a.out/'observer.lua','job.lua':a.out/'job.lua','run_probe.py':Path(__file__)}
 if a.state:paths['source_state']=a.state
 ident={'inputs':{k:{'sha256':sha(v),'size':v.stat().st_size}for k,v in paths.items()},'songs':cfg['songs'],'frames_limit':a.frames,'timeout_seconds':a.timeout}
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(a.out/'home'),RS1_SONG30_JOB=str(a.out/'job.lua'))
 q=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(a.out/'observer.lua'),str(a.timeout)],env=env,capture_output=True,text=True,timeout=a.timeout+20)
 (a.out/'runner.log').write_text(q.stdout+q.stderr);ident['exit_code']=q.returncode;ident['diagnostic_count']=(q.stdout+q.stderr).count('Uninitialized memory read');ident['artifacts']={x.name:sha(x)for x in a.out.iterdir()if x.is_file()}
 (a.out/'identity.json').write_text(json.dumps(ident,indent=2)+'\n');print(a.out.name,q.returncode,ident['diagnostic_count']);assert q.returncode==0
if __name__=='__main__':main()
