"""Offline interpreter for emitted controller instructions; not a native-game busy test."""
from fixture import need
class Controller:
 def __init__(self,rom,meta,ram):self.rom=rom;self.m=meta;self.r=bytearray(ram);self.a=0;self.m8=True;self.c=False;self.z=False;self.sp=0x1ed8;self.pc=0;self.writes=[];self.steps=0
 def fetch(self,n):
  off=(self.pc>>16)*0x8000+(self.pc&0x7fff);v=int.from_bytes(self.rom[off:off+n],'little');self.pc+=n;return v
 def addr(self,a):return a-0x7e0000 if a>=0x7e0000 else a&0x1fff
 def rd(self,a,n):return int.from_bytes(self.r[a:a+n],'little')
 def put(self,a,v,n):self.r[a:a+n]=v.to_bytes(n,'little');self.writes.append((a,v,n,self.pc))
 def run(self,start,stops):
  self.pc=start
  while self.pc not in stops:
   self.steps+=1;need(self.steps<3000,'offline controller instruction ceiling');op=self.fetch(1);n=1 if self.m8 else 2;mask=(1<<(8*n))-1
   if op in (0xc2,0xe2):v=self.fetch(1);need(v==0x20,'offline width-only');self.m8=op==0xe2;continue
   if op==0xea:continue
   if op==0x82:v=self.fetch(2);self.pc+=(v-65536 if v&0x8000 else v);continue
   if op in (0xf0,0xd0,0x90,0xb0):
    v=self.fetch(1);taken={0xf0:self.z,0xd0:not self.z,0x90:not self.c,0xb0:self.c}[op]
    if taken:self.pc+=v-256 if v&128 else v
    continue
   if op in (0xa9,0xad,0xaf,0xa3):
    v=self.fetch(n)if op==0xa9 else self.rd(self.addr(self.fetch(3 if op==0xaf else 2))if op!=0xa3 else self.sp+self.fetch(1),n)
    self.a=(self.a&0xff00|v)if self.m8 else v;self.z=v==0;continue
   if op in (0x83,0x8f):a=self.sp+self.fetch(1)if op==0x83 else self.addr(self.fetch(3));self.put(a,self.a&mask,n);continue
   if op==0xc9:v=self.fetch(n);self.c=(self.a&mask)>=v;self.z=(self.a&mask)==v;continue
   if op in (0x29,0x0d,0x1a,0x3a):
    v=(self.a&self.fetch(n))if op==0x29 else self.a|self.rd(self.addr(self.fetch(2)),n)if op==0x0d else self.a+(1 if op==0x1a else-1)
    v&=mask;self.a=(self.a&0xff00|v)if self.m8 else v;self.z=v==0;continue
   raise ValueError(f'unmodeled opcode{op:02X}@{self.pc-1:06X}')
  return next(k for k,v in self.m['scene_labels'].items()if v==self.pc)
def check(roms,entry):
 cases=[];base=0x1ed9
 def fresh(side,tick,R,phase):
  rom,m=roms[side];r=bytearray(entry);r[base:base+40]=bytes.fromhex(m['frame_hex']);r[base+2:base+4]=tick.to_bytes(2,'little');r[base+8:base+10]=R.to_bytes(2,'little');r[base+10]=phase;r[0x116d]=0 if phase==0 else 1
  return Controller(rom,m,r)
 def run(c):return c.run(c.m['scene_labels']['controller_begin'],{c.m['scene_labels'][k]for k in['controller_done','fail']})
 for side in roms:
  R=0;phase=0
  for tick in range(1,39):
   c=fresh(side,tick,R,phase);need(run(c)=='controller_done','offline prefix');R=c.rd(base+8,2);phase=c.r[base+10];need((R,phase)==(0 if tick==1 else max(37-tick,0),1 if tick==1 else 2 if tick<38 else 3 if side=='candidate'else 4),'offline exactprefix')
   need(c.r[0xa481]==(0x34 if side=='candidate'and tick==38 else 0),'offline release order')
  cases.append(side+'_all38_emitted_controller_opportunities')
 for phase,R,tick in[(0,0,1),(1,0,2),(2,35,3),(2,1,37),(2,0,38)]:
  for addr in [0x1408,0x14ca,0x14cb,0x1508,0x1509]:
   c=fresh('candidate',tick,R,phase);c.r[addr]=1;need(run(c)=='controller_done'and c.rd(base+8,2)==R and c.r[base+10]==phase and c.r[0xa481]==0,'offline busy preserves');cases.append(f'busy_phase{phase}_R{R}_address{addr:04X}')
 for phase,tick in[(2,37),(1,38),(0,38),(3,38),(4,38)]:
  c=fresh('candidate',tick,0,phase);need(run(c)=='fail'and c.r[0xa481]==0,'premature/uninitialized zero rejection');cases.append(f'zero_release_rejected_phase{phase}_update{tick}')
 # Finalpredicate rejects eachmutated requiredinput; uses emittedROM,not an abstractpredicate.
 for side in roms:
  c=fresh(side,38,0,3 if side=='candidate'else 4);c.r[0xa481]=0x33 if side=='candidate'else 0;c.r[0x1137]=0x78 if side=='candidate'else 0x79;c.r[0x1508]=0x10 if side=='candidate'else 0;c.r[0x1446]=0x0a if side=='candidate'else 8
  def final(q):return q.run(q.m['scene_labels']['sweep_restored'],{q.m['scene_labels'][k]for k in['positive_final','fail','loop']})
  need(final(c)=='positive_final','offline finalpositive')
  for addr in [base+2,base+3,base+8,base+9,base+10,0xa480,0xa481,0xa482,0x116d,0x1408,0x1465,0x1446,0x1137,0x1138,0x14ca,0x14cb,0x1508,0x1509]:
   q=Controller(c.rom,c.m,c.r);q.r[addr]^=1;need(final(q)!='positive_final','mutated final rejected');cases.append(f'{side}_mutatedfinal_{addr:04X}')
 return {'status':'OFFLINE_EMITTED_CONTROLLER_SEMANTICS_VERIFIED','cases':len(cases),'case_names':cases,'runtime_busy_case_proven':False,'limitations':'This focusedinstructioninterpreter checkscontroller semantics only; actualgamebusy/interruptiontiming notexecuted.'}
