#!/usr/bin/env python3
"""Build a bounded Unit 9 Sheryl gate/reward fixture.

The fixture validates the SFC-side storage and inventory semantics needed by
the official Sheryl/Sheraha route. It is not the final event integration ROM.
"""
from pathlib import Path
import argparse, hashlib, json

SFC_SHA = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"

def sha(data):
    return hashlib.sha256(data).hexdigest()

class Asm:
    def __init__(self, org=0x8000):
        self.b=bytearray(); self.labels={}; self.fix=[]; self.org=org
    @property
    def pc(self): return self.org+len(self.b)
    def emit(self,*xs): self.b.extend(xs)
    def label(self,n): self.labels[n]=self.pc
    def br(self,op,n): self.emit(op,0); self.fix.append((len(self.b)-1,n,"rel"))
    def jsr(self,n): self.emit(0x20,0,0); self.fix.append((len(self.b)-2,n,"abs"))
    def jmp(self,n): self.emit(0x4C,0,0); self.fix.append((len(self.b)-2,n,"abs"))
    def finish(self):
        for pos,n,k in self.fix:
            addr=self.labels[n]
            if k=="rel":
                rel=addr-(self.org+pos+1)
                assert -128<=rel<=127,(n,rel)
                self.b[pos]=rel&0xff
            else:
                self.b[pos]=addr&0xff
                self.b[pos+1]=(addr>>8)&0xff
        return bytes(self.b)

def build_code(org=0x8000, callable_gate=False):
    a=Asm(org)

    # gate -> A: 00 ineligible, 01 eligible, 02 completed/revisit
    a.label("gate")
    a.emit(0xE2,0x20, 0xC2,0x10)  # A8, XY16
    a.emit(0xAF,0xF9,0x10,0x7E, 0x4A,0x4A,0x4A,0x4A)
    a.br(0xF0,"gate_stones")
    a.emit(0xA9,0x02); a.jmp("stop_gate")

    a.label("gate_stones")
    for sid in (0x26,0xE0,0xE1,0xE2,0xE3,0xE6,0xE9):
        a.emit(0xA9,sid); a.jsr("scan_item"); a.br(0x90,"gate_no")
    a.jsr("find_free"); a.br(0x90,"gate_no")
    a.emit(0xA9,0x01); a.jmp("stop_gate")
    a.label("gate_no"); a.emit(0xA9,0x00); a.jmp("stop_gate")
    a.label("stop_gate")
    if callable_gate:
        a.emit(0x6B,0xEA,0xEA)  # RTL; same length as the validation stop loop.
    else:
        a.emit(0xEA); a.br(0x80,"stop_gate")

    # reward: insert E4,count1 in first free original common slot; B8 0->1.
    a.label("reward")
    a.emit(0xE2,0x20, 0xC2,0x10)
    a.emit(0xAF,0xF9,0x10,0x7E, 0x48, 0x4A,0x4A,0x4A,0x4A)
    a.br(0xD0,"reward_stage_fail")
    a.emit(0x68)
    a.jsr("find_free"); a.br(0x90,"reward_fail")
    a.emit(0xA9,0xE4, 0x9F,0x1D,0x10,0x7E)
    a.emit(0xA9,0x01, 0x9F,0x1E,0x10,0x7E)
    a.emit(0xAF,0xF9,0x10,0x7E, 0x29,0x0F, 0x09,0x10,
           0x8F,0xF9,0x10,0x7E)
    a.emit(0xA9,0x01); a.jmp("stop_reward")
    a.label("reward_stage_fail"); a.emit(0x68)
    a.label("reward_fail"); a.emit(0xA9,0x00); a.jmp("stop_reward")
    a.label("stop_reward"); a.emit(0xEA); a.br(0x80,"stop_reward")

    # scan_item(A target) -> carry set when held by party equipment or common bag.
    # Mirrors original 00:B450 search geometry:
    # party count $119D, 15 equipment records/character at $0045 + n*$80,
    # then 62 common records at $101D.
    # DP $2A/$2B are restored before return.
    a.label("scan_item")
    a.emit(0x48, 0xA5,0x2A,0x48, 0xA5,0x2B,0x48)
    a.emit(0xA3,0x03,0x85,0x2A)
    a.emit(0xAF,0x9D,0x11,0x7E,0x85,0x2B)
    a.emit(0xA2,0x00,0x00)
    a.label("party_next")
    a.emit(0xA5,0x2B); a.br(0xF0,"inv_start")
    a.emit(0xA0,0x0F,0x00)
    a.label("equip_loop")
    a.emit(0xBF,0x45,0x00,0x7E, 0xC5,0x2A); a.br(0xF0,"scan_found")
    a.emit(0xE8,0xE8,0x88); a.br(0xD0,"equip_loop")
    a.emit(0xA0,0x62,0x00)
    a.label("char_advance"); a.emit(0xE8,0x88); a.br(0xD0,"char_advance")
    a.emit(0xC6,0x2B); a.br(0x80,"party_next")
    a.label("inv_start")
    a.emit(0xA2,0x00,0x00, 0xA0,0x3E,0x00)
    a.label("inv_loop")
    a.emit(0xBF,0x1D,0x10,0x7E, 0xC5,0x2A); a.br(0xF0,"scan_found")
    a.emit(0xE8,0xE8,0x88); a.br(0xD0,"inv_loop")
    a.emit(0x18); a.jmp("scan_restore")
    a.label("scan_found"); a.emit(0x38)
    a.label("scan_restore")
    a.emit(0x68,0x85,0x2B, 0x68,0x85,0x2A, 0x68, 0x60)

    # carry set and X=record offset for first free original common slot.
    a.label("find_free")
    a.emit(0xA2,0x00,0x00, 0xA0,0x3E,0x00)
    a.label("free_loop")
    a.emit(0xBF,0x1D,0x10,0x7E, 0xC9,0xFF); a.br(0xF0,"free_found")
    a.emit(0xBF,0x1E,0x10,0x7E, 0xC9,0x00); a.br(0xF0,"free_found")
    a.emit(0xE8,0xE8,0x88); a.br(0xD0,"free_loop")
    a.emit(0x18,0x60)
    a.label("free_found"); a.emit(0x38,0x60)

    return a.finish(), a.labels

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--sfc",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--manifest",type=Path,required=True)
    args=ap.parse_args()

    src=args.sfc.read_bytes()
    assert len(src)==0x100000 and sha(src)==SFC_SHA
    out=bytearray(src+b"\xff"*0x100000)
    code,labels=build_code()
    out[0x180000:0x180000+len(code)]=code
    out[0x7FD7]=0x0B
    out[0x7FDC:0x7FE0]=b"\0\0\0\0"
    cs=(sum(out)+510)&0xffff
    comp=cs^0xffff
    out[0x7FDC:0x7FE0]=comp.to_bytes(2,"little")+cs.to_bytes(2,"little")
    args.output.write_bytes(out)
    args.manifest.write_text(json.dumps({
        "source_sha256":sha(src),
        "fixture_sha256":sha(out),
        "code_sha256":sha(code),
        "code_bytes":len(code),
        "labels":labels,
        "checksum":f"{cs:04X}",
        "purpose":"bounded Unit 9 gate/reward storage fixture; not final event integration"
    },indent=2)+"\n")
    print(sha(out), len(code))

if __name__=="__main__":
    main()
