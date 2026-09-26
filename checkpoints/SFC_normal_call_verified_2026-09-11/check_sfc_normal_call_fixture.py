#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,re
R=Path(__file__).resolve().parents[2]; W=R/'analysis/work/sfc_normal_call_fixture'
rows=[];mode=None
for line in (W/'trace.tsv').read_text().splitlines():
 if line.startswith('AUX\t'):mode=int(re.search(r'mode1684=([0-9A-F]+)',line)[1],16)
 elif 'slots=' in line:
  fields=line.split('\t');rows.append({'tag':fields[1],'mode':mode,'dp':int(re.search(r'D=([0-9A-F]+)',line)[1],16),'depth':int(re.search(r'depth=(\d+)',line)[1]),'slots':re.search(r'slots=(.*)',line)[1].split(','),'line':line})
def one(tag):
 a=[x for x in rows if x['tag']==tag];assert len(a)==1,(tag,len(a));return a[0]
a=one('WATCH_B385');b=one('WATCH_B399');c=one('WATCH_A070');d=one('WATCH_A154');e=one('PARENT_DISPATCH_RESUMED')
assert a['depth']==0 and a['slots'][0]=='CD971AD297000000'
assert b['depth']==1 and b['slots'][0]=='D0971AD297000000'
assert c['slots'][1]=='B8901AE190000000'
assert d['depth']==1 and d['slots'][1]=='E1901AE190000000'
assert e['depth']==0 and e['slots'][0]=='D0971AD297000000'
lo=rows.index(b);hi=rows.index(e)
assert all(x['slots'][0]=='D0971AD297000000' for x in rows[lo:hi+1])
assert all(x['dp']==0x1200 and x['mode']==0 for x in rows[lo:hi+1])
paths=['analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc','analysis/tools/mesen_sfc_input_runner','analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so','analysis/work/sfc_call_v10/last.mss']
hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}
assert hashes[paths[0]]=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
result={'status':'PASS: normal-table original call/return under explicit ID-redirection fixture','natural_reachability':'NOT tested','full_event_end_and_field_return':'NOT tested; stopped at parent dispatcher before final2bytes','fixture_changes':{'cpu.x':['0100','0046'],'WRAM121F':['00','8C'],'WRAM1220':['02','00']},'mode1684':'00 observed, not forcibly written','depth':'0 -> 1 -> 0','parent':'0046 1A:97CD..97D2','child':'002E 1A:90B8..90E1','parent_resume':'1A:97D0','kept_parent_at_all_logged_points':True,'milestones':[x['line'] for x in [a,b,c,d,e]],'hashes':hashes}
(W/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['status'])
