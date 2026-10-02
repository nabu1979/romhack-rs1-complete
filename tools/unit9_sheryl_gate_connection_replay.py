#!/usr/bin/env python3
"""Native field-input initial eligibility and original-dialogue controls."""
from pathlib import Path
import argparse, json, os, subprocess
from unit9_sheryl_gate_connection_fixture import build, wrapper
from unit9_sheryl_choice_fixture import build as choice_build, sha, POC_SHA, WSC_SHA
from unit9_sheryl_choice_replay import digest, rows, CORE

STATE='7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37'
STONES=(0x26,0xE0,0xE1,0xE2,0xE3,0xE6,0xE9)
def lua(v):
    if isinstance(v,str):return json.dumps(v)
    if isinstance(v,list):return '{'+','.join(lua(x) for x in v)+'}'
    if isinstance(v,dict):return '{'+','.join(k+'='+lua(x) for k,x in v.items())+'}'
    return str(v)
def fixture(name):
    inventory=[255]*128;equipment=[255]*30;stage=0;mode='idle';expected=1
    def bag(ids):
        for i,s in enumerate(ids):inventory[2*i:2*i+2]=[s,1]
    def equip(ids):
        for i,s in enumerate(ids):equipment[2*i:2*i+2]=[s,1]
    if name.startswith('common_'):
        bag(STONES);mode=name.split('_')[1]
    elif name=='equipped':equip(STONES)
    elif name=='mixed':bag(STONES[:3]);equip(STONES[3:])
    elif name.startswith('missing_'):
        bag([s for s in STONES if s!=int(name.split('_')[1],16)]);expected=0
    elif name in ('full62','zero_count'):
        inventory[:124]=[0x40,1]*62;equip(STONES)
        if name=='zero_count':inventory[1]=0
        else:expected=0
    elif name.startswith('stage_'):
        stage=int(name.split('_')[1]);bag(STONES);expected=2
    else:raise ValueError(name)
    return dict(inventory=inventory,equipment=equipment,stage=stage,mode=mode),expected

