#!/usr/bin/env python3
"""Bounded E8-only official definition delta, pinned current Unit9 input."""
import argparse,hashlib,json
from pathlib import Path
PARENT='737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248'
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
STATE='0ece419c0de04622c435c7718242cf514317a9adab413a6b61135cff65c1796a'
CORE='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
OFFSET=0xEE108
WSC_OFFSET=0x1D5098
def require(c,m):
    if not c:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def build(p,w):
    require(len(p)==0x200000 and sha(p)==PARENT,'parent identity')
    require(sha(w)==WSC,'WSC identity')
    require(p[OFFSET:OFFSET+5]==bytes.fromhex('08 00 80 00 00'),'E8 input')
    require(w[WSC_OFFSET:WSC_OFFSET+5]==bytes.fromhex('18 00 80 00 00'),'official E8')
    b=bytearray(p);b[OFFSET]=w[WSC_OFFSET];b[0x7fdc:0x7fe0]=bytes(4)
    cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    diff=[i for i,(a,c)in enumerate(zip(p,b))if a!=c]
    require(set(diff)<=set(range(0x7fdc,0x7fe0))|{OFFSET}and OFFSET in diff,'delta scope')
    require(b[OFFSET:OFFSET+5]==p[0xee036:0xee03b],'native BE exact control')
    return bytes(b),dict(parent_sha256=sha(p),output_sha256=sha(b),bytes=len(b),before='0800800000',after='1800800000',changed_offsets=[f'{i:06X}'for i in diff],additional_allocation=0,all_other_bytes_unchanged=True)
def main():
    a=argparse.ArgumentParser()
    for n in ('parent','wsc','output','manifest'):a.add_argument('--'+n,type=Path,required=True)
    x=a.parse_args();b,m=build(x.parent.read_bytes(),x.wsc.read_bytes());x.output.write_bytes(b);x.manifest.write_text(json.dumps(m,indent=2)+'\n');print(m['output_sha256'])
if __name__=='__main__':main()
