#!/usr/bin/env python3
"""E4-only official definition delta atop the bounded Sheryl revisit fixture."""
from pathlib import Path
import argparse,json
from unit9_sheryl_revisit_fixture import build as parent_build
from unit9_sheryl_choice_fixture import sha

OFFSET=0xEE0F4
WSC_OFFSET=0x1D5084
def build(poc,wsc):
    src,parent=parent_build(poc,wsc)
    assert src[OFFSET:OFFSET+5]==bytes.fromhex('0D 01 80 01 00')
    assert wsc[WSC_OFFSET:WSC_OFFSET+5]==bytes.fromhex('1D 01 80 01 00')
    b=bytearray(src);b[OFFSET]=wsc[WSC_OFFSET]
    b[0x7FDC:0x7FE0]=bytes(4);cs=(sum(b)+510)&65535
    b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
    diff=[i for i,(x,y) in enumerate(zip(src,b)) if x!=y]
    assert set(diff)<={OFFSET,*range(0x7FDC,0x7FE0)} and OFFSET in diff
    assert b[0x100000:]==src[0x100000:]
    return bytes(b),dict(parent_sha256=sha(src),output_sha256=sha(b),
        definition_offset=OFFSET,wsc_definition_offset=WSC_OFFSET,
        before='0D 01 80 01 00',after='1D 01 80 01 00',
        changed_offsets=[f'{i:06X}' for i in diff],extra_allocated_bytes=0,
        common_driver_and_expansion_unchanged=True,parent=parent)
def main():
    p=argparse.ArgumentParser()
    for n in ('poc','wsc','output','manifest'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();b,m=build(a.poc.read_bytes(),a.wsc.read_bytes())
    a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n')
    print(m['output_sha256'])
if __name__=='__main__':main()
