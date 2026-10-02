#!/usr/bin/env python3
"""Initial Sheryl eligibility into the confirmed native choice PoC.

Denied/completed cases delegate to SFC dialogue. Official full-bag/revisit
text, battle results and rewards remain separate bounded integrations.
"""
from pathlib import Path
import argparse, json
from unit9_sheryl_choice_fixture import build as choice_build, sha
from unit9_sheryl_gate_reward_fixture import build_code

class Code:
    def __init__(self): self.b=bytearray(); self.labels={}; self.fix=[]
    def p(self,s): self.b.extend(bytes.fromhex(s))
    def mark(self,label): self.labels[label]=len(self.b)
    def br(self,op,label):
        self.p({'D0':'F0','F0':'D0'}[op]+' 03 82 00 00')
        self.fix.append((len(self.b)-2,label))
    def done(self):
        for pos,label in self.fix:
            self.b[pos:pos+2]=(self.labels[label]-pos-2).to_bytes(2,'little',signed=True)
        return bytes(self.b)

def wrapper(gated):
    q=Code(); q.p('08 C230 48 DA 5A E0FF00'); q.br('D0','native')
    q.p('ADE015 29FF0F C90200'); q.br('F0','map_ok')
    q.p('C9AA00'); q.br('D0','native')
    q.mark('map_ok'); q.p('ADF915 29FF00 AA BD5D14 29FF00 C94800'); q.br('D0','native')
    q.p('8A 0A AA BD7C14 C9FF00'); q.br('D0','native')
    if gated:
        # Saved caller registers/P remain on the outer wrapper's stack.
        # Gate leaves A8/XY16. DP/DB are unchanged and DP scratch is restored.
        q.p('2200BE21 C901'); q.br('D0','native')
    q.p('E220 A95A 8F10FF7F A900 8F11FF7F C230 7A FA 68 28 220C9800')
    q.p('08 E220 2200BD21 EA'); q.br('F0','no_post')
    q.p('A902 8F11FF7F A920 0C8018 A2FF00 A00000 220C9800')
    q.mark('no_post'); q.p('28')
    q.p('08 C220 48 E220 A900 8F10FF7F 8F11FF7F C220 68 28 6B')
    q.mark('native'); q.p('C230 7A FA 68 28 5C0C9800')
    return q.done(), q.labels

def build(poc,wsc):
    base,cm=choice_build(poc,wsc)
    old,oldlabels=wrapper(False)
    assert base[0x10B000:0x10B000+len(old)]==old, 'Predecessor wrapper changed'
    original,labels0=build_code()
    assert len(original)==259 and sha(original)=='c244f87519ff69c43c0924b51706bdf3b3705e807dabbe0cb8d6557dfd132254'
    gate,labels=build_code(org=0xBE00,callable_gate=True)
    new,newlabels=wrapper(True)
    assert len(new)<0x200 and 0xBE00+len(gate)<=0xC000
    b=bytearray(base)
    assert b[0x10B000+len(old):0x10B000+len(new)]==b'\xff'*(len(new)-len(old))
    assert b[0x10BE00:0x10BE00+len(gate)]==b'\xff'*len(gate)
    b[0x10B000:0x10B000+len(new)]=new
    b[0x10BE00:0x10BE00+len(gate)]=gate
    b[0x7FDC:0x7FE0]=bytes(4); cs=(sum(b)+510)&65535
    b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    allowed=set(range(0x10B000,0x10B000+len(new)))|set(range(0x10BE00,0x10BE00+len(gate)))|set(range(0x7FDC,0x7FE0))
    diff=[i for i,(x,y) in enumerate(zip(base,b)) if x!=y]
    assert not set(diff)-allowed
    assert all(i in range(0x7FDC,0x7FE0) for i in diff if i<0x100000)
    return bytes(b),dict(base_choice_sha256=sha(base),output_sha256=sha(b),
        gate_sha256=sha(gate),gate_bytes=len(gate),gate_labels=labels,
        wrapper_sha256=sha(new),wrapper_bytes=len(new),wrapper_labels={k:0xB000+v for k,v in newlabels.items()},
        extra_allocated_bytes=len(gate)+len(new)-len(old),
        changed_original_offsets=[f'{i:06X}' for i in diff if i<0x100000],
        original_default_helper_unchanged=True,choice_builder=cm,
        boundary='Initial eligibility and completed-state no-battle routing only; denied uses original dialogue, not official full-bag/revisit text. Reward helper bytes are retained but unreachable in this integration.')

def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','wsc','output','manifest'): ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args(); b,m=build(a.poc.read_bytes(),a.wsc.read_bytes())
    a.output.write_bytes(b); a.manifest.write_text(json.dumps(m,indent=2)+'\n')
    print(m['output_sha256'],m['extra_allocated_bytes'])
if __name__=='__main__': main()
