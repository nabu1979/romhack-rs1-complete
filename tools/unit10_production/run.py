"""One bounded forward-run. Never silently rerun or overwrite a case."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,shutil
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(str(k))+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if v is None:return 'nil'
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('name');p.add_argument('mode',choices=['load','accept','idle','decline','escape','defeat','victory','reset_pending','reset_battle','revisit'])
 for n in ['work','rom','manifest','core','runner','sram']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--frames',type=int,default=1800);p.add_argument('--seconds',type=int,default=300)
 p.add_argument('--fixture',choices=['legacy_victory','legacy_escape']);p.add_argument('--resume-case');a=p.parse_args()
 if Path(a.name).name!=a.name or a.name in ('.','..'):raise ValueError('Simple case name required')
 if not 1<=a.frames<=4000 or not 1<=a.seconds<=600:raise ValueError('Finite bounded run required')
 ROOT=a.work.resolve();CORE=a.core.resolve();RUNNER=a.runner.resolve();SRAM=a.sram.resolve();OBSERVER=HERE/'probe.lua'
 rom=a.rom.resolve();m=json.loads(a.manifest.read_text())
 assert sha(rom)==m['sha256'];assert sha(CORE)=='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7';assert sha(RUNNER)=='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96';assert sha(SRAM)=='130f59429e83052c02eb10e7f6ef0192eddce77df59f2b5807b4784c5065b1f1'
 d=ROOT/'runs'/a.name;d.mkdir(parents=True,exist_ok=False);home=d/'home';(home/'Saves').mkdir(parents=True);shutil.copyfile(SRAM,home/('Saves/'+rom.stem+'.srm'))
 labels=m['labels'];hooks={0x210000+labels['outer'][n]:t for n,t in [('conversation_return','CONVERSATION_RETURN'),('private_call','PRIVATE_CALL'),('private_return','PRIVATE_RETURN')]}
 observer=d/'observer.lua';shutil.copyfile(OBSERVER,observer)
 state=None
 if a.resume_case:
  prior=ROOT/'runs'/a.resume_case;pi=json.loads((prior/'preflight.json').read_text());pr=json.loads((prior/'runtime.json').read_text())
  assert pi['inputs']['rom']['sha256']==sha(rom) and pr['exit_code']==0
  state=prior/'final.mss';assert sha(state)==pr['files']['final.mss']
 cfg=dict(output=str(d),mode=a.mode,frames=a.frames,hooks=hooks,fixture=a.fixture,state=str(state)if state else None);job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n')
 ids={k:dict(path=str(p),sha256=sha(p))for k,p in [('rom',rom),('core',CORE),('runner',RUNNER),('sram',SRAM),('observer',observer),('job',job)]};(d/'preflight.json').write_text(json.dumps(dict(inputs=ids,cfg=cfg,cold_boot=not bool(state),state_restore=bool(state),resume_state_sha256=sha(state)if state else None,memory_injection=bool(a.fixture),fixture_recipe_source='Unit9 Sheraha music target_victory/target_escape_fast observer; exact recorded recipe'if a.fixture else None),indent=2)+'\n')
 subprocess.run(['texluac','-p',str(observer)],check=True)
 env=os.environ|dict(LD_LIBRARY_PATH=str(CORE.parent),RS1_MESEN_HOME=str(home),RS1_UNIT10_JOB=str(job))
 try:
  p=subprocess.run([str(RUNNER),str(rom),str(observer),str(a.seconds)],env=env,capture_output=True,timeout=a.seconds+15);out,err,rc,timed=p.stdout,p.stderr,p.returncode,False
 except subprocess.TimeoutExpired as e:out,err,rc,timed=e.stdout or b'',e.stderr or b'',124,True
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
 result=dict(exit_code=rc,timeout=timed,diagnostics=(out+err).count(b'Uninitialized memory read'),files={x.name:sha(x)for x in d.iterdir()if x.is_file()})
 (d/'runtime.json').write_text(json.dumps(result,indent=2)+'\n');print((d/'result.json').read_text()if(d/'result.json').exists()else 'NO_RESULT');print(json.dumps({k:result[k]for k in ['exit_code','timeout','diagnostics']}))
if __name__=='__main__':main()
