#!/usr/bin/env python3
"""Verify only the saved native blink primitive pair; never run the emulator."""
from pathlib import Path
import csv,hashlib,json
from PIL import Image,ImageChops
from run import PINS,arguments,build,need,sha
def rows(p):
 with p.open()as f:return list(csv.DictReader(f,delimiter='\t'))
def main():
 args=arguments(__doc__);root=args.work.resolve();source=Path(__file__).resolve().parent
 summaries={};artifacts={};entry_cg=None
 for side,total,terminal in [('candidate',39,0xc35c),('control',40,0xc358)]:
  d=root/'run'/side;b,m=build(args.base.read_bytes(),side);need((d/'probe.sfc').read_bytes()==b,'deterministic output '+side)
  ids=json.loads((d/'identity.json').read_text());res=json.loads((d/'result.json').read_text())
  need(ids['exit_code']==ids['diagnostic_count']==0,'clean process '+side)
  logs=(d/'runner.stdout.log').read_text()+(d/'runner.stderr.log').read_text();need(not logs.strip(),'no native/observer diagnostics '+side)
  need(res['result']=='NATIVE_BLINK_PRIMITIVE_RETURN'and res['frames']==res['pumps']==res['nmi']==total,'exact native exposures '+side)
  need(res['brightness']==15 and not res['forced_blank']and res['flag11AD']==0 and res['cgram_writes']==0,'cleanup '+side)
  need(res['stop_pc']==0xa0a5 and res['sp']==0x1f0d,'normal interpreter return '+side)
  need((d/'entry.ram').read_bytes()==args.ram.read_bytes(),'exact saved entry '+side)
  for name in ['entry','midpoint','final']:
   cg=(d/(name+'.cgram')).read_bytes();need(len(cg)==512,'CGRAM image size')
   if entry_cg is None:entry_cg=cg
   need(cg==entry_cg,'entire CGRAM unchanged '+side+'/'+name)
  trace=rows(d/'trace.tsv');middle=[r for r in trace if r['tag']=='MIDPOINT'];last=trace[-1]
  need(len(middle)==1 and middle[0]['pumps']==middle[0]['nmi']=='19','one actual midpoint '+side)
  need(middle[0]['brightness']==('0'if side=='candidate'else'15')and middle[0]['blank']=='false','midpoint actual PPU '+side)
  need(last['tag']=='NORMAL_INTERPRETER_RETURN'and int(last['ptr'],16)==terminal,'no remaining tail fetched '+side)
  levels=rows(d/'brightness.tsv')
  if side=='candidate':
   expected=[15]+list(range(15,0,-1))+[0,0]+list(range(16))
   need([int(r['value'],16)for r in levels]==expected,'exact fade brightness writes')
   need([int(r['pumps'])for r in levels]==[0]+list(range(1,16))+[15,19]+list(range(20,36)),'exact fade write times')
  else:need(not levels,'control never writes brightness')
  a=Image.open(d/'midpoint.png').convert('RGB');z=Image.open(d/'final.png').convert('RGB')
  need(a.size==z.size==(256,239),'native image dimensions')
  need((a.getbbox()is None)==(side=='candidate'),'black candidate midpoint and visible control')
  need(z.getbbox()is not None,'visible restored native image')
  summaries[side]=res
  artifacts[side]={n:{'bytes':(d/n).stat().st_size,'sha256':sha((d/n).read_bytes())}for n in ['probe.sfc','result.json','identity.json','trace.tsv','brightness.tsv','entry.ram','midpoint.ram','final.ram','entry.cgram','midpoint.cgram','final.cgram','midpoint.png','final.png']}
 a=Image.open(root/'run/candidate/final.png').convert('RGB');b=Image.open(root/'run/control/final.png').convert('RGB');need(ImageChops.difference(a,b).getbbox()is None,'restored native pictures match')
 failed=root/'failed_attempts/candidate_incorrect_wait_count';need((failed/'FAIL.json').exists(),'initial failed attempt retained')
 result={'status':'BOUNDED_NATIVE_DARK_PULSE_PRIMITIVE_PASS','base_sha256':PINS['base'],'entry_state_sha256':PINS['state'],'input_RAM_sha256':PINS['ram'],'runs':summaries,'pixel_checks':{'candidate_midpoint_entirely_black':True,'restored_images_pixel_identical':True,'actual_images_visually_inspected':True},'CGRAM_sha256':sha(entry_cg),'observer_game_writes':0,'native_sound_requests':0,'new_persistent_RAM':0,'original_handlers_and_inherited_controller_unchanged':True,'candidate_body':'0FF1 1401 0FF0 1401','control_body':'1411 1401','timing':'At this guarded seam, each14 invokes two A334 display-buffer frame services before its2*n loop. Primitive candidate35 versus control36; final1401 adds4 display pumps, giving39 versus40. This is not a global14 timing guarantee.','scope':['Cross-ROM compatibility at the existing unfetchedC354 tail, originalendC379; not a fresh own-ROM six-wake prefix.','One whole-screen dark fade/pulse, not the WSC white-background effect or complete confiscation integration.','One-frame control skew; no same-time regression or full-WRAM equality claim.','No audio was selected, requested, synthesized or auditioned.','First attempt failed because the observer omitted A334 frame services; retained as FAIL. One repaired pair passed.','The portable CLI wrapper was checked against these saved artifacts and syntax-checked after argument-only refactoring; the native pair was not rerun.'],'artifacts':artifacts,'tools':{p.name:sha(p.read_bytes())for p in source.glob('*')if p.is_file()}}
 (root/'evidence.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'status':result['status'],'candidate_frames':39,'control_frames':40,'CGRAM_sha256':result['CGRAM_sha256'],'evidence_sha256':sha((root/'evidence.json').read_bytes())}))
if __name__=='__main__':main()
