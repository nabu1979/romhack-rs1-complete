#!/usr/bin/env python3
"""Bounded native-input full-bag/revisit matrix; raw evidence stays private."""
from pathlib import Path
import argparse,json,os,subprocess
from unit9_sheryl_revisit_fixture import build
from unit9_sheryl_reward_connection_fixture import build as reward_build
from unit9_sheryl_gate_connection_replay import fixture as previous_fixture,STONES,lua,STATE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA,sha
from unit9_sheryl_choice_replay import digest,rows,CORE

BASE='1a5000bf8cf9975b92139c001e6833a31d2fce5e'
FULL=['full62','full62_missing_26','stage_1_common','stage_2_common','stage_3_common','stage_1_equipped','stage_1_mixed','stage_1_full62','stage_1_idle']+['stage_1_missing_%02X'%x for x in STONES]+['stage_4','stage_15','common_accept','common_decline','zero_count','missing_26']
def fixture(name):
    if name in ('common_accept','common_decline','zero_count','missing_26','stage_4','stage_15','full62'):
        cfg,_=previous_fixture(name);expected={'common_accept':1,'common_decline':1,'zero_count':1,'full62':3}.get(name,0)
    elif name=='full62_missing_26':
        cfg,_=previous_fixture('full62');cfg['equipment'][0:2]=[255,255];expected=0
    elif '_missing_' in name:
        sid=int(name.rsplit('_',1)[1],16);cfg,_=previous_fixture('missing_%02X'%sid);cfg['stage']=1;expected=0
    else:
        stage=int(name.split('_')[1]);kind=name.split('_')[2]
        cfg,_=previous_fixture({'common':'common_idle','equipped':'equipped','mixed':'mixed','full62':'full62','idle':'common_idle'}[kind]);cfg['stage']=stage;expected=2
        cfg['mode']='idle' if kind=='idle' else 'continue'
    if expected!=1 and not name.endswith('_idle'):cfg['mode']='continue'
    return cfg,expected

