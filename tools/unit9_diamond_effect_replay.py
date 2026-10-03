#!/usr/bin/env python3
"""One native incoming effect: Dark Web, with nonmatching light-spell control."""
from pathlib import Path
import argparse,json,os,subprocess
from unit9_diamond_definition_fixture import build
from unit9_sheryl_revisit_fixture import build as parent_build
from unit9_sheryl_choice_replay import digest,rows,CORE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA,sha
from unit9_sheryl_reward_connection_replay import lua

CASES=['light_zero_original','light_zero_corrected','darkweb_original','darkweb_corrected']
def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','sfc','wsc','core','runner','menu-work','work'):ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
    a=ap.parse_args();a.work=a.work.resolve();a.menu_work=a.menu_work.resolve();tool=Path(__file__).resolve().parent
    assert a.work.is_dir() if(a.resume or a.verify_only)else not a.work.exists()
    ids={k:dict(bytes=getattr(a,k).stat().st_size,sha256=digest(getattr(a,k))) for k in ('poc','sfc','wsc','core','runner')}
    for k,h in [('poc',POC_SHA),('wsc',WSC_SHA),('core',CORE)]:assert ids[k]['sha256']==h
    s=a.sfc.read_bytes();w=a.wsc.read_bytes();rom,m=build(a.poc.read_bytes(),w);base,_=parent_build(a.poc.read_bytes(),w)
    assert (a.menu_work/'diamond.sfc').read_bytes()==rom and (a.menu_work/'original.sfc').read_bytes()==base
    mr=json.loads((a.menu_work/'report.json').read_text())
    assert mr['status']=='PASS bounded E4 native equipment and battle-transfer controls'
    assert ids['sfc']==mr['inputs']['sfc'] and ids['core']==mr['inputs']['core'] and ids['runner']==mr['inputs']['runner']
    assert mr['tools']['unit9_diamond_definition_probe.lua']==digest(tool/'unit9_diamond_definition_probe.lua')
    sources={}
    for name,sid,school,learned,attr,cost,command in [('light',0x20,4,1,2,1,'8400'),('darkweb',0x2e,5,0x40,1,9,'8506')]:
        lo=0xEE180+sid*12;wl=0x1D5110+sid*12
        record=s[lo:lo+12];assert record==w[wl:wl+12]
        assert int.from_bytes(record[2:4],'little')==attr and record[0]&63==cost
        sources[name]=dict(spell_id=f'{sid:02X}',school=school,learned=learned,
            SFC_offset=lo,WSC_offset=wl,record_bytes=12,record_sha256=sha(record),
            attribute_word=f'{attr:04X}',mana_cost=cost,command=command)
    if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
    outcomes={};ram_by_case={}
    for case in CASES:
        corrected=case.endswith('corrected');kind='light' if case.startswith('light') else 'darkweb';src=sources[kind]
        tag='corrected' if corrected else 'original';state=a.menu_work/('e4_'+tag+'_battle')/'final.mss'
        dr=a.menu_work/('e4_'+tag+'_battle');raw=(dr/'final.ram').read_bytes()
        assert raw[0x16068:0x1606A]==bytes.fromhex('0180' if corrected else '0000')
        assert digest(state)==mr['private_files'][str(state.relative_to(a.menu_work))]['sha256']
        d=a.work/case;cfg=dict(output=str(d),state=str(state),school=src['school'],learned=src['learned'],rng=0)
        job='return '+lua(cfg)+'\n';obs=tool/'unit9_diamond_effect_probe.lua';rp=a.menu_work/('diamond.sfc' if corrected else 'original.sfc')
        expected=dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner']['sha256'],core_sha256=ids['core']['sha256'],rom_sha256=digest(rp),state_sha256=digest(state))
        if a.verify_only or(a.resume and d.exists()):
            assert (d/'job.lua').read_text()==job and json.loads((d/'execution.json').read_text())==expected,case
        else:
            d.mkdir();(d/'job.lua').write_text(job);(d/'home').mkdir()
            env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_UNIT9_DIAMOND_EFFECT_JOB=str(d/'job.lua'))
            p=subprocess.run([str(a.runner.resolve()),str(rp),str(obs),'55'],env=env,capture_output=True,text=True,timeout=65)
            (d/'runner.log').write_text(p.stdout+p.stderr);(d/'execution.json').write_text(json.dumps(expected|dict(exit_code=p.returncode),indent=2)+'\n');assert p.returncode==0,(case,p.returncode)
        log=(d/'runner.log').read_text();assert not any(x in log for x in ('stack traceback','must be called','LuaException','Script failed'))
        rs=rows(d/'trace.tsv');r=json.loads((d/'result.json').read_text())
        assert r['result'] in ('ONE_ACTION_WINDOW','NEXT_AI') and r['selected']==1 and r['starts'] in (1,2)
        sel=[x for x in rs if x['tag']=='SELECTED'];assert len(sel)==1 and sel[0]['action']==src['command'],(case,sel)
        assert sum(x['tag']=='SELECTOR_INPUT_FIXTURE' for x in rs)==1
        initial=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
        assert int.from_bytes(initial[0x1600e:0x16010],'little')==10000
        hp=int.from_bytes(final[0x1600e:0x16010],'little');assert r['HP']==hp
        assert initial[0x16066:0x1606C]==final[0x16066:0x1606C]==raw[0x16066:0x1606C]
        assert final[0x17026+src['school']]==40-src['mana_cost']
        assert int.from_bytes(final[0x17010:0x17012],'little')==40000
        assert initial[0x45:0x63]==final[0x45:0x63] and initial[0x101D:0x109D]==final[0x101D:0x109D]
        assert initial[0x10F9]==final[0x10F9]==13
        assert any(x['tag'].startswith('READ_16068_') and x['vm']=='1D:C976' for x in rs)
        assert any(x['tag'].startswith('READ_16069_') and x['vm']=='1D:C976' for x in rs)
        writes=[x for x in rs if x['tag'].startswith('WRITE_1600')]
        assert all(x['pc'] in ('00:E0E4','00:E0F3') for x in writes)
        assert any(x['tag']==f'WRITE_{0x17026+src["school"]:05X}_{40-src["mana_cost"]:02X}' and x['vm']=='1D:D85C' for x in rs)
        if kind=='darkweb' and corrected:assert hp==10000 and not writes
        else:assert hp<10000 and writes
        ram_by_case[case]=final
        outcomes[case]=dict(runtime=r,selected=src['command'],hp_before=10000,hp_after=hp,damage=10000-hp,
            mana_before=40,mana_after=40-src['mana_cost'],native_resistance_read='1D:C976 via00:E477/E486',
            native_mana_write='1D:D85C via00:E0E4',native_HP_writers=sorted({x['pc'] for x in writes}),equipment_inventory_progress_and_resistance_preserved=True)
        print(case,src['command'],10000-hp,'damage',flush=True)
    assert outcomes['light_zero_original']['hp_after']==outcomes['light_zero_corrected']['hp_after']
    assert outcomes['darkweb_original']['damage']>0 and outcomes['darkweb_corrected']['damage']==0
    files={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p)) for case in CASES for p in sorted((a.work/case).rglob('*')) if p.is_file() and 'home' not in p.relative_to(a.work).parts}
    report=dict(status='PASS bounded native Dark Web protection with nonmatching light-spell control',base_commit=mr['base_commit'],inputs=ids,menu_report_sha256=digest(a.menu_work/'report.json'),
        official_spell_sources=sources,cases=outcomes,private_files=files,
        tools={p.name:digest(p) for p in sorted(tool.glob('unit9_diamond_effect*')) if p.is_file()},
        limitations=['One-member paired native battle states after original menu equipment and native initialization.',
        'HP/mana/learned/current-intelligence and selector-input cache/PRNG are controlled test inputs. No selected-action/result or post-selection resistance writes.',
        'Only Dark Web85:06 and nonmatching light-school84:00 are tested. This is not all resistance/status-effect validation or WSC damage-magnitude equivalence.',
        'The first effect is observed in a bounded720-frame window with one selection and native mana consumption. Full subsequent combat/end/loss/escape/load lifecycle is outside this test.'])
    (a.work/'effect_report.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'])
if __name__=='__main__':main()
