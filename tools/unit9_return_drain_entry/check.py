#!/usr/bin/env python3
"""Offline instruction checks. Native calls are bounded source models, not emulation."""
from pathlib import Path
import argparse, json, random
from build import BASE, CALLER, CALLER_END, NEUTRAL, ORG, LIMIT, build, need, off, sha
from audit_native import audit

class CPU:
    def __init__(self,rom,ram,stall=None):
        self.rom=rom;self.ram=bytearray(ram);self.a=0x3e;self.x=0x7c;self.y=0x3e
        self.p=0x21;self.d=0x1200;self.db=0;self.sp=0x1f02;self.pc=CALLER
        self.stall=stall;self.calls=[];self.writes=[];self.steps=0;self.minsp=self.sp
    def width(self): return 8 if self.p&0x20 else 16
    def mask(self): return (1<<self.width())-1
    def nz(self,v,bits):
        self.p=(self.p&~0x82)|(2 if not v&((1<<bits)-1) else 0)|(0x80 if v&(1<<(bits-1)) else 0)
    def seta(self,v): self.a=(self.a&~self.mask())|(v&self.mask());self.nz(self.a,self.width())
    def loc(self,a):
        if a>>16 in [0x7e,0x7f]: return a-0x7e0000
        need((a>>16)<0x40 and (a&65535)<0x2000,'unmodeled native memory '+hex(a));return a&65535
    def read(self,a,n=1):
        a=self.loc(a);return int.from_bytes(self.ram[a:a+n],'little')
    def write(self,a,v,n=1,native=False):
        for i in range(n):
            at=self.loc(a+i);self.ram[at]=(v>>(8*i))&255;self.writes.append((self.pc,at,self.ram[at],native))
    def push8(self,v): self.write(self.sp,v);self.sp=(self.sp-1)&65535;self.minsp=min(self.minsp,self.sp)
    def pop8(self): self.sp=(self.sp+1)&65535;return self.read(self.sp)
    def push16(self,v): self.push8(v>>8);self.push8(v)
    def pop16(self): return self.pop8()|(self.pop8()<<8)
    def fetch(self,n=1):
        v=int.from_bytes(self.rom[off(self.pc):off(self.pc)+n],'little');self.pc+=n;return v
    def abs(self,index=0): return self.db*65536+((self.fetch(2)+index)&65535)
    def cmp(self,a,b,bits):
        m=(1<<bits)-1;a&=m;b&=m;self.p=(self.p&~1)|(a>=b);self.nz((a-b)&m,bits)
    def native(self,target):
        need(self.width()==8 and not self.p&0x10 and self.d==0x1800 and self.db==1,'native-call ABI')
        need(self.read(0x180d,2)==255 and self.read(0x180e,2)==0,'native DP constants')
        self.calls.append(target)
        if target==0x008003:
            need(all(self.ram[i]==0 for i in [0x1600,0x1620,0x16bd,0x19a0,0x1686,0x18020]),'quiet pump model precondition')
            return
        need(target==0x21e95e,'only reviewed native call')
        for actor in range(31):
            addresses=[0x14ba+actor*2,0x14bb+actor*2,0x14f8+actor*2,0x14f9+actor*2]
            if 6<=actor<=28:
                need(self.ram[0x1165+actor]&0x40,'owned actor must use hidden native path')
                if actor!=self.stall:
                    for addr in addresses:
                        if self.ram[addr]: self.write(addr,self.ram[addr]-1,native=True);break
                for delta in [0,1,4,5,8,9,12,13]: self.write(0x1a00+actor*16+delta,0xf0,native=True)
            else: need(not any(self.ram[i] for i in addresses),'protected native vehicle/reserved motion')
        # Native D836 need not preserve A or X. Deliberately vary both in the model.
        self.a=0xa53c;self.x=0x9abc;self.p=(self.p&~0x82)|0x20
    def run(self):
        while self.pc not in [CALLER_END,NEUTRAL]:
            self.steps+=1;need(self.steps<500000,'offline instruction ceiling')
            opcode=self.fetch();bits=self.width();n=bits//8;m=(1<<bits)-1
            if opcode==0xc2:self.p&=~self.fetch()
            elif opcode==0xe2:
                self.p|=self.fetch()
                if self.p&0x10:self.x&=255;self.y&=255
            elif opcode==0xa9:self.seta(self.fetch(n))
            elif opcode==0xa2:self.x=self.fetch(1 if self.p&0x10 else 2);self.nz(self.x,8 if self.p&0x10 else 16)
            elif opcode==0xa0:self.y=self.fetch(1 if self.p&0x10 else 2);self.nz(self.y,8 if self.p&0x10 else 16)
            elif opcode in [0xad,0xbd,0xb9]:self.seta(self.read(self.abs(self.x if opcode==0xbd else self.y if opcode==0xb9 else 0),n))
            elif opcode==0xa3:self.seta(self.read((self.sp+self.fetch())&65535,n))
            elif opcode==0x99:self.write(self.abs(self.y),self.a,n)
            elif opcode==0x83:self.write((self.sp+self.fetch())&65535,self.a,n)
            elif opcode==0x8f:self.write(self.fetch(3),self.a,n)
            elif opcode in [0x09,0x0d,0x1d,0x0f]:
                v=self.fetch(n) if opcode==0x09 else self.read(self.fetch(3) if opcode==0x0f else self.abs(self.x if opcode==0x1d else 0),n);self.seta(self.a|v)
            elif opcode==0x29:self.seta(self.a&self.fetch(n))
            elif opcode==0xc9:self.cmp(self.a,self.fetch(n),bits)
            elif opcode==0xc3:self.cmp(self.a,self.read((self.sp+self.fetch())&65535,n),bits)
            elif opcode==0xe0:self.cmp(self.x,self.fetch(2),16)
            elif opcode==0xc0:self.cmp(self.y,self.fetch(2),16)
            elif opcode==0x63:
                value=self.read((self.sp+self.fetch())&65535,n);total=(self.a&m)+value+(self.p&1)
                self.p=(self.p&~1)|(total>m);self.seta(total)
            elif opcode in [0x0a,0x4a,0x2a,0x6a]:
                a=self.a&m;c=self.p&1
                if opcode in [0x0a,0x2a]:out=(a<<1)|(c if opcode==0x2a else 0);carry=bool(a&(1<<(bits-1)))
                else:out=(a>>1)|((c<<(bits-1)) if opcode==0x6a else 0);carry=bool(a&1)
                self.p=(self.p&~1)|carry;self.seta(out)
            elif opcode==0x18:self.p&=~1
            elif opcode==0x8a:self.seta(self.x)
            elif opcode==0x98:self.seta(self.y)
            elif opcode==0xa8:self.y=self.a&(255 if self.p&0x10 else 65535);self.nz(self.y,8 if self.p&0x10 else 16)
            elif opcode==0x3b:self.seta(self.sp)
            elif opcode==0x7b:self.seta(self.d)
            elif opcode==0xe8:self.x=(self.x+1)&65535;self.nz(self.x,16)
            elif opcode==0x88:self.y=(self.y-1)&65535;self.nz(self.y,16)
            elif opcode==0x3a:self.seta((self.a&m)-1)
            elif opcode==0x8b:self.push8(self.db)
            elif opcode==0x08:self.push8(self.p)
            elif opcode==0x0b:self.push16(self.d)
            elif opcode==0x48:(self.push8 if n==1 else self.push16)(self.a)
            elif opcode==0x68:self.seta((self.pop8 if n==1 else self.pop16)())
            elif opcode==0x7a:self.y=self.pop16();self.nz(self.y,16)
            elif opcode==0xab:self.db=self.pop8();self.nz(self.db,8)
            elif opcode==0x2b:self.d=self.pop16();self.nz(self.d,16)
            elif opcode==0xf4:self.push16(self.fetch(2))
            elif opcode==0x22:
                target=self.fetch(3)
                if target in [0x008003,0x21e95e]:self.native(target)
                else:
                    need(target==ORG,'only local helper target');self.push8(self.pc>>16);self.push16((self.pc-1)&65535);self.pc=target
            elif opcode==0x6b:self.pc=(self.pop16()+1)&65535;self.pc|=self.pop8()<<16
            elif opcode in [0xd0,0xf0,0x90,0xb0]:
                d=self.fetch();d=d-256 if d&128 else d
                take={0xd0:not self.p&2,0xf0:bool(self.p&2),0x90:not self.p&1,0xb0:bool(self.p&1)}[opcode]
                if take:self.pc+=d
            elif opcode==0x82:
                d=self.fetch(2);self.pc+=d-65536 if d&32768 else d
            elif opcode!=0xea:raise ValueError(f'unmodeled opcode {opcode:02X} at {self.pc-1:06X}')
        return self

