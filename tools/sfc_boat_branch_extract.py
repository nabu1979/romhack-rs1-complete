"""Read-only evidence for the selected ship conversation, not a full decoder."""
from pathlib import Path
import hashlib,json
r=Path('analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
sha=hashlib.sha256(r).hexdigest();assert sha=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
def event(i):
 def off(k):return 0xd0000+int.from_bytes(r[0xe2620+k*2:0xe2622+k*2],'little')+(0x10000 if k>=0x36a else 0)
 a,b=off(i),off(i+1);return {'start':f'{a:06X}','end_exclusive':f'{b:06X}','raw':r[a:b].hex(' ')}
assert r[0x3861:0x3869]==bytes.fromhex('fa 20 34 a3 64 9b 4c de')
assert int.from_bytes(r[0x22ce:0x22d0],'little')==0xb861
out={'rom_sha256':sha,'events':{f'{i:04X}':event(i) for i in [0x15,0x1c9,0x1ff,0x130]},
 'native':{'choice19_B427':r[0x3427:0x3454].hex(' '),'terminate40_4B_B861':r[0x3861:0x386b].hex(' '),'post_command_A0D2':r[0x20d2:0x20e0].hex(' ')},
 'scoped_common_processing':{f'{i:02X}':{'pointer_raw':r[0xe8000+i*2:0xe8002+i*2].hex(' '),'sample_offset':f'{a:06X}','sample_raw':r[a:a+80].hex(' '),'semantics':'not fully decoded'} for i,a in [(0x1f,0xec16f),(0x0b,0xebcef)]},
 'status':'Static success-path candidate; no boarding or parent-resume dynamic proof'}
print(json.dumps(out,indent=2))
