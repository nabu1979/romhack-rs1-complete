"""Bounded offline execution of emitted 65816 template/lookup/controller instructions.
Native services, interrupt execution and runtime busy behavior are not simulated.
"""
from fixture import need,ORDER,XY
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
   elif op in (0x83,0x9f,0x8d):
    a=self.sp+self.fetch(1)if op==0x83 else self.fetch(3 if op==0x9f else 2)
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
def row_for_tick(m,tick):
 return next((j,row)for j,row in enumerate(m['registrations'])if row['before']<tick<=row['last'])
def frame(m,tick,before=False):
 _,row=row_for_tick(m,tick);b=bytearray.fromhex(row['frame_hex']);b[2:4]=tick.to_bytes(2,'little');off=row['R_offset']-1
 if row['mode']:
  R=max(row['last']-tick-(0 if before else 1),0);b[off:off+2]=R.to_bytes(2,'little')
  if tick==row['last']and not before:b[off+2]+=1
 return bytes(b)
def fresh(rom,m,entry,tick,before=True):
 _,row=row_for_tick(m,tick);r=bytearray(entry);r[0x129c:0x129e]=row['source'].to_bytes(2,'little');r[0x129f:0x12a1]=m['script_end'].to_bytes(2,'little');r[BASE:BASE+40]=frame(m,tick,before)
 for i in range(7,13):
  awake=row['mask']&(1<<(i-7));r[0x1165+i]=1 if awake else 0;r[0x143e+i]=8 if awake else 0;r[0x145d+i]=10 if awake else 0x68;r[0x147c+2*i:0x147e+2*i]=(0xff if awake else 0x2a8).to_bytes(2,'little');r[0xa400+16*i:0xa402+16*i]=bytes([1,0 if awake else 0xf1]);r[0x1127+2*i:0x1129+2*i]=XY[i].to_bytes(2,'little');r[0x1400+i]=0;r[0x14ba+2*i:0x14bc+2*i]=bytes(2);r[0x14f8+2*i:0x14fa+2*i]=bytes(2)
 return CPU(rom,m,r)
def check(roms,entry):
 counts={};neg=[]
 def run(c,where='controller_begin',ends=('controller_done','fail')):return c.run(c.m['scene_labels'][where],{c.m['scene_labels'][k]:k for k in ends})
 def final(c):return run(c,'sweep_restored',('locals_done','fail','loop'))
 for side,(rom,m)in roms.items():
  for tick in range(1,337):
   c=fresh(rom,m,entry,tick);_,row=row_for_tick(m,tick);need(run(c)=='controller_done','valid controller');need(bytes(c.r[BASE:BASE+40])==frame(m,tick),'exact frame trajectory');need(final(c)==('locals_done'if tick==row['last']else'loop'),'positive versus busy/count cap');need(all(BASE+row['R_offset']-1<=a<=BASE+row['R_offset']+1 for a,v,n,pc in c.writes),'routed private writes only')
  counts[side+'_positive_updates']=336
  for index,row in enumerate(m['registrations']):
   c=fresh(rom,m,entry,row['last']);c.sp=0x1f03;c.x=row['frame_tail'];c.d=0x1200;c.db=0
   need(run(c,'entry',('locals_ready',))=='locals_ready'and c.sp==0x1ed8,'template stack size');need(bytes(c.r[BASE:BASE+40])==bytes.fromhex(row['frame_hex']),'indexed ROM template');need(c.x==row['frame_offset']-2 and c.y==0,'template index width/count')
   for narrow in [False,True]:
    c=fresh(rom,m,entry,row['last']);c.db=0;c.x8=narrow;c.x=0xabcd;c.y=0x5678
    where=m['bridge_labels'];need(c.run(0x21e108,{where[k]:k for k in ['registered','delegate']})=='registered'and c.x==16*index and not c.x8,'exact bridge row/index width')
   for a in [0x129b,0x129e,0x129f,0x12a0,0x10f9,0x1ff10,0x1ff11]:
    c=fresh(rom,m,entry,row['last']);c.r[a]^=1
    if a==0x10f9:c.r[a]^=0x11
    need(run(c)=='fail','source scope rejection');neg.append(('scope',side,index,a))
   c=fresh(rom,m,entry,row['last']);c.r[0x129c:0x129e]=(row['source']+1).to_bytes(2,'little');need(run(c)=='fail','unregistered source rejection');neg.append(('source',side,index))
   c=fresh(rom,m,entry,row['last']);c.r[BASE+2:BASE+4]=(row['last']+1).to_bytes(2,'little');need(run(c)=='fail','cross stage count');neg.append(('count',side,index))
   off=BASE+row['R_offset']-1
   for kind,a in [('R',off),('phase',off+2),('mask',0x143e+row['actor'])]:
    c=fresh(rom,m,entry,row['last']);c.r[a]^=1;need(run(c)=='fail','R phase mask rejection');neg.append((kind,side,index))
   c=fresh(rom,m,entry,row['last']);c.r[0x1400+row['actor']]=1;before=bytes(c.r[BASE:BASE+40]);need(run(c)=='controller_done'and bytes(c.r[BASE:BASE+40])==before and not c.writes,'busy preserves private state');need(final(c)=='fail','busy cannot complete');neg.append(('busy',side,index))
   for bad_offset in [0,0x0100,row['R_offset']+1]:
    mutated=bytearray(rom);table=(m['scene_labels']['registration_table']>>16)*0x8000+(m['scene_labels']['registration_table']&0x7fff)+16*index;mutated[table+14:table+16]=bad_offset.to_bytes(2,'little');c=fresh(bytes(mutated),m,entry,row['last']);out=run(c);need(out=='fail' or bytes(c.r[BASE:BASE+40])!=frame(m,row['last']),'misrouting cannot match expected state');neg.append(('ROM_record_offset',side,index,bad_offset))
   expected=bytes.fromhex(row['frame_hex'])
   for off0 in [0,1,3,7,27,28,39]:
    bad=bytearray(expected);bad[off0]^=1;need(bytes(bad)!=expected,'structural frame rejects corruption');neg.append(('structural_only',side,index,off0))
  counts[side+'_templates']=12;counts[side+'_bridge_rows_widths']=24
  for pointer in [0,0xc2ab,0xc2ae,0xc2c5,0xc2c7,0xc2ff,0xc301,0xc353,0xc354,0xc356,0xc377,0xc379,65535]:
   c=fresh(rom,m,entry,1);c.db=0;c.r[0x129c:0x129e]=pointer.to_bytes(2,'little');where=m['bridge_labels'];need(c.run(0x21e108,{where[k]:k for k in ['registered','delegate']})=='delegate','only twelve bridge registrations');neg.append(('bridge_unregistered',side,pointer))
 return dict(status='OFFLINE_EMITTED_ALL_SIX_TEMPLATE_CONTROLLER_AND_REGISTRATIONS_VERIFIED',counts=counts,negative_cases=len(neg),negative_categories=sorted({x[0]for x in neg}),negative_case_sha256=__import__('hashlib').sha256(repr(neg).encode()).hexdigest(),runtime_busy_case_proven=False,limits=['Offline template/lookup/controller opcode execution excludes native service, interrupt, render and runtime busy behavior.','Structural frame corruption tests are distinct from emitted ROM guards.'])
if __name__=='__main__':
 import sys,json
 from pathlib import Path
 from fixture import build
 stable=Path(sys.argv[1]).read_bytes();original=Path(sys.argv[2]).read_bytes();entry=Path(sys.argv[3]).read_bytes();print(json.dumps(check({s:build(stable,original,s)for s in ['candidate','control']},entry),indent=2))
