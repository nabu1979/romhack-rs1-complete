#!/usr/bin/env python3
"""Temporary Unit9 single official departure probe; explicit all-awake compatibility seam."""
import hashlib, json, argparse
from pathlib import Path
BASE_SHA='4ed5b13720751c0eaac777ca016b6f42d0f2767e6d96d76f7a912f9559156ad9'
STATE_SHA='bb844447ed3bf5a2351b36bcc4b36ac4b0d52263302367ee6a0b28d8d3220255'
SCRATCH=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]
XY={7:0x4a79,8:0x4b79,9:0x4c79,10:0x4a71,11:0x4b71,12:0x4c71}
ROUTE=[(1,0x4a71,1,0,0x42),(2,0x4a73,2,0x40,0x12),(3,0x4c73,3,0x10,0x42),(4,0x4c75,4,0x40,0x14),(5,0x5075,5,0x10,0x02)]
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def le(x):return x.to_bytes(2,'little').hex()
class Code:
 def __init__(self,org):self.org=org;self.b=bytearray();self.labels={};self.fix=[]
 def p(self,s):self.b.extend(bytes.fromhex(s))
 def mark(self,k):need(k not in self.labels,'unique label');self.labels[k]=self.org+len(self.b)
 def br(self,op,k):self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+'03820000');self.fix.append((len(self.b)-2,k))
 def jump(self,k):self.p('820000');self.fix.append((len(self.b)-2,k))
 def done(self,extra=None):
  labels=self.labels|(extra or {})
  for i,k in self.fix:self.b[i:i+2]=((labels[k]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def scope(q,fail):
 q.p('e220')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920','adf910c91d']:
  q.p(code);q.br('D0',fail)
 q.p('c220')
 for code in ['ad9f12c979c3','ade01529ff0fc9f900','ad0b10c9754a','ad9c12c963c3']:
  q.p(code);q.br('D0',fail)
def actors(q,fail,entry=False):
 for i in range(7,13):
  q.p('e220')
  for a,v in [(0x143e+i,8),(0x145d+i,10),(0x1400+i,0)]:
   q.p('ad'+le(a)+('29fc' if i==10 and not entry and a==0x1448 else '')+'c9'+bytes([v]).hex());q.br('D0',fail)
  q.p('c220ad'+le(0x147c+2*i)+'c9ff00');q.br('D0',fail)
  if i==10 and not entry:continue
  for code in ['ad'+le(0x1127+2*i)+'c9'+le(XY[i]),'ad'+le(0x14ba+2*i)+'0d'+le(0x14f8+2*i)]:q.p(code);q.br('D0',fail)
  q.p('e220ad'+le(0x1165+i)+'c9'+('00'if i==10 else'01'));q.br('D0',fail)
  q.p('c220af'+le(0xa400+16*i)+'7ec9'+('0800'if i==10 else'0100'));q.br('D0',fail)
def build(base,side,exposure=164):
 need(sha(base)==BASE_SHA,'pinned all-awake base');need(side in ['candidate','control'],'side');need(3<=exposure<=164,'finite exposure')
 b=bytearray(base);fragment=bytes.fromhex('4a0a08000000000080800047116f0000ff');need(len(fragment)==17,'native fragment')
 need(base[0x114354:0x114356]==bytes.fromhex('00ff'),'unfetched C354 sentinel')
 need(base[0x10e179:0x10e17c]==bytes.fromhex('823c00'),'unused lookup miss only')
 # Gateway receives original bridge saves unchanged and delegates every other miss.
 g=Code(0xd200);g.mark('gateway');scope(g,'delegate');actors(g,'delegate',True)
 for off,want in [(0xa4a2,0),(0xa4a4,0),(0xa4a6,0x8080)]:
  g.p('c220af'+le(off)+'7ec9'+le(want));g.br('D0','delegate')
 g.p('e220afa8a47e');g.br('D0','delegate');g.mark('route_entry');g.p('22e0f621');g.mark('route_return');g.p('c2307afa6828');g.mark('final_stop');g.p('80fe');g.mark('delegate');g.p('5cb8e121');gateway=g.done()
 s=Code(0xf6e0);s.mark('entry');s.p('8b0b')
 words=[0x5aa5,0,0xc700]+[0x6100+i for i in range(17)]
 for w in reversed(words):s.p('f4'+le(w))
 s.mark('locals_ready');s.p('e220a90148abf400182b')
 s.mark('loop');s.p('c220a3031a');s.mark('update_write');s.p('8303e220');s.mark('pump');s.p('22038000')
 for a in [0xe980,0xe987,0xe98e,0xe995,0xe99c,0xe99c,0xe99c,0xe99c]:s.p('22'+le(a)+'21')
 s.mark('controller_begin');scope(s,'fail');actors(s,'fail')
 s.p('e220afa0a47ec908');s.br('D0','fail');s.p('afa6a47ec980');s.br('D0','fail');s.p('afa7a47ec980');s.br('D0','fail');s.p('afa8a47e');s.br('D0','fail')
 s.p('c220a303c9'+le(exposure+1));s.br('B0','fail')
 if side=='control':
  for code in ['ad3b11c9714a','adce140d0c15','e220ad6f11c902']:
   s.p(code);s.br('B0'if code.endswith('c902')else'D0','fail')
  for off in range(1,6):s.p('e220af'+le(0xa4a0+off)+'7e');s.br('D0','fail')
  s.p('c220a303c9'+le(exposure));s.br('D0','controller_done');s.p('e220a908');s.mark('control_phase_write');s.p('8305');s.jump('controller_done')
 else:
  s.p('e220a305');s.br('F0','leading')
  for phase,xy,cur,prev,cmd in ROUTE:s.p('c9'+bytes([phase]).hex());s.br('F0','route_'+str(phase))
  s.p('c906');s.br('F0','tail');s.p('c907');s.br('F0','empty');s.jump('fail')
  s.mark('leading');s.p('a901');s.mark('leading_phase_write');s.p('8305');s.jump('controller_done')
  for phase,xy,cur,prev,cmd in ROUTE:
   s.mark('route_'+str(phase));s.p('c220adce140d0c15');s.br('D0','controller_done')
   s.p('ad3b11c9'+le(xy));s.br('D0','controller_done')
   s.p('e220ad6f11c9'+bytes([cur]).hex());s.br('D0','controller_done')
   if phase>1:s.p('af'+le(0xa4a0+cur-1)+'7ec9'+bytes([prev]).hex());s.br('D0','fail')
   s.p('af'+le(0xa4a0+cur)+'7e');s.br('D0','fail')
   s.p('a9'+bytes([cmd]).hex());s.mark('publish_'+str(phase));s.p('8f'+le(0xa4a0+cur)+'7e');s.p('a9'+bytes([phase+1]).hex());s.mark('phase_write_'+str(phase));s.p('8305');s.jump('controller_done')
  for name,nextphase in [('tail',7),('empty',8)]:
   s.mark(name)
   for code in ['c220ad3b11c98080','adce140d0c15','e220ad6f11c908','afa5a47ec902']:
    s.p(code);s.br('D0','fail')
   s.p('a9'+bytes([nextphase]).hex());s.mark(name+'_phase_write');s.p('8305');s.jump('controller_done')
 s.mark('controller_done');s.p('e220ea');s.mark('sweep_before');s.p('08c23048da5a8b0be220')
 for a in SCRATCH:s.p('a5'+bytes([a]).hex()+'48')
 s.mark('sweep_saved')
 for i in range(7,13):s.mark('owned_'+str(i));s.p('a9'+bytes([i]).hex()+'22a3e921')
 s.mark('sweep_services_done')
 for a in reversed(SCRATCH):s.p('6885'+bytes([a]).hex())
 s.p('2babc2307afa6828');s.mark('sweep_restored');s.p('e220a305c908');s.br('F0','positive')
 s.p('c220a303c9'+le(exposure));s.br('B0','fail');s.jump('loop')
 s.mark('positive');scope(s,'fail');actors(s,'fail');s.mark('locals_done');s.p('c2203b186928001b2babe220');s.mark('scene_return');s.p('6b');s.mark('fail');s.p('80fe');scene=s.done()
 need(len(gateway)<=0x500 and len(scene)<=0x920,f'new free-range fit {len(gateway)} {len(scene)}')
 edits=[(0x10e179,bytes([0x82])+((0xd200-0xe17c)&65535).to_bytes(2,'little')),(0x114354,fragment),(0x10d200,gateway),(0x10f6e0,scene)]
 for off,data in edits:
  if off in [0x10d200,0x10f6e0]:need(base[off:off+len(data)]==bytes([255])*len(data),'unreferenced FF range')
  b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 changed=[i for i,(a,c)in enumerate(zip(base,b))if a!=c];allowed=set(range(0x7fdc,0x7fe0))
 for off,data in edits:allowed.update(range(off,off+len(data)))
 need(set(changed)<=allowed,'delta allowlist');need(b[0x10ea00:0x10f6e0]==base[0x10ea00:0x10f6e0],'all-wake helper/table/templates unchanged');need(b[0x114365:0x114379]==base[0x114365:0x114379],'unchanged unfetched remainder');need(b[0x10e1b4:0x10e1b8]==base[0x10e1b4:0x10e1b8],'unchanged resume');need(b[0x10e171:0x10e173]==bytes.fromhex('e0c0'),'lookup upper remains00C0')
 return bytes(b),dict(status='UNVERIFIED_TEMPORARY_ONE_DEPARTURE',side=side,base_sha256=BASE_SHA,sha256=sha(b),gateway_labels={k:0x210000+v for k,v in g.labels.items()},labels={k:0x210000+v for k,v in s.labels.items()},frame_words=words,local_bytes=40,scene_bytes=len(scene),gateway_bytes=len(gateway),edits=[{'offset':o,'bytes':len(x)}for o,x in edits],changed_offsets=changed,script_end=0xc379,sentinel=0xc363,initial_pointer=0xc354,initial_pc=0x21e1b4,exposure_cap=exposure,fragment_hex=fragment.hex(),new_persistent_RAM=0,compatibility_seam=True,same_rom_prefix_claim=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--side',choices=['candidate','control'],required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--exposure',type=int,default=164);a=p.parse_args();b,m=build(a.base.read_bytes(),a.side,a.exposure);a.out.mkdir(parents=True,exist_ok=True);(a.out/'probe.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps({k:v for k,v in m.items()if k not in ['changed_offsets','labels','gateway_labels','frame_words']},indent=2))
if __name__=='__main__':main()
