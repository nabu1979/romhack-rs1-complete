from pathlib import Path
import hashlib,json,re
D=Path('analysis/work/sfc_battle_dispatch');ROOT=Path('.')
o=(D/'original.tsv').read_text();p=(D/'patched.tsv').read_text();integ=(D/'integration.tsv').read_text()
assert 'ERROR' not in o+p+integ
assert 'SUCCESS 12 CASES' in o and 'SUCCESS 12 CASES' in p
assert 'SUCCESS START RETURN BEFORE AI' in integ
def line(s,tag,n):
 m=re.search(rf'^{tag} {n} (.*)$',s,re.M);return m.group(1) if m else None
for n in range(2,12):
 assert line(o,'FALLBACK',n)==line(p,'FALLBACK',n)
 assert line(o,'RESULT',n)==line(p,'RESULT',n)
 assert (D/f'original_{n}_action_ram.bin').read_bytes()==(D/f'patched_{n}_action_ram.bin').read_bytes()
for n in [1,12]:
 assert line(p,'FALLBACK',n) is None
 assert line(p,'RESULT',n)=='action=81070000 metadata=B4 RNG=3705 SP=1F0B VMSTACK=5C16 DATA=1D context=01000009A50109000000000000000000'
base=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
b=(D/'dispatch_probe.sfc').read_bytes();manifest=json.loads((D/'manifest.json').read_text())
assert hashlib.sha256(b).hexdigest()==manifest['output_sha256']
allowed=set()
for a,n in [(0x201a,5),(0x2184,4),(0xe80de,4),(0xe80d7,4),(0x797,5),(0x14001,5),(0x7fd7,1),(0x7fdc,4),(0xe8451,8)]:allowed.update(range(a,a+n))
diff={j for j in range(len(base)) if base[j]!=b[j]};assert diff<=allowed
assert base[0xf0000:]==b[0xf0000:0x100000]
result=dict(status='PASS within boundary fixtures',original_cases=12,patched_cases=12,fallback_matches=10,action_work_bytes_compared_per_fallback=256,selected_test_actions=2,startup_in_combined_rom='PASS',full_startup_to_AI_continuous=False,WSC_AI_implemented=False,original_enemy_data_changed=False,original_rng_code_changed=False)
(D/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
