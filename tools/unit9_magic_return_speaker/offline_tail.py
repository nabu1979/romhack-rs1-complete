"""Bounded offline execution of emitted 65816 template/lookup/controller instructions.
Native services, interrupt execution and runtime busy behavior are not simulated.
"""
from tail_fixture import need
BASE=0x1ed9
class CPU:
 def __init__(self,rom,meta,ram):
  self.rom=rom;self.m=meta;self.r=bytearray(ram);self.a=0;self.x=0;self.y=0;self.m8=True;self.x8=False;self.c=False;self.z=False;self.sp=BASE-1;self.d=0x1800;self.db=1;self.pc=0;self.writes=[];self.steps=0
 def fetch(self,n):
  off=(self.pc>>16)*0x8000+(self.pc&0x7fff);v=int.from_bytes(self.rom[off:off+n],'little');need(off+n<=len(self.rom),'offline code bounds');self.pc+=n;return v
 def read(self,a,n):
  if 0x7e0000<=a<=0x7fffff:return int.from_bytes(self.r[a-0x7e0000:a-0x7e0000+n],'little')
  if (a&0xffff)<0x2000 and ((a>>16)&0x7f)<0x40:return int.from_bytes(self.r[a&0x1fff:(a&0x1fff)+n],'little')
  off=((a>>16)&0x7f)*0x8000+(a&0x7fff);need(a&0xffff>=0x8000 and off+n<=len(self.rom),'offline data bounds');return int.from_bytes(self.rom[off:off+n],'little')
 def write(self,a,v,n):
  off=a-0x7e0000 if 0x7e0000<=a<=0x7fffff else a&0x1fff;need(off+n<=len(self.r),'offline write bounds');self.r[off:off+n]=v.to_bytes(n,'little');self.writes.append((off,v,n,self.pc))
 def seta(self,v):
  mask=255 if self.m8 else 65535;v&=mask;self.a=(self.a&0xff00|v)if self.m8 else v;self.z=v==0
 def push(self,v,n):
  for i in reversed(range(n)):self.write(self.sp,(v>>(i*8))&255,1);self.sp=(self.sp-1)&65535
 def run(self,start,stops):
  self.pc=start
  while self.pc not in stops:
   self.steps+=1;need(self.steps<30000,'offline instruction ceiling');op=self.fetch(1);n=1 if self.m8 else 2;mask=(1<<(8*n))-1
   if op in (0xc2,0xe2):
    v=self.fetch(1)
    if v&0x20:self.m8=op==0xe2
    if v&0x10:self.x8=op==0xe2;self.x&=255 if self.x8 else 65535;self.y&=255 if self.x8 else 65535
   elif op==0xea:pass
   elif op==0x82:
    v=self.fetch(2);self.pc+=v-65536 if v&32768 else v
   elif op in (0xf0,0xd0,0x90,0xb0):
    v=self.fetch(1)
    if {0xf0:self.z,0xd0:not self.z,0x90:not self.c,0xb0:self.c}[op]:self.pc+=v-256 if v&128 else v
   elif op in (0xa9,0xad,0xaf,0xa3,0xbf):
    if op==0xa9:v=self.fetch(n)
    else:
     a=self.sp+self.fetch(1)if op==0xa3 else self.fetch(3 if op in (0xaf,0xbf)else 2)
     if op==0xbf:a+=self.x
     if op==0xad:a+=self.db<<16
     v=self.read(a,n)
    self.seta(v)
   elif op in (0x83,0x9f,0x8d,0x8f):
    a=self.sp+self.fetch(1)if op==0x83 else self.fetch(3 if op in (0x9f,0x8f) else 2)
    if op==0x9f:a+=self.x
    if op==0x8d:a+=self.db<<16
    self.write(a,self.a&mask,n)
   elif op in (0xc9,0xdf,0xe0,0xcd,0xc3):
    if op==0xe0:
     v=self.fetch(1 if self.x8 else 2);aa=self.x
    else:
     v=self.fetch(n)if op==0xc9 else self.read(self.fetch(3)+self.x,n)if op==0xdf else self.read((self.db<<16)+self.fetch(2),n)if op==0xcd else self.read(self.sp+self.fetch(1),n);aa=self.a&mask
    self.c=aa>=v;self.z=aa==v
   elif op in (0xa2,0xa0):
    v=self.fetch(1 if self.x8 else 2)
    if op==0xa2:self.x=v
    else:self.y=v
    self.z=v==0
   elif op in (0x29,0x0d,0x89,0x09):
    v=self.read((self.db<<16)+self.fetch(2),n)if op==0x0d else self.fetch(n)
    if op==0x89:self.z=(self.a&v&mask)==0
    else:self.seta((self.a|v)if op in (0x0d,0x09) else(self.a&v))
   elif op in (0x1a,0x3a):self.seta(self.a+(1 if op==0x1a else -1))
   elif op in (0x18,0x38):self.c=op==0x38
   elif op in (0x69,0x7f,0xe3,0xe9):
    v=self.fetch(n)if op in (0x69,0xe9) else self.read(self.fetch(3)+self.x,n)if op==0x7f else self.read(self.sp+self.fetch(1),n)
    result=(self.a&mask)-v-(not self.c)if op in (0xe3,0xe9)else(self.a&mask)+v+self.c
    self.c=result>=0 if op in (0xe3,0xe9)else result>mask;self.seta(result)
   elif op in (0xaa,0xa8):
    v=self.a&(255 if self.x8 else 65535)
    if op==0xaa:self.x=v
    else:self.y=v
    self.z=v==0
   elif op in (0x8a,0x98):self.seta(self.x if op==0x8a else self.y)
   elif op==0x3b:self.a=self.sp;self.z=self.sp==0
   elif op in (0xca,0x88):
    if op==0xca:self.x=(self.x-1)&(255 if self.x8 else 65535);self.z=self.x==0
    else:self.y=(self.y-1)&(255 if self.x8 else 65535);self.z=self.y==0
   elif op==0x8b:self.push(self.db,1)
   elif op==0x0b:self.push(self.d,2)
   elif op==0x48:self.push(self.a&mask,n)
   else:raise ValueError(f'unmodeled opcode{op:02X}at{self.pc-1:06X}')
  return stops[self.pc]
