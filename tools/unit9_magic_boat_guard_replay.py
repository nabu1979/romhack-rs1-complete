#!/usr/bin/env python3
"""Isolated guard controls resume an authentic native matched-contact snapshot."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,subprocess,os
from unit9_sheryl_reward_connection_replay import lua
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    for n in ['target','predecessor','state','core','runner','work']:ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');ap.add_argument('--resume',action='store_true');a=ap.parse_args();a.work=a.work.resolve()
    if not (a.verify_only or a.resume):a.work.mkdir(parents=True,exist_ok=False)
    setups={'depth':[[0x129b,1]],'scope10':[[0x1ff10,0x5a]],'scope11':[[0x1ff11,0x20]],'mode':[[0x1684,1]],'pending':[[0x18f6,0x41]],'onboard':[[0x10fc,3]]}
    def execute(arg):
        name,control=arg;d=a.work/(name+('_control'if control else''));rom=(a.predecessor if control else a.target).resolve();obs=d/'observer.lua';job=d/'job.lua'
        cfg=dict(output=str(d),state=str(a.state.resolve()),frames=10,setup=setups[name],stop_fallback=True)
        if not a.verify_only and not(a.resume and d.exists()):
            d.mkdir();(d/'home').mkdir();obs.write_bytes(Path(__file__).with_name('unit9_magic_boat_guard_probe.lua').read_bytes());job.write_text('return '+lua(cfg)+'\n')
            ident=dict(inputs={str(p):digest(p)for p in [rom,obs,job,a.state.resolve(),a.core.resolve(),a.runner.resolve()]})
            env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
            p=subprocess.run([str(a.runner.resolve()),str(rom),str(obs),'30'],env=env,capture_output=True,text=True,timeout=35)
            (d/'runner.log').write_text(p.stdout+p.stderr);ident['exit_code']=p.returncode;(d/'identity.json').write_text(json.dumps(ident,indent=2)+'\n')
        ident=json.loads((d/'identity.json').read_text());assert ident['exit_code']==0
        for path,h in ident['inputs'].items():assert digest(Path(path))==h
        assert job.read_text()=='return '+lua(cfg)+'\n'
        assert obs.read_bytes()==Path(__file__).with_name('unit9_magic_boat_guard_probe.lua').read_bytes()
        assert json.loads((d/'result.json').read_text())['result']=='FALLBACK_BOUNDARY'
        assert not any(e in (d/'runner.log').read_text()for e in ['LuaException','stack traceback','Script failed','assertion failed'])
        return d
    with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:list(ex.map(execute,[(n,c)for n in setups for c in [False,True]]))
    pairs=[]
    for n in setups:
        x=a.work/n;y=a.work/(n+'_control');rx=(x/'final.ram').read_bytes();ry=(y/'final.ram').read_bytes()
        def line(d):return next(z for z in (d/'trace.tsv').read_text().splitlines()if '\tFALLBACK_BOUNDARY\t'in z)
        lx,ly=line(x),line(y);assert lx==ly,(n,lx,ly)
        sp=int(lx.split('sp=')[1].split('\t')[0],16);diff=[i for i,(v,w)in enumerate(zip(rx,ry))if v!=w]
        assert all(sp-8<=i<=sp for i in diff),(n,diff)
        assert rx[sp+1:0x2000]==ry[sp+1:0x2000]
        pairs.append(dict(case=n,cpu_live_stack_equal=True,other_wram_equal=True,used_stack_difference_offsets=[f'{i:05X}'for i in diff],diagnostics_target=(x/'runner.log').read_text().count('Uninitialized memory read'),diagnostics_control=(y/'runner.log').read_text().count('Uninitialized memory read')))
    report=dict(status='BOUNDED_GUARD_PASS',state_sha256=digest(a.state),target_sha256=digest(a.target),predecessor_sha256=digest(a.predecessor),pairs=pairs,limits=['Authentic native matched-contact PC snapshot with explicit initial guard-byte edits, not normal-world reachability of busy states','No CPU/PC/event-outcome edits; execution ends at original fallback boundary'])
    if a.verify_only:assert report==json.loads((a.work/'report.json').read_text())
    else:(a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('GUARD PASS',len(pairs),'pairs')
if __name__=='__main__':main()
