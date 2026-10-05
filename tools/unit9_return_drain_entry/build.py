#!/usr/bin/env python3
"""Offline-only, private Unit9 return entry drain. Never launches an emulator."""
from pathlib import Path
import argparse, hashlib, json

BASE='4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0'
ORG=0x21DA96
LIMIT=0x21DC00
CALLER=0x21E473
CALLER_END=0x21E506
NEUTRAL=0x21E52A
def sha(b): return hashlib.sha256(b).hexdigest()
def need(ok, why):
    if not ok: raise ValueError(why)
def off(a): return (a>>16)*0x8000+(a&0x7fff)
class Code:
    def __init__(self,org): self.org=org;self.b=bytearray();self.labels={};self.fix=[]
    def p(self,h): self.b.extend(bytes.fromhex(h))
    def mark(self,n): need(n not in self.labels,'duplicate label');self.labels[n]=self.org+len(self.b)
    def branch(self,opcode,label):
        self.p(opcode+'00');self.fix.append((len(self.b)-1,label,1))
    def long(self,opcode,label):
        self.p({'d0':'f0','f0':'d0','90':'b0','b0':'90'}[opcode]+'03820000');self.fix.append((len(self.b)-2,label,2))
    def jump(self,label): self.p('820000');self.fix.append((len(self.b)-2,label,2))
    def done(self):
        for at,label,size in self.fix:
            target=self.labels[label] if isinstance(label,str) else label
            d=target-(self.org+at+size)
            need(target>>16==self.org>>16 and -(1<<(size*8-1))<=d<(1<<(size*8-1)),f'branch range {label}: {d}')
            self.b[at:at+size]=(d&((1<<(size*8))-1)).to_bytes(size,'little')
        return bytes(self.b)

def helper():
    q=Code(ORG)
    q.mark('entry')
    q.p('0868 2908');q.long('d0','early_fail')
    # Before actor acquisition: native DP constants, untouched vehicle/reserved motion.
    q.p('c220 ad0d18 c9ff00');q.long('d0','early_fail')
    q.p('ad0e18');q.long('d0','early_fail')
    q.p('a20000');q.mark('vehicle_motion')
    q.p('bdba14 1df814');q.long('d0','early_fail')
    q.p('e8e8 e00c00');q.branch('90','vehicle_motion')
    q.p('a23a00');q.mark('reserved_motion')
    q.p('bdba14 1df814');q.branch('d0','early_fail')
    q.p('e8e8 e03e00');q.branch('90','reserved_motion')
    q.p('e220 ad8211 2940')
    q.branch('f0','early_fail')
    q.p('ad8311 2940');q.branch('f0','early_fail')
    q.p('a20600');q.mark('status_check')
    q.p('bd0014');q.branch('d0','early_fail')
    q.p('e8 e01d00');q.branch('90','status_check')
    # Native0072 remains pending during event lookup and the drain helper.
    q.p('c220 ad0a18 c90400');q.branch('d0','early_fail')
    q.p('adf618 c94100');q.branch('d0','early_fail')
    q.p('e220')
    q.jump('acquire')
    q.mark('early_fail');q.p('e220 a900 6b')
    q.mark('acquire')
    # DB/D + five locals: budget word S+1, three original-bit40 bytes S+3..5.
    q.p('8b0b a900 484848 f40000 a20c00')
    q.mark('snapshot')
    q.p('c220 8a4aa8 e220 b96511 0a0a')
    for n in [3,4,5]: q.p(f'a3{n:02x}2a83{n:02x}')
    q.p('b96511 0940 996511')
    # Sum four bytes in 16 bits. The temporary two-byte addend is popped before calls.
    q.p('c220 bdba14 29ff00 48')
    for a in [0x14bb,0x14f8]: q.p('bd'+a.to_bytes(2,'little').hex()+'29ff00 18 6301 8301')
    q.p('bdf914 29ff00 18 6301 7a c301');q.branch('90','keep_budget')
    q.p('8301');q.mark('keep_budget')
    q.p('e8e8 e03a00');q.branch('90','snapshot')
    q.p('a301 c9fd03');q.long('b0','abort')
    q.p('a301');q.long('f0','success')
    q.p('e220 a90148ab f400182b')
    q.mark('pump')
    q.p('22038000')
    q.mark('render_call');q.p('225ee921')
    q.mark('render_return')
    q.p('c220 a20c00');q.mark('drained_scan')
    q.p('bdba14 1df814');q.branch('d0','remaining')
    q.p('e8e8 e03a00');q.branch('90','drained_scan')
    q.jump('success')
    q.mark('remaining')
    q.p('a301 3a 8301');q.branch('f0','abort')
    q.p('e220');q.jump('pump')
    q.mark('abort')
    q.p('e220 a01c00')
    q.mark('restore_bitmap')
    for n,op in [(5,'4a'),(4,'6a'),(3,'6a')]: q.p(f'a3{n:02x}{op}83{n:02x}')
    q.p('b96511 29bf');q.branch('90','restore_cursor')
    q.p('0940');q.mark('restore_cursor');q.p('996511 88 c00600');q.branch('b0','restore_bitmap')
    q.p('a00000');q.jump('cleanup')
    q.mark('success');q.p('e220 a00100')
    q.mark('cleanup');q.p('6868686868 2bab 98 6b')
    b=q.done();need(ORG+len(b)<=LIMIT,f'helper exceeds362-byte verified region: {len(b)}')
    return b,q.labels

