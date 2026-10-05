import argparse,hashlib,json,os,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();d=a.work;i=json.loads((d/'identity.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for k,v in i['inputs'].items():
 if sha(Path(v['path']))!=v['sha256']:raise ValueError(k+' identity')
for n in ['observer.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
try:
 q=subprocess.run([i['inputs']['runner']['path'],str(d/'probe.sfc'),str(d/'observer.lua'),'600'],env=os.environ|dict(LD_LIBRARY_PATH=str(Path(i['inputs']['core']['path']).parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua')),capture_output=True,text=True,timeout=620);out,err=q.stdout,q.stderr;i['exit_code']=q.returncode
except subprocess.TimeoutExpired as e:
 def text(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or '')
 out,err=text(e.stdout),text(e.stderr);i.update(exit_code=124,timeout=True)
(d/'runner.stdout.log').write_text(out);(d/'runner.stderr.log').write_text(err);(d/'runner.log').write_text(out+err)
i['diagnostic_count']=(out+err).count('Uninitialized memory read');i['artifacts']={f.name:sha(f)for f in d.iterdir()if f.is_file()and f.name!='identity.json'};(d/'identity.json').write_text(json.dumps(i,indent=2)+'\n');print(json.dumps({k:i[k]for k in ['exit_code','diagnostic_count']}));print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT')
if i['exit_code'] or not(d/'result.json').exists() or 'FAIL'in(d/'result.json').read_text():raise SystemExit(1)
