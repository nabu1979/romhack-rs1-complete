"""Bounded offline execution of emitted 65816 template/lookup/controller instructions.
Native services, interrupt execution and runtime busy behavior are not simulated.
"""
from fixture import need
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
 from fixture import build,ROUTES,DELAYS,CAP,off
 results={};negatives=0
 for side in ['candidate','control']:
  rom,m=build(base,wsc,side);ram=bytearray(entry);frame=bytes.fromhex(m['frame_hex']);ram[BASE:BASE+40]=frame;anchor=(0x1c,0x30);ram[BASE+4:BASE+6]=bytes(anchor);ram[BASE+6]=0x2d
  # Interpret only the emitted native4A/47 initialization data. This is offline data setup.
  at=0x114810;end=off(0x220000+m['sentinel']);inits=[]
  while at<end:
   op=rom[at]
   if op==0x47:
    a=int.from_bytes(rom[at+1:at+3],'big');v=rom[at+3];ram[a]=v;inits.append((a,v));at+=4
   elif op==0x4a:
    a,n=rom[at+1:at+3];need(7<=a<=15 and n<=15,'native queue parser index');ram[0xa400+16*a:0xa401+16*a+n]=bytes([n])+rom[at+3:at+3+n];at+=3+n
   else:raise ValueError('unexpected initializer opcode')
  need(at==end and len(inits)==108,'initializer command boundary')
  captures={};ticks=0;audio=[];actor_ends={};native_writes=[]
  def make(a):
   c=CPU(rom,m,ram);c.sp=BASE-4;c.db=1;return c
  def execute(a):
   meta=m['actors'][a-7];L=meta['labels'];c=make(a);stops={L['done']:'done',L['fail']:'fail',L['logical08']:'audio'}
   result=c.run(L['actor_entry'],stops)
   if result=='audio':
    audio.append((ticks,a));need(c.r[BASE+meta['phase_offset']-1]==meta['transfer_beats'][0]['phase'],'logical08 exact phase')
    # Audio ABI/runtime is deliberately not simulated; resume at its explicit return label.
    result=c.run(L['audio_return'],{L['done']:'done',L['fail']:'fail'})
   need(result=='done','controller accepted valid native protocol');ram[:]=c.r
   if ram[BASE+meta['phase_offset']-1]==meta['count']and a not in actor_ends:actor_ends[a]=ticks
  # Negative header/cursor/phase corruption must stop before publishing new commands.
  pristine=bytes(ram)
  for meta in m['actors']:
   a=meta['actor'];L=meta['labels']
   for addr,value in [(0xa400+16*a,0),(0x1165+a,0x40),(0x145d+a,0),(BASE+meta['phase_offset']-1,meta['count']+1)]:
    c=make(a);c.r[addr]=value;need(c.run(L['actor_entry'],{L['done']:'done',L['fail']:'fail'})=='fail','invalid field guard');negatives+=1
   c=make(a);c.r[0x1400+a]=1;need(c.run(L['actor_entry'],{L['done']:'done',L['fail']:'fail'})=='done'and not c.writes,'busy actor waits without local mutation');negatives+=1
  need(bytes(ram)==pristine,'negative checks isolate state')
  while len(actor_ends)<9:
   ticks+=1;need(ticks<=CAP,'derived offline cap');ram[BASE+2:BASE+4]=ticks.to_bytes(2,'little')
   # Conservative protocol model: one interpolation decrement per full render pass.
   for a in ROUTES:
    for f in [0x14ba+2*a,0x14bb+2*a,0x14f8+2*a,0x14f9+2*a]:
     if ram[f]:ram[f]-=1
   for a in ROUTES:execute(a)
   # One selected native service per actor. Terrain/render/interrupt behavior is not emulated.
   for a in ROUTES:
    qp=0xa400+16*a;cur=ram[0x1165+a]&15
    if cur==0:cur=1;ram[0x1165+a]=1
    if cur>=ram[qp]:continue
    cmd=ram[qp+cur]
    if cmd==0:continue
    if cmd==2:
     need(all(ram[f]==0 for f in [0x14ba+2*a,0x14bb+2*a,0x14f8+2*a,0x14f9+2*a]),'02 needs drained motion')
     ram[0x1127+2*a:0x1129+2*a]=ram[qp+cur+1:qp+cur+3];ram[0x1165+a]=cur+3
    elif 1<=cmd>>4<=4:
     if cmd&15==0:ram[0x1165+a]=cur+1;continue
     if any(ram[f]for f in [0x14ba+2*a,0x14bb+2*a,0x14f8+2*a,0x14f9+2*a]):continue
     d=cmd>>4;coord=0x1127+2*a+(1 if d in [1,2]else 0);delta=1 if d in [1,4]else-1;value=ram[coord]+delta;need(0<=value<=0x7f,'world envelope');ram[coord]=value;ram[qp+cur]-=1;motion={1:0x14bb,2:0x14ba,3:0x14f8,4:0x14f9}[d]+2*a;ram[motion]=16;ram[0x143e+a]=0x1c+{1:0,2:1,3:2,4:3}[d];native_writes.append((ticks,a,d,value))
    else:raise ValueError('unexpected native command')
  need(len(audio)==9 and sorted(a for _,a in audio)==list(ROUTES),'nine logical08 beats')
  for meta in m['actors']:
   a=meta['actor'];need(ram[0x1127+2*a:0x1129+2*a]==bytes.fromhex('8080')and ram[0x1165+a]==meta['count'],'all nine hidden/terminal')
   total=sum(x&15 for x in meta['approach']+meta['departure']);cap=DELAYS[a-7]+16*total+len(meta['approach'])+len(meta['departure'])+7;need(actor_ends[a]<=cap,'per-actor cap')
  results[side]=dict(sha256=m['sha256'],model_updates=ticks,actor_completion_updates=actor_ends,logical08_beats=audio,native_protocol_unit_steps=len(native_writes),actor_code_bytes={x['actor']:x['bytes']for x in m['actors']},all_nine_hidden=True)
 need(results['candidate']['model_updates']==results['control']['model_updates']and results['candidate']['logical08_beats']==results['control']['logical08_beats'],'identical source routes')
 return dict(status='OFFLINE_CONTROLLER_PROTOCOL_CHECKED_NATIVE_RUNTIME_PENDING',results=results,negative_checks=negatives,limits=['Executes the emitted private controller ISA with a conservative native queue protocol model.','Does not emulate native graphics, audio, interrupts, boarding, map exit or their runtime ABI.','Runtime must independently establish every acceptance condition.'])
if __name__=='__main__':
 import argparse,json
 from pathlib import Path
 p=argparse.ArgumentParser()
 for n in ['base','wsc','entry_ram','output']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=p.parse_args();r=check(a.base.read_bytes(),a.wsc.read_bytes(),a.entry_ram.read_bytes());a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
