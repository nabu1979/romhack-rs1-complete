"""Reproducible raw evidence; candidate names do not establish semantics."""
from pathlib import Path
import hashlib,json
r=Path('analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
h=hashlib.sha256(r).hexdigest();assert h=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
records={}
for i in [0,1,0xe8,0xf5,0xfe,0xff]:
 a=0xf0a08+i*16 if i<0xd0 else 0xf1888+(i-0xe8)*16
 records[f'{i:02X}']={'file':f'{a:06X}','raw':r[a:a+16].hex(' '),'first_word_le':int.from_bytes(r[a:a+2],'little')}
blocks={f'{a:06X}':r[a:a+n].hex(' ') for a,n in [(0xea3c0,0xc8),(0xed8f3,5),(0xec5ae,0x55),(0x15c57,0xb1)]}
print(json.dumps({'rom_sha256':h,'records':records,'raw_blocks':blocks,'candidate':'EA3EE onward: 1E bank selector and 16-byte arithmetic leading to8A08; HP read/write semantics unproven','unknown':['HP destination RAM','current versus maximum HP','signed clamp','damage and death path']},indent=2))
