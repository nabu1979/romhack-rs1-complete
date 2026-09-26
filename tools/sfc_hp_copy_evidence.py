from pathlib import Path
import hashlib,json
r=Path('analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
h=hashlib.sha256(r).hexdigest();assert h=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
assert r[0xed725:0xed72c]==bytes.fromhex('20 96 ec 00 60 1f 06')
assert r[0xed8f3:0xed8f8]==bytes.fromhex('27 96 27 96 06')
assert r[0xea411:0xea41f]==bytes.fromhex('27 96 8a 96 8c 98 1f 05 f3 d8 8a 96 8c 98')
blocks={f'{a:06X}':r[a:a+n].hex(' ') for a,n in [(0xea3c9,0x5a),(0xed725,7),(0xed8f3,5),(0xec550,0x48),(0x5e3b,0x7f),(0x5eba,0x48),(0x600a,14),(0x60b4,0x50),(0x642a,0xa5),(0x63d8,0x40)]}
refs={}
for raw in ['0e 60','10 60']:
 p=bytes.fromhex(raw);refs[raw]=[f'{a:06X}' for a in range(0xe8050,0xed900) if r[a:a+2]==p]
print(json.dumps({'rom_sha256':h,'raw_blocks':blocks,'operand_references_not_all_semantic_xrefs':refs,'static_copy_destinations':['7F:600E','7F:6010'],'limit':'No dynamic loader invocation or damage/death verification'},indent=2))
