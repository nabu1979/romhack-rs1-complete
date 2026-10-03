#!/usr/bin/env python3
"""Native victory/defeat plus isolated award authorization controls."""
from pathlib import Path
import argparse,json,os,subprocess
from unit9_sheryl_reward_connection_fixture import build,sha
from unit9_sheryl_choice_replay import rows,digest,CORE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA

ACCEPTED='d6d3ba0ef0ba5a2b71b73b5ae0a7b4e7effd7dcf4fb3f47dd97f15943ac844da'
FIELD='7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37'
EQUIPMENT=list(bytes.fromhex('FFFF 8101 FFFF FFFF FFFF FFFF FFFF 040F 0800 FFFF FFFF FFFF FFFF FFFF FFFF'))
def lua(v):
    if isinstance(v,str):return json.dumps(v)
    if isinstance(v,bool):return 'true' if v else 'false'
    if isinstance(v,list):return '{'+','.join(lua(x) for x in v)+'}'
    if isinstance(v,dict):return '{'+','.join(k+'='+lua(x) for k,x in v.items())+'}'
    return str(v)

def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','wsc','accepted','field','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
    ap.add_argument('--stop-after-prepare',action='store_true')
    a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
    assert a.work.is_dir() if (a.resume or a.verify_only) else not a.work.exists()
    ids={k:digest(getattr(a,k)) for k in ('poc','wsc','accepted','field','core','runner')}
    assert ids['poc']==POC_SHA and ids['wsc']==WSC_SHA and ids['accepted']==ACCEPTED and ids['field']==FIELD and ids['core']==CORE
    rom,m=build(a.poc.read_bytes(),a.wsc.read_bytes());r2,m2=build(a.poc.read_bytes(),a.wsc.read_bytes());assert rom==r2 and m==m2
    if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
    rp=a.work/'reward.sfc'
    if a.resume or a.verify_only:
        assert rp.read_bytes()==rom and json.loads((a.work/'build.json').read_text())==m
    else:
        rp.write_bytes(rom);(a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n')
    armreturn=0x210000+0xB600+rom[0x10B600:0x10B640].index(bytes.fromhex('2200C021'))+4
    def run(name,cfg,observer='unit9_sheryl_reward_connection_probe.lua',var='RS1_UNIT9_REWARD_JOB'):
        d=a.work/name;cfg=dict(output=str(d),arm_return=armreturn,**cfg)
        job='return '+lua(cfg)+'\n';obs=tool/observer
        expected=dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner'],core_sha256=ids['core'],rom_sha256=sha(rom),state_sha256=digest(Path(cfg['state'])))
        if a.verify_only or(a.resume and d.exists()):
            assert (d/'job.lua').read_text()==job and json.loads((d/'execution.json').read_text())==expected,name
        else:
            d.mkdir();(d/'job.lua').write_text(job);home=d/'home';home.mkdir()
            env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(home),**{var:str(d/'job.lua')})
            p=subprocess.run([str(a.runner.resolve()),str(rp),str(obs),'45'],env=env,capture_output=True,text=True,timeout=55)
            (d/'runner.log').write_text(p.stdout+p.stderr);(d/'execution.json').write_text(json.dumps(expected|dict(exit_code=p.returncode),indent=2)+'\n')
            assert p.returncode==0,(name,p.returncode)
        log=(d/'runner.log').read_text()
        assert not any(s in log for s in ('stack traceback','must be called','LuaException','Script failed')),(name,log[-1000:])
        return d,rows(d/'trace.tsv'),json.loads((d/'result.json').read_text())
    d,rs,r=run('prepare',dict(state=str(a.accepted.resolve()),mode='prepare',frames=180,equipment=EQUIPMENT))
    assert r['result']=='PREPARED_BATTLE' and r['scope']=='5A05'
    assert any(x['tag'] in ('NATIVE_INIT','RESTORED_SETUP') and x['pc']=='02:8000' and x['scope']=='5A04' and x['result']=='0000' for x in rs)
    assert any(x['tag']=='ARM_RETURN' and x['scope']=='5A05' for x in rs)
    pr=(d/'final.ram').read_bytes();assert int.from_bytes(pr[0x17010:0x17012],'little')==40000 and pr[0x15F2]&1==0
    print('prepare','NATIVE_INITIALIZATION_AND_ARM_PASS',flush=True)
    if a.stop_after_prepare:print('DEVELOPMENT PREPARE ONLY; not full PASS');return
    battle_state=d/'final.mss';outcomes={};endpoints={};allrows={}
    for mode in ('victory','defeat'):
        source=battle_state;sequence=[];seen=[]
        for part in range(4):
            d,rs,r=run(mode+'_'+str(part),dict(state=str(source),mode=mode,setup=part==0,input_offset=part*360,frames=360))
            sequence.append(dict(name=d.name,result=r));seen.extend(rs);source=d/'final.mss'
            print(d.name,r['result'],flush=True)
            if r['result'] in ('FIELD_RETURN','DEFEAT_AFTER_CLEANUP') or (mode=='defeat' and any(x['tag']=='ORIGINAL_INIT' for x in rs) and r['scope']=='0000' and r['flagbyte']==0):break
        if mode=='victory':
            assert sequence[-1]['result']['result']=='FIELD_RETURN','Victory did not finish within bounded segments'
            ae=next(x for x in seen if x['tag']=='AWARD_ENTRY');ar=next(x for x in seen if x['tag']=='AWARD_RETURN')
            assert ae['scope']=='5A06' and int(ae['result'],16)&1 and ae['B8B9']=='0D'
            assert ar['scope']=='5A08' and ar['B8B9']=='1D' and int(ar['a'],16)&255==1
            assert sum(x['tag']=='AWARD_ENTRY' for x in seen)==1
            assert any(x['tag']=='CHANGE' and x['enemy']=='0' for x in seen)
            assert any(x['tag']=='NATIVE_CLEANUP' and int(x['result'],16)&1 for x in seen)
            before=(d/'award_entry.ram').read_bytes();after=(d/'award_return.ram').read_bytes()
            inv=bytearray(before[0x101D:0x109D]);free=next(i for i in range(62) if inv[i*2]==255 or inv[i*2+1]==0)
            inv[free*2:free*2+2]=bytes.fromhex('E401');assert after[0x101D:0x109D]==inv
            assert before[0x10F9]==13 and after[0x10F9]==29
            f=(d/'final.ram').read_bytes();assert f[0x1FF10:0x1FF12]==bytes(2) and f[0x10F9]==29
            assert f[0x1684]==0 and f[0x129B]==0
        else:
            reset=next(x for x in seen if x['tag']=='ORIGINAL_INIT')
            assert reset['hero']=='0' and reset['B8B9']=='0D' and not(int(reset['result'],16)&1), 'Defeat must reach original reset without reward/progress'
            assert sequence[-1]['result']['scope']=='0000' and sequence[-1]['result']['flagbyte']==0
            assert not any(x['tag']=='AWARD_ENTRY' for x in seen)
            assert any(x['tag']=='CHANGE' and x['hero']=='0' for x in seen)
            assert not any(x['tag'] in ('QUALIFICATION_ENTRY','AWARD_ENTRY') for x in seen)
            f=(d/'final.ram').read_bytes();assert f[0x10F9]==0 and f[0x1FF00:0x1FF12]==bytes(18)
            assert not any(f[0x101D+i*2]==0xE4 for i in range(62))
        outcomes[mode]=sequence;endpoints[mode]=d;allrows[mode]=seen
    authentic=endpoints['victory']/'award_entry.mss';guards={}
    for name in ('full62','completed','inactive','accepted_only','initialized_only','nonvictory_cleanup','consumed','wrong_result'):
        d,rs,r=run('guard_'+name,dict(state=str(authentic),mode='guard',guard=name,frames=2),observer='unit9_sheryl_reward_authorization_probe.lua')
        assert r['result']=='GUARD_RETURN'
        entry=next(x for x in rs if x['tag']=='RESTORED_SETUP' and x['pc']=='21:C200');ret=next(x for x in rs if x['tag']=='AWARD_RETURN')
        assert int(ret['a'],16)&255==0
        assert all(entry[k]==ret[k] for k in ('x','y','d','db'))
        assert int(ret['sp'],16)==int(entry['sp'],16)+3
        assert int(ret['p'],16)&0x7D==int(entry['p'],16)&0x7D
        setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
        assert setup[0x101D:0x109D]==final[0x101D:0x109D] and setup[0x10F9]==final[0x10F9]
        if name in ('full62','completed'):assert final[0x1FF11]==8
        else:assert setup[0x1FF11]==final[0x1FF11]
        guards[name]=dict(no_award=True,registers_preserved=True,result=r);print('guard_'+name,'NO_AWARD',flush=True)
    # Actual native-input conversation cancel under the new ROM/helper.
    from unit9_sheryl_gate_connection_replay import fixture,wrapper
    cfg,_=fixture('common_decline');wrapped,labels=wrapper(True)
    d,rs,r=run('decline',dict(state=str(a.field.resolve()),gate_return=0x21B000+wrapped.index(bytes.fromhex('2200BE21'))+4,native_delegate=0x21B000+labels['native'],**cfg),observer='unit9_sheryl_gate_connection_probe.lua',var='RS1_UNIT9_GATE_CONNECTION_JOB')
    assert r['result']=='DECLINE_FIELD_RETURN' and r['battles']==0 and r['scope']=='0000'
    setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
    assert setup[0x101D:0x109D]==final[0x101D:0x109D] and setup[0x10F9]==final[0x10F9]==13
    assert setup[0x15F2]&1 and final[0x15F2]==setup[0x15F2]
    files={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(a.work.rglob('*')) if p.is_file() and 'home' not in p.relative_to(a.work).parts and p.suffix!='.sfc' and p.name!='report.json'}
    report=dict(status='PASS bounded native victory/defeat and reward qualification',base_commit='908378943ec7143cb61b0263082a425093a0ae45',inputs=ids,build=m,reproducible_builds=2,outcomes=outcomes,authorization_guards=guards,native_decline=r,private_files=files,
        tools={p.name:digest(p) for p in sorted(list(tool.glob('unit9_sheryl_reward_connection*'))+list(tool.glob('unit9_sheryl_reward_authorization*'))) if p.is_file()},
        limitation='Combat HP/stats/RNG are seeded once, nonzero HP only; full40000 HP depletion not tested. Guard cases modify authentic award-entry fixtures, not actual game-load/escape aborts. Historical FF20..FF41 remains a PoC mechanism; Unit9 overall not complete.')
    (a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],flush=True)
if __name__=='__main__':main()
