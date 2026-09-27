"""Combined provenance/action-entry PoC. Dedicated branch is a fixed test action, NOT WSC AI."""
from pathlib import Path
import hashlib,json,runpy
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'analysis/work/sfc_battle_dispatch'
runpy.run_path(str(ROOT/'analysis/work/sfc_battle_origin/build_probe.py'))
base=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
b=bytearray((ROOT/'analysis/work/sfc_battle_origin/origin_probe.sfc').read_bytes());changes=[]
def put(a,h):
 h=bytes.fromhex(h) if isinstance(h,str)else h
 assert a<0x100000 or all(v==255 for v in b[a:a+len(h)]),'overlap'
 changes.append(dict(offset=f'{a:06X}',before=b[a:a+len(h)].hex(),after=h.hex()));b[a:a+len(h)]=h
code=bytearray();fix=[]
def p(h):code.extend(bytes.fromhex(h))
def reject(h):p(h);p('F0 03 82 00 00');fix.append(len(code)-2)
p('08 C2 30 48 E2 20')
for h in ['AF04FF7F C9A5','AF05FF7F C901','AF06FF7F C909','AF03FF7F C909','AF02FF7F C900','AF07FF7F C900','AF0C1300 C9F5']:reject(h)
p('A981 8F731300 A907 8F741300 A93A 856F A985 8570 C220 68 28 6B')
fallback=len(code)
p('A900 856F A98A 8570 A920 8571 C220 68 28 6B')
for q in fix:code[q:q+2]=(fallback-q-2).to_bytes(2,'little',signed=True)
assert len(code)<0x180
put(0x100800,code)
put(0x100980,'08 C220 48 E220 A959 856F A984 8570 A91D 8571 C220 68 28 6B')
put(0x100a00,base[0xe8451:0xe8459]+bytes.fromhex('03 80 89 20'))
put(0xe8451,'03008820 0259841F')
b[0x7fdc:0x7fe0]=bytes(4);s=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(s^65535).to_bytes(2,'little')+s.to_bytes(2,'little')
D.mkdir(parents=True,exist_ok=True)
(D/'dispatch_probe.sfc').write_bytes(b)
(D/'manifest.json').write_text(json.dumps(dict(purpose=__doc__,origin_sha256=hashlib.sha256((ROOT/'analysis/work/sfc_battle_origin/origin_probe.sfc').read_bytes()).hexdigest(),output_sha256=hashlib.sha256(b).hexdigest(),changes=changes),indent=2))
print('Combined probe built',len(code),'byte dispatcher')
