"""Extract bounded HP arithmetic evidence. Does not patch or execute the ROM."""
from pathlib import Path
import hashlib, json

ROM = Path('analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc')
EXPECTED = 'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
r = ROM.read_bytes()
assert len(r) == 1048576 and hashlib.sha256(r).hexdigest() == EXPECTED

checks = {
    0xEC55A: '20 96 ec 10 60 1f 05 07 cd 20 12 94 96 1f 06',
    0xEC569: '20 96 ec 0e 60 1f 05 07 cd 20 10 94 96 1f 06',
    0xEC578: '20 98 ec 10 60 1f 05 fa cc 20 8f 94 98 1f 06',
    0xEC587: '20 98 ec 0e 60 1f 05 fa cc 20 8d 94 98 1f 06',
    0xEC596: '21 8f 2f 8d 23 d7 1f 02 a8 c5 20 8d 2c 8d 23 d7 1f 06 20 8d 2c 8f 1f 06',
    0xEC6DA: '20 98 0c 75 c5 1f e1 00 01 e3 0e 60 1f 8a 98 94 98 31 d7 1f 20 8d 94 98 1f 06',
    0xEC6F4: '20 98 ec 0d 60 1f 05 fa cc 6a 98 74 98 c6 20 1f 02 8a cf',
    0xECCFA: '20 98 0c 75 c5 1f e1 00 01 23 98 1f 06',
    0xECD07: '20 96 0c 00 e1 00 01 23 96 1f 06',
    0xE98F7: '05 da c6 21 8d ce 00 1f 02 0f 99 05 64 d3 03 21 98 00 05 f4 c6 02 30 d0',
    0x629A: '20 2a e4 20 9d e5 b0 09 9c 4e 16 9c 4f 16 9c 50 16 4c c1 dd',
}
for a, raw in checks.items():
    b = bytes.fromhex(raw)
    assert r[a:a+len(b)] == b, f'Raw mismatch at {a:06X}'

result = {
    'rom': {'size': len(r), 'sha256': EXPECTED, 'copier_header_bytes': 0},
    'method': 'Static interpretation supported by raw bytes; no dynamic execution',
    'raw_checks_passed': len(checks),
    'static_semantics': {
        'EC6DA': 'p=0x600e+((u8[0x1375]&0x1f)*0x100); u16[7f:p]=max(u16[7f:p]-u16[0x13d7],0); u16[0x138d]=u16[7f:p]',
        'EC596': 'u16[0x138d]=min(u16[0x138d]+u16[0x13d7],u16[0x138f])',
        'EC6F4': 'OR 0x20 into u8[7f:0x600d+((u8[0x1375]&0x1f)*0x100)]',
        'E98F7': 'call C6DA; if u16[0x138d]>0 continue; if zero enter additional processing then C6F4'
    },
    'not_proven': [
        'Full defeat processing',
        'Battle return',
        'HP display',
        'All HP callers',
        'Safe supported HP maximum',
        'HP40000 in live battle'
    ]
}
print(json.dumps(result, ensure_ascii=False, indent=2))
