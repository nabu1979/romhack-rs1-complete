#!/usr/bin/env python3
"""Small falsification tests for the new connection checker, no emulator calls."""
import argparse,json,shutil,tempfile
from pathlib import Path
from check import validate
from fixture import need
p=argparse.ArgumentParser()
for k in ['stable','original','wsc','work','output']:p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();inputs=[getattr(a,k).read_bytes()for k in ['stable','original','wsc']]
passed=[]
for case in ['early_or_duplicate_setter','missing_337','return_not_reached','cleared_pending','wrong_rom']:
 with tempfile.TemporaryDirectory(prefix='connection_checker_',dir=a.output.parent)as tmp:
  d=Path(tmp)
  for f in a.work.iterdir():
   if f.is_file():(d/f.name).symlink_to(f.resolve())
  def replace(name,data):
   f=d/name;f.unlink();f.write_bytes(data)
  if case in ['early_or_duplicate_setter','missing_337','return_not_reached']:
   r=json.loads((d/'result.json').read_text())
   if case=='early_or_duplicate_setter':r['counts']['b8_writes']=2
   if case=='missing_337':r['wake_updates']=336
   if case=='return_not_reached':r['counts']['OUTER_RTL']=0
   replace('result.json',json.dumps(r).encode())
  elif case=='cleared_pending':r=bytearray((d/'final.ram').read_bytes());r[0x18f0:0x18f2]=bytes(2);replace('final.ram',r)
  else:r=bytearray((d/'probe.sfc').read_bytes());r[0x1143c6]=3;replace('probe.sfc',r)
  try:validate(*inputs,d)
  except ValueError as e:passed.append({'case':case,'rejected_by':str(e)})
  else:raise ValueError('checker accepted mutation '+case)
need(len(passed)==5,'all falsifications rejected');a.output.write_text(json.dumps(passed,indent=2)+'\n');print(json.dumps(passed))
