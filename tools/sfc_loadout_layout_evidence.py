"""Read-only capacity evidence; no playable ROM or enemy payload is generated."""
from pathlib import Path
import hashlib, json
r=Path('analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(r).hexdigest()=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
def record(i):
 a=0xf0a08+i*16; b=r[a:a+16]; p=int.from_bytes(b[12:14],'little')
 n=b[15]>>5; mask=b[15]&31; sz=2*(n+mask.bit_count())
 off=0xf0000+(p&32767)
 return {'id':f'{i:02X}','record_offset':f'{a:06X}','raw':b.hex(' '),'loadout_pointer':f'1E:{p:04X}',
 'equipment_count':n,'school_presence_mask':f'{mask:02X}','school_pair_count':mask.bit_count(),
 'optional_prefix_flag':bool(b[14]&128),'body_size_excluding_prefix':sz,
 'body_raw_without_optional_prefix':r[off:off+sz].hex(' ') if not b[14]&128 else None}
ids=list(range(0xd0))+list(range(0xe8,0x100))
rows=[record(i) for i in ids]
w=bytes.fromhex('00 40 9C B4 00 1E 3F 61 35 50 39 28 78 DF 64 09 BE 00 CE 00 D1 00 D3 00 C1 00 FF FF FF FF A8 B1 A8 55 A8 41 28 00 A8 48')
pair=lambda b:[b[a:a+2].hex(' ') for a in range(0,len(b),2)]
result={'sfc_sha256':hashlib.sha256(r).hexdigest(),
 'evidence':{'native_equipment_count':{'offset':'04F0F6','raw':r[0x4f0f6:0x4f106].hex(' ')},
 'native_spell_start':{'offset':'04F13C','raw':r[0x4f13c:0x4f156].hex(' ')},
 'native_spell_presence_loop':{'offset':'04F15C','raw':r[0x4f15c:0x4f1ec].hex(' ')},
 'native_pointer_and_optional_prefix':{'offset':'04F085','raw':r[0x4f085:0x4f0ce].hex(' ')}},
 'capacity':{'equipment_pairs':7,'opposition_school_pairs':5,'body_pair_bytes':2},
 'natural_encounter':record(0x7d),'f5':record(0xf5),
 'observed_rom_max_equipment_count':max(x['equipment_count'] for x in rows),
 'observed_rom_max_school_pair_count':max(x['school_pair_count'] for x in rows),
 'wsc_reference':{'source':'restored/deliverables/WSC版一次資料解析とSFC実装方式評価_2026-09-08.md section 5.1; previous extraction, not re-read from WSC ROM this turn',
 'raw':w.hex(' '),'loadout_pairs':pair(w[14:30]),'non_ff_pairs':sum(w[i:i+2]!=b'\xff\xff' for i in range(14,30,2)),
 'school_pairs':pair(w[30:40]),'candidate_body_size_if_all_entries_translatable':22},
 'not_proven':['WSC spell acquisition byte semantics equal SFC','Action candidates/probabilities equal','Optional prefix translation','F5 collision safety','Final new data placement/bank resolver'],
 'records':rows}
print(json.dumps(result,ensure_ascii=False,indent=2))
