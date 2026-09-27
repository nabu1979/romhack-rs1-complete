"""Reproduce bounded spell-storage evidence; no ROM patch is generated.

Run from project root. Requires the original two ROMs and saved probe logs.
Only loader/mask interpretation is checked; SFC AI is explicitly not certified.
"""
from pathlib import Path
import hashlib, json, re, sys

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'analysis/work/sheraha_spell_mapping'
paths = {
    'sfc': 'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc',
    'wsc': 'analysis/input_wsc_restored/Romancing Saga (J) [!].wsc',
}
hashes = {
    'sfc': 'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
    'wsc': '82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412',
}
roms = {k: (ROOT / p).read_bytes() for k,p in paths.items()}
for k,r in roms.items():
    assert hashlib.sha256(r).hexdigest() == hashes[k]
s,w = roms['sfc'],roms['wsc']
record = w[0x1f2648:0x1f2670]
assert record[30:].hex() == 'a8b1a855a8412800a848'

checks = {
 'wsc': {
  0x3c1ad9: '8b04a88074102688653b247f2688452726884531',
  0x3c1b48: '8b04a880741026886540247f2688452c26884536eb0c268865412688452d26884537',
  0x393c73: 'b301b100845ef0745b',
  0x393c80: '8a5eeec0e30302d9',
  0x393cd7: 'fec1d0e380f9087302eb95',
  0x39dd00: '8d7d3a8a015fb100',
  0x39dd47: 'b0072ac1884408',
 },
 'sfc': {
  0x4f19c: '06019024bf00001e8980d00e990000bf01001e991400e8e8800e297f990100bf01001e991500e8e8c8c8a501d0d2',
 },
}
for k,blocks in checks.items():
    for a,raw in blocks.items():
        assert roms[k][a:a+len(bytes.fromhex(raw))] == bytes.fromhex(raw), (k,hex(a))

trace = (WORK/'wsc_f5_reads.tsv').read_text()
assert 'RESTORE_ROUNDTRIP_OK state=02 map=0002 mode=04' in trace
assert '187\tBATTLE_START' in trace and '306\tSUCCESS F5_READS=25' in trace
ram = (WORK/'wsc_f5_loaded_wram.bin').read_bytes()
assert len(ram)==65536
power = ram[0x145f+0x26:0x145f+0x30]
learned = ram[0x145f+0x3a:0x145f+0x44]
assert power.hex()=='00280028002800280028'
assert learned.hex()=='00b10055004100000048'

logs=(WORK/'sfc_pair_probe.tsv').read_text()
assert 'SUCCESS TWO_CASES' in logs and logs.count('READ ')==20
results={int(i): (bytes.fromhex(p),bytes.fromhex(m),int(n)) for i,p,m,n in re.findall(
 r'RESULT (\d+) power=(.*?) learned=(.*?) steps=(\d+)',logs)}
assert set(results)=={1,2}
assert results[1][0]!=power and results[1][1]==learned
assert results[2][:2]==(power,learned)
assert all(t[2]==75 for t in results.values())

print(json.dumps({
 'pass':True,
 'direct_copy_power_match':False,
 'translated_power_match':True,
 'translated_learned_match':True,
 'translation':'28 00 -> A8 00',
 'learned_candidate_count':12,
 'scope':'storage mapping only; AI/action selection not certified'
},ensure_ascii=False,indent=2))