def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','wsc','state','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');ap.add_argument('--resume',action='store_true')
    ap.add_argument('--cases',help='Development subset only; cannot report full PASS')
    a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
    assert a.work.is_dir() if(a.resume or a.verify_only)else not a.work.exists()
    ids={k:digest(getattr(a,k)) for k in ('poc','wsc','state','core','runner')}
    assert ids['poc']==POC_SHA and ids['wsc']==WSC_SHA and ids['state']==STATE and ids['core']==CORE
    p=a.poc.read_bytes();w=a.wsc.read_bytes();rom,m=build(p,w);r2,m2=build(p,w);assert rom==r2 and m==m2
    base,_=reward_build(p,w)
    if not(a.resume or a.verify_only):a.work.mkdir()
    for name,data in [('revisit.sfc',rom),('control.sfc',base)]:
        path=a.work/name
        if a.resume or a.verify_only:assert path.read_bytes()==data
        else:path.write_bytes(data)
    if a.resume or a.verify_only:assert json.loads((a.work/'build.json').read_text())==m
    else:(a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n')
    def run(name,case,control=False):
        d=a.work/name;cfg,_=fixture(case)
        cfg=dict(output=str(d),state=str(a.state.resolve()),**cfg,**{k:0x210000+m['wrapper_labels'][k] for k in ('classified','native','accepted','silent')})
        job='return '+lua(cfg)+'\n';rp=a.work/('control.sfc' if control else 'revisit.sfc');obs=tool/'unit9_sheryl_revisit_probe.lua'
        expected=dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner'],core_sha256=ids['core'],rom_sha256=digest(rp),state_sha256=ids['state'])
        if a.verify_only or(a.resume and d.exists()):
            assert(d/'job.lua').read_text()==job and json.loads((d/'execution.json').read_text())==expected,name
        else:
            d.mkdir();(d/'job.lua').write_text(job);home=d/'home';home.mkdir()
            env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(home),RS1_UNIT9_REVISIT_JOB=str(d/'job.lua'))
            proc=subprocess.run([str(a.runner.resolve()),str(rp),str(obs),'45'],env=env,capture_output=True,text=True,timeout=55)
            (d/'runner.log').write_text(proc.stdout+proc.stderr);(d/'execution.json').write_text(json.dumps(expected|dict(exit_code=proc.returncode),indent=2)+'\n');assert proc.returncode==0,(name,proc.returncode)
        log=(d/'runner.log').read_text();assert not any(x in log for x in ('stack traceback','must be called','LuaException','Script failed')),(name,log[-500:])
        return d,rows(d/'trace.tsv'),json.loads((d/'result.json').read_text())
    cases=a.cases.split(',') if a.cases else FULL
    assert len(set(cases))==len(cases) and set(cases)<=set(FULL)
    outcomes={};controls={}
    for case in cases:
        d,rs,r=run(case,case);cfg,expected=fixture(case)
        # The probe's legacy `awards` field counts authorization-helper entry,
        # not successful storage. Decline calls it once and is rejected.
        assert r['classifications']==1 and r['inputs']>0
        auth=[x for x in rs if x['tag']=='AWARD_ENTRY']
        assert r['awards']==len(auth)==(1 if expected==1 and cfg['mode']=='decline' else 0)
        if auth:assert auth[0]['scope']=='5A01'
        entry=next(x for x in rs if x['tag']=='CLASSIFIER_ENTRY');ret=next(x for x in rs if x['tag']=='CLASSIFIER_RETURN');assert int(ret['a'],16)&255==expected
        assert entry['d']==ret['d'] and entry['db']==ret['db'] and entry['scratch']==ret['scratch']
        setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
        assert setup[0x101D:0x109D]==final[0x101D:0x109D]==bytes(cfg['inventory']) and setup[0x45:0x63]==final[0x45:0x63]==bytes(cfg['equipment'])
        assert setup[0x10F9]==final[0x10F9]==cfg['stage']*16+13
        if expected!=1 or cfg['mode']=='decline':assert setup[0x15F2]==final[0x15F2] and setup[0x15F2]&1
        if expected==2:
            assert r['roots']==1 and r['choices']==0 and r['battles']==0
            assert any(x['tag']=='REVISIT_ROOT' and x['scope']=='5A0A' for x in rs)
            if cfg['mode']=='idle':assert r['result']=='REVISIT_IDLE_WAIT' and r['scope']=='5A0A' and not any(x['tag']=='NPC_RETURN' for x in rs)
            else:assert r['result']=='FIELD_RETURN' and any(x['tag']=='REVISIT_WAIT_COMMAND' for x in rs)
        elif expected==3:
            assert r['result']=='FIELD_RETURN' and r['roots']==0 and r['choices']==0 and r['battles']==0
            assert any(x['tag']=='SILENT_RETURN' for x in rs) and not any(x['tag']=='NATIVE_DIALOGUE' for x in rs)
            caller=next(x for x in rs if x['tag']=='ROUTE_WRAPPER');returned=next(x for x in rs if x['tag']=='NPC_RETURN')
            assert all(caller[k]==returned[k] for k in ('a','x','y','p','d','db'))
            assert int(returned['sp'],16)==int(caller['sp'],16)+3
        elif expected==0:
            assert r['result']=='FIELD_RETURN' and r['roots']==0 and r['choices']==0 and r['battles']==0
            assert any(x['tag']=='NATIVE_DELEGATE' for x in rs) and any(x['tag']=='NATIVE_DIALOGUE' for x in rs)
        elif cfg['mode']=='accept':
            assert r['result']=='ACCEPT_BATTLE_START' and r['scope']=='5A04' and r['battles']==1 and r['choices']==1 and r['roots']==0
            assert next(x for x in rs if x['tag']=='CHOICE_BRANCH')['choice']=='00'
        elif cfg['mode']=='decline':
            assert r['result']=='FIELD_RETURN' and r['battles']==0 and r['choices']==1 and r['roots']==0
            assert next(x for x in rs if x['tag']=='CHOICE_BRANCH')['choice']=='01'
        else:assert r['result']=='CHOICE_WAIT' and r['battles']==0 and r['choices']==0 and r['scope']=='5A01'
        if r['result']=='FIELD_RETURN':
            assert r['scope']=='0000' and r['depth']==0 and r['mode']==0 and final[0x1FF00:0x1FF12]==bytes(18)
        normalized=r.copy();normalized['authorization_calls']=normalized.pop('awards')
        outcomes[case]=dict(runtime=normalized,classification=expected,successful_awards=0,inventory_equipment_progress_unchanged=True,scratch_restored=True)
        print(case,r['result'],flush=True)
        if case in ('stage_1_missing_26','stage_15','missing_26'):
            cd,crs,cr=run('control_'+case,case,True);assert cr['result']=='FIELD_RETURN' and cr['classifications']==0
            pe=next(x for x in rs if x['tag']=='NATIVE_DIALOGUE');ce=next(x for x in crs if x['tag']=='NATIVE_DIALOGUE');fields=('pc','a','x','y','p','d','db','sp')
            assert all(pe[k]==ce[k] for k in fields),(case,pe,ce)
            rr=(cd/'final.ram').read_bytes();assert final[0x101D:0x109D]==rr[0x101D:0x109D] and final[0x10F9]==rr[0x10F9]
            controls[case]=dict(original_dialogue_cpu_entry_equal=True,registers={k:pe[k] for k in fields},runtime=cr)
            print('control_'+case,'NATIVE_ABI_EQUAL',flush=True)
    files={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(a.work.rglob('*')) if p.is_file() and 'home' not in p.relative_to(a.work).parts and p.suffix!='.sfc' and p.name!='report.json'}
    report=dict(status='PASS bounded silent rejection and conditioned revisit' if cases==FULL else 'DEVELOPMENT SUBSET; not full PASS',base_commit=BASE,inputs=ids,build=m,reproducible_builds=2,cases=outcomes,controls=controls,private_files=files,tools={p.name:digest(p) for p in sorted(tool.glob('unit9_sheryl_revisit*')) if p.is_file()},
        limitations=['Prepared map02 one-member position; possession/progress seeded once, subsequent input native.','No new combat outcome, other-map/party/actor choreography, load/escape/interruption or production RAM validation.','045A is a silent cancellation event, not a missing-inventory message.','Reserved B8>=4 uses original fallback under approved Unit7 logical-state contract.'])
    (a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],flush=True)
if __name__=='__main__':main()
