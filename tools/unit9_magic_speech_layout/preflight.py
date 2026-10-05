#!/usr/bin/env python3
"""No-emulation fixture, source, stop, cap and observer preflight."""
import argparse,json,subprocess
from pathlib import Path
from fixture import *

def main():
 p=argparse.ArgumentParser()
 for n in ['base','stable','original','wsc','contract','state','reference-ram','out']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();base=a.base.read_bytes();stable=a.stable.read_bytes();original=a.original.read_bytes();ram=a.reference_ram.read_bytes();need(sha(a.state.read_bytes())==STATE,'exact entry state')
 source=source_check(original,a.wsc.read_bytes(),stable,a.contract.read_bytes(),ram)
 for span in source['spans']:
  if span['rom']=='SFC':lo=int(span['start'],16);hi=int(span['end_exclusive'],16);need(base[lo:hi]==stable[lo:hi]==original[lo:hi],'unchanged original source')
 tools=Path(__file__).resolve().parent
 for name in ['observer.lua','capture.lua']:subprocess.run(['texluac','-p',str(tools/name)],check=True)
 obs=(tools/'observer.lua').read_text();need('emu.write('not in obs and'emu.setState'not in obs,'observer has zero setup edits')
 need("active=false\n emu.removeMemoryCallback(terminal_token"in obs and"capture.capture(c.output,'final')"in obs,'disable/remove callback before unique terminal capture')
 need('a=a-0x7e0000 elseif a&0xffff<0x2000 then a=a&0x1fff'in obs,'normalize long WRAM addresses before beforevalue read')
 pair={}
 for side in ['candidate','control']:
  b,m=build(base,stable,side);need(m['body_bytes']==(26 if side=='candidate'else 22),'known byte fit');pair[side]=m
  need(b[0x114200:OFFSET]==base[0x114200:OFFSET],'all executed script prefix unchanged')
  need(b[0x10e1b4:0x10e1b8]==bytes.fromhex('5ca5a000'),'unchanged JML native interpreter resume')
  need(b[0x10e171:0x10e173]==bytes.fromhex('e0c0'),'12 registrations upper bound unchanged')
  need(b[0x114377:0x114379]==bytes.fromhex('00ff'),'existing end marker left unfetched')
 need(original[0x5d03:0x5d16]==bytes.fromhex('205bdd220c800029ffd00d2209800029f0f0e9'),'terminal native pump and zero-input branch source')
 need(original[0x4634:0x463a]==bytes.fromhex('fada5a2034a3'),'native12 native upload/save ABI')
 need(original[0x5cf1:0x5cf7]==bytes.fromhex('0848a9308517'),'native wait PHP/PHA frame')
 rejects=0
 for which in ['base','stable']:
  wrong=bytearray(base if which=='base'else stable);wrong[0]^=1
  try:build(bytes(wrong)if which=='base'else base,bytes(wrong)if which=='stable'else stable,'candidate')
  except ValueError:rejects+=1
  else:raise ValueError('identity corruption accepted')
 result=dict(status='PREFLIGHT_PASSED_NO_EMULATION',source=source,builds=pair,corrupt_identity_rejections=rejects,source_branch='12:C634 -> DCF1 -> DD03 native pump -> DD14 zero-input BEQ; CPU SP1F05 includes4bytes XY,2bytes return,2bytes PHP/PHA from1F0D.',pending_authorization=True,tools={n:sha((tools/n).read_bytes())for n in ['fixture.py','replay.py','observer.lua','capture.lua','check.py']})
 a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'candidate_bytes':pair['candidate']['body_bytes'],'control_bytes':pair['control']['body_bytes'],'negative_checks':rejects}))
if __name__=='__main__':main()
