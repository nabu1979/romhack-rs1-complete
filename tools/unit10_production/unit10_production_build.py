"""Deterministic original+source/assets candidate. Adoption/distribution pending."""
from pathlib import Path
import argparse,hashlib,json,struct
import non_adapter_sources as source
import unit10_sheryl_adapter as adapter
import unit10_sheryl_music as music
import sheraha_wsc_facefix_sprite as approved_sprite

def sha(b):return hashlib.sha256(b).hexdigest()
def clear(start,n):return bytes.fromhex(f'08c23048dae220a900a2{n-1:02x}009f{start:02x}ff7fca10f9c230fa68286b')

def build(original,wsc,spc):
    source.identify(original,wsc)
    patches=source.battle_patches(original,wsc)+source.stone_patches(original,wsc)+source.song30_patches(original,spc)
    magic,magic_meta=source.magic_patches(original,wsc);patches+=magic
    blocks,labels=adapter.emit(wsc)
    for off,data,name in blocks:patches.append(source.Patch(off,data,name,'unit10_sheryl_adapter.py',b'\xff'*len(data)))
    def put(off,data,name):
        data=bytes.fromhex(data) if isinstance(data,str)else data
        expected=original[off:off+len(data)] if off<0x100000 else b'\xff'*len(data)
        patches.append(source.Patch(off,data,name,'unit10_production_build.py',expected))
    for off,data,name in [(0x100700,clear(0,16),'clear_battle'),(0x100740,clear(4,12),'clear_active'),
       (0x100500,'22008720225080026b','alternate_start_clear'),
       (0x100600,bytes.fromhex('2200b821')+original[0x797:0x79c]+bytes.fromhex('5c9c8700'),'load_invalidate'),
       (0x100640,bytes.fromhex('22008720')+original[0x14001:0x14006]+bytes.fromhex('5c06c002'),'cleanup_invalidate'),
       (0x10b800,'2200872008c22048e220a9008f10ff7f8f11ff7fc22068286b','load_scope_clear'),
       (0x797,'5c008620ea','native_load_hook'),(0x94cc,'5c00d021','counter_contact_hook'),
       (0xc0d6,'2200b021','sheryl_conversation_hook'),(0xc139,'5c00b721ea','sheryl_actor_preservation_hook'),
       (0x14001,'5c408620ea','native_cleanup_hook'),(0xe80d7,'03008520','alternate_vm_hook'),
       (0xe80de,'03008420','startup_vm_hook'),(0xed39c,'03048024','music_vm_hook'),
       (0x7fd7,'0b','rom_size')]:put(off,data,name)
    mcode,mlabels=music.wrapper();put(0x120004,mcode,'pending_private_music');labels['music']=mlabels
    source.validate_patches(patches)
    b=bytearray(original+b'\xff'*0x100000)
    owners=[]
    for p in sorted(patches,key=lambda p:p.offset):
        if b[p.offset:p.end]!=p.expected:raise ValueError('Preimage mismatch: '+p.owner)
        b[p.offset:p.end]=p.data
        owners.append(dict(start=p.offset,end=p.end,bytes=len(p.data),owner=p.owner,source=p.source,preimage_sha256=sha(p.expected),data_sha256=sha(p.data)))
    b[0x7fdc:0x7fe0]=bytes.fromhex('ffff0000');cs=sum(b)&65535;b[0x7fdc:0x7fe0]=struct.pack('<HH',cs^65535,cs)
    allowed=set(range(0x7fdc,0x7fe0))
    for p in patches:
        if p.offset<0x100000:allowed.update(range(p.offset,p.end))
    diff=[i for i in range(0x100000)if b[i]!=original[i]]
    if set(diff)-allowed:raise ValueError('Unowned original-region difference')
    # No legacy backup literal may survive any source-emitted executable region.
    forbidden=[]
    for p in patches:
        if p.offset>=0x100000 and not any(s in p.owner for s in ['data','palette','image','sequence','script','cost','definition']):
            for a in range(0xff20,0xff42):
                needle=a.to_bytes(2,'little')+b'\x7f'
                start=0
                while (pos:=p.data.find(needle,start))!=-1:forbidden.append(dict(owner=p.owner,offset=p.offset+pos,address=f'7F:{a:04X}'));start=pos+1
    if forbidden:raise ValueError('Legacy literal in emitted executable: '+repr(forbidden))
    return bytes(b),dict(status='SOURCE_BUILT_WSC_FACEFIX_FOCUSED_RUNTIME_PENDING',sha256=sha(b),bytes=len(b),original_sha256=sha(original),wsc_sha256=sha(wsc),spc_sha256=sha(spc),approved_sheraha_art=approved_sprite.metadata(),owned_ranges=owners,labels=labels,magic=magic_meta,original_changed_bytes=len(diff),original_changed_offsets=[f'{i:06X}'for i in diff],expansion_reserved_bytes=sum(len(p.data)for p in patches if p.offset>=0x100000),legacy_literal_count=0,checksum=cs,retired=['20:8000 numeric0800 resolver','22:8000 native battle child','21:B400 parent backup','21:B600 depth reset','21:C000/C100 legacy qualification','21:BD00 old wrapper','21:C500/C800 duplicate entry/resolver'],original_A184_restored=bytes(b[0x2184:0x2188])==original[0x2184:0x2188])

def main():
    ap=argparse.ArgumentParser()
    for name in ['sfc','wsc','spc','out']:ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();b,m=build(a.sfc.read_bytes(),a.wsc.read_bytes(),a.spc.read_bytes());a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'candidate.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2,default=lambda v:v.hex() if isinstance(v,bytes) else str(v))+'\n')
    print(json.dumps({k:m[k]for k in ['sha256','bytes','original_changed_bytes','expansion_reserved_bytes','legacy_literal_count','original_A184_restored']}))
if __name__=='__main__':main()
