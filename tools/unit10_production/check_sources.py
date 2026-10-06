#!/usr/bin/env python3
"""Static emission verifier. Outputs JSON only; never creates a ROM or runs a core."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from non_adapter_sources import *

def rows(original,wsc,spc):
    magic,metadata=magic_patches(original,wsc)
    patches=validate_patches(battle_patches(original,wsc)+stone_patches(original,wsc)+song30_patches(original,spc)+magic)
    return patches,[dict(offset=p.offset,end=p.end,bytes=len(p.data),owner=p.owner,source=p.source,sha256=sha(p.data),expected_hex=p.expected.hex() if p.offset<0x100000 else None,expected_expansion='FF' if p.offset>=0x100000 else None) for p in patches]

def main():
    ap=argparse.ArgumentParser()
    for a in ('original','wsc','spc'): ap.add_argument('--'+a,type=Path,required=True)
    ap.add_argument('--compare',type=Path)
    ap.add_argument('--output',type=Path)
    ap.add_argument('--worker',action='store_true')
    a=ap.parse_args()
    original,wsc,spc=(getattr(a,n).read_bytes()for n in ('original','wsc','spc'))
    ps,rs=rows(original,wsc,spc)
    encoded=json.dumps(rs,sort_keys=True,separators=(',',':')).encode()
    if a.worker:
        print(sha(encoded));return
    runs=[]
    for _ in range(2):
        cmd=[sys.executable,str(Path(__file__).resolve()),'--original',str(a.original),'--wsc',str(a.wsc),'--spc',str(a.spc),'--worker']
        r=subprocess.run(cmd,check=True,capture_output=True,text=True);runs.append(r.stdout.strip())
    need(runs==[sha(encoded)]*2,'independent source emissions')
    negatives=[]
    def reject(name,fn):
        try:fn()
        except ValueError:negatives.append(name)
        else:raise ValueError('negative accepted: '+name)
    reject('original_mutation',lambda:battle_patches(bytes([original[0]^1])+original[1:],wsc))
    reject('wsc_mutation',lambda:magic_patches(original,bytes([wsc[0]^1])+wsc[1:]))
    reject('spc_mutation',lambda:song30_patches(original,bytes([spc[0]^1])+spc[1:]))
    reject('overlap',lambda:validate_patches([ps[0],ps[0]]))
    legacy=[]
    for p in ps:
        if p.owner.startswith(('lossless WSC','converted WSC','official Sheraha','official WSC','Song30')):continue
        for i in range(len(p.data)-3):
            if p.data[i] in (0xaf,0xbf,0x8f,0x9f,0xcf,0xdf,0x6f,0x7f,0xef) and 0x20<=p.data[i+1]<=0x41 and p.data[i+2:i+4]==b'\xff\x7f':
                legacy.append(dict(owner=p.owner,offset=p.offset+i,hex=p.data[i:i+4].hex()))
    report=dict(status='PASS_STATIC_NAMED_SOURCE_EMISSION',rom_constructed=False,runtime_executed=False,range_count=len(ps),allocated_bytes=sum(len(p.data) for p in ps),expansion_allocated_bytes=sum(len(p.data) for p in ps if p.offset>=0x100000),original_declared_bytes=sum(len(p.data) for p in ps if p.offset<0x100000),source_emission_digest=sha(encoded),independent_process_digests=runs,negative_guards=negatives,legacy_literal_operand_scan=legacy,legacy_scan_limit='Literal common long addressing opcodes only; not complete reachability or indirect access proof',patches=rs)
    if a.compare:
        candidate=a.compare.read_bytes();need(sha(candidate)=='4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0','comparison-only input identity')
        mismatch=[p.owner for p in ps if candidate[p.offset:p.end]!=p.data]
        report['comparison_only']={'sha256':sha(candidate),'matching_ranges':len(ps)-len(mismatch),'mismatching_ranges':mismatch}
        need(not mismatch,'comparison-only mismatch')
    text=json.dumps(report,indent=2)+'\n'
    if a.output:
        need(a.output.resolve().parent==Path(__file__).resolve().parent,'check output stays in factoring')
        a.output.write_text(text)
    print(json.dumps({k:v for k,v in report.items()if k!='patches'},indent=2))
if __name__=='__main__':main()
