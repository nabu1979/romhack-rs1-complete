#!/usr/bin/env python3
"""Validate saved initialized-second-member evidence; no emulator invocation.

All semantic guards are explicit exceptions and remain enabled under python -O.
Raw ROM, savestate, RAM, screenshots and runtime files stay private.
"""
import argparse, copy, hashlib, json
from pathlib import Path

CANDIDATE='737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248'
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
INITIAL='f08f8575572baecd255322e1bef834cd36daa4a108f4fa1e55f7fe58daecf1e4'
CORE='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
CONTROL='785cc636adeabb8466af8905cad585dabc14af96ca1ddbfea1ba220ab6e1d40c'
CASES=('hawk_choice','hawk_join','hawk_join_lower','eligible_cancel','missing_target','missing_original')
def require(v,msg):
    if not v: raise ValueError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def trace(path):
    out=[]
    for line in path.read_text().splitlines():
        c=line.split('\t');r={'frame':int(c[0]),'tag':c[1]}
        for x in c[2:]:
            if '=' in x:
                for part in x.split(' '):
                    if '=' in part:k,v=part.split('=',1);r[k]=v
        out.append(r)
    return out
def one(rows,tag):
    x=[r for r in rows if r['tag']==tag];require(len(x)==1,tag+' count');return x[0]
def cpu(r):return {k:int(r[k])for k in ('k','pc','a','x','y','ps','d','dbr','sp')}
def diff(a,b):return [i for i,(x,y)in enumerate(zip(a,b))if x!=y]
def semantic(c):
    j=c['hawk_join_lower'];s=j['setup'];f=j['final']
    require(s[0x119d]==1 and f[0x119d]==2,'genuine join count')
    require(f[0x8a]==3 and f[0x8e:0x92]==bytes.fromhex('82008200'),'native Hawk identity/HP')
    writes=j['writes'];require(len(writes)==129,'full native initialization write count')
    require([v[1]for v in writes[:128]]==list(range(0x80,0x100)),'full initialized second record')
    require(all(v[3]['k']==0 and v[3]['pc']==0xc3a7 for v in writes[:128]),'native record writer')
    require(all(f[v[1]]==v[2]for v in writes[:128]),'native initialized record values')
    require(writes[-1][1:3]==(0x119d,2)and writes[-1][3]['k']==0 and writes[-1][3]['pc']==0xc3e4,'native party count writer')
    require(c['hawk_choice']['setup']==c['initial_ram'],'first source is exact actual-LOAD state')
    require(j['setup']==c['hawk_choice']['final'],'join source is exact original native choice')
    require(not j['fixture'] and not c['hawk_choice']['fixture'],'join has no fixture writes')
    require(c['hawk_join']['result']['party']==1 and not c['hawk_join']['writes'],'retained failed resumed-choice attempt')
    for name in ('eligible_cancel','missing_target','missing_original'):
        q=c[name];s=q['setup'];f=q['final'];r=q['result'];t=q['rows']
        require(r['result']=='FIELD_RETURN'and r['party']==2 and r['npc']==r['returns']==1,name+' field')
        require(r['battles']==r['stores']==0,name+' battle/storage')
        require(s[:0x100]==f[:0x100],name+' both complete character records')
        require(s[0x101d:0x109d]==f[0x101d:0x109d],name+' complete inventory')
        require(s[0x10f9]==f[0x10f9]==13,name+' B8/B9')
        require(s[0x100b:0x100d]==f[0x100b:0x100d]==bytes.fromhex('4256'),name+' position')
        require(s[0x15e0:0x15e2]==f[0x15e0:0x15e2]==bytes.fromhex('0210'),name+' map')
        require(f[0x119d]==2 and f[0x1ff00:0x1ff12]==bytes(18)and f[0x1ff41]==0 and f[0x129b]==f[0x1684]==0,name+' closed field context')
        front=one(t,'FRONT_A');require(front['pos']=='4256'and front['sheryl']=='4254',name+' native front A')
        call=one(t,'NPC_CALL');require(int(call['x'])==255,name+' native event00FF')
        require(not q['writes'],name+' no party initialization during test')
        if name!='missing_original':
            require(r['classifiers']==1 and int(one(t,'CLASSIFIER_RETURN')['a'])==(1 if name=='eligible_cancel'else 0),name+' classifier')
            a=q['classifier_entry'];b=q['classifier_return'];require(a[0x182a:0x182c]==b[0x182a:0x182c],name+' caller DP scratch')
        if name=='eligible_cancel':
            require(r['choices']==1 and r['awards']==1,'native cancel qualification count')
            require(one(t,'CHOICE_WAIT')['scope']=='5A01','existing native choice')
            require(any(x['tag']=='INPUT_down'for x in t),'native lower selection')
            require(any(x['tag']=='SCAN_FOUND'and x.get('stone')=='E0'and x.get('scan_x')=='008A'for x in t),'stone read from second member')
        else:require(r['choices']==r['awards']==0,name+' native fallback')
    e=c['eligible_cancel']['setup'];m=c['missing_target']['setup'];o=c['missing_original']['setup'];native=c['hawk_join_lower']['final']
    require(diff(native,e)==[0xcf,0xd0,0x101f,0x1020],'declared item-only initial fixture')
    require(e[0xcf:0xd1]==bytes.fromhex('e001')and e[0x101f:0x1021]==bytes.fromhex('ff00'),'E0 transfer fixture')
    require(0xe0 not in e[0x45:0x63:2]and 0xe0 not in e[0x101d:0x1099:2],'E0 absent first/bag')
    require(sum(v==0xe0 for v in e[0xc5:0xe3:2])==1,'exactly one E0 second')
    require(all(v in e[0x101d:0x1099:2]for v in (0x26,0xe1,0xe2,0xe3,0xe6,0xe9)),'other six stones preserved')
    require(any(e[0x101d+i*2]==255 or e[0x101e+i*2]==0 for i in range(62)),'native bag free')
    require(diff(e,m)==[0xcf,0xd0]and m[0xcf:0xd1]==bytes.fromhex('ff00')and m==o,'missing-only paired fixture')
    ta=one(c['missing_target']['rows'],'NATIVE_DIALOGUE');oa=one(c['missing_original']['rows'],'NATIVE_DIALOGUE')
    require(cpu(ta)==cpu(oa),'original native entry CPU ABI');sp=int(ta['sp'])
    tb=c['missing_target']['native'];ob=c['missing_original']['native'];ds=diff(tb,ob)
    require(len(ds)==15 and all(0x1e00<=i<=sp for i in ds),'used-stack-only exact differences')
    require(tb[sp+1:0x2000]==ob[sp+1:0x2000],'live stack equality')
    return {'native_entry_cpu':cpu(ta),'live_stack_equal':True,'protected_wram_equal':True,'used_stack_differences':[{'address':f'7E:{i:04X}','target':tb[i],'original':ob[i]}for i in ds]}
