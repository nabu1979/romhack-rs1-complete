#!/usr/bin/env python3
"""Paired E4/D3 original-menu and battle-transfer controls; private raw output."""
from pathlib import Path
import argparse,json,os,subprocess
from unit9_diamond_definition_fixture import build,OFFSET
from unit9_sheryl_revisit_fixture import build as parent_build
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA,sha
from unit9_sheryl_choice_replay import digest,rows,CORE
from unit9_sheryl_gate_connection_replay import STATE,STONES
from unit9_sheryl_reward_connection_replay import lua

BASE='da85c32fa0bff8295e5062fd3b7ba54b224ba6d1'
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
CASES=['e4_original','e4_corrected','d3_original','d3_corrected','bag_original','bag_corrected']
def buttons(item,equip=True):
    b=[[10,12,'y'],[100,102,'up'],[130,132,'a'],[190,192,'a'],
       [310,312,'right'],[340,342,'right'],[370,372,'a']]
    if equip:
        if item==0xe4:b.extend([[t,t+2,'down'] for t in (430,445,460,475,490)])
        b.extend([[510,512,'a'],[550,552,'a']])
    return b

def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','sfc','wsc','state','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
    ap.add_argument('--cases',help='Development subset; never full PASS')
    a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
    assert a.work.is_dir() if(a.resume or a.verify_only)else not a.work.exists()
    ids={k:dict(bytes=getattr(a,k).stat().st_size,sha256=digest(getattr(a,k))) for k in ('poc','sfc','wsc','state','core','runner')}
    for k,h in [('poc',POC_SHA),('sfc',SFC),('wsc',WSC_SHA),('state',STATE),('core',CORE)]:assert ids[k]['sha256']==h,k
    p=a.poc.read_bytes();s=a.sfc.read_bytes();w=a.wsc.read_bytes()
    rom,m=build(p,w);r2,m2=build(p,w);assert rom==r2 and m==m2
    parent,_=parent_build(p,w)
    assert s[OFFSET:OFFSET+5]==parent[OFFSET:OFFSET+5]
    # Original player-equipment VM: class00 exits; class10 ORs +68/+69.
    assert s[0xED5CB:0xED5E6]==bytes.fromhex('C1000C C9 C5301F 021ED6 C1300C C9 C5301F 02FBD5 C1100C C9 C5301F')
    assert s[0xED60F:0xED61E]==bytes.fromhex('20962CF2 E36800 1F 80968C96 26CA1F')
    if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
    for name,data in [('diamond.sfc',rom),('original.sfc',parent)]:
        f=a.work/name
        if a.resume or a.verify_only:assert f.read_bytes()==data
        else:f.write_bytes(data)
    if a.resume or a.verify_only:assert json.loads((a.work/'build.json').read_text())==m
    else:(a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n')
    def run(name,cfg,corrected):
        d=a.work/name;cfg=dict(output=str(d),**cfg);job='return '+lua(cfg)+'\n'
        rp=a.work/('diamond.sfc' if corrected else 'original.sfc');obs=tool/'unit9_diamond_definition_probe.lua'
        expected=dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner']['sha256'],core_sha256=ids['core']['sha256'],rom_sha256=digest(rp),state_sha256=digest(Path(cfg['state'])))
        if a.verify_only or(a.resume and d.exists()):
            assert (d/'job.lua').read_text()==job and json.loads((d/'execution.json').read_text())==expected,name
        else:
            d.mkdir();(d/'job.lua').write_text(job);(d/'home').mkdir()
            env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_UNIT9_DIAMOND_JOB=str(d/'job.lua'))
            proc=subprocess.run([str(a.runner.resolve()),str(rp),str(obs),'55'],env=env,capture_output=True,text=True,timeout=65)
            (d/'runner.log').write_text(proc.stdout+proc.stderr)
            (d/'execution.json').write_text(json.dumps(expected|dict(exit_code=proc.returncode),indent=2)+'\n');assert proc.returncode==0,(name,proc.returncode)
        log=(d/'runner.log').read_text()
        assert not any(x in log for x in ('stack traceback','must be called','LuaException','Script failed')),(name,log[-1000:])
        return d,rows(d/'trace.tsv'),json.loads((d/'result.json').read_text())
    cases=a.cases.split(',') if a.cases else CASES
    assert len(set(cases))==len(cases) and set(cases)<=set(CASES)
    results={};ram_by_case={}
    for case in cases:
        corrected=case.endswith('corrected');bag=case.startswith('bag');item=0xd3 if case.startswith('d3') else 0xe4
        inv=[255]*128
        for i,sid in enumerate([item,*STONES]):inv[i*2:i*2+2]=[sid,1]
        d,rs,r=run(case,dict(state=str(a.state.resolve()),mode='equip',inventory=inv,buttons=buttons(item,not bag),frames=660),corrected)
        assert r['result']=='EQUIPMENT_MENU_DONE' and r['scope']=='0000' and r['inputs']>0
        setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
        assert setup[0x10F9]==final[0x10F9]==13 and setup[0x1FF00:0x1FF12]==final[0x1FF00:0x1FF12]==bytes(18)
        if bag:
            assert setup[0x45:0x63]==final[0x45:0x63] and setup[0x101D:0x109D]==final[0x101D:0x109D]==bytes(inv)
            assert setup[0x66:0x6C]==final[0x66:0x6C]==bytes.fromhex('060000000000')
            assert not any(x['tag']=='EQUIPMENT_VM' for x in rs)
            field='060000000000'
        else:
            index=5 if item==0xe4 else 0
            eq=bytearray(setup[0x45:0x63]);eq[index*2:index*2+2]=bytes([item,1])
            assert final[0x45:0x63]==eq,(case,final[0x45:0x63].hex())
            # Original menu clears the ID and decrements count to zero.
            moved=bytearray(inv);moved[0:2]=bytes([255,0]);assert final[0x101D:0x109D]==moved
            field=('072701800000' if corrected else '072700000000') if item==0xe4 else '062701000000'
            assert final[0x66:0x6C].hex()==field,(case,final[0x66:0x6C].hex(),field)
            paths=[x['vm'] for x in rs if x['tag']=='EQUIPMENT_VM']
            assert '1D:D5BC' in paths and '1D:D5CB' in paths
            if item==0xe4:
                reads=[x for x in rs if x['tag']=='E4_READ_0EE0F4_'+('1D' if corrected else '0D')]
                assert reads and ('1D:D60F' in paths)==corrected
                assert any(x['tag']=='FIELD_WRITE_0068_01' for x in rs)==corrected
                assert any(x['tag']=='FIELD_WRITE_0069_80' for x in rs)==corrected
            else:assert '1D:D60F' in paths and not any(x['tag'].startswith('E4_READ_') for x in rs)
        print(case,'NATIVE_MENU_PASS',field,flush=True)
        ram_by_case[case]=final
        summary=dict(menu=r,field_66_6B=field,equipped=not bag,progress_unchanged=True,scope_clear=True)
        if not bag:
            bd,brs,br=run(case+'_battle',dict(state=str(d/'final.mss'),mode='battle',buttons=[[t,t+2,'b'] for t in (10,40,70,100,130)]+[[180,184,'down']],frames=650),corrected)
            assert br['result'] in ('INITIALIZED_COMMAND_WAIT','INITIALIZED_BATTLE') and br['scope']=='5A05',(case,br)
            assert sum(x['tag']=='NATIVE_BATTLE_START' for x in brs)==1
            assert any(x['tag']=='CHOICE_WAIT' for x in brs)
            bf=(bd/'final.ram').read_bytes();assert bf[0x16066:0x1606C].hex()==field
            assert bf[0x45:0x63]==final[0x45:0x63] and bf[0x101D:0x109D]==final[0x101D:0x109D]
            assert bf[0x10F9]==13 and int.from_bytes(bf[0x17010:0x17012],'little')==40000
            summary.update(battle=br,battle_66_6B=field,native_transfer=True)
            print(case,'NATIVE_BATTLE_TRANSFER_PASS',flush=True)
        results[case]=summary
    controls={}
    for kind in ('e4','d3','bag'):
        n0,n1=kind+'_original',kind+'_corrected'
        if n0 not in ram_by_case or n1 not in ram_by_case:continue
        r0,r1=ram_by_case[n0],ram_by_case[n1]
        assert r0[0x45:0x63]==r1[0x45:0x63] and r0[0x101D:0x109D]==r1[0x101D:0x109D]
        assert r0[:0x68]==r1[:0x68] and r0[0x6A:0x80]==r1[0x6A:0x80]
        if kind!='e4':assert r0[0:0x80]==r1[0:0x80]
        controls[kind]=dict(equipment_inventory_equal=True,other_character_fields_equal=True,resistance_delta=kind=='e4')
    files={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(a.work.rglob('*')) if p.is_file() and 'home' not in p.relative_to(a.work).parts and p.suffix!='.sfc' and p.name!='report.json'}
    anchors={f'{lo:06X}..{hi:06X}':dict(bytes=hi-lo,sha256=sha(s[lo:hi])) for lo,hi in [(0xED54D,0xED626),(0xED5CB,0xED61E),(0xE9D77,0xE9D8D),(0xEA02D,0xEA03D),(0xEA2F4,0xEA300)]}
    report=dict(status='PASS bounded E4 native equipment and battle-transfer controls' if cases==CASES else 'DEVELOPMENT SUBSET; not full PASS',base_commit=BASE,inputs=ids,build=m,reproducible_builds=2,cases=results,controls=controls,original_VM_anchors=anchors,private_files=files,
        tools={p.name:digest(p) for p in sorted(tool.glob('unit9_diamond_definition*')) if p.is_file()},
        limitations=['Prepared map02 one-member character; initial bag/progress seeded once, no equipment or calculated field writes. Subsequent equipment and battle entry use native input.',
        'Original equipment definition class00 skips resistance OR; class10 applies the existing two-byte mask. Full individual resistance names and all incoming spell/damage behavior are not established by transfer alone.',
        'No WSC live equipment/effect comparison, actual LOAD/escape/interruption, other party/map, production RAM conversion or final distribution validation.',
        'Mesen debugger uninitialized-read bookkeeping is not restored by old savestates; these warnings are retained privately and distinguished from Lua assertions/runtime errors.'])
    (a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],flush=True)
if __name__=='__main__':main()
