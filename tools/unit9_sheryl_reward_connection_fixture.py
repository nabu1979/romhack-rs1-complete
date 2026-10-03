#!/usr/bin/env python3
"""Bounded victory-only Diamond connection; not a production ROM builder."""
from pathlib import Path
import argparse,json
from unit9_sheryl_gate_connection_fixture import build as gate_build, Code, sha

def saved():
    q=Code();q.p('08 C230 48 DA 5A E220');return q
def guards(q,phase,active=False):
    for h in ['AF10FF7F C95A',f'AF11FF7F C9{phase:02X}']:
        q.p(h);q.br('D0','return')
    if active:
        for h in ['AF41FF7F C95A','AF04FF7F C9A5','AF05FF7F C901','AF06FF7F C909']:
            q.p(h);q.br('D0','return')
def arm():
    q=saved();guards(q,4,True)
    q.p('AFF2157E 2901');q.br('D0','return')
    q.p('A905 8F11FF7F')
    q.mark('return');q.p('C230 7A FA 68 28 6B');return q.done()
def completed():
    q=saved();guards(q,5,True)
    q.p('AFF2157E 2901');q.br('F0','nonvictory')
    q.p('A906 8F11FF7F');q.br('D0','return')  # A6 is nonzero.
    q.mark('nonvictory');q.p('A907 8F11FF7F')
    q.mark('return');q.p('C230 7A FA 68 28 6B');return q.done()
def award(reward):
    q=saved()
    for h in ['AF10FF7F C95A','AF11FF7F C906']:
        q.p(h);q.br('D0','fail')
    q.p('AFF2157E 2901');q.br('F0','fail')
    # Consume the successful-cleanup qualification before the storage call.
    q.p(f'A908 8F11FF7F 22{reward&255:02X}{reward>>8:02X}21')
    q.p('C901');q.br('D0','fail')
    q.p('C230 7A FA 68 28 A901 6B')
    q.mark('fail');q.p('C230 7A FA 68 28 A900 6B')
    return q.done()

def build(poc,wsc):
    src,gm=gate_build(poc,wsc);b=bytearray(src);edits=[]
    def put(off,data,expected):
        assert b[off:off+len(data)]==expected,(hex(off),b[off:off+len(data)].hex())
        b[off:off+len(data)]=data
        edits.append(dict(offset=off,bytes=len(data),before_sha256=sha(expected),after_sha256=sha(data)))
    ah=arm();ch=completed();rh=award(gm['gate_labels']['reward'])
    put(0x10C000,ah,b'\xff'*len(ah));put(0x10C100,ch,b'\xff'*len(ch));put(0x10C200,rh,b'\xff'*len(rh))
    init=bytes.fromhex('08 C220 48 E220 AF41FF7F C95A F003 820300 9C9B12 C220 68 28 22008002 6B')
    assert b[0x10B600:0x10B600+len(init)]==init
    extension=bytes.fromhex('2200C021 6B')
    put(0x10B600+len(init)-1,extension,b'\x6b'+b'\xff'*4)
    # Existing 02:C001 trampoline: qualify a scoped victorious cleanup entry,
    # then clear battle context and execute the displaced original prologue.
    cleanup=bytes.fromhex('22008720 0B08C22048 5C06C002')
    assert b[0x100640:0x100640+len(cleanup)]==cleanup
    put(0x100640,bytes.fromhex('2200C121')+cleanup,cleanup+b'\xff'*4)
    post=bytes.fromhex('08 AF11FF7F C904 D007 28 ADF215 2901 6B 28 A900 6B')
    assert b[0x10BD00:0x10BD00+len(post)]==post
    put(0x10BD00,bytes.fromhex('2200C221 6B'),post[:5])
    stop=0x108000+gm['gate_labels']['stop_reward']-0x8000
    # Same fixed-length callable transformation as the gate. Storage logic unchanged.
    put(stop,bytes.fromhex('6B EA EA'),bytes.fromhex('EA 80 FD'))
    b[0x7FDC:0x7FE0]=bytes(4);cs=(sum(b)+510)&65535
    b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    allowed=set(range(0x7FDC,0x7FE0))
    for e in edits:allowed.update(range(e['offset'],e['offset']+e['bytes']))
    diff=[i for i,(x,y) in enumerate(zip(src,b)) if x!=y]
    assert not set(diff)-allowed
    assert all(i in range(0x7FDC,0x7FE0) for i in diff if i<0x100000)
    return bytes(b),dict(base_gate_sha256=sha(src),output_sha256=sha(b),helpers={
        'arm':dict(cpu='21:C000',bytes=len(ah),sha256=sha(ah)),
        'cleanup_qualification':dict(cpu='21:C100',bytes=len(ch),sha256=sha(ch)),
        'award':dict(cpu='21:C200',bytes=len(rh),sha256=sha(rh))},
        extra_allocated_bytes=len(ah)+len(ch)+len(rh)+8,
        phases={'04':'accepted, not initialized','05':'native initialized, result not victorious','06':'scoped victorious cleanup entry','07':'scoped nonvictorious cleanup','08':'qualification consumed'},
        reward_cpu=f"21:{gm['gate_labels']['reward']:04X}",reward_return_cpu=f"21:{gm['gate_labels']['stop_reward']:04X}",
        edits=edits,changed_original_offsets=[f'{i:06X}' for i in diff if i<0x100000],
        boundary='Historical PoC connection only; no production-layout, full abort/protection or Unit9 closure claim.')
def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','wsc','output','manifest'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();b,m=build(a.poc.read_bytes(),a.wsc.read_bytes())
    a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(m['output_sha256'],m['extra_allocated_bytes'])
if __name__=='__main__':main()
