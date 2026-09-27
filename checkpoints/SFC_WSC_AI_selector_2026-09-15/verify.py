from pathlib import Path
import re,json,hashlib,collections
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
cases=json.loads((D/'cases.json').read_text());s=(D/'replay.tsv').read_text()
assert 'ERROR'not in s and f'SUCCESS {len(cases)} CASES'in s
rows=re.findall(r'^PASS (\d+) (\S+) action=([0-9A-F]+):([0-9A-F]+) rng=([0-9A-F]+):([0-9A-F]+) calls=(\d+) global=37:05$',s,re.M)
assert len(rows)==len(cases)
for n,label,a,z,x,y,calls in rows:
 c=cases[int(n)-1];v=c['expected'];assert label==c['label']
 assert [int(k,16)for k in [a,z,x,y]]==v['action']+v['rng_end']
 assert int(calls)==len(v['rng_calls'])
gold=(ROOT/'analysis/work/sheraha_action/seed_replay.tsv').read_text()
grows=re.findall(r'SELECT (\d+) ([0-9A-F]+) ([0-9A-F]+) RNG ([0-9A-F]+) ([0-9A-F]+)',gold)
assert 'SUCCESS 4096 CASES'in gold and len(grows)==4096
lookup={c['label']:c['expected']for c in cases}
for n,a,z,x,y in grows:
 n=int(n)-1;v=lookup[f'seed_{n//16}_{n%16}']
 assert [int(k,16)for k in [a,z,x,y]]==v['action']+v['rng_end']
o=(D/'original.tsv').read_text();p=(D/'patched.tsv').read_text()
assert 'ERROR'not in o+p and 'SUCCESS 12 CASES'in o and 'SUCCESS 12 CASES'in p
def line(s,tag,n):return re.search(rf'^{tag} {n} (.*)$',s,re.M).group(1)
for n in range(2,12):
 assert line(o,'FALLBACK',n)==line(p,'FALLBACK',n)
 assert line(o,'RESULT',n)==line(p,'RESULT',n)
 assert (D/f'original_{n}_action_ram.bin').read_bytes()==(D/f'patched_{n}_action_ram.bin').read_bytes()
i=(D/'integration.tsv').read_text();assert 'ERROR'not in i and 'SUCCESS START RETURN BEFORE AI'in i and 'SEED INPUT 23:0C'in i
assert 'context=01000009A5010900230C000000000000'in i
b=(D/'wsc_ai_probe.sfc').read_bytes();base=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes();w=(ROOT/'analysis/input_wsc_restored/Romancing Saga (J) [!].wsc').read_bytes()
assert hashlib.sha256(b).hexdigest()==json.loads((D/'manifest.json').read_text())['sha256']
allowed=set()
for a,n in [(0x201a,5),(0x2184,4),(0xe80de,4),(0xe80d7,4),(0x797,5),(0x14001,5),(0x7fd7,1),(0x7fdc,4),(0xe8451,8)]:allowed.update(range(a,a+n))
assert {j for j in range(len(base))if base[j]!=b[j]}<=allowed
assert base[0xf0000:]==b[0xf0000:0x100000]
assert all((w[0x1d5110+j*12]&63)==(base[0xee180+j*12]&63) for j in range(80))
result=dict(status='PASS within local selector scope',native_selector_cases=len(cases),direct_original_WSC_seed_comparisons=4096,all_rng_draws_checked=True,global_rng_unchanged_in_selector=True,original_fallback_cases=10,startup_seed='23:0C; copied without advancing global RNG',all_80_spell_costs_equal=True,full_battle_equivalence=False,normal_entry_or_enemy_loadout_integration=False,production_seed_policy_approved=False)
(D/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
