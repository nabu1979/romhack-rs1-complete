#!/usr/bin/env python3
"""Official silent full-bag rejection and seven-stone revisit, bounded PoC."""
from pathlib import Path
import argparse,json,struct
from unit9_sheryl_reward_connection_fixture import build as reward_build
from unit9_sheryl_gate_connection_fixture import Code,sha
from unit9_sheryl_gate_reward_fixture import build_code

class BranchCode(Code):
    def br(self,op,label):
        inverse={'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]
        self.p(inverse+' 03 82 00 00');self.fix.append((len(self.b)-2,label))

def classifier():
    _,l=build_code(org=0xBE00,callable_gate=True)
    q=BranchCode();q.p('E220 C210 AFF9107E 4A4A4A4A C904');q.br('B0','no')
    q.p('48')
    for sid in (0x26,0xE0,0xE1,0xE2,0xE3,0xE6,0xE9):
        q.p(f'A9{sid:02X} 20{l["scan_item"]&255:02X}{l["scan_item"]>>8:02X}')
        q.br('90','missing')
    q.p('68 C900');q.br('D0','revisit')
    q.p(f'20{l["find_free"]&255:02X}{l["find_free"]>>8:02X}');q.br('90','full')
    q.p('A901 6B');q.mark('revisit');q.p('A902 6B')
    q.mark('full');q.p('A903 6B');q.mark('missing');q.p('68')
    q.mark('no');q.p('A900 6B');return q.done()

def wrapper():
    q=BranchCode();q.p('08 C230 48 DA 5A E0FF00');q.br('D0','native')
    q.p('ADE015 29FF0F C90200');q.br('F0','map_ok')
    q.p('C9AA00');q.br('D0','native')
    q.mark('map_ok');q.p('ADF915 29FF00 AA BD5D14 29FF00 C94800');q.br('D0','native')
    q.p('8A 0A AA BD7C14 C9FF00');q.br('D0','native')
    q.p('2200C421');q.mark('classified');q.p('C901');q.br('F0','accepted')
    q.p('C903');q.br('F0','silent');q.p('C902');q.br('D0','native')
    q.p('A95A 8F10FF7F A909 8F11FF7F C230 7A FA 68 28 220C9800')
    q.p('08 C220 48 E220 A900 8F10FF7F 8F11FF7F C220 68 28 6B')
    q.mark('silent');q.p('C230 7A FA 68 28 6B')
    q.mark('accepted');q.p('C230 7A FA 68 28 08C23048 5C04B021')
    q.mark('native');q.p('C230 7A FA 68 28 5C0C9800')
    return q.done(),q.labels

def resolver(end):
    q=BranchCode();q.p('08 C220 48 E220 AF10FF7F C95A');q.br('D0','delegate')
    q.p('E0FF00');q.br('D0','delegate');q.p('C00000');q.br('D0','delegate')
    q.p('AF11FF7F C909');q.br('D0','delegate')
    # Same registered-root ABI as the inherited resolver; text has no child.
    q.p('C220 68 28 A90A 8F11FF7F A900 999C12 A9BC 999D12 A922 999E12')
    q.p(f'A9{end&255:02X} 999F12 A9{end>>8:02X} 99A012 BB 5C70A000')
    q.mark('delegate');q.p('C220 68 28 08C22048 5C04B221')
    return q.done()

def official_sources(wsc):
    meta={};records={}
    for eid in (0x401,0x415,0x416,0x417,0x41D,0x45A):
        desc=0x4B000+eid*8;p,bank,unk,n=struct.unpack_from('<HBBH',wsc,desc)
        off=(bank&0x3F)*0x10000+p;assert bank in (0xCA,0xCB) and unk==0
        raw=wsc[off:off+n];records[eid]=raw
        meta[f'{eid:04X}']=dict(descriptor=desc,descriptor_sha256=sha(wsc[desc:desc+8]),offset=off,bytes=n,sha256=sha(raw))
    assert records[0x45A]==bytes.fromhex('29 3F 01 00 FF'), '045A has no dialogue text'
    assert records[0x401][:7]==bytes.fromhex('1E03 283F11 045A')
    text=bytes.fromhex('8E90B69B929C F7F7')
    assert all(raw.count(text)==1 for eid,raw in records.items() if eid in (0x415,0x416,0x417,0x41D))
    meta['revisit_text']=dict(bytes=len(text),sha256=sha(text),unchanged_across=['0415','0416','0417','041D'])
    return text,meta

def build(poc,wsc):
    src,rm=reward_build(poc,wsc);text,sources=official_sources(wsc)
    # One native NPC text, wait and close; no new WSC wording or actor commands.
    script=bytes.fromhex('130C3020 10')+text+bytes.fromhex('12 15')
    c=classifier();wr,labels=wrapper();res=resolver(0xBC00+len(script))
    b=bytearray(src);edits=[]
    def put(off,data,expected):
        assert b[off:off+len(data)]==expected,hex(off)
        b[off:off+len(data)]=data
        edits.append(dict(offset=off,bytes=len(data),before_sha256=sha(expected),after_sha256=sha(data)))
    for off,data in [(0x10C400,c),(0x10C500,wr),(0x10C800,res),(0x113C00,script)]:put(off,data,b'\xff'*len(data))
    put(0x10B000,bytes.fromhex('5C00C521'),bytes.fromhex('08C23048'))
    put(0x10B200,bytes.fromhex('5C00C821'),bytes.fromhex('08C22048'))
    b[0x7FDC:0x7FE0]=bytes(4);cs=(sum(b)+510)&65535
    b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    allowed=set(range(0x7FDC,0x7FE0))
    for e in edits:allowed.update(range(e['offset'],e['offset']+e['bytes']))
    diff=[i for i,(x,y) in enumerate(zip(src,b)) if x!=y];assert not set(diff)-allowed
    assert all(i in range(0x7FDC,0x7FE0) for i in diff if i<0x100000)
    for lo,hi in [(0x10BE00,0x10BF03),(0x10BC00,0x10BD20),(0x10C000,0x10C300),(0x113A00,0x113B00)]:assert b[lo:hi]==src[lo:hi]
    return bytes(b),dict(base_reward_sha256=sha(src),output_sha256=sha(b),official_sources=sources,
        classifier_cpu='21:C400',classifier_bytes=len(c),wrapper_cpu='21:C500',wrapper_bytes=len(wr),wrapper_labels={k:0xC500+v for k,v in labels.items()},
        resolver_cpu='21:C800',resolver_bytes=len(res),script_cpu=f'22:BC00..{0xBC00+len(script):04X}',script_bytes=len(script),script_sha256=sha(script),
        extra_allocated_bytes=len(c)+len(wr)+len(res)+len(script),edits=edits,
        changed_original_offsets=[f'{i:06X}' for i in diff if i<0x100000],
        classifier_results={'0':'original fallback (missing stones, reserved B8 or target mismatch)','1':'unchanged native choice/reward predecessor','2':'B8=1..3 and seven stones; revisit regardless of bag capacity','3':'B8=0 and seven stones but no free original record; official silent rejection'},
        transient_phases={'09':'revisit root pending','0A':'revisit root registered'},
        boundary='One recorded map02 position; SFC dialogue presentation, not complete WSC positional choreography or production architecture.')

def main():
    ap=argparse.ArgumentParser()
    for n in ('poc','wsc','output','manifest'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();b,m=build(a.poc.read_bytes(),a.wsc.read_bytes())
    a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(m['output_sha256'],m['extra_allocated_bytes'])
if __name__=='__main__':main()