def main():
    ap=argparse.ArgumentParser()
    for k in ('work','candidate','original','initial-state','core','runner'):ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');a=ap.parse_args();w=a.work.resolve()
    for k,h in [('candidate',CANDIDATE),('original',ORIGINAL),('initial_state',INITIAL),('core',CORE),('runner',RUNNER)]:require(sha(getattr(a,k))==h,k+' hash pin')
    require(sha(w/'original_counter.sfc')==CONTROL,'control hash pin')
    original=a.original.read_bytes();target=a.candidate.read_bytes();control=(w/'original_counter.sfc').read_bytes()
    require(original[0xee0e0]&15==original[0xee0f4]&15==13,'legal finger E0/E4 class')
    for lo,hi in ((0x4300,0x4400),(0xd8bad,0xd8bcb),(0xd9a9c,0xd9aa8),(0xd9950,0xd99e3)):
        require(original[lo:hi]==target[lo:hi],'original native join code/event bytes')
    require(control[0x10d000:0x10d137]==target[0x10d000:0x10d137],'same counter helper')
    require(diff(original,control[:0x100000])==[0x7fd7,0x7fdc,0x7fdd,0x7fde,0x7fdf,0x94cc,0x94cd,0x94ce,0x94cf],'original control allowed changes')
    cases={'initial_ram':a.initial_state.with_suffix('.ram').read_bytes()};executions={};artifacts={}
    initial_files={'rom':a.candidate,'core':a.core,'runner':a.runner,'state':a.initial_state}
    for name in CASES:
        d=w/name;ident=json.loads((d/'identity.json').read_text());config=ident['config'];log=(d/'runner.log').read_text()
        require(ident['exit_code']==0 and ident['diagnostic_count']==log.count('Uninitialized memory read')==0,name+' clean observed exit')
        require(not any(x in log for x in ('stack traceback','LuaException','Script failed','assertion failed')),name+' Lua errors')
        for filename,h in ident['artifacts'].items():require(sha(d/filename)==h,name+'/'+filename+' hash')
        paths=initial_files|{'rom':w/'original_counter.sfc'if name=='missing_original'else a.candidate,'state':a.initial_state if name=='hawk_choice'else w/('hawk_choice'if name.startswith('hawk_join')else 'hawk_join_lower')/'final.mss','observer':d/'observer.lua','runner_py':Path(__file__).with_name('run_probe.py'),'job':d/'job.lua','config':w/'configs'/('hawk_join.json'if name=='hawk_join_lower'else name+'.json')}
        for key,info in ident['inputs'].items():require(sha(paths[key])==info['sha256']and paths[key].stat().st_size==info['bytes'],name+'/'+key+' input identity')
        writes=[]
        for line in (d/'native_party_writes.tsv').read_text().splitlines():
            q=line.split('\t');regs={k:int(v)for k,v in (x.split('=',1)for x in q[3:])};writes.append((int(q[0]),int(q[1],16),int(q[2],16),regs))
        q={'setup':(d/'setup.ram').read_bytes(),'final':(d/'final.ram').read_bytes(),'rows':trace(d/'trace.tsv'),'result':json.loads((d/'result.json').read_text()),'writes':writes,'fixture':config.get('fixture',[])}
        for key,file in [('native','native_dialogue.ram'),('classifier_entry','classifier_entry.ram'),('classifier_return','classifier_return.ram')]:
            if (d/file).exists():q[key]=(d/file).read_bytes()
        cases[name]=q;executions[name]={'exit_code':0,'diagnostics':0,'inputs':ident['inputs'],'result':q['result'],'fixture_writes':q['fixture']}
        for p in sorted(d.iterdir()):
            if p.is_file():artifacts[str(p.relative_to(w))]={'bytes':p.stat().st_size,'sha256':sha(p)}
    comparison=semantic(cases)
    negatives=[]
    mutations=[('party_count',lambda c:c['hawk_join_lower'].__setitem__('final',c['hawk_join_lower']['final'][:0x119d]+bytes([1])+c['hawk_join_lower']['final'][0x119e:])),('native_writer',lambda c:c['hawk_join_lower']['writes'][-1][3].__setitem__('pc',0)),('extra_fixture',lambda c:c['hawk_join_lower'].__setitem__('fixture',[[0x119d,2]])),('wrong_classifier',lambda c:next(r for r in c['eligible_cancel']['rows']if r['tag']=='CLASSIFIER_RETURN').__setitem__('a','0')),('wrong_stride',lambda c: [r.__setitem__('scan_x','000A')for r in c['eligible_cancel']['rows']if r.get('stone')=='E0']),('battle',lambda c:c['eligible_cancel']['result'].__setitem__('battles',1)),('storage',lambda c:c['eligible_cancel']['result'].__setitem__('stores',1)),('missing_control_cpu',lambda c:next(r for r in c['missing_original']['rows']if r['tag']=='NATIVE_DIALOGUE').__setitem__('a','999'))]
    for name,mutate in mutations:
        bad=copy.deepcopy(cases);mutate(bad)
        try:semantic(bad)
        except ValueError:negatives.append(name)
        else:raise ValueError('negative accepted '+name)
    report={'status':'BOUNDED_INITIALIZED_SECOND_MEMBER_E0_GATE_CANCEL_PASS','base_commit':'4916aa829b859f539a04153fc72d6b5b9ba154c3','candidate_sha256':CANDIDATE,'rom_change_bytes':0,'party_source':'Native adjacent Hawk recruitment: original0204→0232→0230, lower invite choice; full128-byte member initialization at00:C3A7 and119D increment at00:C3E4. Source map02 post-LOAD state retains historical save-position/checksum fixture lineage.','initial_item_fixture':'Only E0,count1 moves from bag record1 to second-member finger00CF/D0; no native equipment-menu/recalculation claim. Original E0 class0D matches verified native finger class.','missing_control':'Remove only second-member E0,count1 toFF,00; paired original SFC + identical311-byte counter helper.','comparison':comparison,'executions':executions,'semantic_negatives':negatives,'private_artifacts':artifacts,'limits':['One genuine two-member party/map02/42:56/one required stone; not full-party or all-map coverage.','No battle/reward/menuSAVE matrix, story continuity, music adjustment, final RAM/layout/BPS or Unit9-wide completion.','Raw result awards means entry21:C200 qualification helper, not actual grant: cancel enters once, storage0 and inventory unchanged.','Development hawk_join run selected refusal because a one-shot choice-entry callback did not recur after resuming an already waiting state; retained as non-join history. Corrected input-only continuation is hawk_join_lower.','All six observed runs exit0/diagnostics0; prior project diagnostic exceptions are unchanged.','Historical FF20..FF41 remains PoC-only; runtime binary/source provenance unproved.']}
    report['tools']={n:{'bytes':Path(__file__).with_name(n).stat().st_size,'sha256':sha(Path(__file__).with_name(n))}for n in ('check_second_member.py','probe.lua','run_probe.py')}
    dest=w/'evidence.json'
    if a.verify_only:require(json.loads(dest.read_text())==report,'saved aggregate equality');print('VERIFY_ONLY_COMPLETE_REPORT_AND_PAYLOAD_PASS')
    else:dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(report['status'])
    print('8 semantic negatives rejected; 6 retained executions; 3 main cases; native pair15 used-stack bytes')
if __name__=='__main__':main()
