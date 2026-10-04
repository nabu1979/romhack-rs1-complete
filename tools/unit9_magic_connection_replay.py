#!/usr/bin/env python3
"""Replay bounded Magic Island decisions and direct return event; no boat-placement claim."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,os,subprocess
from unit9_magic_connection_fixture import build,STONES
from unit9_sheryl_reward_connection_replay import lua

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(free=54,zero=False):
    return sum(([x,1]for x in list(STONES)+[1]*(54-free)),[])+([2,0]if zero else[255,255])*free

def verify(d,case):
    result=json.loads((d/'result.json').read_text());a=(d/'setup.ram').read_bytes();b=(d/'final.ram').read_bytes();trace=(d/'trace.tsv').read_text()
    identity=json.loads((d/'identity.json').read_text())
    for name in ['observer.lua','job.lua']:
        expected=next(v for k,v in identity['inputs'].items()if k.endswith('/'+name))
        assert digest(d/name)==expected, name
    kind=case['kind'];scope=result['scope'];stage=result['stage'];name=case['name']
    if kind=='idle':
        assert stage==1 and scope=='5A20' and result['waits']==2
        assert a[0x101d:0x1099]==b[0x101d:0x1099]
    elif kind in ('accept','decline','fallback'):
        assert scope=='0000'and result['result']=='RETURN'
        assert ('scope=5A20'in trace)==(kind!='fallback')
        assert stage==(2 if kind=='accept'else a[0x10f9]>>4)
        if kind=='accept':
            for sid in STONES:
                assert sid not in b[0x101d:0x1099:2]
                for n in range(b[0x119d]):assert sid not in b[0x45+n*0x80:0x63+n*0x80:2]
            assert 'COMMON_15_PTR_'in trace
        else:assert a[0x101d:0x1099]==b[0x101d:0x1099]and a[0:0x400]==b[0:0x400]
    elif kind=='return':
        assert stage==3 and scope=='0000'and result['map']=='1500'and result['pos']=='424E'
        assert b[0x10f3]&8
        order=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]
        start=case.get('occupied',0);assert b[0x101d+start*2:0x101d+(start+9)*2]==bytes(sum(([x,1]for x in order),[]))
        assert 'depth=01'in trace and 'slot=1A:AE5D-AE85'in trace
        line=next(x for x in trace.splitlines()if '\tSTAGE_WRITE\t'in x)
        assert 'pos=424E' in line and 'map=1500'in line and 'B8B9=2D'in line
    elif kind=='return_blocked':
        assert stage==2 and scope=='0000'and result['map']=='F400'
        assert a[0x101d:0x1099]==b[0x101d:0x1099]
    elif kind=='return_fallback':
        assert stage==a[0x10f9]>>4 and scope=='0000'and result['map']=='1500'
        assert a[0x101d:0x1099]==b[0x101d:0x1099]
    assert a[0x1099:0x109d]==b[0x1099:0x109d], 'reserved records changed'
    assert b[0x10f9]&15==a[0x10f9]&15
    return dict(name=name,kind=kind,status='PASS',result=result,identity=json.loads((d/'identity.json').read_text()))

def main():
    ap=argparse.ArgumentParser()
    for n in ['poc','wsc','choice-state','return-state','core','runner','work']:ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');a=ap.parse_args();a.work=a.work.resolve()
    if a.verify_only:
        cases=json.loads((a.work/'cases.json').read_text());results=[verify(a.work/c['name'],c)for c in cases]
        old=json.loads((a.work/'report.json').read_text());assert results==old['results']
        rom,m=build(a.poc.read_bytes(),a.wsc.read_bytes());assert m==old['fixture']
        for c,r in zip(cases,results):
            ident=r['identity']['inputs'];state=a.return_state if c['kind'].startswith('return')else a.choice_state
            assert digest(state)==ident[c['cfg']['state']]
            for p in [a.core,a.runner]:assert digest(p)==next(v for k,v in ident.items()if k.endswith('/'+p.name))
        print('PASS',len(results));return
    a.work.mkdir(exist_ok=False,parents=True)
    rom,manifest=build(a.poc.read_bytes(),a.wsc.read_bytes());rompath=a.work/'fixture.sfc';rompath.write_bytes(rom)
    (a.work/'fixture.json').write_text(json.dumps(manifest,indent=2)+'\n')
    choice=dict(state=str(a.choice_state.resolve()),frames=500,resume_dialogue=True,initial_wait=True,dialogue=True,choices=[2,2],stage=1,inventory=inventory(),stop_return=True)
    cases=[]
    def add(name,kind,changes=None,base=choice,**extra):cases.append(dict(name=name,kind=kind,cfg=base|dict(changes or {}),**extra))
    add('accept','accept',dict(choices=[2,1]));add('decline','decline');add('free9','decline',dict(inventory=inventory(9)));add('free8','fallback',dict(inventory=inventory(8)))
    add('count0_free9','decline',dict(inventory=inventory(9,True)))
    add('idle','idle',dict(choices=[2,0],stop_choice=2))
    for stage in [0,2,3,4,15]:add('stage'+str(stage),'fallback',dict(stage=stage))
    for i,sid in enumerate(STONES):
        bag=inventory();bag[i*2:i*2+2]=[255,255];add('missing%02x'%sid,'fallback',dict(inventory=bag))
    setup=sum(([[0x45+i*2,sid],[0x46+i*2,1]]for i,sid in enumerate(STONES)),[])
    add('equipped','accept',dict(inventory=[255,255]*62,setup=setup,choices=[2,1]))
    ret=dict(state=str(a.return_state.resolve()),warp=0x72,frames=270,resume_dialogue=True,dialogue=True,stage=2)
    add('return9','return',base=ret)
    for free in [9,8]:add('return_free'+str(free),'return'if free==9 else'return_blocked',dict(inventory=[1,1]*(62-free)+[255,255]*free),base=ret,occupied=62-free)
    add('return_count0','return',dict(inventory=[1,1]*53+[2,0]*9),base=ret,occupied=53)
    for stage in [1,3]:add('return_stage'+str(stage),'return_fallback',dict(stage=stage),base=ret)
    (a.work/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')
    observer=Path(__file__).with_name('unit9_magic_island_probe.lua').resolve()
    def execute(case):
        d=a.work/case['name'];d.mkdir();(d/'home').mkdir();obs=d/'observer.lua';obs.write_bytes(observer.read_bytes());job=d/'job.lua';job.write_text('return '+lua(dict(output=str(d),**case['cfg']))+'\n')
        paths=[obs,job,rompath,Path(case['cfg']['state']),a.core.resolve(),a.runner.resolve()];identity=dict(inputs={str(p):digest(p)for p in paths})
        env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
        p=subprocess.run([str(a.runner.resolve()),str(rompath),str(obs),'180'],env=env,capture_output=True,text=True,timeout=195)
        (d/'runner.log').write_text(p.stdout+p.stderr);identity['exit_code']=p.returncode;(d/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
        assert p.returncode==0 and not any(x in p.stdout+p.stderr for x in ['LuaException','stack traceback','Script failed','assertion failed']),case['name']
        r=verify(d,case);print(case['name'],'PASS',flush=True);return r
    with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:results=list(ex.map(execute,cases))
    report=dict(status='BOUNDED_PASS',fixture=manifest,results=results,limits=['Return event is explicitly requested; ordinary boat contact is not proved.','No full WSC actor choreography, normal SAVE/LOAD, or production integration claim.'])
    (a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS',len(results))
if __name__=='__main__':main()
