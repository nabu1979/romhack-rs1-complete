"""Read-only, bounded F5 reference audit. Does not prove global unreachability."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analysis/work/sfc_f5_dispatch_audit'
OUT.mkdir(parents=True,exist_ok=True)
b=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(b).hexdigest()=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
def pair(off):return tuple(b[off:off+2])
fixed=[dict(battle_id=f'{i:02X}',offset=0xf0308+(i&127)*2,group=pair(0xf0308+(i&127)*2)[0],occupancy=pair(0xf0308+(i&127)*2)[1]) for i in range(128,256)]
normal=[dict(species=i,rank_plus_random=j,offset=0xf0028+i*46+j*2,group=pair(0xf0028+i*46+j*2)[0],occupancy=pair(0xf0028+i*46+j*2)[1])for i in range(16)for j in range(23)]
assert all(0<=r['group']<64 and 0<=r['occupancy']<64 for r in fixed+normal)
groups=[list(b[0xf0408+i*16:0xf0418+i*16])for i in range(64)]
occupancy=[[v>>(4*(n&1))&15 for n in range(16) for v in [b[0xf0808+i*8+n//2]]] for i in range(64)]
f5_in_groups=[dict(group=g,cell=c)for g,row in enumerate(groups)for c,v in enumerate(row)if v==0xf5]
assert not f5_in_groups
referenced=sorted({v for row in fixed+normal for v in groups[row['group']]})
ids=list(range(0xd0))+list(range(0xe8,0x100));records=[]
for i in ids:
 off=0xf0a08+16*i;r=b[off:off+16];ptr=int.from_bytes(r[12:14],'little')
 n=2*((r[15]>>5)+(r[15]&31).bit_count());prefixes=[0]
 if r[14]&128:
  first=b[0xf0000+(ptr&32767)];prefixes=[(first+1)&255,(((first*2)&255)+1)&255]
 spans=[(ptr,ptr+k+n) for k in prefixes]
 records.append(dict(id=f'{i:02X}',status_offset=off,raw=r.hex(' '),pointer=ptr,body_bytes=n,prefix_lengths=prefixes,
  overlap_f5=any(a<0xa064 and z>0xa05a for a,z in spans)))
overlap=[r['id']for r in records if r['overlap_f5']]
assert overlap==['F5'],overlap
event_hits=[i for i in range(0xd0000,0xe2620)if b[i]==0xf5]
anchors={
 'fixed_and_normal_resolver':(0x13801,0x1388e),
 'formation_table_offsets_and_loop':(0x13488,0x134fe),
 'enemy_id_cell_read':(0x13385,0x133a8),
 'occupancy_cell_read':(0x133ed,0x13420),
 'direct_single_enemy_entry':(0x138c0,0x138d9),
 'enemy_id_to_status_pointer':(0x15c57,0x15cab),
 'loadout_prefix':(0x4f085,0x4f0ce),
 'ai_preconditions_and_entry':(0xe83ef,0xe8459),
 'spell_resume':(0xe853a,0xe8554),
 'equipment_resume':(0xe8633,0xe8651),
}
result=dict(rom_sha256=hashlib.sha256(b).hexdigest(),fixed=fixed,normal=normal,groups=groups,occupancy=occupancy,
 f5_in_groups=f5_in_groups,referenced_enemy_ids=[f'{i:02X}'for i in referenced],loadout_overlaps=overlap,loadout_records=records,
 unclassified_event_f5_literals=[f'{i:06X}'for i in event_hits],
 anchors={k:dict(file_offset=a,end_exclusive=z,raw=b[a:z].hex(' '))for k,(a,z)in anchors.items()},
 limits=['No global event-bytecode dataflow proof','Direct enemy-ID path exists at 02:B8C0','Unclassified event bytes are not references','No corrupted-state/bug-route reachability proof','Loadout span audit uses documented status regions 00-CF and E8-FF','No production hook installed'])
(OUT/'audit.json').write_text(json.dumps(result,indent=2))
print(json.dumps(dict(status='PASS',fixed_records=len(fixed),normal_records=len(normal),group_cells=1024,occupancy_cells=1024,f5_in_group_cells=len(f5_in_groups),loadout_overlaps=overlap,event_literals_unclassified=len(event_hits)),indent=2))
