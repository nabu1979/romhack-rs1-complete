#!/usr/bin/env python3
"""Recreate the declared historical landed input using only native inputs."""
from pathlib import Path
import argparse,json,hashlib,os,subprocess
from unit9_sheryl_reward_connection_replay import lua
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    for n in ['rom','state','core','runner','work']:ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();a.work=a.work.resolve();a.work.mkdir(parents=True,exist_ok=False)
    assert digest(a.rom)=='9a925d53b53a8be9a6cab84e6e6a4a5f40561e9944c10bf0c9db264c9392b20e'
    assert digest(a.state)=='00bad1eb314e9119719b7d88a9d2fe2b55824d177477df192191dbdd3e08fd45'
    specs=[('left_scout',130,[[20,100,'left']],[60,100],'2645'),('west_coast',320,[[20,100,'left'],[120,280,'up']],[100,200,280],'1C31'),('green_side_land',100,[[20,60,'right']],[50,80],'1D31'),('green_side_a',100,[[20,22,'a'],[50,66,'right']],[40,80],'1D31'),('clear_green_land',110,[[20,28,'up'],[40,48,'right'],[60,62,'a'],[80,88,'right']],[35,55,75,100],'1F30')]
    state=a.state.resolve();results=[]
    for name,frames,inputs,shots,pos in specs:
        d=a.work/name;d.mkdir();(d/'home').mkdir();obs=d/'observer.lua';obs.write_bytes(Path(__file__).with_name('unit9_magic_island_probe.lua').read_bytes());job=d/'job.lua';job.write_text('return '+lua(dict(output=str(d),state=str(state),frames=frames,inputs=inputs,shots=shots,event_snap=True))+'\n')
        ident=dict(inputs={str(p):digest(p)for p in [obs,job,state,a.rom.resolve(),a.core.resolve(),a.runner.resolve()]})
        env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
        p=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(obs),'90'],env=env,capture_output=True,text=True,timeout=100)
        (d/'runner.log').write_text(p.stdout+p.stderr);ident['exit_code']=p.returncode;(d/'identity.json').write_text(json.dumps(ident,indent=2)+'\n')
        assert p.returncode==0 and not any(e in p.stdout+p.stderr for e in ['LuaException','stack traceback','Script failed','assertion failed'])
        r=json.loads((d/'result.json').read_text());assert r['pos']==pos and r['map']=='F490'and r['stage']==2
        results.append(r);state=d/'final.mss';print(name,'PASS',flush=True)
    f=(state.with_suffix('.ram')).read_bytes();assert f[0x10fc]==0
    assert digest(state)=='7164eedc8f7280707d232022a2bcd4e0f56a03132ed60cb6a0e32a9b4db889c5'
    report=dict(status='BOUNDED_LANDING_REPRODUCTION',results=results,landed_state_sha256=digest(state),landed_ram_sha256=digest(state.with_suffix('.ram')),limits=['Historical magic_v3 with pre-existing artificialB8=2 setup; not accepted story progression','Blocked shore/torch segments are retained only to reproduce the exact tested input identity'])
    (a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
