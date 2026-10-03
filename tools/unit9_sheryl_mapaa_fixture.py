#!/usr/bin/env python3
"""Bounded map02/up and mapAA/down Sheryl counter A entry. No actor relocation or new RAM."""
from pathlib import Path
import argparse,json
from unit9_sheryl_counter_fixture import build as parent_build, helper as old_helper
from unit9_sheryl_choice_fixture import sha
from unit9_sheryl_revisit_fixture import BranchCode
ORG=0xD000
HOOK=0x94CC
NATIVE_MATCH=bytes.fromhex('A57C250DF0183A0AAAA5AC250DEB05AADD2711F00BE00000F004CACA80F218603860')
def helper():
 q=BranchCode();q.p('200000');q.br('B0','done')
 # Preserve the original miss result exactly on all denied paths.
 q.p('08 C230 48 DA 5A 7B C90018');q.br('D0','denied')
 q.p('AF00127E 298000');q.br('F0','denied')
 q.p('AFE0157E 29FF0F C90200');q.br('F0','map02')
 q.p('C9AA00');q.br('D0','denied')
 q.p('AFA0117E 293000');q.br('D0','denied')
 q.p('AF0C107E 29FF00 C90500');q.br('D0','denied')
 q.p('A5AC250D C90600');q.br('D0','denied')
 q.p('820000');q.fix.append((len(q.b)-2,'geometry_ok'))
 q.mark('map02');q.p('AFA0117E 293000 C91000');q.br('D0','denied')
 q.p('AF0C107E 29FF00 C95600');q.br('D0','denied')
 q.p('A5AC250D C95500');q.br('D0','denied')
 q.mark('geometry_ok')
 q.p('AF0B107E 29FF00 C5AA');q.br('D0','denied')
 # Search one additional tile, using the current native NPC positions.
 q.p('A57C250D');q.br('F0','denied')
 q.p('3A0AAA A5AC250D C90600');q.br('F0','down')
 q.p('3A');q.p('820000');q.fix.append((len(q.b)-2,'far_row'))
 q.mark('down');q.p('1A');q.mark('far_row');q.p('EB05AA')
 q.mark('far_loop');q.p('DD2711');q.br('F0','candidate')
 q.p('E00000');q.br('F0','denied');q.p('CACA 820000');q.fix.append((len(q.b)-2,'far_loop'))
 q.mark('candidate');q.p('48 DA 8A4AAA BD5D14 29FF00 C94800');q.br('D0','reject_candidate')
 q.p('BD6511 294000');q.br('D0','reject_candidate')
 q.p('FA BD7C14 C9FF00');q.br('D0','reject_event')
 q.p('68 8305 8A8303 7AFA682838');q.br('B0','done')
 q.mark('reject_candidate');q.p('FA')
 q.mark('reject_event');q.p('68')
 q.mark('denied');q.p('7AFA6828')
 q.mark('done');q.p('5CED9401')
 q.mark('nearest');q.p(NATIVE_MATCH.hex())
 b=bytearray(q.done());addr=ORG+q.labels['nearest'];b[1:3]=addr.to_bytes(2,'little')
 return bytes(b),{k:ORG+v for k,v in q.labels.items()}
def build(poc,wsc):
 src,parent=parent_build(poc,wsc);code,labels=helper();b=bytearray(src)
 old,_=old_helper()
 assert src[HOOK:HOOK+4]==bytes.fromhex('5C00D021')
 assert src[0x10D000:0x10D000+len(old)]==old
 assert src[0x10D000+len(old):0x10D000+len(code)]==b'\xff'*(len(code)-len(old))
 b[HOOK:HOOK+4]=bytes.fromhex('5C00D021');b[0x10D000:0x10D000+len(code)]=code
 b[0x7FDC:0x7FE0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 changed=[i for i,(x,y)in enumerate(zip(src,b))if x!=y]
 assert set(changed)<=set(range(HOOK,HOOK+4))|set(range(0x7FDC,0x7FE0))|set(range(0x10D000,0x10D000+len(code)))
 return bytes(b),dict(parent_sha256=sha(src),output_sha256=sha(b),bytes=len(b),hook='01:94CC..94CF',helper='21:D000',helper_bytes=len(code),helper_sha256=sha(code),labels={k:f'21:{v:04X}'for k,v in labels.items()},changed_original_offsets=[f'{i:06X}'for i in changed if i<0x100000],extra_allocated_bytes=len(code)-len(old),new_ram_bytes=0,original_nearest_match_precedes_far_match=True,scope='map02 y56/up/A to y54 retained; mapAA y05/down/A to y07 added; current same-x active kind48/event00FF only; no actor/query/CPU/cursor/result writes',parent=parent)
def original_control(sfc):
 assert len(sfc)==0x100000 and sfc[HOOK:HOOK+len(NATIVE_MATCH)]==NATIVE_MATCH
 b=bytearray(sfc)+bytearray(b'\xff'*0x100000);code,_=helper()
 b[HOOK:HOOK+4]=bytes.fromhex('5C00D021');b[0x10D000:0x10D000+len(code)]=code;b[0x7FD7]=11
 b[0x7FDC:0x7FE0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7FDC:0x7FE0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 return bytes(b)
def main():
 p=argparse.ArgumentParser()
 for n in ('poc','wsc','output','manifest'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();b,m=build(a.poc.read_bytes(),a.wsc.read_bytes());a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(m['output_sha256'],m['helper_bytes'])
if __name__=='__main__':main()
