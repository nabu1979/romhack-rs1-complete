#!/usr/bin/env python3
"""Reproduce bounded native-input Sheryl choices plus original delegation."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess
from unit9_sheryl_choice_fixture import build, sha, POC_SHA, WSC_SHA

STATE='d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839'
CORE='15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57'
def digest(p): return sha(p.read_bytes())
def lua(v):
    if isinstance(v,str): return json.dumps(v)
    if isinstance(v,bool): return 'true' if v else 'false'
    if isinstance(v,dict): return '{'+','.join(k+'='+lua(x) for k,x in v.items())+'}'
    return str(v)
def rows(p):
    result=[]
    for line in p.read_text().splitlines():
        c=line.split('\t');result.append({'frame':int(c[0]),'tag':c[1],**dict(x.split('=',1) for x in c[2:])})
    return result

def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','wsc','state','core','runner','work'): ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true',help='Verify a completed recorded run without re-executing it')
    a=ap.parse_args(); a.work=a.work.resolve()
    assert a.work.is_dir() if a.verify_only else not a.work.exists(),'Use a fresh --work directory (or --verify-only)'
    ids={k:digest(getattr(a,k)) for k in ('poc','wsc','state','core','runner')}
    assert ids['poc']==POC_SHA and ids['wsc']==WSC_SHA and ids['state']==STATE and ids['core']==CORE
    tool=Path(__file__).resolve().parent
    if not a.verify_only: a.work.mkdir(parents=True)
    src=a.poc.read_bytes(); wsc=a.wsc.read_bytes()
    rom,m=build(src,wsc); rom2,m2=build(src,wsc);assert rom==rom2 and m==m2
    fixture=a.work/'choice.sfc'
    if a.verify_only:
        assert fixture.read_bytes()==rom and json.loads((a.work/'build.json').read_text())==m
    else:
        fixture.write_bytes(rom);(a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n')
    def run(name,rom,observer,cfg,var):
        d=a.work/name;cfg={'output':str(d),**cfg}
        if a.verify_only:
            assert d.is_dir() and (d/'job.lua').read_text()=='return '+lua(cfg)+'\n',name
            e=json.loads((d/'execution.json').read_text())
            assert e['exit_code']==0 and e['observer_sha256']==digest(tool/observer)
            assert e['runner_sha256']==ids['runner'] and e['core_sha256']==ids['core']
            assert e['rom_sha256']==digest(rom) and e['state_sha256']==digest(Path(cfg['state']))
            log=(d/'runner.log').read_text()
            assert not any(s in log for s in ('stack traceback','must be called','LuaException','Script failed')),(name,log[-1000:])
            return d
        d.mkdir()
        job=d/'job.lua'; job.write_text('return '+lua(cfg)+'\n')
        home=d/'home';home.mkdir()
        env=os.environ|{'LD_LIBRARY_PATH':str(a.core.resolve().parent),'RS1_MESEN_HOME':str(home),var:str(job)}
        p=subprocess.run([str(a.runner.resolve()),str(rom.resolve()),str(tool/observer),'45'],env=env,capture_output=True,text=True,timeout=55)
        log=p.stdout+p.stderr;(d/'runner.log').write_text(log)
        (d/'execution.json').write_text(json.dumps({'exit_code':p.returncode,'observer_sha256':digest(tool/observer),
            'runner_sha256':ids['runner'],'core_sha256':ids['core'],'rom_sha256':digest(rom),
            'state_sha256':digest(Path(cfg['state']))},indent=2)+'\n')
        assert p.returncode==0,(name,p.returncode)
        assert not any(s in log for s in ('stack traceback','must be called','LuaException','Script failed')),(name,log[-1000:])
        return d
    prepare=run('prepare',fixture,'unit9_sheryl_choice_probe.lua',{'state':str(a.state.resolve()),'mode':'prepare'},'RS1_UNIT9_CHOICE_JOB')
    assert json.loads((prepare/'result.json').read_text())['result']=='FIELD_READY'
    state=prepare/'final.mss'; results={}
    for mode in ('accept','decline','down_up','idle'):
        d=run(mode,fixture,'unit9_sheryl_choice_probe.lua',{'state':str(state),'mode':mode},'RS1_UNIT9_CHOICE_JOB')
        rs=rows(d/'trace.tsv');r=json.loads((d/'result.json').read_text())
        assert r['input_count']>0 and any(x['tag']=='NPC_WRAPPER' for x in rs)
        assert any(x['tag']=='CHOICE_ROOT' for x in rs)
        wait=next(x for x in rs if x['tag']=='CHOICE_WAIT');assert wait['count']=='02'
        branches=[x for x in rs if x['tag']=='CHOICE_BRANCH']
        restored=(d/'restored.ram').read_bytes(); final=(d/'final.ram').read_bytes()
        assert final[0x10F9]==restored[0x10F9]==0
        assert final[0x101D:0x1099]==restored[0x101D:0x1099]
        if mode in ('accept','down_up'):
            assert r['result']=='ACCEPT_BATTLE_START' and r['battles']==1 and len(branches)==1
            assert branches[0]['choice']=='00' and r['scope']=='5A04'
            assert any(x['tag']=='ACCEPT_TARGET' and x['depth']=='00' for x in rs)
            assert any(x['tag']=='ORIGINAL_RESOLVER' and x['x']=='0800' and x['depth']=='01' for x in rs)
            assert final[0x1FF04:0x1FF07]==bytes.fromhex('A5 01 09')
        elif mode=='decline':
            assert r['result']=='DECLINE_FIELD_RETURN' and r['battles']==0 and len(branches)==1
            assert branches[0]['choice']=='01' and r['scope']=='0000' and r['depth']==0 and r['mode']==0
            assert not any(x['tag']=='ACCEPT_TARGET' for x in rs)
            assert not any(x['slot'].startswith('22:B1') for x in rs if x['tag']=='RESOLVER' and x['frame']>=wait['frame'])
            assert restored[0x15F2]&1 and final[0x15F2]==restored[0x15F2]
            assert final[0x1FF00:0x1FF12]==bytes(18)
        else:
            assert r['result']=='IDLE_WAIT' and r['battles']==0 and not branches
            assert r['scope']=='5A01'
        results[mode]={'runtime':r,'choice_wait_frame':wait['frame'],'branch_frame':branches[0]['frame'] if branches else None,'selected':branches[0]['choice'] if branches else None}
        print(mode,r['result'],flush=True)
    source=int(m['jump_source'].split(':')[1],16)
    controls={
        'scope_inactive':dict(scope=0,stage=1,depth=0,source=source,bank=0x22,a=4),
        'wrong_stage':dict(scope=0x5a,stage=4,depth=0,source=source,bank=0x22,a=4),
        'wrong_depth':dict(scope=0x5a,stage=1,depth=1,source=source,bank=0x22,a=4),
        'wrong_source':dict(scope=0x5a,stage=1,depth=0,source=source+1,bank=0x22,a=4),
        'wrong_bank':dict(scope=0x5a,stage=1,depth=0,source=source,bank=0x1a,a=4),
        'original_low':dict(scope=0x5a,stage=1,depth=0,source=0xba00,bank=0x22,a=0),
    }
    guard_results={}
    for name,cfg in controls.items():
        ds=[]
        for variant,rp in [('base',a.poc),('patched',fixture)]:
            ds.append(run('guard_'+name+'_'+variant,rp,'unit9_sheryl_choice_guards_probe.lua',{'state':str(a.state.resolve()),**cfg},'RS1_UNIT9_GUARD_JOB'))
        assert (ds[0]/'trace.tsv').read_bytes()==(ds[1]/'trace.tsv').read_bytes(),name
        rb=[(d/'final.ram').read_bytes() for d in ds]
        differences=[i for i,(x,y) in enumerate(zip(*rb)) if x!=y]
        assert set(differences)<=set(range(0x1eec,0x1ef1)),(name,differences)
        # SP=1EF0: helper pushes/pops and bounded NMI stack residue are below
        # the live stack. Record exact differences instead of claiming full equality.
        assert rb[0][0x1ef1:0x2000]==rb[1][0x1ef1:0x2000]
        nmis=[(d/'nmi.tsv').read_text().splitlines() for d in ds]
        assert all(len(n)==1 and 'sp=1EEC' in n[0] for n in nmis)
        assert 'return_stack=' in nmis[0][0] and nmis[0][0].endswith('74A100')
        assert nmis[1][0].endswith('00BC21')
        guard_results[name]={'cpu_boundary_equal':True,'live_stack_equal':True,'wram_differences':[f'{x:05X}' for x in differences],
            'base_nmi':nmis[0][0],'patched_nmi':nmis[1][0]}
    files={}
    for p in sorted(a.work.rglob('*')):
        if p.is_file() and not p.relative_to(a.work).parts[0].startswith('home') and 'home' not in p.relative_to(a.work).parts and p.suffix!='.sfc':
            files[str(p.relative_to(a.work))]={'bytes':p.stat().st_size,'sha256':digest(p)}
    report={'status':'PASS bounded Unit9 native-input Sheryl accept/decline connection',
        'base_commit':'0fe8087f201c0192bbdab558450dbdcbca0ef733','inputs':ids,'build':m,'reproducible_builds':2,
        'tool_identities':{p.name:digest(p) for p in sorted(tool.glob('unit9_sheryl_choice*')) if p.is_file()},
        'runner_source_sha256':digest(tool/'mesen_sfc_input_runner.cpp'),'prepared_state_sha256':digest(state),
        'natural_input_cases':results,'delegation_controls':guard_results,'private_files':files,
        'limitations':['Existing prepared map02 position, not natural world progression or approach route.',
            'Accept stops at original 02:8000 before battle initialization; no combat/victory/reward integration claim.',
            'The 9/23 skeleton still carries legacy FF20..FF41 mechanisms; not final Unit7/production layout.',
            'Confirmed gate/reward helpers are not wired into this choice PoC.','B-button, other maps/actors/party sizes, menu save and interruption regression are not covered.']}
    (a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],flush=True)
if __name__=='__main__': main()
