#!/usr/bin/env python3
"""Bounded actor06 hide evidence validator; explicit checks survive python -O."""
import argparse,copy,json
from pathlib import Path
from fixture import PARENT,ORIGINAL,WSC,STATE,CORE,RUNNER,STONES,build,require,sha
from replay import CASES,config,lua
FIXED='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
def rows(p):
    out=[]
    for l in p.read_text().splitlines():
        c=l.split('\t');out.append(dict(frame=int(c[0]),tag=c[1],**dict(x.split('=',1)for x in c[2:])))
    return out
def changes(a,b,start=0,end=None):return [i for i in range(start,len(a)if end is None else end)if a[i]!=b[i]]
def detail(b):
    return dict(position=b[0x100b:0x100d].hex(),map=b[0x15e0:0x15e2].hex(),mage_position=b[0x1133:0x1135].hex(),mage_command_cursor=b[0x116b],B8=b[0x10f9]>>4,B9=b[0x10f9]&15,AA=b[0x10f2]>>4,boat=b[0x1015:0x1019].hex(),request_mode=b[0x180a:0x180c].hex(),request_flags=b[0x18f6:0x18f8].hex(),scope=b[0x1ff10:0x1ff12].hex(),context=b[0x1ff20:0x1ff42].hex(),party_count=b[0x119d],depth=b[0x129b],mode=b[0x1684])
