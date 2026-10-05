#!/usr/bin/env python3
"""Prepare unchanged coexistence ROM for one active-controller reset/load probe."""
import argparse,hashlib,json,re,shutil,subprocess
from pathlib import Path
PINS={'rom':'2096b6b17a66c508ab5f309811c22620d76ab3a1a39634990dba59f54272a802','state':'8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4','sram':'130f59429e83052c02eb10e7f6ef0192eddce77df59f2b5807b4784c5065b1f1','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','capture':'450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def config(source,output,state,sram,capture):
 normalized=source
 for key in ['output','state','capture_helper']:normalized=re.sub(r'\["'+key+r'"\]="[^"\\]*"','["'+key+'"]="<PATH>"',normalized)
 if hashlib.sha256(normalized.encode()).hexdigest()!='79e208d989697111f8982a827c634b07528f5d80c46c4950135de97b512ebf5d':raise ValueError('Established acceptance config identity')
 s=source
 for key,value in [('output',output),('state',state),('capture_helper',capture)]:
  s,n=re.subn(r'\["'+key+r'"\]="[^"\\]*"',lambda m:'['+json.dumps(key)+']='+json.dumps(str(value)),s)
  if n!=1:raise ValueError('Config key '+key)
 return s.rstrip().removesuffix('}')+', ["sram"]='+json.dumps(str(sram))+'}\n'
def main():
 p=argparse.ArgumentParser()
 for k in [*PINS,'acceptance-job','work']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();paths={k:getattr(a,k).resolve()for k in PINS}
 for k,v in paths.items():
  if sha(v)!=PINS[k]:raise ValueError(k+' identity')
 d=a.work.resolve();d.mkdir(exist_ok=False);(d/'home').mkdir()
 for k,n in [('rom','probe.sfc'),('capture','capture.lua')]:shutil.copy2(paths[k],d/n)
 shutil.copy2(Path(__file__).with_name('observer.lua'),d/'observer.lua')
 (d/'job.lua').write_text(config(a.acceptance_job.read_text(),d,paths['state'],paths['sram'],d/'capture.lua'))
 for n in ['observer.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
 paths|={'rom':d/'probe.sfc',**{n:d/n for n in ['observer.lua','capture.lua','job.lua']}}
 ids={'inputs':{k:{'path':str(v),'sha256':sha(v),'bytes':v.stat().st_size}for k,v in paths.items()},'caps':{'approach_frames':1200,'reset_load_frames':750,'total_frames':1950,'runner_seconds':600,'process_seconds':620}}
 (d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');print('preflight pins and Lua parse PASS')
if __name__=='__main__':main()
