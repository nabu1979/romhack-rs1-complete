"""Read-only event-entry call inventory; does not decode arbitrary bytecode."""
from pathlib import Path
import hashlib, json

rom = Path('analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(rom).hexdigest() == 'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'

split = int.from_bytes(rom[0xe261e:0xe2620], 'little')

def start(i):
    return 0xd0000 + int.from_bytes(rom[0xe2620+2*i:0xe2622+2*i], 'little') + (0x10000 if i >= split else 0)

heads = []
for i in range(1023):
    a, b = start(i), start(i+1)
    if b > a and rom[a] == 0x1b:
        heads.append({'id':f'{i:04X}', 'offset':f'{a:06X}', 'child':rom[a+1:a+3].hex().upper()})

records = {}
for i in [0x46, 0x6e, 0x70, 0x71, 0x77, 0x34d, 0x355]:
    a,b = start(i),start(i+1)
    records[f'{i:04X}'] = {'start':f'{a:06X}', 'end_exclusive':f'{b:06X}', 'raw':rom[a:b].hex(' ')}

print(json.dumps({
    'method':'Known 1B only at pointer-defined entry; last ID omitted because terminal pointer not assumed',
    'heads':heads,
    'target_records':records
}, indent=2))
