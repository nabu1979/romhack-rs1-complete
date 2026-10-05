#!/usr/bin/env python3
"""Temporary one-bird primitive at an explicit unfetched-return seam."""
from pathlib import Path
import argparse,hashlib,json
BASE='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def le(n):return n.to_bytes(2,'little').hex()
class Code:
 def __init__(self,org):self.org=org;self.b=bytearray();self.labels={};self.fix=[]
 def p(self,s):self.b.extend(bytes.fromhex(s))
 def mark(self,n):self.labels[n]=self.org+len(self.b)
 def br(self,op,n):self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+'03820000');self.fix.append((len(self.b)-2,n))
 def jump(self,n):self.p('820000');self.fix.append((len(self.b)-2,n))
 def done(self):
  for i,n in self.fix:self.b[i:i+2]=((self.labels[n]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def compare(q,seq,target='fail'):
 for text in seq:q.p(text);q.br('D0',target)
def build(base,side):
 need(sha(base)==BASE,'base identity');need(side in ('candidate','control'),'side')
 original=base[0x114400:0x114442];need(original[-2:]==bytes.fromhex('00ff'),'original tail')
 writes=[(0x116c,0x40),(0x1407,0),(0x14c8,0),(0x14c9,0),(0x1506,0),(0x1507,0),(0x1135,0x1d),(0x1136,0x2e),(0x148a,0xff),(0x148b,0),(0x1464,0x42),(0x1445,0x1c)]
 fragment=b''.join(op47(a,v)for a,v in writes)+bytes([0x4a,7,2,0x41 if side=='candidate'else 0,0])+op47(0x116c,0)
 need(len(fragment)==57,'fragment length')
 script=fragment+bytes.fromhex('00ff')+original;sentinel=0xc639;continuation=0xc63b;end=0xc67d
 need(0xc600+len(script)==end,'script end')
 inherited=base[0x10e100:0x10e21b];old=bytes.fromhex('ad9c12c940c4');new=bytes.fromhex('ad9c12c97bc6');need(inherited.count(old)==1,'return end operand');inherited=inherited.replace(old,new)
 q=Code(0xe100);q.p('08c23048da5a e220')
 compare(q,['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc921'],'delegate')
 q.p('c220ad9c12c900c4');q.br('F0','initial');q.p('c939c6');q.br('F0','staged');q.jump('delegate')
 q.mark('initial')
 compare(q,['c220ad9f12c942c4','ade01529ff0fc9f400','ad0b10c91e30','e220adf910c92d','ad80182980','ad0714','c220adc8140d0615','ad8a14c90b0e','e220ad6414c942','ad451429fcc918','ad6c11c901','c220af70a47ec901f3'])
 for a,v in [(0x129c,0),(0x129d,0xc6),(0x129e,0x22),(0x129f,end&255),(0x12a0,end>>8)]:q.p('e220a9'+bytes([v]).hex()+'8d'+le(a))
 q.jump('resume')
 q.mark('staged')
 compare(q,['c220ad9f12c97dc6','ade01529ff0fc9f400','ad0b10c91e30','ad3511c91d2e','adc8140d0615','ad8a14c9ff00','e220adf910c92d','ad80182980','ad0714','ad6414c942','ad4514c91c','ad6c11','af70a47ec902','af71a47ec9'+('41'if side=='candidate'else'00'),'af72a47e'])
 q.mark('controller_entry');q.p('2200ea21');q.mark('controller_return');q.p('c220a93bc68d9c12')
 q.mark('resume');q.p('c2307afa6828');q.mark('resume_jump');q.p('5ca5a000')
 q.mark('delegate');q.p('c2307afa6828 5c00e821');q.mark('fail');q.p('80fe');bridge=q.done();need(len(bridge)<0x300,'bridge space')
 s=Code(0xea00);s.p('8b0b f40000 f4a55a');s.mark('locals_ready');s.p('e220a90148abf400182b')
 s.mark('loop');s.p('c220a3031a8303e220');s.mark('pump');s.p('22038000')
 for off in [0xef00,0xef07,0xef0e,0xef15,0xef1c,0xef1c,0xef1c,0xef1c]:s.p('22'+le(off)+'21')
 compare(s,['ad80182980','c220ad0b10c91e30','ade01529ff0fc9f400','ad9c12c939c6','ad9f12c97dc6','e220adf910c92d','af10ff7fc95a','af11ff7fc921'])
 scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]
 s.mark('sweep_before');s.p('08c23048da5a8b0be220')
 for a in scratch:s.p('a5'+bytes([a]).hex()+'48')
 s.mark('sweep_saved');s.p('a9072223ef21');s.mark('sweep_native_return')
 for a in reversed(scratch):s.p('6885'+bytes([a]).hex())
 s.p('2babc2307afa6828');s.mark('sweep_restored');s.p('c220a303c92000');s.br('90','loop');s.br('D0','fail')
 compare(s,['ad3511c9'+('1e2e'if side=='candidate'else'1d2e'),'adc8140d0615','ad8a14c9ff00','e220ad0714','ad6414c942','ad4514c9'+('1f'if side=='candidate'else'1c'),'ad6c11c9'+('02'if side=='candidate'else'01'),'af70a47ec902','af71a47ec9'+('40'if side=='candidate'else'00'),'af72a47e'])
 s.mark('positive');s.p('c2203b186904001b2babe220');s.mark('return');s.p('6b');s.mark('fail');s.p('80fe');body=s.done();need(len(body)<0x500,'body space')
 thunks=b''.join(bytes.fromhex('f414805c')+a.to_bytes(2,'little')+bytes([1])for a in [0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc397])
 need(base[0x8015]==0x6b,'existing native RTL landing')
 edits=[(0x114400,bytes.fromhex('00ff')),(0x114600,script),(0x10e100,bridge),(0x10e800,inherited),(0x10ea00,body),(0x10ef00,thunks)]
 b=bytearray(base)
 for off,data in edits:
  if off not in (0x114400,0x10e100):need(base[off:off+len(data)]==bytes([255])*len(data),'private free space')
  b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 dif=[i for i,(a,z)in enumerate(zip(base,b))if a!=z];allowed=set(range(0x7fdc,0x7fe0))
 for off,data in edits:allowed.update(range(off,off+len(data)))
 need(set(dif)<=allowed and len(b)==0x200000,'delta');need(b[0x2172:0x2176]==base[0x2172:0x2176],'common hook unchanged')
 return bytes(b),dict(status='UNVERIFIED_ONE_BIRD_RETURN_PRIMITIVE',side=side,base_sha256=BASE,sha256=sha(b),script_start='22:C600',sentinel=sentinel,continuation=continuation,script_end=end,bridge_labels={k:0x210000+v for k,v in q.labels.items()},labels={k:0x210000+v for k,v in s.labels.items()},staging_writes=[dict(address=f'{a:04X}',value=f'{v:02X}')for a,v in writes+[(0x116c,0)]],native4a_count=1,native47_count=len(writes)+1,pumps=32,local_bytes=4,scratch_dp=scratch,common_hook_unchanged=True,new_persistent_RAM=0,changed_offsets=dif,edits=[dict(offset=f'{o:06X}',bytes=len(z))for o,z in edits],limits=['Exact unfetchedC400 compatibility seam only.','Single1tile approach fragment, not nine birds or full route.','Existing early nine-item insertion remains unchanged.','Temporary probe ROM; original map/graphics assets unchanged.'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--side',choices=['candidate','control'],required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args();b,m=build(a.base.read_bytes(),a.side);a.output.write_bytes(b);a.manifest.write_text(json.dumps(m,indent=2)+'\n');print(m['sha256'])
