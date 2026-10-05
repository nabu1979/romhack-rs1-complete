#!/usr/bin/env python3
"""Temporary single confiscation cue; portable exact-input source rebuild."""
import argparse,json
from pathlib import Path
import fixture,prefix_fixture as prefix
from prefix_fixture import sha,need,Code,le
BASE='2096b6b17a66c508ab5f309811c22620d76ab3a1a39634990dba59f54272a802'
BLOCKS=[(0xd200,0xddf4),(0xe100,0xe220),(0xe220,0xe2f0),(0xe980,0xe9aa),(0xea00,0xf440),(0xf440,0xf648),(0xf6e0,0xfaef),(0xfc00,0xfd49)]
def off(a):return 0x118000+(a&0x7fff)
def build(base,stable,original,wsc,side):
 need(sha(base)==BASE and len(base)==0x200000,'exact coexistence2MiB input');need(side in ['candidate','control'],'side')
 need(sha(wsc)=='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412','WSC identity')
 need(wsc[0xa259f:0xa25c1].hex()=='461201ef1e0b46142014014614101401461420140146141014014614201408461410','official post-removal flash before hide')
 prefix.CODE_BANK=0x23;prefix.DELEGATE=0xdd00
 staged,m=fixture.build(stable,original,'candidate')
 need(base[off(0xe1c2):off(0xe100)+m['prefix_metadata']['bridge_bytes']]==b'\xff'*(m['prefix_metadata']['bridge_bytes']-0xc2),'gateway extension verified FF')
 b=bytearray(base);edits=[]
 def edit(at,data,name):
  edits.append(dict(offset=at,bytes=len(data),name=name,before_sha256=sha(base[at:at+len(data)]),after_sha256=sha(data)));b[at:at+len(data)]=data
 for a,z in [(a,0xe100+m['prefix_metadata']['bridge_bytes'] if a==0xe100 else z)for a,z in BLOCKS]:edit(off(a),staged[0x100000+a:0x100000+z],'acceptance_source_'+hex(a))
 need(base[0x1143cd:0x1143d7]==b'\xff'*10,'script expansion FF')
 edit(0x114200,staged[0x114200:0x1143d7],'event_single_cue10bytes')
 # The existing bank21 final-end dispatch delegates with exactly its original frame.
 for at,x,y in [(0x10e8ca,0xcd,0xd7),(0x10e8ec,0xcb,0xd5)]:need(base[at]==x,'old final-end operand');edit(at,bytes([y]),'existing_end_operand')
 q=Code(0xe300);q.mark('cue_entry');q.p('08c23048da5a8b0be220');q.p('ad0017');q.br('D0','fail');q.p('adad112902');q.br('D0','fail');q.p('adc016');q.br('D0','fail')
 # Caller status/A/X/Y/DB/DP and native request parameters have stack lifetime.
 q.p('ad031748ad021748');q.mark('audio_saved');q.jump('restore_parameters') if side=='control' else q.p('eaeaea')
 q.mark('packet_begin');q.p('a9018d0017a9968d0117a90f8d0217a92f8d0317');q.mark('driver_call');q.p('22048004');q.mark('native_return');q.p('ad0017');q.br('D0','fail');q.mark('restore_parameters');q.p('688d0217688d03172babc2307afa6828');q.mark('cue_return');q.p('6b');q.mark('fail');q.p('80fe')
 data=q.done();need(q.org+len(data)<=0xe400,'helper fits FF pocket');need(base[off(q.org):off(q.org)+len(data)]==b'\xff'*len(data),'verified original helper FF');edit(off(q.org),data,'owned_cue_audio')
 # Current inherited script contains no EE/EF requests: no stacked placeholder cue.
 need(base[0x114248:0x114280]==b''.join(bytes([0x40,0x19,sid,0,0xff,0x1e,0x15])for sid in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9]),'original eight removals')
 need(b[0x114280:0x114293]==bytes.fromhex('00ff0ff114010ff014014a0603027f7f1b0174'),'cue then preserved hide/sync')
 need(b[0x114200:0x1143d7]==base[0x114200:0x114280]+bytes.fromhex('00ff0ff114010ff01401')+base[0x114280:0x1143cd],'exact10byte insertion with dialogue/order preserved')
 spans=sorted((e['offset'],e['offset']+e['bytes'])for e in edits);need(all(x[1]<=y[0]for x,y in zip(spans,spans[1:])),'allocated edit nonoverlap')
 need(b[0xcfc94:0xcfc96]==bytes.fromhex('b506'),'art descriptor maintained')
 edit(0x7fdc,bytes(4),'checksum');cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little');edits[-1]['after_sha256']=sha(b[0x7fdc:0x7fe0])
 allowed={a for e in edits for a in range(e['offset'],e['offset']+e['bytes'])};diff={a for a,(x,y)in enumerate(zip(base,b))if x!=y};need(diff<=allowed,'exact edits only');need(len(b)==0x200000 and b[0x2172:0x2176]==base[0x2172:0x2176],'2MiB/commonhook unchanged')
 m.update(status='TEMPORARY_CONFISCATION_CUE_UNVERIFIED',side=side,sha256=sha(b),base_sha256=BASE,cue_labels={k:prefix.bus(v)for k,v in q.labels.items()},cue_sentinel=0xc280,cue_dark=0xc282,cue_restored=0xc28a,edits=edits,changed_bytes=len(diff),new_common_hook=False,new_persistent_RAM=0)
 return bytes(b),m
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['base','stable','original','wsc','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--side',choices=['candidate','control'],required=True);a=p.parse_args();b,m=build(*(getattr(a,n).read_bytes()for n in ['base','stable','original','wsc']),a.side);a.out.mkdir(parents=True,exist_ok=False);(a.out/'probe.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(m['sha256'])
