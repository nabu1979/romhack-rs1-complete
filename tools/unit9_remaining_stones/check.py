#!/usr/bin/env python3
"""Hash-pinned, optimization-safe six-definition and native-class evidence checks."""
import argparse,copy,json
from pathlib import Path
from fixture import PARENT,ORIGINAL,WSC,STATE,CORE,RUNNER,CHANGES,OFFICIAL,offset,woffset,require,sha,build
from replay import CASES,KINDS,buttons,inventory,lua
FIXED='06ce7fe00e74321ffb7df2ccd0947494e4caf4d11dfd10fc9650ee18eb43e574'
HEAD='c662df324edc1ed2e2fcb100ddb0b1a52f21f65d2de9b84d5858c1883aae75d6'
def rows(p):
    out=[]
    for line in p.read_text().splitlines():
        v=line.split('\t');out.append(dict(frame=int(v[0]),tag=v[1],**dict(x.split('=',1)for x in v[2:])))
    return out

def semantics(data):
    result={};differences={}
    for name in CASES:
        kind=name.split('_')[0];item,slot=KINDS[kind];bag=kind=='bag';fixed=name.endswith('fixed')
        definition=bytes.fromhex(OFFICIAL[item-0xe0]);active=not bag and(fixed or item==0xe9)
        res=int.from_bytes(definition[1:3],'little')if active else 0
        defense=int.from_bytes(definition[3:5],'little')if not bag else 0
        field=defense.to_bytes(2,'little')+res.to_bytes(2,'little')+bytes(2)
        c=data[name];source,setup,final=c['source'],c['setup'],c['final'];ts=c['rows'];r=c['result']
        inv=bytes(inventory(item));expected=bytearray(source);expected[0x101d:0x109d]=inv
        require(setup==expected,name+' setup changes only explicit bag')
        require(source[0x119d]==1 and source[0x45:0x63]==bytes([255])*30 and source[0x10f9]==13,name+' source contract')
        require(r['result']=='EQUIPMENT_MENU_DONE'and r['frames']==660 and r['inputs']>0 and r['scope']=='0000',name+' menu complete')
        require(setup[0x1ff00:0x1ff42]==final[0x1ff00:0x1ff42]==bytes(66),name+' inactive context')
        require(final[0x10f9]==13 and final[0x100b:0x100d]==bytes.fromhex('6205')and final[0x119d]==1,name+' progress position party')
        require(final[0x66:0x6c]==field,name+' derived fields: '+final[0x66:0x6c].hex()+' expected '+field.hex())
        eq=bytearray(setup[0x45:0x63]);moved=bytearray(inv)
        if not bag:eq[slot*2:slot*2+2]=bytes([item,1]);moved[:2]=bytes([255,0])
        require(final[0x45:0x63]==eq and final[0x101d:0x109d]==moved,name+' exact native movement')
        paths=[v['vm']for v in ts if v['tag']=='EQUIPMENT_VM']
        if bag:require(not paths and final[:128]==setup[:128],name+' bag is not equipment')
        else:
            actual=bytes([definition[0]if active else definition[0]^0x10])+definition[1:]
            for j,v in enumerate(actual):
                require(any(x['tag']==f'ITEM_READ_{offset(item)+j:06X}_{v:02X}'and x['pc']in('00:E477','00:E486')for x in ts),name+f' native definition byte {j}')
            require(any(v['tag']==f'CLASS_CHECK_SLOT_{slot:02X}'and v['pc']=='00:A83B'and int(v['a'],16)&255==actual[0]for v in ts),name+' native class acceptance')
            require('1D:D5CB'in paths and('1D:D60F'in paths)==active,name+' original class branch')
            for a,val,pc in ((0x68,res&255,'00:E0E4'),(0x69,res>>8,'00:E0F3')):
                writes=[v for v in ts if v['tag']==f'FIELD_WRITE_{a:04X}_{val:02X}'and v['vm']=='1D:D61E']
                require(bool(writes)==active,name+' native OR writer '+hex(a))
                if active:require(all(v['pc']==pc for v in writes),name+' native OR CPU')
            b=data[name+'_battle'];bs,bf=b['setup'],b['final'];br=b['result'];bt=b['rows']
            require(bs==b['source'],name+' no battle injection')
            require(bs[:128]==final[:128]and bs[0x101d:0x109d]==final[0x101d:0x109d],name+' native equipped source')
            require(br['result']in('INITIALIZED_BATTLE','INITIALIZED_COMMAND_WAIT')and br['scope']=='5A05'and br['inputs']>0,name+' initialized battle')
            require(sum(v['tag']=='NATIVE_BATTLE_START'for v in bt)==1 and any(v['tag']=='CHOICE_WAIT'for v in bt),name+' natural acceptance entry')
            require(bf[0x16066:0x1606c]==field,name+' exact actor transfer')
            require(bf[:128]==final[:128]and bf[0x101d:0x109d]==final[0x101d:0x109d]and bf[0x10f9]==13,name+' character bag progress preserved')
            require(int.from_bytes(bf[0x17010:0x17012],'little')==40000,name+' enemy maxHP')
            for a,val in ((0x16068,res&255),(0x16069,res>>8)):
                require(any(v['tag']==f'ACTOR_WRITE_{a:05X}_{val:02X}'for v in bt),name+' native transfer write '+hex(a))
        result[name]={'item':f'{item:02X}','slot_index':slot if not bag else None,'equipment_record':f'{0x45+slot*2:04X}'if not bag else None,'field_66_6B':field.hex(),'native_transfer':not bag,'frames':r['frames']}
    for kind,(item,slot)in KINDS.items():
        p=data[kind+'_parent']['final'];f=data[kind+'_fixed']['final'];active=kind not in('e9','bag')
        mask=bytes.fromhex(OFFICIAL[item-0xe0])[1:3]
        expected=[0x68+j for j,v in enumerate(mask)if v]if active else[]
        md=[i for i,(a,b)in enumerate(zip(p,f))if a!=b]
        require(md==sorted(expected+([0x13c9]if active else[])+([0x1396,0x1649,0x164c]if kind=='e0'else[])),kind+' full menu WRAM exact differences')
        if kind=='e0':require([(p[i],f[i])for i in(0x1396,0x1649,0x164c)]==[(0x67,0x68),(0x67,0x68),(3,4)],'Ruby exact additional menu work values')
        differences[kind+'_menu']=[f'{i:05X}:{p[i]:02X}>{f[i]:02X}'for i in md]
        if kind!='bag':
            pb=data[kind+'_parent_battle']['final'];fb=data[kind+'_fixed_battle']['final']
            bd=[i for i,(a,b)in enumerate(zip(pb,fb))if a!=b]
            require(bd==expected+[i+0x16000 for i in expected],kind+' full battle WRAM exact differences')
            differences[kind+'_battle']=[f'{i:05X}:{pb[i]:02X}>{fb[i]:02X}'for i in bd]
    return result,differences

