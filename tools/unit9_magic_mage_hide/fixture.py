#!/usr/bin/env python3
"""Nine-byte native actor06 hide/sync insertion; no predecessor rebuild."""
import argparse,hashlib,json
from pathlib import Path
PARENT='06ce7fe00e74321ffb7df2ccd0947494e4caf4d11dfd10fc9650ee18eb43e574'
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
STATE='8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4'
CORE='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
PROBE_PARENT='dc992232113ba9cfd835566e8a41ed84dc21ed5500ffa0fb0718ed9ac31e7cbf'
STONES=(0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9)
HIDE=bytes.fromhex('4a0603027f7f');INSERT=HIDE+bytes.fromhex('1b0174')
ACCEPT=bytes.fromhex('151015c3eec3eec3eeff8eb48faca2abf81098ad9bb6ab53ab9497b29fa3103f4496958f9e8ba258f812103f3da295bab78fb7ff98a2108bb895bab75892ffabb694a89657f8121540192600ff1e154019e000ff1e154019e100ff1e154019e200ff1e154019e300ff1e154019e400ff1e154019e600ff1e154019e900ff1e15130b98b79ef7f71096609ca26fc8ced1eac8cff6e8b6108c959eb89c95a8b899f71215130c3024108cf6b7ffaf91a19910949cff8b8d9f8f8db28f121529b8021115101500ff')
def require(x,m):
    if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def build(parent,original,wsc):
    for b,h,n in((parent,PARENT,'parent'),(original,ORIGINAL,'original'),(wsc,WSC,'wsc')):require(sha(b)==h,n+' identity')
    require(len(parent)==0x200000,'2 MiB')
    require(wsc[0xa25c1:0xa25c7]==HIDE,'official post-erase hide')
    require(original[0xdcfcc:0xdcfd2]==HIDE,'native02D0 hide')
    require(original[0xe25bb:0xe25c4]==INSERT,'native03FA hide+0174')
    require(original[0xd7a58:0xd7a5f]==bytes.fromhex('4a2002e2000f01'),'native0174')
    for lo,hi in((0x32ba,0x32e8),(0xc425,0xc45a),(0xd7a58,0xd7a5f),(0xdcfcc,0xdcfd2),(0xe25bb,0xe25c4)):
        require(parent[lo:hi]==original[lo:hi],f'original unchanged {lo:06X}')
    require(parent[0x114200:0x1142c6]==ACCEPT,'old accept bytes')
    require(parent[0x1142c6:0x114400]==bytes([255])*0x13a,'reserved script padding')
    k=ACCEPT.index(bytes.fromhex('130b98b79e'))
    require(ACCEPT[k-7:k]==bytes.fromhex('4019e900ff1e15'),'immediately after eighth native erase')
    fixed=bytearray(parent);new=ACCEPT[:k]+INSERT+ACCEPT[k:];fixed[0x114200:0x114200+len(new)]=new
    edits=[]
    for old,newseq in((bytes.fromhex('a9c68d9f12a9c28da012'),bytes.fromhex('a9cf8d9f12a9c28da012')),(bytes.fromhex('ad9c12c9c4c2'),bytes.fromhex('ad9c12c9cdc2'))):
        block=parent[0x10e100:0x10e21b];require(block.count(old)==1,'unique accept-end operand')
        off=0x10e100+block.index(old);fixed[off:off+len(old)]=newseq
        edits.extend(i for i in range(off,off+len(old))if parent[i]!=fixed[i])
    require(len(new)==207 and len(new)<0x200,'bounded script growth')
    fixed[0x7fdc:0x7fe0]=bytes(4);cs=(sum(fixed)+510)&65535;fixed[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    diff=[i for i,(a,b)in enumerate(zip(parent,fixed))if a!=b];allowed=set(range(0x114200,0x1142cf))|set(edits)|set(range(0x7fdc,0x7fe0))
    require(not set(diff)-allowed,'unrelated ROM change')
    return bytes(fixed),dict(parent_sha256=PARENT,output_sha256=sha(fixed),bytes=len(fixed),new_RAM_bytes=0,script_old_bytes=198,script_new_bytes=207,incremental_script_bytes=9,insertion_offset=f'{0x114200+k:06X}',hide_dispatch=f'22:{0xc200+k:04X}',child_dispatch=f'22:{0xc200+k+6:04X}',loss_dispatch=f'22:{0xc200+k+9:04X}',wake_dispatch=f'22:{0xc200+new.index(bytes.fromhex("130c3024")):04X}',accept_end='22:C2CF',operand_offsets=[f'{v:06X}'for v in edits],changed_bytes=[dict(offset=f'{i:06X}',before=f'{parent[i]:02X}',after=f'{fixed[i]:02X}')for i in diff],only_script_end_operands_and_checksum_changed=True,original_handlers_and_scripts_preserved=True)
def main():
    p=argparse.ArgumentParser()
    for n in('parent','original','wsc','output','manifest'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();b,m=build(a.parent.read_bytes(),a.original.read_bytes(),a.wsc.read_bytes());a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2))
if __name__=='__main__':main()
