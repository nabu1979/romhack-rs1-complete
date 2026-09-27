from pathlib import Path
import json,hashlib,re
d=Path('analysis/work/sfc_battle_origin')
g=(d/'guards.tsv').read_text();i=(d/'integration.tsv').read_text()
assert 'ERROR' not in g+i and 'SUCCESS 22 CASES' in g
passed=[x for x in g.splitlines() if x.startswith('PASS ')]
assert len(passed)==22
assert sum('registers=PASS' in x for x in passed)==20
assert all('neighbors=69/96' in x for x in passed)
assert 'SUCCESS START RETURN BEFORE AI frame=142' in i
assert 'context=01000009A50109000000000000000000' in i
manifest=json.loads((d/'manifest.json').read_text())
assert hashlib.sha256((d/'origin_probe.sfc').read_bytes()).hexdigest()==manifest['probe_sha256']
result=dict(integration='PASS; synthetic resolver entry to original startup return',guard_cases=len(passed),register_entry_checks=20,neighbor_checks=22,production_implementation=False,global_ram_availability_proven=False)
(d/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