def main():
    ap=argparse.ArgumentParser()
    for k in('parent','original','wsc','state','core','runner','independent','head-evidence','work'):ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true');a=ap.parse_args();w=a.work.resolve();tool=Path(__file__).resolve().parent
    for k,h in [('parent',PARENT),('original',ORIGINAL),('wsc',WSC),('state',STATE),('core',CORE),('runner',RUNNER),('independent',FIXED),('head_evidence',HEAD)]:require(sha(getattr(a,k).read_bytes())==h,k+' pin')
    p=a.parent.read_bytes();orig=a.original.read_bytes();official=a.wsc.read_bytes();fixed,m=build(p,official)
    require(sha(fixed)==FIXED and(w/'fixed.sfc').read_bytes()==fixed and a.independent.resolve()!=(w/'fixed.sfc').resolve(),'independent builds')
    require(json.loads((w/'build.json').read_text())==m,'build manifest')
    head=json.loads(a.head_evidence.read_text());require(head['status']=='BOUNDED_E8_NATIVE_EQUIPMENT_TRANSFER_PASS'and head['build']['output_sha256']==PARENT,'established head evidence identity')
    for i,h in enumerate(OFFICIAL,0xe0):
        expected=bytes.fromhex(h);s=orig[offset(i):offset(i)+5]
        original_expected=bytes([expected[0]^0x10])+expected[1:]if i not in(0xe1,0xe9)else expected
        require(s==original_expected and fixed[offset(i):offset(i)+5]==official[woffset(i):woffset(i)+5]==expected,f'all original and official five bytes {i:02X}')
    anchors=[(0x2837,0x2846,'BF00DF1D8908F0272907CD1416D020'),(0xed5cb,0xed5e6,'C1000CC9C5301F021ED6C1300CC9C5301F02FBD5C1100CC9C5301F'),(0xed60f,0xed61e,'20962CF2E368001F80968C9626CA1F')]
    require(p[0xed54d:0xed626]==fixed[0xed54d:0xed626]==orig[0xed54d:0xed626],'entire original equipment VM unchanged')
    for lo,hi,h in anchors:require(orig[lo:hi]==bytes.fromhex(h)and p[lo:hi]==orig[lo:hi]and fixed[lo:hi]==orig[lo:hi],f'original anchor {lo:06X}')
    require(orig[0xec96c:0xec992]==p[0xec96c:0xec992]==fixed[0xec96c:0xec992],'prior E4 tested effect-consumer block unchanged')
    require(fixed[0xed900:0xedf00]==p[0xed900:0xedf00]==orig[0xed900:0xedf00],'original weapon definition region unchanged')
    data={};execution={};files={}
    names=[n for c in CASES for n in([c]if c.startswith('bag')else[c,c+'_battle'])]
    for name in names:
        d=w/name;i=json.loads((d/'identity.json').read_text());base=name.removesuffix('_battle');kind=base.split('_')[0];item,slot=KINDS[kind];fixedcase=base.endswith('fixed');battle=name.endswith('_battle');bag=kind=='bag'
        require(i['exit_code']==0,name+' process')
        for k,h in [('rom',FIXED if fixedcase else PARENT),('core',CORE),('runner',RUNNER),('observer',sha((tool/'probe.lua').read_bytes()))]:require(i[k]['sha256']==h,name+' '+k)
        state=w/base/'final.mss'if battle else a.state.resolve();require(i['state']['sha256']==sha(state.read_bytes()),name+' state')
        require((d/'observer.lua').read_bytes()==(tool/'probe.lua').read_bytes(),name+' observer')
        require(i['job']['sha256']==sha((d/'job.lua').read_bytes()),name+' job hash')
        if battle:cfg=dict(output=str(d),state=str(state),mode='battle',item=item,buttons=[[t,t+2,'b']for t in(10,40,70,100,130)]+[[180,184,'down']],frames=900)
        else:cfg=dict(output=str(d),state=str(state),mode='equip',inventory=inventory(item),item=item,buttons=buttons(slot,not bag),frames=660,shot=490)
        require((d/'job.lua').read_text()=='return '+lua(cfg)+'\n',name+' exact ordinary input plan')
        log=(d/'runner.log').read_text();require(not any(x in log for x in('stack traceback','must be called','LuaException','Script failed')),name+' Lua')
        require(i['diagnostic_count']==log.count('Uninitialized memory read'),name+' retained diagnostics')
        data[name]={n:(d/(n+'.ram')).read_bytes()for n in('source','setup','final')};data[name].update(rows=rows(d/'trace.tsv'),result=json.loads((d/'result.json').read_text()))
        require(all(len(data[name][k])==0x20000 for k in('source','setup','final')),name+' RAM length')
        execution[name]={'exit_code':0,'diagnostic_count':i['diagnostic_count'],'frames':data[name]['result']['frames'],'source_state_sha256':i['state']['sha256']}
        for f in sorted(d.iterdir()):
            if f.is_file():files[str(f.relative_to(w))]={'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}
    result,differences=semantics(data)
    def change(d,case,key,index,value):
        b=bytearray(d[case][key]);b[index]=value;d[case][key]=bytes(b)
    mutations=[('missing_mask',lambda d:change(d,'e0_fixed','final',0x68,0)),('missing_VM_read',lambda d:d['e2_fixed'].__setitem__('rows',[v for v in d['e2_fixed']['rows']if not v['tag'].startswith('ITEM_READ_')])),('missing_native_OR',lambda d:d['e6_fixed'].__setitem__('rows',[v for v in d['e6_fixed']['rows']if v['tag']!='FIELD_WRITE_0069_90'])),('forced_setup',lambda d:change(d,'e0_fixed','setup',0x68,0x44)),('wrong_slot',lambda d:change(d,'e2_fixed','final',0x4d,0xff)),('missing_class_check',lambda d:d['e2_fixed'].__setitem__('rows',[v for v in d['e2_fixed']['rows']if not v['tag'].startswith('CLASS_CHECK_')])),('actor_transfer',lambda d:change(d,'e6_fixed_battle','final',0x16069,0)),('missing_choice',lambda d:d['e0_fixed_battle'].__setitem__('rows',[v for v in d['e0_fixed_battle']['rows']if v['tag']!='CHOICE_WAIT'])),('control_altered',lambda d:change(d,'e9_fixed','final',0x69,0)),('bag_effect',lambda d:change(d,'bag_fixed','final',0x69,0x80)),('unrelated_WRAM',lambda d:change(d,'e2_fixed','final',0x1200,d['e2_fixed']['final'][0x1200]^1)),('wrong_defense',lambda d:change(d,'e6_fixed','final',0x66,2))]
    negatives=[]
    for name,mut in mutations:
        case=copy.deepcopy(data);mut(case)
        try:semantics(case)
        except ValueError:negatives.append(name)
        else:raise ValueError('accepted negative '+name)
    for name,k in [('parent_one_byte',0),('parent_truncated',1),('wsc_one_byte',2)]:
        bad=bytearray(p if k<2 else official)
        if k==1:bad.pop()
        else:bad[offset(0xe0)if k==0 else woffset(0xe0)]^=1
        try:build(bytes(bad)if k<2 else p,official if k<2 else bytes(bad))
        except ValueError:negatives.append(name)
        else:raise ValueError('accepted builder negative '+name)
    report={'status':'BOUNDED_SIX_OFFICIAL_DEFINITIONS_AND_REPRESENTATIVE_NATIVE_EQUIPMENT_PASS','base_commit':'c72f5afa82d657286667ed2205e2fed9dc67f65d','build':m,'independent_builds':2,'runtime_pins':{'core':CORE,'runner':RUNNER,'initial_state':STATE,'original':ORIGINAL,'wsc':WSC},'head_evidence_reused':{'sha256':HEAD,'path':'research/evidence/UNIT9_EMERALD_E8_2026-10-04.json','scope':'Established class08/head original-menu,8000 OR and battle transfer. No new head runtime claimed. Entire equipment VM and E8 definition remain identical.'},'slot_evidence':'Original00:A837 BIT08 / AND07 compares selected1614. Actual menu read/class check/native placement: E0 lowD index5/finger004F; E2 lowC index4/neck004D; E6 lowA index2/arms0049. Existing E9 neck control index4.','initial_writes':'Exactly128 bag bytes101D..109C only: test item,count1 then26/E0/E1/E2/E3/E6/E9/E5/E7,count1,remaining108bytesFF. No progress/equipment/resistance/stat/actor/PC/event/choice/result writes. Battle runs write no RAM.','cases':result,'paired_full_WRAM_differences':differences,'executions':execution,'semantic_and_builder_negatives':negatives,'private_artifacts':files,'tools':{n:sha((tool/n).read_bytes())for n in('fixture.py','replay.py','probe.lua','check.py')},'source_preservation':{'equipment_VM_sha256':sha(fixed[0xed54d:0xed626]),'prior_effect_consumer_EC96C_EC991_sha256':sha(fixed[0xec96c:0xec992]),'all_outside_six_plus_checksum_equal':True,'all_six_remaining_definition_bytes_and_masks_match_official':True,'E1_E9_already_official_E4_E8_previous_corrections_preserved':True,'E7_definition_not_event_weapon26':True},'limits':['Explicit initial bag possession, one member/mapAA/previous06CD-warp endpoint lineage. No new warp, acquisition event or continuous story proof.','Fresh native representatives E0/E2/E6 and unchanged E9 cover finger/neck/arms. Head contract reuses established E8 evidence plus identical common VM; E3/E5/E7 have static five-byte evidence, not fresh individual native runs.','All six add missing0x10 control bit without shifting any bits or changing the low equipment class. Existing two-byte mask/defense data remain untouched. E7 equipment definition is separate from event weapon26; no weapon stat or acquisition change.','Original effect calculation here means definition loading, original resistance OR into character68/69 and native actor transfer. Prior E4 effect-consumer result is reused only as a common-path precedent; no new incoming-damage test, effect/immunity names or WSC live equivalence is claimed.','Ruby menu also differs at1396/1649/164C in native work values, retained exactly without assigning an unproved cause. These additional values do not differ at the paired native battle boundary.',
        'All other ROM bytes unchanged, including music, shared code, helpers, event state, E4/E8. Prior tests remain historical at their hashes; not a latest whole-game regression.','Diagnostic counts retained per process; savestate-restored debugger access metadata and asynchronous stop are separate from functional snapshot equality. No diagnostic sweep or cause-resolution claim; old exceptions remain.','Unit9 remains in progress. Unit10 final architecture/layout/BPS require separate approval; Magic actor work is separate.']}
    path=w/'evidence.json'
    if a.verify_only:require(json.loads(path.read_text())==report,'saved aggregate equality')
    else:path.write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],len(names),'runs',len(files),'artifacts',len(negatives),'negatives',sum(v['diagnostic_count']for v in execution.values()),'diagnostics')
if __name__=='__main__':main()
