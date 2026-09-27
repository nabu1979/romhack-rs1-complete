from pathlib import Path
import json,re,hashlib
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
observations=[]
def word(b,a):return int.from_bytes(b[a:a+2],'little')
for name,action,cost,rng,frame in [('healing',(0x81,0),1,'a506',449),('drain',(0x64,0),0,'5309',510),('watergun',(0x81,4),3,'c505',449)]:
 s=(D/f'{name}.tsv').read_text()
 assert 'ERROR'not in s and 'BUDGET'not in s
 assert len(re.findall(r'^SELECTED ',s,re.M))==1
 assert f'SUCCESS NEXT AI frame={frame}'in s
 a=(D/f'{name}_selected_ram.bin').read_bytes();b=(D/f'{name}_next_ai_ram.bin').read_bytes()
 assert len(a)==len(b)==0x20000
 assert tuple(a[0x1373:0x1375])==action
 assert a[0x1ff00:0x1ff10]==b[0x1ff00:0x1ff10]
 assert b[0x1ff08:0x1ff0a].hex()==rng
 assert b[0x1ff04]==0xa5 and b[0x1ff05]==1
 assert a[0x17027]==40 and b[0x17027]==40-cost
 assert b[0x1328:0x1332]==b[0x17026:0x17030]
 assert b[0x133c:0x1346]==b[0x1703a:0x17044]==a[0x1703a:0x17044]
 assert b[0x130c]==b[0x1700a]==0xf5
 assert word(b,0x17010)==40000 and word(b,0x16010)==10000
 dp=word(b,0x1600e)-word(a,0x1600e);de=word(b,0x1700e)-word(a,0x1700e)
 if name=='healing':assert dp==0 and de>0
 if name=='drain':assert dp<0 and de==-dp
 if name=='watergun':assert dp<0 and de==0
 observations.append(dict(case=name,action=list(action),frames=frame,player_hp_before=word(a,0x1600e),player_hp_after=word(b,0x1600e),enemy_hp_before=word(a,0x1700e),enemy_hp_after=word(b,0x1700e),mana_before=40,mana_after=40-cost,next_ai_mana_matches_actor=True,private_context_preserved=True))
assert 'SUCCESS 6 SNAPSHOTS'in(D/'snapshots.tsv').read_text()
rom=(ROOT/'analysis/work/sfc_wsc_ai/wsc_ai_probe.sfc').read_bytes()
assert hashlib.sha256(rom).hexdigest()==json.loads((ROOT/'analysis/work/sfc_wsc_ai/manifest.json').read_text())['sha256']
result=dict(status='PASS: selection through original effect processing to next AI entry',cases=observations,ROM_changed_since_selector=False,artificial_battle_inputs=True,natural_battle_start_included=False,all_spells_verified=False,WSC_effect_equivalence_verified=False)
(D/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
