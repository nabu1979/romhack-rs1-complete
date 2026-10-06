from pathlib import Path
import os,json,hashlib,subprocess,sys
R=Path(__file__).resolve().parent;W=R.parent;P=W/'rs1-unit10-magic-strengthened/12_recovery_port';D=R/'candidate';D.mkdir();(D/'home').mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pre=json.loads((P/'preflight.json').read_text());rt=json.loads((P/'runtime.json').read_text());state=dict(s.split('\t',1)for s in(P/'final.state.tsv').read_text().splitlines());cpu={k:int(state['cpu.'+k])for k in ['k','pc','a','x','y','ps','d','dbr','sp']}
for n in ['final.mss','final.ram','final.state.tsv']:
 if sha(P/n)!=rt['files'][n]:raise ValueError('Current producer identity')
samples=[0x1f15,0x1f16,0x1f17,0x1f18,0x18fd,0x1804,0x10010,0x10208,0x19a0,0x1686,0x16c0,0x1600,0x101d,0x101e,0x102b,0x102c]
job='return {output='+json.dumps(str(D))+',state='+json.dumps(str(P/'final.mss'))+',ram='+json.dumps(str(P/'final.ram'))+',cpu={'+','.join(k+'='+str(v)for k,v in cpu.items())+'},samples={'+','.join(map(str,samples))+'}}\n';(D/'job.lua').write_text(job)
inputs={k:v for k,v in pre['inputs'].items()if k in ['rom','core','runner']}
for k,p in [('state',P/'final.mss'),('ram',P/'final.ram'),('state_tsv',P/'final.state.tsv'),('observer',R/'observe.lua'),('job',D/'job.lua')]:inputs[k]={'path':str(p),'sha256':sha(p)}
for k,v in inputs.items():
 if sha(Path(v['path']))!=v['sha256']:raise ValueError(k)
(D/'preflight.json').write_text(json.dumps({'inputs':inputs,'frames':5,'seconds':35,'sample_offsets':samples,'purpose':'Classify selected fresh-core MSS-restored original-native reads only; not all25700 or a SAVE replay','no_game_writes':True,'no_input_pulses':True},indent=2)+'\n')
subprocess.run(['texluac','-p',str(R/'observe.lua')],check=True);(D/'launch.once').write_text('One five-frame released native continuation.\n');env=os.environ|dict(LD_LIBRARY_PATH=str(Path(inputs['core']['path']).parent),RS1_MESEN_HOME=str(D/'home'),RS1_MAGIC_JOB=str(D/'job.lua'))
try:
 q=subprocess.run([inputs['runner']['path'],inputs['rom']['path'],str(R/'observe.lua'),'35'],env=env,capture_output=True,timeout=45);out,err,code,timed=q.stdout,q.stderr,q.returncode,False
except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
(D/'stdout.log').write_bytes(out);(D/'stderr.log').write_bytes(err);report={'exit_code':code,'timeout':timed,'diagnostics':(out+err).count(b'Uninitialized memory read'),'files':{p.name:sha(p)for p in D.iterdir()if p.is_file()}};(D/'runtime.json').write_text(json.dumps(report,indent=2)+'\n');print((D/'result.json').read_text()if(D/'result.json').exists()else'NO_RESULT');print(json.dumps({k:report[k]for k in ['exit_code','timeout','diagnostics']}))