def check(base,wsc,entry):
 from tail_fixture import build,sha
 rom,m=build(base,wsc);G=m['gateway_labels'];L=m['actor_labels'];results=[];negatives=0
 c=CPU(rom,m,entry);c.db=0;c.sp=0x1f06
 need(c.run(G['guards'],{G['compatibility_transition']:'entry',G['delegate']:'delegate',G['fail']:'fail'})=='entry','exact saved seam recognized')
 for a in [0x129b,0x129c,0x129e,0x129f,0x12a0,0x1ff10,0x1ff11,0x15e0,0x10fc]:
  r=bytearray(entry);r[a]^=1;c=CPU(rom,m,r);c.db=0;c.sp=0x1f06
  need(c.run(G['guards'],{G['compatibility_transition']:'entry',G['delegate']:'delegate',G['fail']:'fail'})=='delegate','non-target delegate');need(not c.writes,'delegate performs no game writes');negatives+=1
 for x,face,delta in [(0x1c,0x30,2),(0x44,0x40,-2)]:
  ram=bytearray(entry);ram[0x100b:0x100d]=bytes([x,0x30]);ram[0x112b:0x112d]=bytes([x,0x30]);ram[0x129c:0x129e]=m['stage'].to_bytes(2,'little');ram[0x129f:0x12a1]=m['end'].to_bytes(2,'little')
  for a,v in m['staging_writes']:ram[a]=v
  ram[0xa460:0xa466]=bytes([5,0,0,0,0,0]);ram[0x116b]=0;frame=bytearray.fromhex(m['frame_hex']);frame[4:6]=bytes([x,0x30]);frame[9]=face;framebase=0x1ef5;ram[framebase:framebase+12]=frame
  for tick in range(1,14):
   ram[framebase+2:framebase+4]=tick.to_bytes(2,'little');c=CPU(rom,m,ram);c.db=1;c.sp=framebase-1
   need(c.run(L['controller_begin'],{L['sweep']:'done',L['fail']:'fail'})=='done','valid controller phase');ram[:]=c.r
   cur=ram[0x116b]
   if cur==0:cur=1;ram[0x116b]=1
   if cur<5:
    cmd=ram[0xa460+cur]
    if cmd==2:ram[0x1133:0x1135]=ram[0xa460+cur+1:0xa460+cur+3];ram[0x116b]=cur+3
    elif cmd in [0x30,0x40]:ram[0x1444]=6 if cmd==0x30 else 7;ram[0x116b]=cur+1
    else:need(cmd==0,'native allowed command')
  need(ram[framebase+8]==4 and ram[0x1133:0x1135]==bytes([x+delta,0x30])and ram[0x116b]==5 and ram[0x1444]==(6 if face==0x30 else 7),'thirteen updates to native facing/empty')
  results.append(dict(origin=[x,0x30],speaker=[x+delta,0x30],face=face,updates=13,final_outward=[x-1 if face==0x30 else x+1,0x30]))
 return dict(status='OFFLINE_TAIL_PROTOCOL_CHECKED_RUNTIME_PENDING',ROM_sha256=m['sha256'],sides=results,non_target_delegate_cases=negatives,ROM_edit_ranges=m['edits'],limits=['Private controller and gate instructions are executed offline; native rendering/dialogue/interrupts are not emulated.','Both side calculations are checked; the actual runtime input is west-side only.'])
if __name__=='__main__':
 import argparse,json
 from pathlib import Path
 p=argparse.ArgumentParser()
 for n in ['base','wsc','entry_ram','output']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=p.parse_args();r=check(a.base.read_bytes(),a.wsc.read_bytes(),a.entry_ram.read_bytes());a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
