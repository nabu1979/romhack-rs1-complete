"""Read-only focused old/new build boundary check. No ROM generation/runtime.

Baseline is evidence-only, never an input to the production builder.
"""
from pathlib import Path
import argparse, hashlib, json, struct
import sheraha_wsc_b_sprite as sprite

BASELINE_SHA = '13d3e2f1d580733841381f5da7112f814d9e32a6d6d2762ed4e189b30ef1c772'
CANDIDATE_SHA = '3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b'

def check(old, new, manifest, wsc):
    def require(condition, why):
        if not condition: raise ValueError(why)
    digest=lambda b:hashlib.sha256(b).hexdigest()
    require(digest(old)==BASELINE_SHA,'baseline identity')
    require(digest(new)==CANDIDATE_SHA,'candidate identity')
    require(len(new)==len(old)==0x200000,'2 MiB')
    require(manifest['sha256']==CANDIDATE_SHA,'build manifest identity')
    operands=[(0x10a045,0x10,0x12),(0x10a163,0x18,0x1b),(0x10a23f,0xa8,0xab)]
    for off,before,after in operands:
        require(old[off]==before and new[off]==after,'exact display operand')
    allowed=set(range(0x7fdc,0x7fe0))|set(range(0x111000,0x112b20))|{x[0] for x in operands}
    diff=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b]
    require(not set(diff)-allowed,'no unrelated ROM differences')
    require(new[0x111000:0x112b00]==sprite.encode(wsc),'canonical sprite bytes')
    require(new[0x112b00:0x112b20]==old[0x112800:0x112820],'unchanged palette')
    require(old[0x112820:0x112b20]==b'\xff'*0x300,'new occupied region was free')
    cs=struct.unpack('<HH',new[0x7fdc:0x7fe0])
    require(cs[0]^cs[1]==65535 and sum(new)&65535==cs[1],'header checksum')
    ordered=sorted(manifest['owned_ranges'],key=lambda row:row['start'])
    require(all(0<=r['start']<r['end']<=len(new) for r in ordered),'range bounds')
    require(all(a['end']<=b['start'] for a,b in zip(ordered,ordered[1:])),'range separation')
    require(all(digest(new[r['start']:r['end']])==r['data_sha256'] for r in ordered),'all owner hashes')
    return dict(status='PASS_FOCUSED_WSC_B_BUILD',baseline_sha256=BASELINE_SHA,candidate_sha256=CANDIDATE_SHA,
                changed_bytes=len(diff),display_operand_changes=[dict(offset=f'{o:06X}',before=f'{b:02X}',after=f'{a:02X}') for o,b,a in operands],
                original_region_changes_from_baseline=[f'{i:06X}' for i in diff if i<0x100000],palette_unchanged=True,
                image_bytes=6912,image_sha256=sprite.IMAGE_SHA256,allocated_ranges=len(ordered),
                expansion_reserved_bytes=manifest['expansion_reserved_bytes'],gap_after_palette=0x113100-0x112b20,
                runtime_executed=False,whole_regression=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('baseline','candidate','manifest','wsc'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--output',type=Path)
    a=p.parse_args();r=check(a.baseline.read_bytes(),a.candidate.read_bytes(),json.loads(a.manifest.read_text()),a.wsc.read_bytes())
    text=json.dumps(r,indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text,end='')

if __name__=='__main__':main()