def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','wsc','state','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true')
    ap.add_argument('--resume',action='store_true',help='Reuse completed cases only after identity and result checks')
    ap.add_argument('--cases',help='Development subset, comma separated; never reported as full PASS')
    a=ap.parse_args();a.work=a.work.resolve()
    assert a.work.is_dir() if (a.verify_only or a.resume) else not a.work.exists()
    ids={k:digest(getattr(a,k)) for k in ('poc','wsc','state','core','runner')}
    assert ids['poc']==POC_SHA and ids['wsc']==WSC_SHA and ids['state']==STATE and ids['core']==CORE
    tool=Path(__file__).resolve().parent
    if not (a.verify_only or a.resume):a.work.mkdir(parents=True)
    p=a.poc.read_bytes();w=a.wsc.read_bytes();rom,m=build(p,w);rom2,m2=build(p,w)
    assert rom==rom2 and m==m2
    base,_=choice_build(p,w);control=bytearray(base)
    assert control[0xC0D6:0xC0DA]==bytes.fromhex('2200B021')
    control[0xC0D6:0xC0DA]=bytes.fromhex('220C9800')
    control[0x7FDC:0x7FE0]=bytes(4);cs=(sum(control)+510)&65535
    control[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    for name,data in [('gate.sfc',rom),('control.sfc',control)]:
        f=a.work/name
        if a.verify_only or a.resume:assert f.read_bytes()==data
        else:f.write_bytes(data)
    if a.verify_only or a.resume:assert json.loads((a.work/'build.json').read_text())==m
    else:(a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n')
    wrapped,_=wrapper(True)
    gate_return=0x21B000+wrapped.index(bytes.fromhex('2200BE21'))+4
    delegate=0x210000+m['wrapper_labels']['native']
    full=['common_accept','common_decline','equipped','mixed','zero_count']+['missing_%02X'%s for s in STONES]+['full62','stage_1','stage_2','stage_3','stage_15']
    cases=a.cases.split(',') if a.cases else full
    assert len(set(cases))==len(cases) and set(cases)<=set(full)
    def run(name,case,control=False):
        cfg,_=fixture(case);d=a.work/name
        cfg=dict(output=str(d),state=str(a.state.resolve()),gate_return=gate_return,native_delegate=delegate,**cfg)
        rp=a.work/('control.sfc' if control else 'gate.sfc');obs=tool/'unit9_sheryl_gate_connection_probe.lua'
        job='return '+lua(cfg)+'\n'
        if a.verify_only or (a.resume and d.exists()):
            assert (d/'job.lua').read_text()==job
            e=json.loads((d/'execution.json').read_text())
            assert e==dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner'],core_sha256=ids['core'],rom_sha256=digest(rp),state_sha256=ids['state'])
        else:
            d.mkdir();(d/'job.lua').write_text(job);home=d/'home';home.mkdir()
            env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(home),RS1_UNIT9_GATE_CONNECTION_JOB=str(d/'job.lua'))
            proc=subprocess.run([str(a.runner.resolve()),str(rp),str(obs),'45'],env=env,capture_output=True,text=True,timeout=55)
            (d/'runner.log').write_text(proc.stdout+proc.stderr)
            (d/'execution.json').write_text(json.dumps(dict(exit_code=proc.returncode,observer_sha256=digest(obs),runner_sha256=ids['runner'],core_sha256=ids['core'],rom_sha256=digest(rp),state_sha256=ids['state']),indent=2)+'\n')
            assert proc.returncode==0,(name,proc.returncode)
        log=(d/'runner.log').read_text()
        assert not any(s in log for s in ('stack traceback','must be called','LuaException','Script failed')),(name,log[-1000:])
        return d
    results={};controls={}
    for case in cases:
        d=run(case,case);rs=rows(d/'trace.tsv');r=json.loads((d/'result.json').read_text())
        cfg,expected=fixture(case)
        assert r['gates']==1 and r['inputs']>0
        entry=next(x for x in rs if x['tag']=='GATE_ENTRY');ret=next(x for x in rs if x['tag']=='GATE_RETURN')
        assert int(ret['a'],16)&255==expected,(case,ret)
        assert ret['d']==entry['d'] and ret['db']==entry['db'] and ret['scratch']==entry['scratch']
        setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
        assert setup[0x10F9]==final[0x10F9]==cfg['stage']*16+13
        assert setup[0x101D:0x109D]==final[0x101D:0x109D]==bytes(cfg['inventory'])
        assert setup[0x45:0x63]==final[0x45:0x63]==bytes(cfg['equipment'])
        ge=(d/'gate_entry.ram').read_bytes();gr=(d/'gate_return.ram').read_bytes()
        dp=int(entry['d'],16);assert ge[dp+0x2A:dp+0x2C]==gr[dp+0x2A:dp+0x2C]
        branches=[x for x in rs if x['tag']=='CHOICE_BRANCH'];wait=[x for x in rs if x['tag']=='CHOICE_WAIT' and x['pc']=='00:BADA']
        if expected==1:
            assert len(wait)==1 and wait[0]['count']=='02'
            assert not any(x['tag']=='NATIVE_DELEGATE' for x in rs)
            if cfg['mode']=='accept':
                assert r['result']=='ACCEPT_BATTLE_START' and r['battles']==1 and r['choices']==1
                assert branches[0]['choice']=='00' and r['scope']=='5A04'
                assert final[0x1FF04:0x1FF07]==bytes.fromhex('A50109')
            elif cfg['mode']=='decline':
                assert r['result']=='DECLINE_FIELD_RETURN' and r['battles']==0 and branches[0]['choice']=='01'
                assert r['scope']=='0000' and r['depth']==0 and r['mode']==0
                assert final[0x1FF00:0x1FF12]==bytes(18)
                assert setup[0x15F2]&1 and final[0x15F2]==setup[0x15F2]
            else:assert r['result']=='CHOICE_WAIT' and r['scope']=='5A01' and not branches and r['battles']==0
        else:
            assert r['result']=='ORIGINAL_FIELD_RETURN' and r['scope']=='0000' and r['battles']==0 and not branches and not wait
            assert r['depth']==0 and r['mode']==0 and final[0x1FF00:0x1FF12]==bytes(18)
            assert any(x['tag']=='NATIVE_DELEGATE' for x in rs)
            assert not any(x['slot'].startswith('22:BA') for x in rs)
        results[case]=dict(runtime=r,gate_result=expected,scratch_restored=True,inventory_and_progress_unchanged=True,entry_frame=entry['frame'],return_frame=ret['frame'],choice_frame=wait[0]['frame'] if wait else None)
        print(case,r['result'],flush=True)
        if case in ('missing_26','full62','stage_1'):
            c=run('control_'+case,case,True);crs=rows(c/'trace.tsv');cr=json.loads((c/'result.json').read_text())
            assert cr['result']=='ORIGINAL_FIELD_RETURN' and cr['gates']==0 and cr['battles']==0
            fields=('pc','a','x','y','p','d','db','sp')
            pe=next(x for x in rs if x['tag']=='NATIVE_DIALOGUE');ce=next(x for x in crs if x['tag']=='NATIVE_DIALOGUE')
            assert all(pe[k]==ce[k] for k in fields),(case,pe,ce)
            pr=(d/'final.ram').read_bytes();rr=(c/'final.ram').read_bytes()
            assert pr[0x101D:0x109D]==rr[0x101D:0x109D] and pr[0x10F9]==rr[0x10F9]
            controls[case]=dict(native_cpu_entry_equal=True,registers={k:pe[k] for k in fields},control_runtime=cr)
            print('control_'+case,'NATIVE_ABI_EQUAL',flush=True)
    files={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(a.work.rglob('*')) if p.is_file() and 'home' not in p.relative_to(a.work).parts and p.suffix!='.sfc' and p.name!='report.json'}
    report=dict(status='PASS bounded initial gate connection' if cases==full else 'DEVELOPMENT SUBSET; not full PASS',base_commit='b121dca1d7ac0f5e8bb673ff304c4e7201e25c01',executed_utc_date='2026-10-02',inputs=ids,build=m,reproducible_builds=2,cases=results,controls=controls,private_files=files,
        tools={p.name:digest(p) for p in sorted(tool.glob('unit9_sheryl_gate_connection*')) if p.is_file()},gate_component_sha256=digest(tool/'unit9_sheryl_gate_reward_fixture.py'),
        limitations=['One-member prepared map02 field position; initial possession/progress are synthetic fixtures, all subsequent movement/dialogue/choice uses native input.',
        'Denied/completed routes use original SFC dialogue. Official full-bag failure and revisit text are not connected; return2 is not permission for official revisit text, which also requires seven stones.',
        'Accept stops at 02:8000 before battle initialization. Victory/defeat/reward integration remains unverified.',
        'Historical skeleton retains FF20..FF41; no production-layout or full interruption/regression claim.',
        'No new other-map/NPC, party-size, world approach, menu-save or reserved-stage consumer validation.'])
    (a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],flush=True)
if __name__=='__main__':main()
