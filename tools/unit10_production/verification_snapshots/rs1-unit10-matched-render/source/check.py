"""Verify existing render followups; no emulator activity."""
from pathlib import Path
import argparse,hashlib,json,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];PARENT=ROOT.parent/'rs1-unit10-matched-reset'
sys.path.insert(0,str(PARENT/'source'));from inspect_endpoints import read_mss
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def readj(p):return json.loads(p.read_text())
def rows(p):
    out=[]
    for line in p.read_text().splitlines():
        q=line.split('\t');out.append(dict(frame=int(q[0]),tag=q[1],**dict(x.split('=',1)for x in q[2:])))
    return out
def case(v):
    d=ROOT/v;pre=readj(d/'preflight.json');rt=readj(d/'runtime.json');r=readj(d/'result.json');tr=rows(d/'trace.tsv')
    for k,x in pre['inputs'].items():need(sha(Path(x['path']))==x['sha256'],'Pinned source '+k)
    for n,h in rt['files'].items():need(sha(d/n)==h,'Output identity '+n)
    need(rt['exit_code']==0 and not rt['timeout']and rt['seconds']<60,'Bounded runtime')
    need(r['result']=='RENDERED_NATIVE_FIELD_READY'and r['frames']<120,'Reached render terminal')
    need(r['state_restores']==1 and r['game_value_writes']==r['input_pulses']==0,'Restored-only scope')
    need(r['copy_return']>=0 and r['field_ready']>=r['copy_return']and r['complete_rendered_frames']>=2,'Copy/fade/render ordering')
    need(len([x for x in tr if x['tag']=='NATIVE_COPY_RETURN_BD58'])==1,'One native copy return')
    need(len([x for x in tr if x['tag']=='COMPLETE_RENDERED_FRAME'])>=2,'Two complete frame events')
    source=Path(pre['inputs']['ram']['path']).read_bytes();restored=(d/'restored.ram').read_bytes();final=(d/'final.ram').read_bytes();need(source==restored,'Exact captured RAM restore')
    sram=Path(pre['inputs']['sram']['path']).read_bytes()
    for n in ['restored','fade_complete','final']:need((d/(n+'.sram')).read_bytes()==sram,'SRAM preserved '+n)
    spans=readj(PARENT/'plan.json')['protected_spans'];protected={n:source[a:z]==final[a:z]for n,(a,z)in spans.items()};need(all(protected.values()),'Protected fields unchanged')
    fields,parsed=read_mss(d/'final.mss');need(fields['memoryManager.workRam']==final,'MSS/RAM consistent')
    num=lambda k:int.from_bytes(fields[k],'little')
    need(num('cpu.pc')==0x80ce and num('cpu.k')==1 and num('cpu.sp')==0x1f1f and num('cpu.d')==0x1800 and num('cpu.dbr')==1,'Native field service boundary')
    need(num('ppu.forcedBlank')==0 and num('ppu.screenBrightness')==15,'Visible full brightness')
    need(final[0x18f6]==0 and final[0x1832]==15 and final[0x1880]==0x12 and final[0x11ad]&3==0,'Native reconstruction/fade complete')
    im=Image.open(d/'final.png').convert('RGB');ext=im.getextrema();need(any(a!=b for a,b in ext),'Rendered screenshot nonuniform')
    out=dict(status='ONE_RENDER_CONTINUATION_VERIFIED',variant=v,result=r,runtime={k:x for k,x in rt.items()if k!='files'},protected_fields_equal=protected,exact_source_restore=True,SRAM_unchanged=True,final_SRAM_sha256=hashlib.sha256(sram).hexdigest(),final_native_boundary=tr[-1],MSS_parser=parsed,PPU=dict(forcedBlank=num('ppu.forcedBlank'),brightness=num('ppu.screenBrightness')),screenshot=dict(bytes=(d/'final.png').stat().st_size,sha256=sha(d/'final.png'),extrema=ext),artifacts={p.name:sha(p)for p in d.iterdir()if p.is_file()and p.name!='checked.json'},limits=['Fresh MSS-restored followup; diagnostic counts are a separate history from the continuous1940-frame pair.','Released inputs only. Native field service and rendering verified, not a player-input response test.'])
    (d/'checked.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--variant',choices=['original','candidate']);arg=ap.parse_args()
    if arg.variant:
        x=case(arg.variant);print(json.dumps({k:x[k]for k in ['status','variant','result','runtime','PPU','screenshot']}));return
    cases={v:case(v)for v in ['original','candidate']};need(cases['original']['final_SRAM_sha256']==cases['candidate']['final_SRAM_sha256'],'Pair SRAM')
    image_equal=(ROOT/'original/final.png').read_bytes()==(ROOT/'candidate/final.png').read_bytes()
    result=dict(status='SEPARATE_MATCHED_RENDER_COMPLETION_VERIFIED',launches=2,observer_corrections=0,frames_cap_each=120,seconds_cap_each=60,paired_final_screenshot_equal=image_equal,cases=cases,preserved_continuous_pair=readj(ROOT/'plan.json')['preserved_pair'],limits=['Preserved1940-frame no-MSS pair remains at its documented black pre-fade endpoint.','These followups restore each matching endpoint once; never mix their diagnostic histories with the continuous pair.','Rendered full-brightness native field boundary plus two complete frames established; released-input test does not itself demonstrate menu/movement response.','No retries, cap extensions, value edits, ROM changes, Git actions, or publication.'])
    (ROOT/'evidence.json').write_text(json.dumps(result,indent=2)+'\n')
    compact={k:v for k,v in result.items()if k!='cases'};compact['cases']={v:{k:x[k]for k in ['result','runtime','PPU','screenshot']}for v,x in cases.items()};(ROOT/'summary.json').write_text(json.dumps(compact,indent=2)+'\n');print(json.dumps(compact,indent=2))
if __name__=='__main__':main()
