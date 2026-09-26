"""Check actual Mesen observations; reference arithmetic is only an oracle."""
from pathlib import Path
import csv
import hashlib
import json

w=Path('analysis/work/sfc_hp_boundary')
cases=json.loads((w/'cases.json').read_text())
rows=list(csv.DictReader((w/'results.tsv').open(),delimiter='\t'))
assert len(rows)==len(cases)==26
for index,(c,row) in enumerate(zip(cases,rows),1):
    assert int(row['id'])==index and row['kind']==c['kind']
    for key in ['hp','max','amount']: assert int(row[key])==c[key]
    expected=max(c['hp']-c['amount'],0) if c['kind']=='damage' else min(c['hp']+c['amount'],c['max'])
    branch=('positive' if expected else 'zero') if c['kind']=='damage' else 'writeback'
    assert int(row['observed_hp'])==int(row['result_138d'])==expected,row
    assert int(row['observed_max'])==c['max'],row
    assert row['branch']==branch,row
    amount_after=c['amount'] if c['kind']=='damage' else expected-c['hp']
    assert int(row['amount_after'])==amount_after,row
trace=(w/'trace.tsv').read_text()
assert 'ALL_CASES_COMPLETE' in trace and 'HARNESS_ERROR' not in trace
assert 'PREFLIGHT_SAVE_RESTORE_OK' in trace and 'PREFLIGHT_INPUT_OK' in trace
assert 'PASS case26' in (w/'replay.tsv').read_text()
assert json.loads((w/'replay_process.json').read_text())['exit_code']==0
env=json.loads((w/'environment.json').read_text())
for f in env['files']:
    assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
print(json.dumps({'observations_passed':26,'damage':17,'heal':9,
    'base_rom_unchanged':True,'source_state_unchanged':True,
    'preflight_passed':True,'checkpoint_replay_passed':True,
    'suite_exit_code':124,'replay_exit_code':0,
    'limit':'Artificial CPU/WRAM fixture; no actual battle, display or completed death/return proof'},indent=2))
