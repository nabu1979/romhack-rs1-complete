#!/usr/bin/env python3
"""Bounded native-input Sheryl choice connection; not a release builder."""
from pathlib import Path
import argparse, hashlib, json

POC_SHA='b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749'
WSC_SHA='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
def sha(b): return hashlib.sha256(b).hexdigest()

def helper(source, target=0xB012, finish=0xB015):
    b=bytearray(); labels={}; fix=[]
    def p(h): b.extend(bytes.fromhex(h))
    def br(op,label): b.extend((op,0)); fix.append((len(b)-1,label))
    def mark(label): labels[label]=len(b)
    # Preserve the original A/P; only registered root source at depth zero.
    p('08 48 AF10FF7F C95A'); br(0xD0,'delegate')
    p('AD9B12 C900'); br(0xD0,'delegate')
    p('AF11FF7F C901'); br(0xD0,'delegate')
    p('AD9E12 C922'); br(0xD0,'delegate')
    p(f'AD9C12 C9{source&255:02X}'); br(0xD0,'delegate')
    p(f'AD9D12 C9{source>>8:02X}'); br(0xD0,'delegate')
    p('A904 8F11FF7F')  # bounded accepted-this-conversation marker
    p(f'A9{target&255:02X} 8D9C12 A9{target>>8:02X} 8D9D12 A922 8D9E12 '
      f'A9{finish&255:02X} 8D9F12 A9{finish>>8:02X} 8DA012 68 28 5CA5A000')
    mark('delegate'); p('68 28 C904'); br(0x90,'low')
    p('5C76A100'); mark('low'); p('5C90A100')
    for pos,label in fix:
        rel=labels[label]-pos-1
        assert -128<=rel<=127
        b[pos]=rel&255
    return bytes(b)

def build(poc, wsc):
    assert len(poc)==0x200000 and sha(poc)==POC_SHA
    assert len(wsc)==0x400000 and sha(wsc)==WSC_SHA
    # Bounded official text slices: WSC 0402 choices and 0419 explanation.
    upper=wsc[688142:688149]; lower=wsc[688151:688157]
    assert upper==bytes.fromhex('8F959C9158948B')
    assert lower==bytes.fromhex('A89993B75C5B')
    explanation=wsc[759236:759269]
    assert explanation[0]==0x10 and explanation[-1]==0x12
    assert poc[0x113000:0x113015]==bytes.fromhex('130C30201093A23F113F245B968FF7F712151B0800')
    # Reuse the existing ring response, close it, then the official explanation.
    script=poc[0x113000:0x113012]+bytes.fromhex('130C3020')+explanation
    script+=bytes.fromhex('11 17 18')+upper+bytes.fromhex('11 18')+lower
    script+=bytes.fromhex('17 19 00 FF')
    source=0xBA00+len(script)
    script+=bytes.fromhex('04 03 10 15 11 15')
    end=0xBA00+len(script)
    h=helper(source)
    b=bytearray(poc); edits=[]
    def put(off,data,expect):
        assert b[off:off+len(data)]==expect,(hex(off),b[off:off+len(data)].hex())
        b[off:off+len(data)]=data
        edits.append({'offset':off,'bytes':len(data),'before_sha256':sha(expect),'after_sha256':sha(data)})
    put(0x113A00,script,b'\xff'*len(script))
    put(0x10BC00,h,b'\xff'*len(h))
    # The historical wrapper tested a possibly stale 15F2 victory bit even
    # after decline. Test it only if this conversation took the accept path.
    # Restore P before the original LDA/AND so its carry/overflow ABI survives.
    eligibility=bytes.fromhex('08 AF11FF7F C904 D007 28 ADF215 2901 6B 28 A900 6B')
    put(0x10BD00,eligibility,b'\xff'*len(eligibility))
    postcheck=b.find(bytes.fromhex('08 E220 ADF215 2901'),0x10B000,0x10B100)
    assert postcheck>=0
    put(postcheck+3,bytes.fromhex('22 00 BD21 EA'),bytes.fromhex('ADF215 2901'))
    put(0x2172,bytes.fromhex('5C00BC21'),bytes.fromhex('C904901A'))
    # Replace only the pending root slot in the existing guarded resolver.
    old=bytes.fromhex('A9018F11FF7F A900999C12 A9B0999D12 A922999E12 A915999F12 A9B099A012')
    off=b.find(old,0x10B200,0x10B300); assert off>=0
    new=bytes.fromhex(f'A9018F11FF7F A900999C12 A9BA999D12 A922999E12 A9{end&255:02X}999F12 A9{end>>8:02X}99A012')
    put(off,new,old)
    # Existing battle child, original songs/driver/sample data remain byte-identical.
    for lo,hi in [(0x113000,0x113A00),(0x0C0000,0x0E8000)]: assert b[lo:hi]==poc[lo:hi]
    b[0x7FDC:0x7FE0]=bytes(4); cs=(sum(b)+510)&65535
    b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    changed=[i for i,(x,y) in enumerate(zip(poc,b)) if x!=y]
    allowed=set(range(0x7FDC,0x7FE0))
    for e in edits: allowed.update(range(e['offset'],e['offset']+e['bytes']))
    assert not set(changed)-allowed
    return bytes(b), {'base_sha256':POC_SHA,'wsc_sha256':WSC_SHA,'output_sha256':sha(b),
        'script_bytes':len(script),'script_sha256':sha(script),'script_cpu':f'22:BA00..{end:04X}',
        'helper_bytes':len(h),'helper_sha256':sha(h),'jump_source':f'22:{source:04X}',
        'post_eligibility_bytes':len(eligibility),'post_eligibility_sha256':sha(eligibility),
        'transient_accept_marker':'7F:FF11=04, private PoC choice; cleared by existing wrapper',
        'accept_target':'22:B012..B015','decline':'inline 10 15 11 15 then root completion',
        'edits':edits,'changed_original_offsets':[f'{i:06X}' for i in changed if i<0x100000],
        'boundary':'native choice integration into historical skeleton; gate/reward, production hook/RAM layout and Unit9 overall remain open'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--poc',type=Path,required=True);p.add_argument('--wsc',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True)
    a=p.parse_args();b,m=build(a.poc.read_bytes(),a.wsc.read_bytes())
    a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2))
if __name__=='__main__': main()
