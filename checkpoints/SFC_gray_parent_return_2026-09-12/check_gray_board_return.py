from pathlib import Path
import re,json
p=Path('analysis/work/gray_board_trace')
lines=(p/'trace.tsv').read_text().splitlines()
def one(tag):
 rows=[s for s in lines if s.startswith(tag+'\t')];assert len(rows)==1,(tag,len(rows));return rows[0]
def context(s):return re.search(r'context=([0-9A-F]+)',s).group(1)
a,b,c,d=[one(t) for t in ['RESTORED','WATCH_A154','WATCH_A168','PARENT_RESUMED']]
for s in [a,b,c,d]:
 assert 'D=1200 ' in s and 'mode=00 ' in s
 assert context(s)[2:18]=='A7E81A00EB000000'
assert context(a)[:2]=='01'
assert context(b)[:34]=='01A7E81A00EB000000878B1A878B000000'
assert context(c)[:34]=='00A7E81A00EB000000878B1A878B000000'
assert 'PC=00:A0A5 ' in d and 'X=0000 ' in d and 'frame=2658 ' in d
assert json.loads((p/'exit.json').read_text())['exit_code']==0
assert (p/'last.mss').stat().st_size>0
result={'pass':True,'parent':'0130','child':'0015','parent_resume':'1A:E8A7','child_end':'1A:8B87','DP':'1200','frame':2658,'limit':'Stopped before first resumed parent opcode; not proof of transport or integrated overlay'}
(p/'checked.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
