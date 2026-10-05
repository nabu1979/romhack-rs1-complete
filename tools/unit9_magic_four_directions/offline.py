#!/usr/bin/env python3
"""Finite decoder checks of emitted gate/layout paths; not a game emulator."""
import argparse,json
from pathlib import Path
from prefix_fixture import need,sha
class CPU:
 def __init__(self,rom,pc,ram=None,p=0xa0):
  self.rom=rom;self.mem=bytearray(0x20000) if ram is None else bytearray(ram);self.pc=pc;self.p=p;self.a=0xff00;self.x=0x1234;self.y=0x4567;self.sp=0x1f0d;self.db=0;self.dp=0x1200;self.writes=[];self.steps=0
 def read(self,a,n=1):
  if a>>16 in [0x7e,0x7f]:o=a-0x7e0000;b=self.mem
  elif a&0xffff<0x2000 and a>>16<0x40:o=a&0x1fff;b=self.mem
  else:o=((a>>16)&0x7f)*0x8000+(a&0x7fff);b=self.rom
  return int.from_bytes(b[o:o+n],'little')
 def write(self,a,v,n=1):
  need(a>>16==0 and a<0x2000,'finite model WRAM writes only');self.mem[a:a+n]=v.to_bytes(n,'little');self.writes.append((a,v,n))
 def fetch(self,n=1):v=self.read(self.pc,n);self.pc+=n;return v
 def nz(self,v,n):self.p=(self.p&~0x82)|(2 if v==0 else 0)|(0x80 if v&(1<<(8*n-1)) else 0)
 def set_a(self,v,n):self.a=(self.a&0xff00|v) if n==1 else v;self.nz(v,n)
 def push(self,v,n):
  for i in reversed(range(n)):self.mem[self.sp]=(v>>(8*i))&255;self.sp-=1
 def pull(self,n):
  v=0
  for i in range(n):self.sp+=1;v|=self.mem[self.sp]<<(8*i)
  return v
 def run(self,stops=()):
  while self.pc not in stops:
   self.steps+=1;need(self.steps<=2000,'finite model step cap');at=self.pc;op=self.fetch();n=1 if self.p&0x20 else 2;xn=1 if self.p&0x10 else 2;mask=(1<<(8*n))-1
   if op==0x08:self.push(self.p,1)
   elif op==0x28:self.p=self.pull(1)
   elif op==0xc2:self.p&=~self.fetch()
   elif op==0xe2:
    self.p|=self.fetch()
    if self.p&0x10:self.x&=255;self.y&=255
   elif op==0x48:self.push(self.a&mask,n)
   elif op==0x68:self.set_a(self.pull(n),n)
   elif op==0xda:self.push(self.x,xn)
   elif op==0xfa:self.x=self.pull(xn);self.nz(self.x,xn)
   elif op==0x5a:self.push(self.y,xn)
   elif op==0x7a:self.y=self.pull(xn);self.nz(self.y,xn)
   elif op==0xa9:self.set_a(self.fetch(n),n)
   elif op in [0xad,0xaf,0xbf]:
    addr=(self.db<<16|self.fetch(2)) if op==0xad else self.fetch(3)
    if op==0xbf:addr=(addr+self.x)&0xffffff
    self.set_a(self.read(addr,n),n)
   elif op==0x8d:self.write(self.db<<16|self.fetch(2),self.a&mask,n)
   elif op==0x29:self.set_a((self.a&mask)&self.fetch(n),n)
   elif op==0x0a:
    v=self.a&mask;self.p=(self.p&~1)|int(bool(v&(1<<(8*n-1))));self.set_a((v<<1)&mask,n)
   elif op==0xaa:self.x=self.a&((1<<(8*xn))-1);self.nz(self.x,xn)
   elif op in [0xc9,0xdf]:
    rhs=self.fetch(n) if op==0xc9 else self.read(self.fetch(3)+self.x,n);v=self.a&mask;self.p=(self.p&~1)|int(v>=rhs);self.nz((v-rhs)&mask,n)
   elif op in [0xf0,0xd0,0xb0,0x90]:
    d=self.fetch();d=d-256 if d&128 else d;take={0xf0:bool(self.p&2),0xd0:not self.p&2,0xb0:bool(self.p&1),0x90:not self.p&1}[op]
    if take:self.pc+=d
   elif op==0x82:
    d=self.fetch(2);self.pc+=d-65536 if d&32768 else d
   elif op==0x5c:return ('jml',self.fetch(3))
   elif op==0x6b:return ('rtl',self.a&mask)
   else:raise ValueError(f'Unsupported finite-model opcode {op:02X} at {at:06X}')
  return ('stop',self.pc)
