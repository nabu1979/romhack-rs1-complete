"""Check native-call bridge evidence; do not claim lifecycle or full RAM identity."""
from pathlib import Path
import json,hashlib,re
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'analysis/work/sfc_battle_hook_design'
b=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(b).hexdigest()=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
assert int.from_bytes(b[0x5dcf+3*2:0x5dd1+3*2],'little')==0xdfd4
assert b[0xe8451:0xe8459].hex()=='20960cb1e360f41f'
assert b[0xe80de:0xe80e2].hex()=='03008002'
for a in [0xe9552,0xe95ba]:assert b[a:a+4].hex()=='03048002'
o=(D/'original.tsv').read_text();p=(D/'patched.tsv').read_text()
assert 'SUCCESS 6 CASES' in o and 'SUCCESS 8 CASES' in p and 'ERROR' not in o+p
def line(s,tag,i):return re.search(rf'^{tag} {i} (.*)$',s,re.M).group(1)
for i in range(1,7):
 assert line(o,'FALLBACK',i)==line(p,'FALLBACK',i)
 assert line(o,'RESULT',i)==line(p,'RESULT',i)
 a=(D/f'original_{i}_fallback_ram.bin').read_bytes();c=(D/f'patched_{i}_fallback_ram.bin').read_bytes()
 d=[j for j in range(len(a)) if a[j]!=c[j]]
 assert set(d)=={0x121c,0x16b3,0x16b5,*range(0x1efe,0x1f00),*range(0x1f01,0x1f0c),0x15800,0x15801}
 assert a[0x1300:0x1400]==c[0x1300:0x1400]
 assert a[0x1210:0x1212]==c[0x1210:0x1212]
 assert a[0x1658:0x1660]==c[0x1658:0x1660]
assert line(p,'RESULT',7)=='action=81070000 metadata=B4 RNG=3705 SP=1F0B VMSTACK=165C DATA=1D'
assert line(p,'RESULT',8)=='action=64000007 metadata=10 RNG=3705 SP=1F0B VMSTACK=165C DATA=1D'
ctx=(D/'context_trace.tsv').read_text();assert 'SUCCESS START RETURN BEFORE AI' in ctx and 'vm=E2801D' in ctx
result={'original_cases':6,'patched_cases':8,'fallback_matches':6,'selected_returns':2,'fallback_ram_differences_each':18,'startup_returns_before_ai':True,'production_context_allocated':False,'lifecycle_verified':False,'dedicated_ai_implemented':False,'status':'PASS within stated scope'}
print(json.dumps(result,indent=2))
