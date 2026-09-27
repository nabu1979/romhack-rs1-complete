from pathlib import Path
import importlib.util,json
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
spec=importlib.util.spec_from_file_location('wsc_model',ROOT/'analysis/work/sheraha_action/model.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
cases=[]
def add(name,x,y,rank=0,stat=80,mana=None):
 mana=m.MANA if mana is None else mana
 z=m.choose(x,y,mana,rank,stat)
 cases.append(dict(label=name,x=x,y=y,rank=rank,stat=stat,mana=mana,expected=z))
for c in json.loads((ROOT/'analysis/work/sheraha_action/cases.json').read_text()):add(c['label'],c['x'],c['y'],c.get('rank',0),80,c.get('mana'))
for stat in [0,40,95,96,255]:
 for rank in [0,15,255]:add(f'stat_{stat}_rank_{rank}',88,7,rank,stat)
for x in range(256):
 for y in range(16):add(f'seed_{x}_{y}',x,y)
def lua(x):
 if x is None:return 'nil'
 if isinstance(x,str):return json.dumps(x)
 if isinstance(x,list):return '{'+','.join(map(lua,x))+'}'
 if isinstance(x,dict):return '{'+','.join(k+'='+lua(v)for k,v in x.items())+'}'
 return str(x)
(D/'cases.lua').write_text('return '+lua(cases)+'\n')
(D/'cases.json').write_text(json.dumps(cases,indent=2))
print('Cases',len(cases))
