"""Check original-ROM evidence and native CPU logs against independently derived selection model."""
from pathlib import Path
import json, re, hashlib
from collections import Counter
from model import choose, b, ROOT
D=Path(__file__).resolve().parent
cases=json.loads((D/'cases.json').read_text())
def rows(path):
 s=path.read_text()
 vals=re.findall(r'SELECT (\d+) ([0-9A-F]+) ([0-9A-F]+) RNG ([0-9A-F]+) ([0-9A-F]+)',s)
 return s,[(int(n),*[int(v,16) for v in (a,z,x,y)]) for n,a,z,x,y in vals]
s,rs=rows(D/'replay.tsv');assert f'SUCCESS {len(cases)} CASES' in s
assert len(rs)==len(cases);assert len({r[0] for r in rs})==len(cases)
for n,*r in rs:
 c=cases[n-1];z=choose(c['x'],c['y'],c.get('mana'),c.get('rank',0));assert r==z['action']+z['rng_end'],(n,r,z)
s,rs=rows(D/'seed_replay.tsv');assert 'SUCCESS 4096 CASES' in s;assert len(rs)==4096
assert {r[0] for r in rs}==set(range(1,4097))
counts=Counter()
for n,*r in rs:
 z=choose((n-1)//16,(n-1)%16);assert r==z['action']+z['rng_end'],(n,r,z)
 counts[f'{r[0]:02X}:{r[1]:02X}']+=1
assert dict(counts)==json.loads((D/'seed_enumeration.json').read_text())['counts']
assert 'SUCCESS NORMAL_AI_RETURN' in (D/'observe_corrected.tsv').read_text()
m=(D/'mana_trace.tsv').read_text();assert 'SUCCESS NEXT AI' in m
assert 'IP=DB24 SI=144D action=81,00 mana=00 28' in m
assert 'IP=DB78 SI=144D action=81,00 mana=00 27' in m
ram=(D/'ai_entry_ram.bin').read_bytes();assert len(ram)==65536
assert ram[0x145f+0xa]==0xf5
assert ram[0x145f+0x53:0x145f+0x63]==bytes.fromhex('64 09 '+'ff '*14)
assert b[0x1d63d5]==128 and b[0x1d6408]==255 and b[0x1d6198:0x1d619a]==bytes.fromhex('00 01')
# Captured raw code windows are checked against the hash-identified ROM.
for v in json.loads((D/'evidence.json').read_text())['code_windows']:
 a=int(v['file_offset'],16);n=v['length'];assert hashlib.sha256(b[a:a+n]).hexdigest()==v['sha256']
result={'rom_sha256':hashlib.sha256(b).hexdigest(),'normal_ai_observed':True,'native_seed_cases':4096,'state_variant_cases':len(cases),'action_and_rng_mismatches':0,'mana_consumption_40_to_39_observed':True,'counts':dict(sorted(counts.items())),'scope':'Original WSC AI local selection and documented natural action. No SFC validation; conditional seed enumeration is not measured in-battle frequencies.'}
(D/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