def semantics(data):
    summary={}
    for name,c in data.items():
        a,b=c['setup'],c['final'];rs=c['rows'];result=c['result'];acc=name.startswith('accept');fixed=name.endswith('fixed')
        def tags(n):return [v for v in rs if v['tag']==n]
        require(len(a)==len(b)==0x20000,name+' RAM size')
        require(result['result']=='RETURN'and result['waits']==2,name+' normal completed two-choice conversation')
        require(len(tags('NPC_CALL'))==len(tags('NPC_RETURN'))==len(tags('EVENT_ENTRY'))==1,name+' single native02D0 conversation')
        require(tags('NPC_CALL')[0]['x']==tags('EVENT_ENTRY')[0]['x']=='02D0',name+' original entry')
        require(tags('NPC_CALL')[0]['selected']=='06'and a[0x1488:0x148a]==bytes.fromhex('d002'),name+' actor06 native event02D0')
        require(tags('NPC_CALL')[0]['frame']==223,name+' same approach')
        require(b[0x100b:0x100d]==bytes.fromhex('754a')and b[0x15e0:0x15e2]==bytes.fromhex('f910'),name+' hero fixed on same map')
        require(b[:0x300]==a[:0x300],name+' all six character records unchanged')
        for lo,hi in((0x1015,0x1019),(0x1099,0x109d),(0x10f3,0x10f9),(0x10fa,0x1100),(0x119d,0x119e),(0x1ff20,0x1ff42)):
            require(b[lo:hi]==a[lo:hi],name+f' invariant {lo:05X}')
        require(b[0x1015:0x1019]==bytes.fromhex('e5061d30'),name+' parked-record retained')
        require(b[0x10f9]==(0x2d if acc else 0x1d)and b[0x10f2]==0x2d,name+' exact B8/B9/AA')
        expected_bag=bytes([255])*124 if acc else a[0x101d:0x1099]
        require(b[0x101d:0x1099]==expected_bag,name+' eight-stone outcome')
        require(b[0x180a:0x180c]==b[0x18f6:0x18f8]==b[0x1ff10:0x1ff12]==bytes(2)and b[0x1ff20:0x1ff42]==bytes(34)and b[0x129b]==b[0x1684]==0,name+' quiescent closed request/context')
        ret=tags('NPC_RETURN')[0]['frame'];require(result['frames']==ret+60,name+'60-frame idle')
        require(all(v['tag']=='INPUT_none'for v in rs if v['tag'].startswith('INPUT_')and v['frame']>=ret),name+' no inputs after return')
        require(all(v['boat']=='E5061D30'for v in rs),name+' boat throughout')
        removed=[v for v in rs if v['tag'].startswith('COMMON_15_PTR_')]
        require([v['tag']for v in removed]==([f'COMMON_15_PTR_{0x101d+2*i:04X}'for i in range(8)]if acc else []),name+' exact native removals')
        require(len(tags('STAGE_WRITE'))==(1 if acc else 0),name+' stage writes')
        require(b[0x1133:0x1135]==(bytes.fromhex('7f7f')if acc and fixed else bytes.fromhex('7549')),name+' mage outcome')
        coord=[v for v in rs if v['tag'].startswith('MAGE_COORD_WRITE_')]
        if acc and fixed:
            require([v['tag']for v in coord]==['MAGE_COORD_WRITE_11133_7F','MAGE_COORD_WRITE_11134_7F'],name+' two reported native CPU-mirror coordinate writes')
            require(all(v['pc']=='01:C43D'and v['a']=='7F7F'and v['x']=='000C'and v['depth']=='01'and v['scope']=='5A20'for v in coord),name+' original native writer and active child')
            for tag in ('MARK_hide','MARK_child','MARK_loss','MARK_wake'):require(len(tags(tag))==1,name+' exact dispatch '+tag)
            order=[rs.index(removed[-1]),rs.index(tags('MARK_hide')[0]),rs.index(tags('MARK_child')[0]),rs.index(coord[0]),rs.index(tags('MARK_loss')[0]),rs.index(tags('MARK_wake')[0]),rs.index(tags('STAGE_WRITE')[0]),rs.index(tags('NPC_RETURN')[0])]
            require(order==sorted(order)and len(set(order))==len(order),name+' erase/hide/sync/loss/wake/progress/end order')
            call=[v for v in tags('MAGIC_RESOLVER')if v['x']=='0174'];require(len(call)==1 and call[0]['depth']=='01'and call[0]['scope']=='5A20',name+' original0174 child resolved')
            ends=[v for v in tags('CHILD_END')if v['slot']=='1A:FA5F-FA5F'];returns=[v for v in tags('CHILD_RETURN')if v['slot']=='22:C289-C2CF']
            require(len(ends)==len(returns)==1 and ends[0]['depth']=='01'and returns[0]['depth']=='00'and returns[0]['scope']=='5A20',name+'0174 ordinary unwind returns overlay parent')
            require(returns[0]['frame']==tags('MARK_loss')[0]['frame'],name+' resumed loss same frame')
            before,after=c['hide'],c['loss']
            require(changes(before,after,0x1127,0x119d)==[0x1133,0x1134,0x116b],name+' exact actor-table changes across native hide')
            require(before[0x1133:0x1135]==bytes.fromhex('7549')and after[0x1133:0x1135]==bytes.fromhex('7f7f')and(before[0x116b],after[0x116b])==(1,4),name+' cursor is command progress')
            require(before[0x100b:0x100d]==after[0x100b:0x100d]==bytes.fromhex('754a'),name+' child keeps hero coordinates')
            require(after[0xa460:0xa464]==bytes.fromhex('03027f7f')and before[0xa300:0xa303]==bytes.fromhex('02e200')and after[0xa300:0xa303]==bytes.fromhex('02e000'),name+' original mage and player sync command buffers')
        else:require(not coord and not tags('ACTOR02'),name+' no hide outside fixed acceptance')
        if acc:require(tags('MARK_loss')[0]['frame']<tags('MARK_wake')[0]['frame']<tags('STAGE_WRITE')[0]['frame']<ret,name+' retained dialogue and B8 ordering')
        summary[name]=dict(initial=detail(a),final=detail(b),frames=result['frames'],return_frame=ret,removal_frame=removed[0]['frame']if removed else None,hide_frame=coord[0]['frame']if coord else None,loss_frame=tags('MARK_loss')[0]['frame']if acc else None,wake_frame=tags('MARK_wake')[0]['frame']if acc else None,progress_frame=tags('STAGE_WRITE')[0]['frame']if acc else None)
    p,f=data['decline_parent']['final'],data['decline_fixed']['final'];require(p==f,'decline entire WRAM exact equality')
    p,f=data['accept_parent']['final'],data['accept_fixed']['final']
    require(changes(p,f,0x1100,0x119e)==[0x1133,0x1134,0x114c,0x116b],'accept final exact actor differences including post-return wander')
    require((p[0x114c],f[0x114c])==(0x4a,0x49),'explicit actor12 post-return Y difference')
    for snap in ('loss','wake','npc_return'):
        p0,f0=data['accept_parent'][snap],data['accept_fixed'][snap]
        require(changes(p0,f0,0x1100,0x119e)==[0x1133,0x1134,0x116b],snap+' exact mage-only actor/control difference')
        require(p0[0x143e:0x147c]==f0[0x143e:0x147c],snap+' actor flags identical')
    require(changes(p,f,0x143e,0x147c)==[0x1450]and(p[0x1450],f[0x1450])==(0x58,0x59)and p[0x147c:0x14ba]==f[0x147c:0x14ba],'explicit actor12 post-return state difference; all event identities preserved')
    require(changes(p,f,0xa300,0xa600)==[0xa301,0xa460,0xa461,0xa462,0xa463],'only original player sync and mage command-buffer differences')
    return summary

