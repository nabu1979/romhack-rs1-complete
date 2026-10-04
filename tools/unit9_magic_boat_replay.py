#!/usr/bin/env python3
"""Bounded native A tests from declared historical landed-state lineage."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,os,subprocess
from unit9_magic_boat_fixture import build
from unit9_magic_connection_fixture import build as predecessor
from unit9_sheryl_reward_connection_replay import lua

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    for n in ['poc','wsc','state','core','runner','work']:ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');ap.add_argument('--resume',action='store_true');a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).parent
    rom,m=build(a.poc.read_bytes(),a.wsc.read_bytes());old,_=predecessor(a.poc.read_bytes(),a.wsc.read_bytes())
    if not (a.verify_only or a.resume):
        a.work.mkdir(parents=True,exist_ok=False);(a.work/'target.sfc').write_bytes(rom);(a.work/'predecessor.sfc').write_bytes(old)
    else:assert (a.work/'target.sfc').read_bytes()==rom and (a.work/'predecessor.sfc').read_bytes()==old
    base=dict(state=str(a.state.resolve()),frames=450,inputs=[[20,36,'left'],[60,62,'a']],inventory=[255,255]*62,dialogue=True,stop_return=True,stage=2)
    cases=[]
    def add(n,kind,change=None,control=False):cases.append(dict(name=n,kind=kind,cfg=base|dict(change or {}),control=control))
    add('return9','return',dict(inventory=[1,1]*53+[255,255]*9))
    add('return_count0','return',dict(inventory=[1,1]*53+[2,0]*9))
    add('return_held_a','return',dict(inputs=[[20,36,'left'],[60,160,'a']]))
    add('blocked8','blocked',dict(inventory=[1,1]*54+[255,255]*8,frames=170))
    add('blocked8_walk','blocked',dict(inventory=[1,1]*54+[255,255]*8,inputs=[[20,36,'left'],[60,62,'a'],[100,108,'right']],frames=140))
    add('no_a','no_contact',dict(inputs=[[20,36,'left']],frames=170))
    add('off_front_a','no_contact',dict(inputs=[[20,28,'up'],[60,62,'a']],frames=170))
    for stage in [0,1,3,4,15]:
        for control in [False,True]:add('stage'+str(stage)+('_control'if control else''),'fallback',dict(stage=stage,frames=170),control)
    for control in [False,True]:add('othermap'+('_control'if control else''),'fallback',dict(setup=[[0x15e0,0xf5]],frames=170),control)
    # Explicit synthetic vehicle-table branch control, not world reachability.
    for control in [False,True]:add('vehicle1'+('_control'if control else''),'fallback',dict(setup=[[0x1127,0x1d],[0x1128,0x30],[0x112b,0x7f],[0x112c,0x7f],[0x1165,0x80]],frames=170),control)
    def execute(c):
        d=a.work/c['name'];rp=a.work/('predecessor.sfc'if c['control']else'target.sfc');obs=d/'observer.lua';job=d/'job.lua'
        if not a.verify_only and not (a.resume and d.exists()):
            d.mkdir();(d/'home').mkdir();obs.write_bytes((tool/'unit9_magic_boat_probe.lua').read_bytes());job.write_text('return '+lua(dict(output=str(d),**c['cfg']))+'\n')
            ident=dict(inputs={str(p):digest(p)for p in [rp,obs,job,a.state.resolve(),a.core.resolve(),a.runner.resolve()]})
            env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
            p=subprocess.run([str(a.runner.resolve()),str(rp),str(obs),'180'],env=env,capture_output=True,text=True,timeout=195)
            (d/'runner.log').write_text(p.stdout+p.stderr);ident['exit_code']=p.returncode;(d/'identity.json').write_text(json.dumps(ident,indent=2)+'\n')
        assert job.read_text()=='return '+lua(dict(output=str(d),**c['cfg']))+'\n'
        assert obs.read_bytes()==(tool/'unit9_magic_boat_probe.lua').read_bytes()
        ident=json.loads((d/'identity.json').read_text());assert ident['exit_code']==0,c['name']
        for p in [rp,obs,job,a.state.resolve(),a.core.resolve(),a.runner.resolve()]:assert digest(p)==ident['inputs'][str(p)]
        log=(d/'runner.log').read_text();assert not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed'])
        s=(d/'setup.ram').read_bytes();f=(d/'final.ram').read_bytes();t=(d/'trace.tsv').read_text();r=json.loads((d/'result.json').read_text());kind=c['kind']
        assert s[0x1099:0x109d]==f[0x1099:0x109d] and s[0x10f9]&15==f[0x10f9]&15
        if kind=='return':
            assert r['result']=='RETURN'and r['map']=='1500'and r['pos']=='424E'and r['stage']==3 and r['scope']=='0000'
            assert f[0x10f3]&8 and f[0x10fc]==0
            first=53 if c['name']!='return_held_a'else 0
            assert f[0x101d+first*2:0x101d+(first+9)*2]==bytes(sum(([sid,1]for sid in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]),[]))
            assert t.count('\tNPC_CALL\t')==1 and t.count('\tEVENT_ENTRY\t')==1 and '\tVEHICLE_ENTER\t'not in t
            assert 'depth=01'in t and 'slot=1A:AE5D-AE85'in t
            assert t.count('\tSTAGE_WRITE\t')==1
        else:
            assert s[0x101d:0x1099]==f[0x101d:0x1099]and s[0x10f9]==f[0x10f9]
            assert '\tEVENT_ENTRY\t'not in t and '\tSTAGE_WRITE\t'not in t
            if kind=='fallback':assert '\tBOAT_FALLBACK_RETURN\t'in t and '\tVEHICLE_ENTER\t'in t and f[0x10fc]==(1 if c['name'].startswith('vehicle1')else 3)
            else:assert '\tVEHICLE_ENTER\t'not in t and f[0x10fc]==0
            if c['name']=='blocked8_walk':assert r['pos']=='1F30',r
        result=dict(name=c['name'],kind=kind,status='PASS',result=r,diagnostics=log.count('Uninitialized memory read'))
        print(c['name'],'PASS',flush=True);return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:results=list(ex.map(execute,cases))
    pairs=[]
    for n in ['stage0','stage1','stage3','stage4','stage15','othermap','vehicle1']:
        x=a.work/n;y=a.work/(n+'_control');rx=(x/'fallback_return.ram').read_bytes();ry=(y/'fallback_return.ram').read_bytes()
        def line(d):return next(z for z in (d/'trace.tsv').read_text().splitlines()if '\tBOAT_FALLBACK_RETURN\t'in z)
        lx,ly=line(x),line(y)
        # Timing is unchanged within a frame; native fallback state is exact except used stack.
        assert lx==ly,(n,lx,ly)
        sp=int(lx.split('sp=')[1].split('\t')[0],16)
        dif=[i for i,(v,w)in enumerate(zip(rx,ry))if v!=w];assert all(sp-8<=i<=sp for i in dif),(n,dif)
        assert rx[sp+1:0x2000]==ry[sp+1:0x2000]
        pairs.append(dict(case=n,cpu_live_stack_equal=True,other_wram_equal=True,used_stack_difference_offsets=[f'{i:05X}'for i in dif]))
    report=dict(status='BOUNDED_PASS_NATIVE_BOAT_RETURN',fixture=m,state_sha256=digest(a.state),results=results,fallback_pairs=pairs,limits=['Source landed state descends from historical magic_v3/artificialB8=2 boat exploration','Inventory/stage/othermap/vehicle-table test conditions are explicit initial setup; native movement and A initiate contact; no event request/CPU/cursor forcing','No full accepted_field storyline, actor choreography, B8=2/3 SAVE-LOAD, or production claim'])
    if a.verify_only:assert report==json.loads((a.work/'report.json').read_text());print('VERIFY PASS')
    else:(a.work/'cases.json').write_text(json.dumps(cases,indent=2)+'\n');(a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],len(results),flush=True)
if __name__=='__main__':main()
