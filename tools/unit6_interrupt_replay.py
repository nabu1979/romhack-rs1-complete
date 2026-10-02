"""Bounded existing NMI handler exposure at real Unit6 helper boundaries.

Scheduled cases set only cpu.needNmi before one instruction. This is an
emulator pending-NMI intervention, not proof of natural timing/reachability.
"""
from __future__ import annotations
import argparse,collections,hashlib,importlib.util,json,os,pathlib,re,subprocess,sys
SOURCE=pathlib.Path(__file__).resolve().parent
POC='b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749'
STATE='d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839'
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
CORE='65f69a7bdb25c35fdca77c9c73e71ef3e8ec233380204d94cfc0179933048c74'
HEADER='1306e63ae83878228a05de780bda0a935c61d96e8d48023be1c558a6a9ac2c15'
POINTS={'call':[0x21be03,0x21be27,0x21be58,0x21bea5,0x21beab,0x21beb6,0x21bebb,0x21bec0,0x21bec5,0x21beca],
        'jump':[0x21bc01,0x21bc02,0x21bc0a,0x21bc18,0x21bc1d,0x21bc21,0x21bc26,0x21bc2b,0x21bc30,0x21bc35]}
FIELDS=['pc','a','x','y','p','d','db','sp','context','scope','mode']
WATCH=list(range(0x1200,0x1228))+list(range(0x129b,0x12bc))+[0x1684]+list(range(0x1ff00,0x1ff42))
def module(name):
    spec=importlib.util.spec_from_file_location(name,SOURCE/(name+'.py'))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def cases():
    out={}
    for kind,points in POINTS.items():
        out[kind+'_natural']={'kind':kind,'force_pc':-1,'raise_nmi':False}
        out[kind+'_noop']={'kind':kind,'force_pc':points[0],'raise_nmi':False}
        for pc in points:out[f'{kind}_nmi_after_{pc:06X}']={'kind':kind,'force_pc':pc,'raise_nmi':True}
    return out
def parse(p):
    out=[]
    for line in p.read_text().splitlines():
        c=line.split('\t');row={'frame':int(c[0]),'tag':c[1]}
        row.update(x.split('=',1)for x in c[2:]if '='in x);out.append(row)
    return out