def input_ram(seed=0,remaining=None):
    r=bytearray(0x20000);r[0x180d]=255;r[0x1980]=8;r[0x187c]=0x1d;r[0x1880]=0x32
    r[0x180a]=4;r[0x18f6]=0x41
    r[0x1182]=r[0x1183]=0x40;r[0x101d:0x1099]=bytes([255])*124;r[0x10f9]=0x20
    randomizer=random.Random(seed)
    for i in range(6,29):r[0x1165+i]=randomizer.randrange(256)
    for actor,values in (remaining or {}).items():
        for a,v in zip([0x14ba+2*actor,0x14bb+2*actor,0x14f8+2*actor,0x14f9+2*actor],values):r[a]=v
    return r
def motion(r,i):return [r[a] for a in [0x14ba+2*i,0x14bb+2*i,0x14f8+2*i,0x14f9+2*i]]
def verify_case(rom,name,r,expected,stall=None,modify=None):
    cpu=CPU(rom,r,stall)
    if modify:modify(cpu)
    original=(cpu.sp,cpu.d,cpu.db);cpu.run()
    need(cpu.pc==(CALLER_END if expected else NEUTRAL),name+' expected exit')
    need((cpu.sp,cpu.d,cpu.db)==original and cpu.width()==8 and not cpu.p&0x10,name+' restored caller ABI')
    budget=max(sum(motion(r,i)) for i in range(6,29));calls=len(cpu.calls)//2
    need(cpu.calls==[0x008003,0x21e95e]*calls and calls<=budget,name+' native call count/budget')
    if expected:
        need(all(not any(motion(cpu.ram,i)) for i in range(6,29)),name+' positive drain predicate')
        need(cpu.ram[0x1ff10:0x1ff12]==bytes.fromhex('5a21'),name+' scope only after success')
        need(all(cpu.ram[0x1165+i]==r[0x1165+i]|0x40 for i in range(6,29)),name+' cursor ownership')
    else:
        need(cpu.ram[0x1ff10:0x1ff12]==r[0x1ff10:0x1ff12],name+' no scope on rejection')
        need(cpu.ram[0x116b:0x1182]==r[0x116b:0x1182],name+' exact23 cursor restore')
    for pc,a,v,native in cpu.writes:
        allowed=(0x116b<=a<=0x1181)or(0x1e00<=a<=0x1fff)or(expected and a in [0x1ff10,0x1ff11])
        if native:allowed=(0x1a60<=a<0x1bd0)or any(a in [0x14ba+2*i,0x14bb+2*i,0x14f8+2*i,0x14f9+2*i] for i in range(6,29))
        need(allowed,name+' narrow write set '+hex(a))
    need(cpu.ram[0x101d:0x1099]==r[0x101d:0x1099] and cpu.ram[0x10f9]==r[0x10f9],name+' no grant/B8 write')
    need(cpu.ram[0x180a:0x180c]==r[0x180a:0x180c] and cpu.ram[0x18f6:0x18f8]==r[0x18f6:0x18f8],name+' native pending request preserved')
    return dict(name=name,success=expected,pumps=calls,budget=budget,instructions=cpu.steps,helper_min_observed_model_sp=cpu.minsp)