def main():
    ap=argparse.ArgumentParser()
    for n in('parent','original','wsc','state','park','core','runner','independent','work'):ap.add_argument('--'+n,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');a=ap.parse_args();w=a.work.resolve();tool=Path(__file__).resolve().parent
    for k,h in(('parent',PARENT),('original',ORIGINAL),('wsc',WSC),('state',STATE),('core',CORE),('runner',RUNNER),('independent',FIXED)):require(sha(getattr(a,k).read_bytes())==h,k+' pin')
    parent,orig,official=a.parent.read_bytes(),a.original.read_bytes(),a.wsc.read_bytes();fixed,m=build(parent,orig,official)
    require(sha(fixed)==FIXED and (w/'fixed.sfc').read_bytes()==fixed and a.independent.resolve()!=(w/'fixed.sfc').resolve(),'two independent builds')
    require(json.loads((w/'build.json').read_text())==m,'build manifest')
    source=a.state.with_suffix('.ram').read_bytes();park=a.park.read_bytes()[0x1015:0x1019];data={};files={};execution={}
    for name in CASES:
        d=w/name;i=json.loads((d/'identity.json').read_text());isfixed=name.endswith('fixed');acc=name.startswith('accept');cfg=config(d,a.state.resolve(),source,park,m,acc,isfixed)
        require(i['exit_code']==0,name+'exit')
        for k,h in(('rom',FIXED if isfixed else PARENT),('state',STATE),('core',CORE),('runner',RUNNER),('observer',sha((tool/'probe.lua').read_bytes())),('job',sha((d/'job.lua').read_bytes())),('state_ram',sha(source)),('park_source',sha(a.park.read_bytes()))):require(i[k]['sha256']==h,name+' identity '+k)
        require((d/'observer.lua').read_bytes()==(tool/'probe.lua').read_bytes(),name+' exact observer');require((d/'job.lua').read_text()=='return '+lua(cfg)+'\n',name+' exact native input plan')
        log=(d/'runner.log').read_text();require(not any(v in log for v in('LuaException','stack traceback','Script failed','assertion failed')),name+' no runtime script errors')
        require(i['diagnostic_count']==log.count('Uninitialized memory read')==0,name+' diagnostics recorded')
        c={n:(d/(n+'.ram')).read_bytes()for n in('restored','setup','final')};require(c['restored']==source,name+' exact restoredRAM')
        expected=bytearray(source)
        for ad,v in cfg['setup']:expected[ad]=v
        require(c['setup']==expected and len(changes(source,expected))==9,name+' exactly9initial changed bytes')
        sw=(d/'setup_writes.tsv').read_text().splitlines();require(sw[0]=='address\tbefore\tafter'and len(sw)==131,name+'130declared writes')
        expected=bytearray(source)
        for line,(ad,v)in zip(sw[1:],cfg['setup']):require(line==f'{ad:05X}\t{expected[ad]:02X}\t{v:02X}',name+' exact setup write');expected[ad]=v
        require(expected==c['setup'],name+'setup replay')
        c.update(rows=rows(d/'trace.tsv'),result=json.loads((d/'result.json').read_text()))
        if acc:
            for n in(('hide','child','loss','wake','npc_return')if isfixed else('loss','wake','npc_return')):c[n]=(d/(n+'.ram')).read_bytes()
        data[name]=c;execution[name]={'exit_code':0,'diagnostic_count':i['diagnostic_count']}
        for f in sorted(d.iterdir()):
            if f.is_file():files[str(f.relative_to(w))]={'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}
    summary=semantics(data)
    def mutate(d,case,key,ad,v):
        b=bytearray(d[case][key]);b[ad]=v;d[case][key]=bytes(b)
    mutations=[('mage_not_hidden',lambda d:mutate(d,'accept_fixed','final',0x1133,0x75)),('wrong_native_writer',lambda d:[v.update(pc='21:FFFF')for v in d['accept_fixed']['rows']if v['tag'].startswith('MAGE_COORD_WRITE_')]),('missing_child_return',lambda d:d['accept_fixed'].__setitem__('rows',[v for v in d['accept_fixed']['rows']if not(v['tag']=='CHILD_RETURN'and v['slot'].startswith('22:'))])),('other_actor_moved',lambda d:mutate(d,'accept_fixed','loss',0x1135,0)),('hero_moved',lambda d:mutate(d,'accept_fixed','final',0x100b,0x76)),('B9_corrupt',lambda d:mutate(d,'accept_fixed','final',0x10f9,0x20)),('stone_left',lambda d:mutate(d,'accept_fixed','final',0x101d,0xe0)),('pending_request',lambda d:mutate(d,'accept_fixed','final',0x180a,4)),('decline_actor_changed',lambda d:mutate(d,'decline_fixed','final',0x1133,0x7f)),('wrong_sync_buffer',lambda d:mutate(d,'accept_fixed','loss',0xa301,0x10))]
    negatives=[]
    for name,fn in mutations:
        bad=copy.deepcopy(data);fn(bad)
        try:semantics(bad)
        except ValueError:negatives.append(name)
        else:raise ValueError('accepted negative '+name)
    for name,p,o,s in [('parent_changed',bytes([parent[0]^1])+parent[1:],orig,official),('parent_truncated',parent[:-1],orig,official),('official_changed',parent,orig,official[:-1]),('original_changed',parent,orig[:-1],official)]:
        try:build(p,o,s)
        except ValueError:negatives.append(name)
        else:raise ValueError('accepted builder negative '+name)
    idle={}
    for side in ('parent','fixed'):
        name='idle_'+side;d=w/name;case='accept_'+side;ids=json.loads((d/'identity.json').read_text());state=w/case/'npc_return.mss'
        require(ids['exit_code']==0,name+'process')
        cfg={'output':str(d),'state':str(state),'frames':60}
        require((d/'job.lua').read_text()=='return '+lua(cfg)+'\n',name+'exact neutral-input job')
        for k,h in(('rom',PARENT if side=='parent'else FIXED),('state',sha(state.read_bytes())),('core',CORE),('runner',RUNNER),('observer',sha((tool/'idle_probe.lua').read_bytes())),('job',sha((d/'job.lua').read_bytes()))):require(ids[k]['sha256']==h,name+'identity '+k)
        require((d/'observer.lua').read_bytes()==(tool/'idle_probe.lua').read_bytes(),name+'source')
        require((d/'restored.ram').read_bytes()==data[case]['npc_return'],name+'restored exact return snapshot')
        require((d/'final.ram').read_bytes()==data[case]['final'],name+'resume reproduces complete final WRAM')
        log=(d/'runner.log').read_text();require(ids['diagnostic_count']==log.count('Uninitialized memory read')==0,name+'diagnostics')
        ts=rows(d/'trace.tsv');writes=[v for v in ts if v['tag'].startswith('WRITE_')];times=[33,49]if side=='parent'else[15,31,46]
        expected=[]
        for j,t in enumerate(times):
            down=j%2==1;expected.extend([(t,'WRITE_01114C_'+('4A'if down else'49'),'01:CBE6'if down else'01:CC22'),(t,'WRITE_011450_'+('58'if down else'59'),'01:CC32')])
        require([(v['frame'],v['tag'],v['pc'])for v in writes]==expected,name+'exact original wandering writers and times')
        require(ts[-1]['frame']==60 and ts[-1]['tag']=='END',name+'bounded idle')
        idle[name]={'frames':60,'restored_full_WRAM_equal':True,'reproduced_final_full_WRAM_equal':True,'writes':writes,'diagnostic_count':0}
        execution[name]={'exit_code':0,'diagnostic_count':0}
        for f in sorted(d.iterdir()):
            if f.is_file():files[str(f.relative_to(w))]={'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}
    require(parent[0xcbe0:0xcc34]==fixed[0xcbe0:0xcc34]==orig[0xcbe0:0xcc34],'original actor12 native wandering writer bytes preserved')
    p,f=data['accept_parent']['final'],data['accept_fixed']['final'];diff=changes(p,f)
    report={'status':'BOUNDED_MAGIC_ACTOR06_FINAL_HIDE_PASS','base_commit':'32d47ca23ea236fc187548d866c0bff2e595dec2','build':m,'runtime_pins':{'state':STATE,'core':CORE,'runner':RUNNER,'original':ORIGINAL,'wsc':WSC},'executions':execution,'read_only_idle_replays':idle,'cases':summary,'negative_controls':negatives,'decline_full_WRAM_equal':True,'accept_actor_region_1100_119D_differences':[f'{i:05X}:{p[i]:02X}>{f[i]:02X}'for i in changes(p,f,0x1100,0x119e)],'accept_full_WRAM_differences':[f'{i:05X}:{p[i]:02X}>{f[i]:02X}'for i in diff],'private_artifacts':files,'tools':{n:sha((tool/n).read_bytes())for n in('fixture.py','replay.py','probe.lua','check.py','idle_replay.py','idle_probe.lua')},'visual_inspection':{'before':'accept_parent/final.png','after':'accept_fixed/final.png','result':'Mage sprite absent at former position; hero, six stationary NPCs and room remain rendered. Prepared endpoint, not a full story.'},'setup':'Same prepared mage_approach; AA0/B8=1/B9D/eight stones/authentic E5061D30 parked record transplanted at initialization.130 explicit writes,9changed bytes; no coordinates/actors/CPU/event cursor/choice/result writes. No subsequent test RAM writes.','interpretation':['4A0603027F7F queues original actor06 command02.01:C43D writes actual coordinates; reported callback address011133/011134 is native bank01 low-WRAM mirror of1133/1134.','0174 uses original4A2002E200/0F/01 to run native synchronization. Parent overlay survives ordinary depth0->1->0 return. Mage116B1->4 is commandcursor progress, not a visibilityflag. Player sync bufferA300..A302 changes from prior021000 to02E000 as original0174 processes.','At loss,wake,NPC_RETURN, paired1100..119D differs only at mage1133/1134 and116B, with actor flags143E..147B identical. After60idle frames, actor12 differs at114C4A>49 and145058>59; narrow read-only resumes record original native movement writers. This post-conversation difference is retained without asserting its ultimate timer cause. No actor freezing or compensation is added. All138finalWRAM differences are listed; fullWRAM equality is claimed only for decline.','Observer field actors is raw1127..1166; cursors is raw115F..117E. Those historical broad raw labels do not establish table geometry; checker uses exact native1165+actor cursor and actual RAM spans.'], 'limits':['Only actor06 final hide is added. WSC0407 initial16-byte animation, party07..12 choreography and CE-relative wake-display translation remain unimplemented. Fixed3024 remains unverified for direction0.','2MiB historical Unit9 fixture; newRAM0,9scriptbytes plus2accept-end operand bytes and checksum. Other stone/music/boat code unchanged; their old runtime results stay hash-specific.','Prepared nearby-mage state and explicit initial inventory/progress/parked-record setup. No new warp, long dungeon walk, natural F9-to-F4 propagation, complete story, SAVE or boat-return replay.','Four primary local native processes plus two60-frame read-only idle resumes and saved-artifact checks only; no full Magic or Unit9 PASS, no production layout conversion, Unit10 or BPS approval.','Mesen runtime hashes identify supplied binaries, not verified source-build provenance. Savestate restoration does not restore debugger access metadata; stop is asynchronous. No general diagnostic-causality claim.']}
    dest=w/'evidence.json'
    if a.verify_only:require(json.loads(dest.read_text())==report,'saved aggregate exact equality')
    else:dest.write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],'6runs',len(files),'artifacts',len(negatives),'negatives',len(diff),'acceptWRAM differences')
if __name__=='__main__':main()
