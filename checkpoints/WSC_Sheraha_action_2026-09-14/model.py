"""ROM-derived WSC F5 action selection, through 39:DEAA (before target selection).
No independence/uniform-distribution assumption. Seed counts are conditional enumerations.
"""
from pathlib import Path
from collections import Counter
import json, hashlib
ROOT=Path(__file__).resolve().parents[3]
ROM=ROOT/'analysis/input_wsc_restored/Romancing Saga (J) [!].wsc'
b=ROM.read_bytes()
assert hashlib.sha256(b).hexdigest()=='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
MASK=[0,0xb1,0,0x55,0,0x41,0,0,0,0x48]
MANA=[0,40,0,40,0,40,0,40,0,40]
def choose(x,y,mana=None,rank=0,stat=80):
 mana=MANA if mana is None else mana
 rng=[]
 def R(n):
  nonlocal x,y
  if not n:return 0
  x=(3*x+y)&255;y=(y+1)&15
  v=x%n;rng.append([n,v,x,y]);return v
 p=min(255,b[0x1d63f0+min(rank,15)]+2*stat)
 school=R(9)
 for _ in range(10):
  if mana[school]:break
  school=(school+1)%10
 else:school=None
 if school is not None:
  q=min(255,b[0x1d62e0+0xf5]+b[0x1d63e0+min(rank,15)])
  if R(255)<=q:
   for bit in range(7,-1,-1):
    if MASK[school]&(1<<bit) and mana[school]>=(b[0x1d5110+(school*8+bit)*12]&63):
     if R(255)<p:return {'action':[school|128,bit],'rng_end':[x,y],'rng_calls':rng,'school':school,'p':p,'q':q}
 # 39:DDD0 scans actor+53; F5 has precisely one valid item (64,09).
 R(255) # weapon slot selection; one-entry table [1D6408]=FF always passes
 # [1D6198]=0100. 39:DE6D tests low byte AL=0 -> no skill RNG; AH remains 0.
 return {'action':[0x64,0],'rng_end':[x,y],'rng_calls':rng,'school':school,'p':p,'q':None if school is None else q}

def build():
 cases=[];counts=Counter();first={}
 for x in range(256):
  for y in range(16):
   z=choose(x,y);key=tuple(z['action']);counts[key]+=1;first.setdefault(key,(x,y))
 for a,(x,y) in sorted(first.items()):cases.append(dict(label=f'normal_{a[0]:02x}_{a[1]:02x}',x=x,y=y))
 # Exact observed run and state-dependent questions that materially affect interpretation.
 cases.append(dict(label='natural_seed',x=0x5e,y=1))
 for rank in [0,3,4,15]:cases.append(dict(label=f'rank_{rank}',x=88,y=7,rank=rank))
 for hp in [1,20000,40000]:cases.append(dict(label=f'hp_{hp}',x=0x5e,y=1,hp=hp))
 for label,m in [('all_mana_zero',[0]*10),('empty_qi_only',[0,0,0,0,0,0,0,40,0,0]),('water_cost1',[0,1,0,0,0,0,0,0,0,0]),('water_cost8',[0,8,0,0,0,0,0,0,0,0]),('water_cost9',[0,9,0,0,0,0,0,0,0,0]),('wind_cost1',[0,0,0,1,0,0,0,0,0,0]),('water_exhausted',[0,0,0,40,0,40,0,40,0,40])]:
  cases.append(dict(label=label,x=0x5e,y=1,mana=m))
 for c in cases:c['expected']=choose(c['x'],c['y'],c.get('mana'),c.get('rank',0))
 Path(__file__).with_name('cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2))
 Path(__file__).with_name('cases.lua').write_text('return {\n'+''.join('{label="'+c['label']+'",x='+str(c['x'])+',y='+str(c['y'])+',rank='+str(c.get('rank',0))+',hp='+str(c.get('hp',40000))+',mana={'+','.join(map(str,c.get('mana',MANA)))+'}},\n' for c in cases)+'}\n')
 out={'assumptions':'All 4096 incoming PRNG states equally enumerated, rank=0, stat=80, original mana and masks. Not measured battle probabilities. Counts stop before targeting.','counts':{f'{a:02X}:{s:02X}':n for (a,s),n in sorted(counts.items())},'cases':len(cases)}
 Path(__file__).with_name('seed_enumeration.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':build()