def check(base,native_entry_ram):
    rom,m=build(base);native=audit(rom);cases=[]
    historical=bytes(native_entry_ram)
    need(sha(historical)=='beccbb20022ce2a3f982674b2e1ff25b762bc9a1b3a0d09bd319c95fc07052d0','historical native entry RAM pin')
    need(historical[0x180a:0x180c]==bytes.fromhex('0400') and historical[0x18f6:0x18f8]==bytes.fromhex('4100') and historical[0x10fb:0x10fd]==bytes(2),'source-backed native pending and vehicle values')
    cases.append(verify_case(rom,'historical_native_request_RAM_lookup_register_model',historical,True))
    cases.append(verify_case(rom,'zero',input_ram(),True))
    for bit in range(23):
        r=input_ram(1,{6:(1,0,0,0)});r[0x116b:0x1182]=bytes([0x81])*23;r[0x116b+bit]|=0x40
        cases.append(verify_case(rom,'bitmap_abort_'+str(bit),r,False,stall=6))
    r=input_ram(24,{i:tuple((i*j+7)%17 for j in range(1,5)) for i in range(6,29)})
    cases.append(verify_case(rom,'concurrent_four_byte_drain',r,True))
    cases.append(verify_case(rom,'maximum_byte_budget',input_ram(30,{6:(255,255,255,255),28:(0,0,255,0)}),True))
    for seed in range(4):
        cases.append(verify_case(rom,'arbitrary_cursor_abort_'+str(seed),input_ram(seed,{6:(2,3,4,5),28:(1,2,3,4)}),False,stall=28))
    for a in [0x1601,0x1621,0x16be,0x19a1,0x1687]:
        r=input_ram(3,{7:(1,0,0,0)});r[a]=0x55;cases.append(verify_case(rom,'byte_guard_high_unread_'+hex(a),r,True))
    for a in [0x1600,0x1620,0x16bd,0x19a0,0x1686,0x18020,0x1ff11,0x1880,0x1980,0x187c,0x10fb,0x10fc,0x1805,0x1806,0x180a,0x180b,0x18f6,0x18f7,0x180d,0x180e,0x180f,0x1182,0x1183]:
        r=input_ram(2,{7:(0,16,0,0)});r[a]=0x80 if a==0x1880 else 0 if a in [0x1980,0x187c,0x180d,0x1182,0x1183] else 1
        cases.append(verify_case(rom,'reject_'+hex(a),r,False))
    for i in range(31):
        r=input_ram(3,{i:(1,0,0,0)})
        if 6<=i<=28:r[0x1400+i]=1
        cases.append(verify_case(rom,'reject_actor_'+str(i),r,False))
    for name,mutator in [('sp',lambda c:setattr(c,'sp',0x1f01)),('dp',lambda c:setattr(c,'d',0x1300)),('db',lambda c:setattr(c,'db',1)),('decimal',lambda c:setattr(c,'p',c.p|8))]:
        cases.append(verify_case(rom,'reject_'+name,input_ram(4),False,modify=mutator))
    # The caller protects all branch targets and original fallbacks structurally.
    need(rom[off(0x21e400):off(CALLER)]==base[off(0x21e400):off(CALLER)],'original admission/delegation prefix')
    need(rom[off(CALLER_END):off(0x21e558)]==base[off(CALLER_END):off(0x21e558)],'original slot, neutral and unrelated delegation exits')
    need(rom[off(0x21d353):off(0x21d564)]==base[off(0x21d353):off(0x21d564)],'original final zero-status/motion guards')
    spans={}
    for name,start,end,expected in [
        ('frame_service',0x8f3,0x963,'5807e8888ebbbcd93ce1058f31cca7c184608cb88490912053228147d393a8e5'),
        ('nmi',0x488,0x652,'daecff25bf3de4633f5dc7589fea3f4c14091a17148b6dae646c5af721de7f5e')]:
        need(sha(rom[start:end])==expected,name+' unchanged reviewed source');spans[name]=dict(start=start,end=end,sha256=expected)
    need(rom[0x8f3:0x903]==bytes.fromhex('088b0bc210c22048e220da5aa90048ab'),'88F3 establishesM8 before guarded frame reads')
    need(rom[0x1800:0x1809]==bytes.fromhex('4c4c984c0c9a4c008b'),'quiet native dispatches')
    need(rom[0x1a0c:0x1a21]==bytes.fromhex('a0000020199aa0200020199a60b90016c9fff00160'),'1600/1620 native byte checks')
    need(rom[0xb00:0xb05]==bytes.fromhex('adbd16f01a'),'16BD native byte branch')
    for pattern in ['ada019d0da','af861600d047']:
        need(bytes.fromhex(pattern) in rom[0x8f3:0x963],'19A0/1686 nativeM8 branch')
    return dict(status='PASS_OFFLINE_RETURN_ENTRY_DRAIN_ONLY',candidate=m,case_count=len(cases),cases=cases,native_renderer_audit=native,quiet_source_spans=spans,quiet_byte_width_proof='00:88F3 establishesM8 at88FB and retainsM8 for19A0/1686 and JSR9803/9806.9803 jumps9A0C, checking1600 and1620 viaM8 LDA1600,Y;9806 jumps8B00, checking16BD viaM8 LDA16BD. High bytes are not native branch inputs.',pending_request_proof=dict(native_entry_RAM_sha256=sha(historical),word180A='0004',word18F6='0041',bytes10FB10FC='0000',source='Unchanged21:E700 posts request;01:813C..8142 drains delay18F7 before dispatch.01:C0C2..C0D6 and00:9F2A..9FF7 do not clear180A/18F6.01:C0FC clears18F6 after event return;01:814D..815C then clears180A.',historical_correction='Previous93-case zero-request model preserved in history/zero-input-model; its admission expectations did not match the proven native pending request. No runtime was run.'),scope='Generated65816 instructions executed in a limited offline interpreter. Native00:8003 and D836 use explicit source models; no emulator or genuine game state execution.',stack_design=dict(resolver_after_save=0x1f02,helper_idle=0x1ef7,locals=5,transient_sum_bytes=2,quiet_plus_single_nmi_floor=0x1ec1,renderer_plus_single_nmi_floor=0x1ed2,guard_floor=0x1ea8),runtime_started=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--native-entry-ram',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=check(a.base.read_bytes(),a.native_entry_ram.read_bytes());a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(status=r['status'],cases=r['case_count'],sha256=r['candidate']['sha256'],runtime_started=False)))
if __name__=='__main__':main()
