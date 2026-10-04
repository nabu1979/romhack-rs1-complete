#!/usr/bin/env python3
"""Temporary source-specific stack/ABI probe, not scene implementation."""
import hashlib,json,argparse
from pathlib import Path
STABLE='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
class Code:
 def __init__(self,org):self.org=org;self.b=bytearray();self.labels={};self.fix=[]
 def p(self,s):self.b.extend(bytes.fromhex(s))
 def mark(self,s):self.labels[s]=self.org+len(self.b)
 def br(self,op,s):
  self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+' 03 82 0000');self.fix.append((len(self.b)-2,s))
 def done(self):
  for i,s in self.fix:self.b[i:i+2]=((self.labels[s]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def build(stable,original,pumps=4):
 need(sha(stable)==STABLE and sha(original)==ORIGINAL,'input identity');need(pumps==4,'bounded four pumps')
 b=bytearray(stable);old=stable[0x114200:0x1142cf]
 need(old[0xac:0xb0]==bytes.fromhex('130c3024') and old[0xc6:0xc9]==bytes.fromhex('29b802'),'script insertion anchors')
 new=old[:0xac]+bytes.fromhex('00ff')+old[0xac:0xc6]+bytes.fromhex('00ff')+old[0xc6:]
 need(len(new)==0xd3,'new script size')
 inherited=bytearray(stable[0x10e100:0x10e21b])
 for x,y in [('a9cf8d9f12a9c28da012','a9d38d9f12a9c28da012'),('ad9c12c9cdc2','ad9c12c9d1c2')]:
  x,y=bytes.fromhex(x),bytes.fromhex(y);need(inherited.count(x)==1,'inherited operand');inherited=inherited.replace(x,y)
 q=Code(0xe100);q.p('08c23048da5a e220')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920']:
  q.p(code);q.br('D0','delegate')
 q.p('c220 ad9f12c9d3c2');q.br('D0','delegate')
 q.p('ade01529ff0fc9f900');q.br('D0','delegate')
 q.p('e220 aff9107e29f0c910');q.br('D0','delegate')
 q.p('c220 ad9c12c9acc2');q.br('F0','entry1')
 q.p('c9c8c2');q.br('D0','delegate')
 q.mark('entry2');q.p('e220 2200ea21');q.mark('returned2');q.p('c220 a9cac28d9c12');q.br('F0','unused') if False else None
 q.p('820000');q.fix.append((len(q.b)-2,'resume'))
 q.mark('entry1');q.p('e220 2200ea21');q.mark('returned1');q.p('c220 a9aec28d9c12')
 q.mark('resume');q.p('c2307afa6828');q.mark('resume_jump');q.p('5ca5a000')
 q.mark('delegate');q.p('c2307afa6828 5c00e821')
 bridge=q.done();need(len(bridge)<0x300,'bridge fit')
 s=Code(0xea00);s.p('8b0b')
 # 40 stack-local bytes: stage/replacement, pump counter, six opaque 6-byte records.
 words=[0x5aa5,pumps]+[0x6100+i for i in range(18)]
 for v in reversed(words):s.p('f4'+v.to_bytes(2,'little').hex())
 s.mark('locals_ready');s.p('e220 a90148ab f400182b')
 s.mark('pump');s.p('22038000')
 for target in [0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc38d,0xc38d,0xc38d]:
  thunk=0xeb00+[0x815d,0xef27,0xd836,0xd2dc,0xc38d].index(target)*7
  s.p('22'+thunk.to_bytes(2,'little').hex()+'21')
 s.mark('pump_done');s.p('c220 a303 3a 8303');s.br('D0','pump')
 s.mark('locals_done');s.p('3b18 6928001b 2bab e220');s.mark('scene_return');s.p('6b')
 scene=s.done();need(len(scene)<0x100,'scene fit')
 thunks=b''.join(bytes.fromhex('f414805c')+a.to_bytes(2,'little')+bytes([1])for a in [0x815d,0xef27,0xd836,0xd2dc,0xc38d])
 edits=[(0x114200,new),(0x10e100,bridge),(0x10e800,bytes(inherited)),(0x10ea00,scene),(0x10eb00,thunks)]
 for off,data in edits:
  if off>=0x10e800 and off<0x110000:need(stable[off:off+len(data)]==bytes([255])*len(data),'private free span')
  b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 allowed=set(range(0x7fdc,0x7fe0))
 for off,data in edits:allowed.update(range(off,off+len(data)))
 dif={i for i,(x,y)in enumerate(zip(stable,b))if x!=y};need(dif<=allowed,'unrelated byte mutation');need(b[0x2172:0x2176]==stable[0x2172:0x2176],'common hook preserved')
 segments=[(0x8000,0x8016),(0x815d,0x8180),(0xb88e,0xb8a2),(0xef27,0xf07a),(0xd836,0xdb2b),(0xd2dc,0xd33f),(0xc384,0xc82d),(0x811b-0x8000,0x812e-0x8000),(0x8400-0x8000,0x8500-0x8000)]
 for a,z in segments:need(stable[a:z]==original[a:z],'original native segment')
 return bytes(b),dict(status='UNVERIFIED_TEMPORARY_ABI_PROBE',stable_sha256=STABLE,output_sha256=sha(b),bridge_labels={k:0x210000+v for k,v in q.labels.items()},scene_labels={k:0x210000+v for k,v in s.labels.items()},sentinels=[0xc2ac,0xc2c8],continuations=[0xc2ae,0xc2ca],script_end=0xc2d3,local_words=words,local_bytes=40,pump_iterations=pumps,scene_bytes=len(scene),bridge_bytes=len(bridge),source_segments=[dict(start=a,end=z,sha256=sha(original[a:z]))for a,z in segments],changed_offsets=sorted(dif),common_hook_unchanged=True,new_persistent_RAM=0)
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','output','manifest']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();b,m=build(a.stable.read_bytes(),a.original.read_bytes());a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(sha(b))
if __name__=='__main__':main()