def first(rows,tag):return next(r for r in rows if r['tag']==tag)
def protected(a):return 0x129b<=a<=0x12bb or 0x1ff00<=a<=0x1ff41
def verify(runs,original):
    config=cases();execution=json.loads((runs/'execution.json').read_text());assert set(execution)==set(config)
    windows=module('unit6_transition_windows').inventory()['candidates']
    all_rows={name:parse(runs/name/'events.tsv')for name in config};results={};all_pcs=set()
    for name,cfg in config.items():
        d=runs/name;rows=all_rows[name];kind=cfg['kind'];base=all_rows[kind+'_natural']
        assert execution[name]['exit_code']==0,(name,'INDETERMINATE host exit')
        assert rows[-1]['tag']=='FINISH'and not any(r['tag']in ['REENTRY_HOOK','UNEXPECTED_ABORT','TIMEOUT']for r in rows),name
        assert all(r['hirq']=='false'and r['virq']=='false'and r['nmi_enabled']=='true'for r in rows),name
        assert sum(r['tag']=='INJECT_AFTER'for r in rows)==1
        tags=['CALL_HELPER','CALL_BEGIN','CALL_CHILD_CREATED','A01A','RESOLVE_DONE','RETURN_UNWIND','RETURN_PARENT','EVENT_EXIT','FINISH']if kind=='call'else ['JUMP_HELPER','JUMP_CLASSIFY','EVENT_EXIT','FINISH']
        for tag in tags:
            actual=[r for r in rows if r['tag']==tag];expected=[r for r in base if r['tag']==tag]
            assert len(actual)==len(expected)==1,(name,tag)
            assert all(actual[0][key]==expected[0][key]for key in FIELDS),(name,tag,'semantic CPU/context difference')
        dispatch=[r for r in rows if r['tag']=='DISPATCH']
        assert [r['context']for r in dispatch]==[r['context']for r in base if r['tag']=='DISPATCH']
        if kind=='call':
            assert len(dispatch)==2 and bytes.fromhex(dispatch[-1]['context'])[:6]==bytes.fromhex('00 83 BA 22 84 BA')
        else:assert len(dispatch)==1 and bytes.fromhex(dispatch[0]['context'])[:6]==bytes.fromhex('00 00 BD 22 01 BD')
        vectors=[r for r in rows if r['tag']=='VECTOR'];returns={r['id']:r for r in rows if r['tag']=='IRQ_RETURN'}
        assert len(vectors)==len(returns)==(10 if kind=='call'else 31)+int(cfg['raise_nmi'])
        scratch=collections.Counter();return_pc=collections.Counter()
        for v in vectors:
            ret=returns[v['id']];assert v['kind']=='NMI'
            assert all(v[k]==ret[k]for k in ['a','x','y','d','db','context','scope','mode'])
            assert ret['pc']==v['return_pc']and ret['p']==v['return_p']and ret['sp']==v['return_sp']
            before=(d/f'irq_{v["id"]}_before.watched.bin').read_bytes();after=(d/f'irq_{v["id"]}_after.watched.bin').read_bytes()
            assert len(before)==len(after)==len(WATCH)==140
            assert before[40:]==after[40:],(name,v['id'],'protected window changed')
            scratch.update(f'{WATCH[i]:06X}'for i,(a,b)in enumerate(zip(before,after))if a!=b)
            return_pc[v['return_pc']]+=1
        pending=[r for r in rows if r['tag']=='FORCE_PENDING_NMI'];noop=[r for r in rows if r['tag']=='NOOP_PENDING_NMI']
        assert len(pending)==int(cfg['raise_nmi'])and len(noop)==int(cfg['force_pc']>=0 and not cfg['raise_nmi'])
        helper_vectors=[r for r in vectors if r['return_pc'].startswith('21')]
        assert len(helper_vectors)==int(cfg['raise_nmi'])
        assert all(r['return_pc']in ['00893B','00893E']for r in vectors if not r['return_pc'].startswith('21'))
        exposure=None
        if cfg['raise_nmi']:
            inventory=windows['overlay_call'if kind=='call'else'direct_jump']
            ins=next(i for i in inventory['instructions']if int(i['pc'],16)==cfg['force_pc'])
            resume=int(ins['after_pc'],16)+(3 if cfg['force_pc']==0x21beab else 0)
            v=helper_vectors[0];assert int(v['return_pc'],16)==resume
            start=bytearray.fromhex(first(rows,'CALL_HELPER'if kind=='call'else'JUMP_HELPER')['context'])
            slot=9 if kind=='call'else 1;target=bytes.fromhex('80 BB 22 81 BB'if kind=='call'else'00 BD 22 01 BD')
            installed=sum(int(w['pc'],16)<=cfg['force_pc']for w in inventory['writes'])
            start[slot:slot+installed]=target[:installed]
            assert v['context']==start.hex().upper(),(name,'unexpected partial slot')
            exposure={'after_instruction':ins['pc'],'return_pc':v['return_pc'],'installed_slot_bytes':installed,'context':v['context'],'return_p':v['return_p'],'return_sp':v['return_sp'],'scanline':int(v['scanline']),'hclock':int(v['hclock'])}
        accesses=collections.Counter();nonirq=collections.Counter();per_irq=collections.Counter();touched=set();countdown={}
        for line in (d/'access.tsv').read_text().splitlines():
            c=line.split('\t');addr=int(c[2],16);iid=int(c[5].split('=')[1])
            if iid:
                assert str(iid)in returns
                accesses[c[1]]+=1;per_irq[iid]+=1;touched.add(addr)
                assert not protected(addr),(name,'interrupt accessed provenance/context',line)
                if addr in [0x12f5,0x12f6]:
                    expected_pc='008562'if c[1]=='read'else'008565';assert c[4]=='pc='+expected_pc
                    key=(iid,c[1],addr);assert key not in countdown;countdown[key]=int(c[3],16)
            elif protected(addr):nonirq[c[1]]+=1
        assert accesses['read']>0 and accesses['write']>0 and len(per_irq)==len(vectors)
        assert nonirq['read']>0 and nonirq['write']>0,'protected watch positive control missing'
        for iid in per_irq:
            before=countdown[iid,'read',0x12f5]|(countdown[iid,'read',0x12f6]<<8)
            after=countdown[iid,'write',0x12f5]|(countdown[iid,'write',0x12f6]<<8)
            assert before>1 and after==before-1,'This fixture covers only nonzero countdown branch'
        code_ids=collections.defaultdict(list);candidate=(runs/(kind+'.sfc')).read_bytes()
        for line in (d/'interrupt_code.tsv').read_text().splitlines():
            c=line.split('\t');pc=int(c[1],16);b=bytes.fromhex(c[2]);assert pc&0xffff>=0x8000
            offset=((pc>>16)&0x7f)*0x8000+(pc&0x7fff)
            assert original[offset:offset+4]==candidate[offset:offset+4]==b,(name,'IRQ code differs from original',c[1])
            code_ids[c[0]].append(c[1]);all_pcs.add(c[1])
        assert set(code_ids)==set(returns)
        assert all(pcs[0]=='008488'and pcs[-1]=='0084AB'for pcs in code_ids.values())
        log=(d/'runner.log').read_text(errors='replace');bad=[];diagnostics=0
        for line in filter(str.strip,log.splitlines()):
            if re.fullmatch(r'\[CPU\] Uninitialized memory read: \$[0-9A-Fa-f]{6}',line):diagnostics+=1
            elif line in ['Loading script...','Script loaded successfully.']:pass
            elif re.fullmatch(r'(Registered|Removed) memory callback from \$[0-9A-Fa-f]+ to \$[0-9A-Fa-f]+',line):pass
            else:bad.append(line)
        assert not bad,(name,'INDETERMINATE unexpected diagnostic',bad[:4])
        a=(d/'final.ram').read_bytes();b=(runs/(kind+'_natural')/'final.ram').read_bytes();assert len(a)==len(b)==131072
        diffs=[i for i,(x,y)in enumerate(zip(a,b))if x!=y]
        assert diffs==([0x12f5]if cfg['raise_nmi']else[]),(name,'unexpected final WRAM difference')
        actual_count=int.from_bytes(a[0x12f5:0x12f7],'little');base_count=int.from_bytes(b[0x12f5:0x12f7],'little')
        assert actual_count==base_count-int(cfg['raise_nmi'])
        results[name]={'termination':'FINISH','nmi_count':len(vectors),'irq_count':0,'return_pcs':dict(return_pc),'intervention':exposure,
            'nmi_wram_accesses':dict(accesses),'nmi_unique_wram_addresses':len(touched),'nmi_protected_accesses':0,
            'nonirq_protected_positive_controls':dict(nonirq),'cpu_and_protected_windows_restored':True,'scratch_changed_per_interrupt':dict(scratch),
            'semantic_boundaries_equal_natural_control':True,'final_wram_diff_count':len(diffs),'final_wram_diff_addresses':[f'{x:06X}'for x in diffs],
            'nmi_countdown_each_decrement_verified':True,'final_countdown':{'natural_control':base_count,'actual':actual_count},
            'uninitialized_read_diagnostics':diagnostics}
    assert not all_pcs.intersection({'00A01A','00A0A5','00B385','00A154','00A168','00B861','21B082','21B096'})
    assert original[0x7fea:0x7fec]==bytes.fromhex('88 84')and original[0x7fee:0x7ff0]==bytes.fromhex('8F 89')
    assert original[0x98f:0x993]==bytes.fromhex('5C 0C 80 02')
    assert original[0x562:0x569]==bytes.fromhex('A6 F5 CA 86 F5 D0 15')
    return {'status':'PASS bounded NMI exposure at twenty real helper instruction boundaries',
        'natural_timing':'Natural NMI returns only to original wait loop00893B/00893E in these two fixtures; no natural helper interruption observed.',
        'intervention':'Twenty cases set only serialized cpu.needNmi=true before one existing helper instruction; hardware interrupt entry follows that instruction in recorded Mesen core. Two no-op controls set the same flag false.',
        'cases':results,'handler':{'nmi_vector':'00:FFEA -> 00:8488','rti':'00:84AB','irq_vector':'00:FFEE -> 00:898F -> 02:800C (not executed)',
        'executed_pc_count':len(all_pcs),'executed_pcs':sorted(all_pcs),'all_observed_instruction_bytes_match_original':True},
        'limits':['One recorded field/dialogue state and two existing synthetic helper fixtures; not all handler branches or gameplay states.',
        'Scheduled pending NMI proves these handler/context interactions, not natural hardware timing at the forced point.',
        'Horizontal/vertical IRQ disabled at all recorded boundaries; IRQ handler untested. NMI countdown12F5/12F6 never expires; its zero branch and other unobserved handler paths are untested.',
        'No generic reentry/interrupt proof, final RAM allocation, production approval, or Unit6-wide PASS.',
        'Uninitialized-read diagnostics remain recorded and unexplained; they are not general memory-safety evidence.']}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('workspace',type=pathlib.Path);ap.add_argument('--runs',type=pathlib.Path,required=True);ap.add_argument('--verify-only',action='store_true');args=ap.parse_args()
    root=args.workspace.resolve();runs=args.runs.resolve()
    inputs={'probe':root/'handoff/private/probe/connection_probe.sfc','state':root/'handoff/private/state/ui_fixed_return_state.mss',
        'original':root/'inputs/sfc_rev1.sfc','core':root/'runtime/official/MesenCore.dll','header':root/'runtime/mesen_2.1.1_source/Core/Shared/SettingTypes.h',
        'runner':SOURCE/'mesen_windows_headless_runner.py','observer':SOURCE/'unit6_interrupt_probe.lua','replay':pathlib.Path(__file__).resolve(),
        'call_builder':SOURCE/'unit6_overlay_call_replay.py','jump_builder':SOURCE/'unit6_direct_jump_replay.py','window_inventory':SOURCE/'unit6_transition_windows.py'}
    for name,want in [('probe',POC),('state',STATE),('original',SFC),('core',CORE),('header',HEADER)]:assert sha(inputs[name])==want,name
    identities={}
    for name,p in inputs.items():
        data=p.read_bytes();normalized=name in ['jump_builder','window_inventory','call_builder']
        if normalized:data=data.replace(b'\r\n',b'\n')
        identities[name]={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'basis':'LF normalized'if normalized else'raw bytes'}
    if not args.verify_only:
        assert os.name=='nt','Execution validated with Windows host only';runs.mkdir(parents=True,exist_ok=False);save(runs/'identities.json',identities)
        builders={kind:module('unit6_overlay_call_replay'if kind=='call'else'unit6_direct_jump_replay')for kind in POINTS}
        for kind,builder in builders.items():
            built=builder.build(inputs['probe'].read_bytes(),True);data=built[0]if isinstance(built,tuple)else built;(runs/(kind+'.sfc')).write_bytes(data)
        execution={}
        for name,cfg in cases().items():
            d=runs/name;d.mkdir();kind=cfg['kind'];job=cfg|{'source':inputs['state'].as_posix(),'output':d.as_posix(),'ptr':0xba80 if kind=='call'else 0xba20,'finish':0xba84 if kind=='call'else 0xba22}
            (d/'job.lua').write_text('return '+builders[kind].lua(job)+'\n',encoding='utf-8',newline='\n')
            env=os.environ|{'RS1_UNIT6_INTERRUPT_JOB':str(d/'job.lua'),'RS1_MESEN_CORE':str(inputs['core']),'RS1_MESEN_SETTING_TYPES':str(inputs['header']),'RS1_MESEN_HOME':str(root/'runtime/home')}
            with (d/'runner.log').open('w',encoding='utf-8')as log:
                p=subprocess.run([sys.executable,'-B',str(inputs['runner']),str(runs/(kind+'.sfc')),str(inputs['observer']),'50'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=60)
            execution[name]={'exit_code':p.returncode};save(runs/'execution.json',execution);print(name,p.returncode,flush=True)
            assert p.returncode==0,(name,'INDETERMINATE runner exit')
    assert json.loads((runs/'identities.json').read_text())==identities,'Input/source identity changed'
    if args.verify_only:
        frozen=json.loads((runs/'result.json').read_text())
        for name,identity in frozen['files'].items():assert sha(runs/name)==identity['sha256']and (runs/name).stat().st_size==identity['bytes'],name
    result=verify(runs,inputs['original'].read_bytes());result['identities']=identities
    result['roms']={kind:sha(runs/(kind+'.sfc'))for kind in POINTS}
    result['files']={p.relative_to(runs).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)}for p in sorted(runs.rglob('*'))if p.is_file()and p.name!='result.json'}
    if args.verify_only:assert result==frozen,'Frozen report differs'
    else:save(runs/'result.json',result)
    print(result['status'])
if __name__=='__main__':main()
