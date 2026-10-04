#!/usr/bin/env python3
"""Bounded native parked-boat return entry; not production or full-story proof."""
from pathlib import Path
import argparse,json
from unit9_magic_connection_fixture import build as predecessor
from unit9_sheryl_revisit_fixture import BranchCode
from unit9_sheryl_choice_fixture import sha

HOOK=0x98CB
PAYLOAD=0x10E700
DISPLACED=bytes.fromhex('8A 1A 29 0F 00')

def code():
    q=BranchCode();q.p('08 C230 48 DA 5A')
    # Native coordinate/visible-bit match has already selected vehicle index2.
    q.p('E00200');q.br('D0','fallback')
    q.p('ADE015 29FF0F C9F400');q.br('D0','fallback')
    q.p('E220 ADFC10');q.br('D0','fallback')
    q.p('ADF910 29F0 C920');q.br('D0','fallback')
    q.p('AD9B12');q.br('D0','fallback')
    q.p('AD8416 2901');q.br('D0','fallback')
    q.p('AF10FF7F 0F11FF7F');q.br('D0','fallback')
    q.p('A5F6');q.br('D0','fallback')
    # WSC vehicle3 capacity gate blocks before any return event or boarding.
    q.p('A20000 A00000');q.mark('scan');q.p('BF1D107E C9FF');q.br('F0','free')
    q.p('BF1E107E');q.br('D0','next')
    q.mark('free');q.p('C8');q.mark('next');q.p('E8E8 E07C00');q.br('90','scan')
    q.p('98 C909');q.br('90','handled')
    # Mirror ordinary tile-event request metadata, without NPC actor mutation.
    q.p('A526 8DFD15 ADA011 2930 4A4A4A4A 8DFA15 64FD')
    q.p('C220 A97200 85F0 A90400 850A E220 A94185F6 A91085F7')
    # Native scheduler owns the eventual event-call frame and its lifetime.
    q.mark('handled');q.p('C230 7A FA 68 28 E220 5CFE9801')
    q.mark('fallback');q.p('C230 7A FA 68 28 8A1A290F00 5CD09801')
    return q.done(),q.labels

def build(poc,wsc):
    src,parent=predecessor(poc,wsc);assert sha(src)=='4164eb27a9e0dbd8c9deff64db52aeb052580602c5ddae7c57b7118a9d7d6a9b'
    payload,labels=code();b=bytearray(src)
    assert b[HOOK:HOOK+5]==DISPLACED
    assert b[PAYLOAD:PAYLOAD+len(payload)]==bytes([255])*len(payload)
    b[HOOK:HOOK+5]=bytes.fromhex('5C00E721 EA')
    b[PAYLOAD:PAYLOAD+len(payload)]=payload
    b[0x7FDC:0x7FE0]=bytes(4);cs=(sum(b)+510)&65535
    b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    diffs=[i for i,(a,z) in enumerate(zip(src,b)) if a!=z]
    allowed=set(range(HOOK,HOOK+5))|set(range(PAYLOAD,PAYLOAD+len(payload)))|set(range(0x7FDC,0x7FE0))
    assert not set(diffs)-allowed and len(b)==2097152
    return bytes(b),dict(status='UNVERIFIED_BOUNDED_NATIVE_BOAT_FIXTURE',parent_sha256=sha(src),output_sha256=sha(b),bytes=len(b),hook='01:98CB',payload='21:E700',payload_bytes=len(payload),labels={k:0x21E700+v for k,v in labels.items()},new_ram_bytes=0,changed_original_offsets=[f'{i:06X}' for i in diffs if i<0x100000],limits=['Historical Unit9 architecture, not Unit10 production approval','Hook requires native matched active vehicle3, mapF4, BF0, B8=2, depth0, inactive scope','Existing return resolver retains9-slot boundary; full choreography and normal-story journey remain unverified'])

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for n in ['poc','wsc','output','manifest']:ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();b,m=build(a.poc.read_bytes(),a.wsc.read_bytes());b2,m2=build(a.poc.read_bytes(),a.wsc.read_bytes());assert b==b2 and m==m2
    a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2))
