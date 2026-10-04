"""Bounded offline execution of emitted 65816 template/lookup/controller instructions.
Native services, interrupt execution and runtime busy behavior are not simulated.
"""
from fixture import need,XY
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
   elif op in (0xc9,0xdf,0xe0):
    if op==0xe0:
     v=self.fetch(1 if self.x8 else 2);aa=self.x
    else:v=self.fetch(n)if op==0xc9 else self.read(self.fetch(3)+self.x,n);aa=self.a&mask
    self.c=aa>=v;self.z=aa==v
   elif op in (0xa2,0xa0):
    v=self.fetch(1 if self.x8 else 2)
    if op==0xa2:self.x=v
    else:self.y=v
    self.z=v==0
   elif op in (0x29,0x0d,0x89):
    v=self.read((self.db<<16)+self.fetch(2),n)if op==0x0d else self.fetch(n)
    if op==0x89:self.z=(self.a&v&mask)==0
    else:self.seta((self.a|v)if op==0x0d else(self.a&v))
   elif op in (0x1a,0x3a):self.seta(self.a+(1 if op==0x1a else -1))
   elif op in (0x18,0x38):self.c=op==0x38
   elif op in (0x69,0x7f,0xe3):
    v=self.fetch(n)if op==0x69 else self.read(self.fetch(3)+self.x,n)if op==0x7f else self.read(self.sp+self.fetch(1),n)
    result=(self.a&mask)-v-(not self.c)if op==0xe3 else(self.a&mask)+v+self.c
    self.c=result>=0 if op==0xe3 else result>mask;self.seta(result)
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
def check(stable,original,entry):
 from fixture import build,ROUTES,COUNTS,PREFIX,SENTINEL,END
 results={};negative=0
 for side in ['candidate','control']:
  rom,m=build(stable,original,side);L=m['labels'];G=m['gateway_labels'];r=bytearray(entry);r[0x129c:0x129e]=SENTINEL.to_bytes(2,'little');r[0x129f:0x12a1]=END.to_bytes(2,'little')
  for a in range(7,13):
   n=COUNTS[a];r[0xa400+16*a:0xa401+16*a+n]=bytes([n])+bytes(n-3)+bytes.fromhex('808000');r[0x1165+a]=0
  c=CPU(rom,m,r);c.db=0;need(c.run(G['gateway'],{G['route_entry']:'entry',G['delegate']:'delegate'})=='entry','exact own gateway')
  for a in [0x129b,0x129c,0x129d,0x129e,0x129f,0x12a0,0x1ff10,0x1ff11]+[x for a in range(7,13)for x in [0x1165+a,0x143e+a,0x145d+a,0x147c+2*a,0x1127+2*a,0xa400+16*a]]:
   bad=bytearray(r);bad[a]^=1;c=CPU(rom,m,bad);c.db=0;need(c.run(G['gateway'],{G['route_entry']:'entry',G['delegate']:'delegate'})=='delegate','negative own gateway');negative+=1
  def fresh(tick,all_final=False):
   z=bytearray(r);z[BASE:BASE+40]=bytes.fromhex(m['frame_hex']);z[BASE+2:BASE+4]=tick.to_bytes(2,'little')
   for a in range(7,13):
    z[0x1165+a]=1
    if all_final:z[BASE+4+4*(a-7):BASE+7+4*(a-7)]=bytes([0,0,COUNTS[a]])
   return CPU(rom,m,z)
  def run(c):return c.run(L['controller_begin'],{L['controller_done']:'done',L['fail']:'fail'})
  c=fresh(1);need(run(c)=='done','leading all6')
  for a in range(7,13):need(c.r[BASE+6+4*(a-7)]==1 and int.from_bytes(c.r[BASE+4+4*(a-7):BASE+6+4*(a-7)],'little')==36*PREFIX[a],'leading preserves R')
  for busy in [0x1407,0x14c8,0x14c9,0x1506,0x1507]:
   x=fresh(1);x.r[busy]=1;need(run(x)=='done','leadingbusy skip');need(x.r[BASE+6]==0 and x.r[BASE+10]==1,'busy leading own hold and later progress');negative+=1
  for busy in [0x1407,0x14c8,0x14c9,0x1506,0x1507]:
   x=fresh(2)
   for a in range(7,13):x.r[BASE+6+4*(a-7)]=1
   x.r[busy]=1;need(run(x)=='done','countdownbusy skip');need(int.from_bytes(x.r[BASE+4:BASE+6],'little')==180 and int.from_bytes(x.r[BASE+8:BASE+10],'little')==35,'busycountdown ownhold laterprogress');negative+=1
  # Actor07 busy must not prevent others counting down or actor0A publishing.
  c.r[BASE+2:BASE+4]=(2).to_bytes(2,'little');c.r[0x14c8]=1;c.steps=0;need(run(c)=='done','actor local busy')
  need(int.from_bytes(c.r[BASE+4:BASE+6],'little')==180,'busy own R preserved');need(int.from_bytes(c.r[BASE+8:BASE+10],'little')==35,'later actor counts despite earlier busy')
  need(c.r[0xa4a1]==(0x42 if side=='candidate'else 0),'later actor reaches publication despite earlier busy')
  if side=='candidate':
   for a,route in ROUTES.items():
    ro=BASE+4+4*(a-7);po=ro+2
    for j,(xy,cmd)in enumerate(route,1):
     c=fresh(2,True);c.r[po]=j;c.r[0x1127+2*a:0x1129+2*a]=xy.to_bytes(2,'little');c.r[0x1165+a]=j
     if j>1:c.r[0xa400+16*a+j-1]=route[j-2][1]&0xf0
     initial=bytes(c.r);need(run(c)=='done'and c.r[po]==j+1 and c.r[0xa400+16*a+j]==cmd,'native slot publication')
     need({x[0]for x in c.writes}=={po,0xa400+16*a+j},'publication only2singlebytewrites')
     for addr in [0x1400+a,0x14ba+2*a,0x14bb+2*a,0x14f8+2*a,0x14f9+2*a]:
      bad=bytearray(initial);bad[addr]=1;x=CPU(rom,m,bad);need(run(x)=='done'and not x.writes,'own4motionbytesblock');negative+=1
     for addr in [0xa400+16*a+j]+([0xa400+16*a+j-1]if j>1 else[]):
      bad=bytearray(initial);bad[addr]^=1;x=CPU(rom,m,bad);need(run(x)=='fail','queue invalidfail');negative+=1
    for phase in [COUNTS[a]-2,COUNTS[a]-1]:
     c=fresh(343,True);c.r[po]=phase;c.r[0x1127+2*a:0x1129+2*a]=bytes.fromhex('8080');c.r[0x1165+a]=COUNTS[a];c.r[0xa400+16*a+COUNTS[a]-3]=2;need(run(c)=='done'and c.r[po]==phase+1,'separate tail/empty')
  else:
   for tick in [1,2,36,180,343,344]:
    c=fresh(tick,True)
    for a in range(7,13):c.r[BASE+6+4*(a-7)]=1
    need(run(c)=='done','held control valid')
    need(all(c.r[BASE+6+4*(a-7)]==(COUNTS[a]if tick==344 else 1)for a in range(7,13)),'controlallpositiveonlycap')
  c=fresh(345);need(run(c)=='fail','capfails');negative+=1
  results[side]={k:m[k]for k in ['sha256','controller_bytes','scene_bytes','gateway_bytes','script_end','sentinel']}
 return dict(status='OFFLINE_SIX_CONTROLLER_AND_GATEWAY_VERIFIED',builds=results,negative_cases=negative,actor_local_busy_proven=True,native_runtime_not_simulated=True)
if __name__=='__main__':
 import argparse,json
 from pathlib import Path
 p=argparse.ArgumentParser()
 for n in ['stable','original','entry-ram']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(check(a.stable.read_bytes(),a.original.read_bytes(),a.entry_ram.read_bytes()),indent=2))
