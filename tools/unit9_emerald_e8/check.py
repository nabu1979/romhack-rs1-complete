#!/usr/bin/env python3
"""Hash-pinned saved evidence and semantic checks; works with Python -O."""
import argparse,copy,json
from pathlib import Path
from fixture import PARENT,ORIGINAL,WSC,STATE,CORE,RUNNER,OFFSET,require,sha,build
from replay import CASES,buttons,lua
FIXED='2f6ae88efc1bdc399c0520022aeb2f69e1e210b47aca4466c0a8fa4bde1f631f'
def rows(p):
    out=[]
    for line in p.read_text().splitlines():
        v=line.split('\t');out.append(dict(frame=int(v[0]),tag=v[1],**dict(x.split('=',1)for x in v[2:])))
    return out

def semantics(data):
    result={}
    for name in CASES:
        c=data[name];bag=name.startswith('bag');item=0xbe if name.startswith('be')else 0xe8
        fixed=name.endswith('fixed');res=0x8000 if name.startswith('be')or(fixed and not bag)else 0
        source,setup,final=c['source'],c['setup'],c['final'];ts=c['rows'];r=c['result']
        inv=bytes([item,1,0x26,1,0xe0,1,0xe1,1,0xe2,1,0xe3,1,0xe6,1,0xe9,1]+[255]*112)
        expected=bytearray(source);expected[0x101d:0x109d]=inv
        require(setup==expected,name+' setup changes only explicit bag')
        require(source[0x119d]==1 and source[0x45:0x63]==bytes([255])*30 and source[0x10f9]==13,name+' source contract')
        require(r['result']=='EQUIPMENT_MENU_DONE'and r['frames']==660 and r['inputs']>0 and r['scope']=='0000',name+' menu complete')
        require(setup[0x1ff00:0x1ff42]==final[0x1ff00:0x1ff42]==bytes(66),name+' inactive context')
        require(final[0x10f9]==13 and final[0x100b:0x100d]==bytes.fromhex('6205')and final[0x119d]==1,name+' progress position party')
        require(final[0x66:0x6c]==bytes([0,0,res&255,res>>8,0,0]),name+' derived fields')
        eq=bytearray(setup[0x45:0x63]);moved=bytearray(inv)
        if not bag:eq[:2]=bytes([item,1]);moved[:2]=bytes([255,0])
        require(final[0x45:0x63]==eq and final[0x101d:0x109d]==moved,name+' exact native movement')
        paths=[v['vm']for v in ts if v['tag']=='EQUIPMENT_VM']
        if bag:require(not paths and final[:128]==setup[:128],name+' bag is not equipment')
        else:
            offset=0xedc80+item*5;first=0x18 if res else 8
            require(any(v['tag']==f'ITEM_READ_{offset:06X}_{first:02X}'and v['pc']=='00:E477'for v in ts),name+' original VM definition read')
            require('1D:D5CB'in paths and ('1D:D60F'in paths)==bool(res),name+' class branch')
            writes=[v for v in ts if v['tag']=='FIELD_WRITE_0069_80']
            require(bool(writes)==bool(res),name+' high resistance OR')
            if res:require(all(v['pc']=='00:E0F3' and v['vm']=='1D:D61E'for v in writes),name+' native OR writer')
            b=data[name+'_battle'];bs,bf=b['setup'],b['final'];br=b['result'];bt=b['rows']
            require(bs==b['source'],name+' no battle injection')
            require(bs[:128]==final[:128]and bs[0x101d:0x109d]==final[0x101d:0x109d],name+' native equipped source')
            require(br['result']in ('INITIALIZED_BATTLE','INITIALIZED_COMMAND_WAIT')and br['scope']=='5A05'and br['inputs']>0,name+' initialized battle')
            require(sum(v['tag']=='NATIVE_BATTLE_START'for v in bt)==1 and any(v['tag']=='CHOICE_WAIT'for v in bt),name+' natural acceptance entry')
            require(bf[0x16066:0x1606c]==final[0x66:0x6c],name+' exact actor transfer')
            require(bf[:128]==final[:128]and bf[0x101d:0x109d]==final[0x101d:0x109d]and bf[0x10f9]==13,name+' character bag progress preserved')
            require(int.from_bytes(bf[0x17010:0x17012],'little')==40000,name+' enemy maxHP')
            require(any(v['tag']==f'ACTOR_WRITE_16069_{res>>8:02X}'for v in bt),name+' native transfer write')
        result[name]={'head_slot':'0045/0046'if not bag else None,'field_66_6B':final[0x66:0x6c].hex(),'native_transfer':not bag,'frames':r['frames']}
    for kind in ('e8','be','bag'):
        p=data[kind+'_parent']['final'];f=data[kind+'_fixed']['final']
        diff=[i for i,(a,b)in enumerate(zip(p[:128],f[:128]))if a!=b]
        require(diff==([0x69]if kind=='e8'else []),kind+' paired character differences')
        require(p[0x101d:0x109d]==f[0x101d:0x109d],kind+' paired bag')
        require([i for i,(x,y)in enumerate(zip(p,f))if x!=y]==([0x69,0x13c9]if kind=='e8'else []),kind+' full menu WRAM exact differences')
        if kind!='bag':
            pb=data[kind+'_parent_battle']['final'];fb=data[kind+'_fixed_battle']['final']
            require(pb[0x16066:0x1606c]==p[0x66:0x6c]and fb[0x16066:0x1606c]==f[0x66:0x6c],kind+' paired transfer')
            require([i for i,(x,y)in enumerate(zip(pb,fb))if x!=y]==([0x69,0x16069]if kind=='e8'else []),kind+' full battle WRAM exact differences')
    return result