def caller():
    q=Code(CALLER)
    # Every reject arrives at the existing neutral path in M8/X16.
    q.p('c220 3b c9021f e220');q.long('d0',NEUTRAL)
    q.p('c220 7b c90012 e220');q.long('d0',NEUTRAL)
    q.p('8b68 c900');q.long('d0',NEUTRAL)
    q.p('ad0016 0d2016 0dbd16 0da019 0d8616 0f20807f 0f11ff7f');q.long('d0',NEUTRAL)
    q.p('ad8018 2980');q.long('d0',NEUTRAL)
    q.p('ad8019 c908');q.long('d0',NEUTRAL)
    q.p('ad7c18 c91d');q.long('d0',NEUTRAL)
    q.p('adfb10 0dfc10');q.long('d0',NEUTRAL)
    q.p('c220 ad0518 e220');q.long('d0',NEUTRAL)
    q.mark('helper_call');q.p('22'+ORG.to_bytes(3,'little').hex())
    q.mark('helper_return');q.p('c901');q.long('d0',NEUTRAL)
    q.mark('scope_begin');q.p('a95a8f10ff7f a9218f11ff7f')
    b=q.done();need(len(b)<=CALLER_END-CALLER,f'caller exceeds147 bytes: {len(b)}')
    return b+bytes([0xea])*(CALLER_END-CALLER-len(b)),q.labels,len(b)

def build(base):
    need(sha(base)==BASE,'current ROM identity')
    need(base[off(ORG):off(LIMIT)]==bytes([255])*362,'helper FF ownership')
    need(base[off(CALLER):off(CALLER_END)]==bytes.fromhex('a95a8f10ff7fa9218f11ff7f')+bytes([234])*135,'scope plus retired early-grant padding')
    h,hl=helper();c,cl,used=caller();out=bytearray(base)
    out[off(ORG):off(ORG)+len(h)]=h;out[off(CALLER):off(CALLER_END)]=c
    out[0x7fdc:0x7fe0]=bytes(4);cs=(sum(out)+510)&65535;out[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    allowed=set(range(off(ORG),off(ORG)+len(h)))|set(range(off(CALLER),off(CALLER_END)))|set(range(0x7fdc,0x7fe0))
    need(all(i in allowed for i,(a,b) in enumerate(zip(base,out)) if a!=b),'only private ownership spans/checksum')
    m=dict(status='OFFLINE_ONLY_UNVERIFIED_RETURN_ENTRY_DRAIN',base_sha256=BASE,sha256=sha(out),helper_labels=hl,caller_labels=cl,helper_bytes=len(h),helper_limit=362,caller_used=used,caller_span=147,local_bytes=5,transient_sum_push=2,bitmap_bits=23,max_budget=1020,neutral=NEUTRAL,native_calls=[0x008003,0x21e95e],persistent_RAM=0,common_hooks_changed=False,original_ROM_changed_except_checksum=False,runtime_started=False)
    return bytes(out),m
def main():
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    b,m=build(a.base.read_bytes());a.out.mkdir(parents=True,exist_ok=True);(a.out/'probe.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m))
if __name__=='__main__':main()
