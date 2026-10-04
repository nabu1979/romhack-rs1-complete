#!/usr/bin/env python3
"""Six approved official stone control bits; no acquisition or stat redesign."""
import argparse,hashlib,json
from pathlib import Path
PARENT='2f6ae88efc1bdc399c0520022aeb2f69e1e210b47aca4466c0a8fa4bde1f631f'
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
STATE='0ece419c0de04622c435c7718242cf514317a9adab413a6b61135cff65c1796a'
CORE='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
CHANGES=(0xe0,0xe2,0xe3,0xe5,0xe6,0xe7)
OFFICIAL=('1d44800000','1880800000','1c10800000','1820800100','1d01800100','1d02800000','1a00900100','1800fe0000','1800800000','1c00900100')
def require(c,m):
    if not c:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def offset(i):return 0xedc80+i*5
def woffset(i):return 0x1d5070+(i-0xe0)*5
def build(p,w):
    require(len(p)==0x200000 and sha(p)==PARENT,'parent identity')
    require(len(w)==0x400000 and sha(w)==WSC,'WSC identity')
    b=bytearray(p);records={}
    for i,h in enumerate(OFFICIAL,0xe0):
        a=offset(i);o=woffset(i);official=bytes.fromhex(h);before=p[a:a+5]
        require(w[o:o+5]==official,f'official {i:02X}')
        expected=bytes([official[0]^0x10])+official[1:] if i in CHANGES else official
        require(before==expected,f'parent {i:02X}')
        if i in CHANGES:
            require(before[0]|0x10==official[0] and before[0]&0xf==official[0]&0xf,f'only add control bit {i:02X}')
            b[a]=official[0]
        records[f'{i:02X}']=dict(sfc_offset=f'{a:06X}',wsc_offset=f'{o:06X}',before=before.hex(),after=official.hex(),changed=i in CHANGES,low_class=f'{official[0]&15:02X}',mask=f'{int.from_bytes(official[1:3],"little"):04X}')
    b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535
    b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    diff=[i for i,(a,c)in enumerate(zip(p,b))if a!=c]
    require(set(diff)-set(range(0x7fdc,0x7fe0))=={offset(i)for i in CHANGES},'delta scope')
    require(sum(b)&65535==cs,'checksum')
    return bytes(b),dict(parent_sha256=sha(p),output_sha256=sha(b),bytes=len(b),records=records,changed_offsets=[f'{i:06X}'for i in diff],additional_allocation=0,all_other_bytes_unchanged=True)
def main():
    a=argparse.ArgumentParser()
    for n in ('parent','wsc','output','manifest'):a.add_argument('--'+n,type=Path,required=True)
    x=a.parse_args();b,m=build(x.parent.read_bytes(),x.wsc.read_bytes());x.output.write_bytes(b);x.manifest.write_text(json.dumps(m,indent=2)+'\n');print(m['output_sha256'])
if __name__=='__main__':main()