def main():
    ap=argparse.ArgumentParser()
    for k in ('parent','original','wsc','state','core','runner','independent','work'):ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');a=ap.parse_args();w=a.work.resolve();tool=Path(__file__).resolve().parent
    for k,h in [('parent',PARENT),('original',ORIGINAL),('wsc',WSC),('state',STATE),('core',CORE),('runner',RUNNER),('independent',FIXED)]:require(sha(getattr(a,k).read_bytes())==h,k+' pin')
    p=a.parent.read_bytes();orig=a.original.read_bytes();official=a.wsc.read_bytes();fixed,m=build(p,official)
    require(sha(fixed)==FIXED and(w/'fixed.sfc').read_bytes()==fixed and a.independent.resolve()!=(w/'fixed.sfc').resolve(),'independent builds')
    require(json.loads((w/'build.json').read_text())==m,'build manifest')
    # Native menu: BIT #08, AND #07, CMP selected armor index at1614.
    anchors=[(0x2837,0x2846,'BF00DF1D8908F0272907CD1416D020'),(0xed5cb,0xed5e6,'C1000CC9C5301F021ED6C1300CC9C5301F02FBD5C1100CC9C5301F'),(0xed60f,0xed61e,'20962CF2E368001F80968C9626CA1F')]
    require(p[0xed54d:0xed626]==fixed[0xed54d:0xed626]==orig[0xed54d:0xed626],'entire original equipment VM unchanged')
    for lo,hi,h in anchors:require(orig[lo:hi]==bytes.fromhex(h)and p[lo:hi]==orig[lo:hi]and fixed[lo:hi]==orig[lo:hi],f'original anchor {lo:06X}')
    require(orig[0xee09f]&15==p[OFFSET]&15==8 and fixed[OFFSET]&7==0,'E8 class08 head index0; native D3 comparator')
    require(orig[0xee036:0xee03b]==fixed[OFFSET:OFFSET+5]==official[0x1d5098:0x1d509d],'BE/E8 definition equality')
    data={};execution={};files={}
    names=[n for c in CASES for n in ([c]if c.startswith('bag')else[c,c+'_battle'])]
    for name in names:
        d=w/name;i=json.loads((d/'identity.json').read_text());fixedcase=name.replace('_battle','').endswith('fixed');battle=name.endswith('_battle');base=name.removesuffix('_battle');bag=base.startswith('bag');item=0xbe if base.startswith('be')else 0xe8
        require(i['exit_code']==0,name+' process')
        for k,h in [('rom',FIXED if fixedcase else PARENT),('core',CORE),('runner',RUNNER),('observer',sha((tool/'probe.lua').read_bytes()))]:require(i[k]['sha256']==h,name+' '+k)
        state=w/base/'final.mss'if battle else a.state.resolve();require(i['state']['sha256']==sha(state.read_bytes()),name+' state')
        require((d/'observer.lua').read_bytes()==(tool/'probe.lua').read_bytes(),name+' observer')
        require(i['job']['sha256']==sha((d/'job.lua').read_bytes()),name+' job hash')
        cfg=dict(output=str(d),state=str(state),mode='battle'if battle else'equip',item=item)
        if battle:cfg.update(buttons=[[t,t+2,'b']for t in (10,40,70,100,130)]+[[180,184,'down']],frames=900)
        else:cfg.update(inventory=[item,1,0x26,1,0xe0,1,0xe1,1,0xe2,1,0xe3,1,0xe6,1,0xe9,1]+[255]*112,buttons=buttons(not bag),frames=660,shot=490)
        # Dictionary order is irrelevant; compare exact original generated order.
        if not battle:cfg=dict(output=cfg['output'],state=cfg['state'],mode=cfg['mode'],inventory=cfg['inventory'],item=item,buttons=cfg['buttons'],frames=660,shot=490)
        require((d/'job.lua').read_text()=='return '+lua(cfg)+'\n',name+' exact ordinary input plan')
        log=(d/'runner.log').read_text();require(not any(x in log for x in ('stack traceback','must be called','LuaException','Script failed')),name+' Lua')
        require(i['diagnostic_count']==log.count('Uninitialized memory read'),name+' retained diagnostics')
        data[name]={n:(d/(n+'.ram')).read_bytes()for n in ('source','setup','final')};data[name].update(rows=rows(d/'trace.tsv'),result=json.loads((d/'result.json').read_text()))
        require(all(len(data[name][k])==0x20000 for k in ('source','setup','final')),name+' RAM length')
        execution[name]={'exit_code':0,'diagnostic_count':i['diagnostic_count'],'frames':data[name]['result']['frames'],'source_state_sha256':i['state']['sha256']}
        for f in sorted(d.iterdir()):
            if f.is_file():files[str(f.relative_to(w))]={'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}
    result=semantics(data)
    mutations=[('missing_resistance',lambda d:d['e8_fixed'].__setitem__('final',d['e8_parent']['final'])),('missing_VM_read',lambda d:d['e8_fixed'].__setitem__('rows',[v for v in d['e8_fixed']['rows']if not v['tag'].startswith('ITEM_READ_')])),('missing_native_OR',lambda d:d['e8_fixed'].__setitem__('rows',[v for v in d['e8_fixed']['rows']if v['tag']!='FIELD_WRITE_0069_80'])),('forced_setup',lambda d:d['e8_fixed'].__setitem__('setup',bytes([1])+d['e8_fixed']['setup'][1:])),('actor_transfer',lambda d:d['e8_fixed_battle'].__setitem__('final',d['e8_parent_battle']['final'])),('missing_choice',lambda d:d['e8_fixed_battle'].__setitem__('rows',[v for v in d['e8_fixed_battle']['rows']if v['tag']!='CHOICE_WAIT'])),('control_altered',lambda d:d['be_fixed'].__setitem__('final',d['e8_parent']['final'])),('bag_equipped',lambda d:d['bag_fixed'].__setitem__('final',d['e8_fixed']['final']))]
    negatives=[]
    for name,mut in mutations:
        case=copy.deepcopy(data);mut(case)
        try:semantics(case)
        except ValueError:negatives.append(name)
        else:raise ValueError('accepted negative '+name)
    for name,k in [('parent_one_byte',0),('parent_truncated',1),('wsc_one_byte',2)]:
        bad=bytearray(p if k<2 else official)
        if k==1:bad.pop()
        else:bad[OFFSET if k==0 else 0x1d5098]^=1
        try:build(bytes(bad)if k<2 else p,official if k<2 else bytes(bad))
        except ValueError:negatives.append(name)
        else:raise ValueError('accepted builder negative '+name)
    report={'status':'BOUNDED_E8_NATIVE_EQUIPMENT_TRANSFER_PASS','base_commit':'cf1f6e820d46e2bb5e031957c5488eb639ed9c3d','build':m,'independent_builds':2,'runtime_pins':{'core':CORE,'runner':RUNNER,'initial_state':STATE,'original':ORIGINAL,'wsc':WSC},'slot_evidence':'Original00:A837 uses bit08 then low3bits equal selected slot1614. E8 lowclass08 => index0, head0045/46. Pixels show head label and Emerald equipped. Existing native D3 is also class08; native BE exact five-byte control.','initial_writes':'Menu preparation writes exactly128 bytes101D..109C: item,count1;26/E0/E1/E2/E3/E6/E9 each count1;remaining112bytesFF. No progress/equipment/derived-field/actor writes. Battle runs write no RAM.','cases':result,'paired_full_WRAM_differences':{'e8_menu':['00069:00>80','013C9:08>18'],'e8_battle':['00069:00>80','16069:00>80'],'be_menu':[],'be_battle':[],'bag_menu':[]},'executions':execution,'semantic_and_builder_negatives':negatives,'private_artifacts':files,'tools':{n:sha((tool/n).read_bytes())for n in ('fixture.py','replay.py','probe.lua','check.py')},'limits':['Initial bag fixture, not native Emerald acquisition. Existing06CD-warp/approach endpoint lineage; no new warp or long traversal.','One member/mapAA/head slot; field defense0 remains0. Native computation and battle transfer only, no damage/status/immunity name, all-effects or WSC live-behavior equivalence.','All other ROM bytes identical including music/helpers/other stones. Historical results remain tied to earlier hashes; no latest global regression claim.','Other six official0x10 differences E0/E2/E3/E5/E6/E7 remain data facts, adoption pending; unchanged.','Unit9 remains in progress; legacy PoC and Unit10 final architecture/layout/BPS require separate approval.','Process uninitialized-read diagnostic counts are retained per execution, separately from functional boundary equality. Diagnostics are not localized to the saved boundary and their cause is not resolved.','Debugger access metadata not restored with savestates; recorded process diagnostics and main-CPU snapshot boundaries are separate from asynchronous stop. Runtime binary/source provenance not established.']}
    path=w/'evidence.json'
    if a.verify_only:require(json.loads(path.read_text())==report,'saved aggregate equality')
    else:path.write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],len(names),'runs',len(files),'artifacts',len(negatives),'negatives',sum(v['diagnostic_count']for v in execution.values()),'diagnostics')
if __name__=='__main__':main()