def state(selected,direction,xy,cam=0,b9=0):
 r=bytearray(0x20000)
 def w(a,v,n=1):r[a:a+n]=v.to_bytes(n,'little')
 w(0x15f9,selected);w(0x15fa,direction);w(0x100b,xy,2);w(0x1805,cam,2);w(0x129e,0x22);w(0x129f,0xc3d7,2);w(0x15e0,0x10f9,2);w(0x10f9,0x10|b9);w(0x1ff10,0x205a,2);w(0x129c,0xc361,2)
 for a in range(0x1f0e,0x2000):r[a]=(a*7)&255
 return r
def check(rom,m):
 need(sha(rom)==m['sha256'],'ROM identity');xy=m['contact_xy'];cases=0
 def gate_case(sel,d,pos,cam,yes):
  nonlocal cases
  c=CPU(rom,m['gate_labels']['entry'],state(sel,d,pos,cam));r=c.run({m['gate_labels']['original_body']});need(r==('stop',m['gate_labels']['original_body']) if yes else r==('rtl',0),'gate finite result');need(c.p&0x20 and not c.p&0x10,'gate M8 X16 on both exits');need(not c.writes,'gate guard no writes');cases+=1
 for sel in range(256):
  for d in range(4):gate_case(sel,d,xy[d],0,sel==6)
 for d in range(256):gate_case(6,d,xy[d%4],0,d<4)
 for d in range(4):
  for x in range(0x73,0x78):
   for y in range(0x47,0x4c):gate_case(6,d,x|(y<<8),0,(x|(y<<8))==xy[d])
  for cam in [1,0x100,0xffff]:gate_case(6,d,xy[d],cam,False)
 abi=0
 for d in range(4):
  for b9 in range(16):
   for p in [0x20,0x21,0x22,0xa0,0xe7]:
    r=state(6,d,xy[d],0,b9);c=CPU(rom,m['bridge_address'],r,p);before=(c.a,c.x,c.y,c.sp,c.p,c.db,c.dp,bytes(c.mem[0x1f0e:0x2000]));end=c.run();after=(c.a,c.x,c.y,c.sp,c.p,c.db,c.dp,bytes(c.mem[0x1f0e:0x2000]));need(end==('jml',0x00a0a5) and before==after,'layout restores caller CPU/status/live stack')
    operand=m['layout_operands'][d];need(c.mem[0x1293]==operand>>4 and c.mem[0x1294]==operand&15 and c.mem[0x129c:0x129e]==bytes.fromhex('63c3'),'native layout fields and continuation');need(c.writes==[(0x1294,operand&15,1),(0x1293,operand>>4,1),(0x129c,0xc363,2)],'only native layout/pointer stores');abi+=1
 # These malformed contexts reach the original restored delegate, before layout writes.
 reject=0
 for addr,value,n in [(0x15f9,7,1),(0x15fa,4,1),(0x100b,0x4874,2),(0x1805,1,2),(0x129f,0xc3d6,2),(0x129e,0x21,1),(0x129b,1,1),(0x1ff10,0,2),(0x15e0,0xf8,2),(0x10f9,0x20,1)]:
  r=state(6,0,xy[0]);r[addr:addr+n]=value.to_bytes(n,'little');c=CPU(rom,m['bridge_address'],r);before=(c.a,c.x,c.y,c.sp,c.p,bytes(c.mem[0x1f0e:0x2000]));end=c.run();after=(c.a,c.x,c.y,c.sp,c.p,bytes(c.mem[0x1f0e:0x2000]));need(end==('jml',0x21dd00) and before==after and not c.writes,'malformed layout source restores delegate');reject+=1
 return dict(status='PASS_FINITE_EMITTED_GATE_AND_LAYOUT_PATHS',rom_sha256=sha(rom),gate_cases=cases,layout_ABI_cases=abi,malformed_context_cases=reject,model='Finite supported-opcode decoder; no game services, timing, native rendering, source-state reachability or runtime claimed.',notes=['M16 contact failures enter explicit M8 rejection stub.','Four positions, all256 selected/direction byte values, near-coordinate mismatches and camera-busy cases.','All16 B9 values and five caller-status combinations preserve the actual emitted layout ABI.'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rom',type=Path,required=True);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r=check(a.rom.read_bytes(),json.loads(a.metadata.read_text()));a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
