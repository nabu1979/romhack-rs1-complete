from pathlib import Path
import json,hashlib,re
R=Path(__file__).resolve().parents[2]
w=R/'analysis/work/sfc_common_probe'
m=json.loads((w/'environment.json').read_text())
for k in ('sfc_rom','mesen_core','runner'):
 assert hashlib.sha256((R/m[k]['path']).read_bytes()).hexdigest()==m[k]['sha256']
for n in ('exit.json','reload_exit.json'):assert json.loads((w/n).read_text())['returncode']==0
assert (w/'trace.tsv').read_text().endswith('PASS_STOP\n')
assert (w/'reload_trace.tsv').read_text().endswith('RELOAD_MATCH_PASS_STOP\n')
expected=(w/'expected.txt').read_text()
assert (w/'reload_trace.tsv').read_text().splitlines()[0]=='RELOADED '+expected
d=R/'analysis/work/sfc_field_input_diagnostic'
assert json.loads((d/'exit.json').read_text())['returncode']==0
rows={}
for line in (d/'trace.tsv').read_text().splitlines():
 if line.startswith('RECEIVE '):
  row=dict(re.findall(r'(\w+)=([^ ]+)',line));rows[int(row['frame'])]=row
for f in (3,4,5):assert rows[f]['joy']=='0100' and rows[f]['dp00_20'].startswith('0001')
for f in (9,10,11):assert rows[f]['joy']=='0080' and rows[f]['dp00_20'].startswith('8000')
for f in (6,7,12,13,14):assert rows[f]['joy']=='0000' and rows[f]['dp00_20'].startswith('0000')
result={'common_gate':'passed (separate save/reload processes)','normal_field_parent_child_example':'not_yet_confirmed','input_delivery':'controller readback, SNES JOY1 and sampled game RAM agree','right_frames':[3,4,5],'a_frames':[9,10,11],'latest_state':'analysis/work/sfc_field_input_diagnostic/last.mss','latest_state_reload_verified':False,'next_task':'inspect current game movement/contact acceptance conditions; no repeated waiting or periodic input'}
(d/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False))
