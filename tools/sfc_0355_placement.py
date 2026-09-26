"""Targeted read-only placement hypothesis check: maps 0A and 15 only."""
from pathlib import Path
import hashlib, json
r=Path('analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
sha=hashlib.sha256(r).hexdigest()
assert sha=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
def start(i):
    return 0xc0000+int.from_bytes(r[0xc0000+2*i:0xc0002+2*i],'little')-0x8000
maps=[]
for mid,target in [(0x0a,0x034d),(0x15,0x0355)]:
    a,b=start(mid),start(mid+1)
    assert r[a+10]&0xe0==0x60
    p=a+12+2*r[a+11]
    selector=r[p];p+=1;rows=[];parent=None
    while r[p]!=0xff:
        short=r[p]==0xfe
        n=4 if short else 9+r[p+8]
        assert p+n<=b
        if not short:parent=int.from_bytes(r[p+6:p+8],'little')
        rows.append({'offset':f'{p:06X}','raw':r[p:p+n].hex(' '),
          'short':short,'candidate_event':f'{parent:04X}',
          'candidate_xy':[r[p+2],r[p+3]]})
        p+=n
    matches=[x for x in rows if x['candidate_event']==f'{target:04X}']
    assert len(matches)==1
    name_id=r[a+7];na=0xe6d40+8*name_id
    maps.append({'map_index':f'{mid:02X}','start':f'{a:06X}','end_exclusive':f'{b:06X}',
      'header_raw':r[a:a+11].hex(' '),'selector':selector,'rows':rows,
      'terminator':f'{p:06X}','target':matches[0], 'candidate_name_index':f'{name_id:02X}',
      'candidate_name_offset':f'{na:06X}','candidate_name_raw':r[na:na+8].hex(' ')})
print(json.dumps({'rom_sha256':sha,'status':'Static structure consistent on two selected maps; SFC loader semantics and target rendering not dynamically verified', 'maps':maps},indent=2))
