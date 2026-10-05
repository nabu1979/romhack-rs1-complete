#!/usr/bin/env python3
"""Temporary Unit9 coexistence; bank-aware source assembly, explicit private spans."""
import argparse,json
from pathlib import Path
import fixture,prefix_fixture as prefix
from fixture import need,sha
ACCEPT='e3cdbf8f925729f777985035da0491e833179dff7b74b3eaa2278bde1c816108'
RETURN='5bf9ac8ee48a03452281a1fb88760154df3ae1348d39fcce2df143aae35332bb'
BLOCKS=[(0xd200,0xddf4),(0xe100,0xe1c2),(0xe220,0xe2f0),(0xe980,0xe9aa),(0xea00,0xf440),(0xf440,0xf648),(0xf6e0,0xfaef),(0xfc00,0xfd49)]
def offset(bank,address):return bank*0x8000+(address&0x7fff)
def build(stable,original,base,wsc):
 need(sha(base)==RETURN,'return input identity');need(len(base)==len(stable)==0x200000,'2MiB inputs')
 prefix.CODE_BANK=0x21;prefix.DELEGATE=0xe800
 old,oldmeta=fixture.build(stable,original,'candidate');need(sha(old)==ACCEPT,'exact historical source rebuild')
 prefix.CODE_BANK=0x23;prefix.DELEGATE=0xdd00
 staged,m=fixture.build(stable,original,'candidate')
 prefix.CODE_BANK=0x21;prefix.DELEGATE=0xe800
 b=bytearray(base);edits=[]
 def edit(off,data,name):edits.append(dict(offset=off,bytes=len(data),name=name,before_sha256=sha(base[off:off+len(data)]),after_sha256=sha(data)));b[off:off+len(data)]=data
 # New bank was never allocated by any of the three fixtures.
 lo,hi=offset(0x23,0xd200),offset(0x23,0xfd49)
 for label,image in [('stable',stable),('acceptance',old),('return',base)]:need(image[lo:hi]==b'\xff'*(hi-lo),'free destination '+label)
 refs=[]
 for a,z in BLOCKS:
  src=offset(0x21,a);dst=offset(0x23,a);data=staged[src:src+z-a];before=old[src:src+z-a]
  deltas=[i for i,(x,y)in enumerate(zip(before,data))if x!=y]
  for i in deltas:
   # The only semantic change is final fallback E800 -> DD00; all other changes
   # are the bank byte of an explicit long opcode emitted by source assembler.
   if a+i==0xe1c0:need(before[i]==0xe8 and data[i]==0xdd,'fallback operand')
   else:need(before[i]==0x21 and data[i]==0x23 and i>=3 and data[i-3]in [0x22,0x5c,0xbf,0xdf,0x7f],'source long reference')
   refs.append(dict(bus=f'23:{a+i:04X}',old=before[i],new=data[i]))
  edit(dst,data,'relocated_acceptance_'+f'{a:04X}_{z:04X}')
 need(base[0x10e100:0x10e104]==bytes.fromhex('5c00dd21'),'return dispatch input')
 edit(0x10e100,bytes.fromhex('5c00e123'),'private_dispatch')
 need(base[0xcfc94:0xcfc96]==bytes(2)and wsc[0x50494:0x50496]==bytes.fromhex('b506'),'official group18/type0A descriptor')
 need(all(original[0xcfc80+2*i:0xcfc82+2*i]==wsc[0x50480+2*i:0x50482+2*i]for i in range(24)if i!=10),'other23 official descriptor words')
 need(stable[0x6ea00:0x6ec00]==original[0x6ea00:0x6ec00]and sha(original[0x6ea00:0x6ec00])=='037b6e919a54841d27fe0685e033a5844459c72aae651f168a3f74e0d48bd85d','existing graphics512')
 edit(0xcfc94,bytes.fromhex('b506'),'standing_art_descriptor')
 edit(0x114200,staged[0x114200:0x1143cd],'acceptance_event_data')
 for at,x,y in [(0x10e8ca,0xcf,0xcd),(0x10e8cf,0xc2,0xc3),(0x10e8ec,0xcd,0xcb),(0x10e8ed,0xc2,0xc3)]:need(base[at]==x,'fallback operand input');edit(at,bytes([y]),'acceptance_end_operand')
 need(b[0x10e8fe:0x10e900]==base[0x10e8fe:0x10e900]==bytes.fromhex('81ca'),'return cleanup preserved')
 edit(0x7fdc,bytes(4),'checksum');cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little');edits[-1]['after_sha256']=sha(b[0x7fdc:0x7fe0])
 allowed={i for e in edits for i in range(e['offset'],e['offset']+e['bytes'])};delta={i for i,(x,y)in enumerate(zip(base,b))if x!=y};need(delta<=allowed,'only declared edits')
 need(b[0x2172:0x2176]==base[0x2172:0x2176]==stable[0x2172:0x2176],'existing common hook');need(len(b)==0x200000,'no expansion')
 need(b[offset(0x23,0xe1b8):offset(0x23,0xe1c2)]==bytes.fromhex('c2307afa68285c00dd21'),'exact restored fallback')
 need(b[offset(0x23,0xe179):offset(0x23,0xe17c)]==bytes.fromhex('826415'),'departure relative branch')
 m.update(sha256=sha(b),status='TEMPORARY_UNIT9_COEXISTENCE_OFFLINE',return_parent_sha256=RETURN,acceptance_parent_sha256=ACCEPT,coexistence_edits=edits,relocated_blocks=BLOCKS,reference_deltas=refs,changed_from_return=len(delta),new_common_hook=False,new_persistent_RAM=0,art_descriptor=dict(offset=0xcfc94,before='0000',after='b506',existing_material_sha256=sha(original[0x6ea00:0x6ec00])),scope_markers=dict(acceptance='5a20',return_='5a21'))
 return bytes(b),m
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ['stable','original','base','wsc','out']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();b,m=build(*(getattr(a,k).read_bytes()for k in ['stable','original','base','wsc']));a.out.mkdir(parents=True,exist_ok=True);(a.out/'probe.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps({k:m[k]for k in ['sha256','changed_from_return','scope_markers']}))
