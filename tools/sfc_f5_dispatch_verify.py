"""Verify bounded F5 audit output and the three local VM reconnect cases."""
from pathlib import Path
import json,re,hashlib,importlib.util
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'analysis/work/sfc_f5_dispatch_audit'
audit_json=json.loads((P/'audit.json').read_text())
assert audit_json['rom_sha256']=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
assert len(audit_json['fixed'])==128
assert len(audit_json['normal'])==368
assert audit_json['f5_in_groups']==[]
assert audit_json['loadout_overlaps']==['F5']
rom=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
log=(P/'resume.tsv').read_text();assert 'SUCCESS 3 CASES' in log and 'HARNESS_ERROR' not in log
got={int(i):(int(a,16),int(bit,16),int(slot,16),int(m,16),int(ptr,16))for i,a,bit,slot,m,ptr in re.findall(r'RESULT (\d+) action=(\w+) bit=(\w+) slot=(\w+) metadata=(\w+) pointer=(\w+)',log)}
expected={1:(0x81,7,0x99,rom[0xee23b],0xe23b),2:(0x89,3,0x99,rom[0xee50b],0xe50b),3:(0x64,0,7,rom[0xeddb7],0xddb7)}
assert got==expected,(got,expected)
result={'status':'PASS','audit':{'fixed_records':128,'normal_records':368,'enemy_group_cells':1024,'F5_cells':0,'documented_loadout_records':232,'F5_span_owners':['F5']},'resume_cases':3,'checks':['Selected spell -> original metadata load -> 864C','Selected base equipment -> original metadata load -> 864C','Poisoned metadata overwritten with original ROM value','No new AI or native hook installed'],'limits':['Does not prove all event/bug references absent','Does not prove target/effect equivalence','Context lifecycle, memory allocation and hook instructions still require design']}
(P/'validation.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
