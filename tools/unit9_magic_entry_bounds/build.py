#!/usr/bin/env python3
"""Bounded Magic entry safety fix, rebuilt from exact public scene source."""
import argparse,json,struct
from pathlib import Path
import fixture,prefix_fixture as prefix
from prefix_fixture import sha,need
from gate_source import gate

BASE='d14ee70ab6bc235af365a2818bd96044af78b58f1bb88a33ae509e39c3e47134'
GATE='77f5d55551ffee14572751d7f7fd2c528cc291edf9af09a5e06119d8323ce184'
OLD_BLOCKS=[(0xd200,0xddf4),(0xe100,0xe1fe),(0xe220,0xe2f0),(0xe980,0xe9aa),(0xea00,0xf440),(0xf440,0xf648),(0xf6e0,0xfaef),(0xfc00,0xfd49)]
def off(a):return 0x118000+(a&0x7fff)

def build(base,stable,original,base_metadata):
    need(len(base)==0x200000 and sha(base)==BASE,'exact current2MiB candidate')
    need(base_metadata['sha256']==BASE,'base metadata identity')
    prefix.CODE_BANK=0x23;prefix.DELEGATE=0xdd00;prefix.MASK_B9=False
    old,om=fixture.build(stable,original,'candidate')
    for a,z in OLD_BLOCKS:
        need(old[0x100000+a:0x100000+z]==base[off(a):off(z)],'exact old scene source '+hex(a))
    need(old[0x114200:0x1143d7]==base[0x114200:0x1143d7],'old event exact')
    og,old_gate_labels=gate(False)
    need(len(og)==148 and sha(og)==GATE and base[0x10e000:0x10e094]==og,'old gate148 exact')
    prefix.MASK_B9=True
    staged,m=fixture.build(stable,original,'candidate')
    ng,gate_labels=gate(True)
    need(len(ng)==170 and ng[:4]==og[:4] and ng[26:]==og[4:],'only22-byte M8 preflight')
    need(ng[4:10]==bytes.fromhex('af0b107ec975') and ng[15:21]==bytes.fromhex('af0c107ec94a'),'long M8 x/y checks')
    pm=m['prefix_metadata'];opm=om['prefix_metadata']
    need(pm['bridge_bytes']==256 and pm['scene_bytes']==2628 and m['gateway_bytes']==1041 and m['controller_bytes']==3062,'exact bounded source sizes')
    need(pm['template_bytes']==opm['template_bytes']==520 and pm['registration_bytes']==208,'unchanged table/template sizes')
    need(staged[0x10f444:0x10f64c]==old[0x10f440:0x10f648],'frame templates exact relocated content')
    for j in range(13):
        a=old[0x10e220+16*j:0x10e230+16*j];b=staged[0x10e220+16*j:0x10e230+16*j]
        need(a[:4]==b[:4] and a[6:]==b[6:] and int.from_bytes(b[4:6],'little')==int.from_bytes(a[4:6],'little')+4,'only frame pointer+4 row'+str(j))
    blocks=[(0xd200,0xddf6),(0xe100,0xe200),(0xe220,0xe2f0),(0xe980,0xe9aa),(0xea00,0xf444),(0xf444,0xf64c),(0xf6e0,0xfaf1),(0xfc00,0xfd49)]
    old_owned={i for a,z in OLD_BLOCKS for i in range(off(a),off(z))}
    b=bytearray(base);edits=[]
    def edit(at,data,name):
        before=base[at:at+len(data)]
        if before==data:return
        edits.append(dict(offset=at,bytes=len(data),name=name,before_sha256=sha(before),after_sha256=sha(data)))
        b[at:at+len(data)]=data
    growth=[]
    for a,z in blocks:
        data=staged[0x100000+a:0x100000+z]
        for i in range(off(a),off(z)):
            if i not in old_owned:
                need(base[i]==255,'new byte must be verified FF '+hex(i));growth.append(i)
        edit(off(a),data,'scene_source_'+hex(a))
    need(base[0x10e094:0x10e0aa]==bytes([255])*22,'gate growth22 FF')
    edit(0x10e000,ng,'proposal_position_preflight_M8')
    spans=sorted((e['offset'],e['offset']+e['bytes'])for e in edits)
    need(all(x[1]<=y[0]for x,y in zip(spans,spans[1:])),'source block nonoverlap')
    old_tests=[];new_tests=[]
    for a,z in blocks:
        for needle,target,image in [(bytes.fromhex('adf910c91d'),old_tests,base),(bytes.fromhex('adf91029f0c910'),new_tests,b)]:
            start=off(a);end=off(z);at=start-1
            while True:
                at=image.find(needle,at+1,end)
                if at<0:break
                target.append(at)
    need(len(old_tests)==len(new_tests)==5,'five independent B8 nibble checks')
    need(all(bytes.fromhex('adf910c91d')not in b[off(a):off(z)]for a,z in blocks),'no fixed B9 comparisons remain')
    need(b[off(0xe300):off(0xe362)]==base[off(0xe300):off(0xe362)],'cue audio body unchanged')
    need(b[0x114200:0x1143d7]==base[0x114200:0x1143d7],'event script unchanged')
    need(b[0x2172:0x2176]==base[0x2172:0x2176] and b[0x201a:0x201e]==base[0x201a:0x201e],'common hooks unchanged')
    edit(0x7fdc,bytes(4),'checksum');cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    edits[-1]['after_sha256']=sha(b[0x7fdc:0x7fe0])
    allowed={i for e in edits for i in range(e['offset'],e['offset']+e['bytes'])}
    diff={i for i,(x,y)in enumerate(zip(base,b))if x!=y}
    need(diff<=allowed and all(0x7fdc<=i<0x7fe0 for i in diff if i<0x100000),'only declared private spans/checksum')
    need(len(b)==0x200000 and b[off(0xf64c):off(0xf6e0)]==bytes([255])*148,'2MiB and remaining148-byte FF gap')
    m.update(status='OFFLINE_MAGIC_ENTRY_BOUNDS_BUILT_NOT_RUNTIME_VALIDATED',sha256=sha(b),base_sha256=BASE,gate_labels=gate_labels,old_gate_labels=old_gate_labels,old_gate_bytes=148,gate_bytes=170,old_gate_sha256=GATE,template_relocation=4,relocated_blocks=blocks,cue_labels=base_metadata['cue_labels'],cue_sentinel=base_metadata['cue_sentinel'],cue_dark=base_metadata['cue_dark'],cue_restored=base_metadata['cue_restored'],edits=edits,changed_bytes=len(diff),added_owned_code_bytes=10,added_gate_bytes=22,new_common_hook=False,new_persistent_RAM=0,new_stack_bytes=0,guard_compare_offsets={'old':old_tests,'new':new_tests},growth_FF_bytes=len(growth)+22,limits=['Proposal addition remains limited to hero75:4A; other native contacts delegate before added transaction.','B9 is independent; arbitrary B9/position safety remains unproven.','No save format, refusal flag/filter, production layout or Unit10 change.'])
    return bytes(b),m

def main():
    p=argparse.ArgumentParser()
    for k in ['base','stable','original','base_metadata','out']:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
    a=p.parse_args();b,m=build(a.base.read_bytes(),a.stable.read_bytes(),a.original.read_bytes(),json.loads(a.base_metadata.read_text()))
    m['source_files']={n:sha((Path(__file__).parent/n).read_bytes())for n in ['build.py','gate_source.py','fixture.py','prefix_fixture.py']}
    a.out.mkdir(parents=True,exist_ok=False);(a.out/'probe.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps({k:m[k]for k in ['status','sha256','changed_bytes','growth_FF_bytes','new_stack_bytes']}))
if __name__=='__main__':main()
