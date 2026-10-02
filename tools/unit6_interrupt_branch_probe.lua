-- Supplement: countdown/minute setup occurs once at initial fixture injection.
-- native0800 receives no further input after injection; expiry cases retain
-- the original helper fixture's A pulses. All later writes are observed.
-- Real vector/RTI observation, initial fixture-slot writes, and explicitly
-- scheduled cpu.needNmi interventions. No PC/register/slot repair at a helper.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_INTERRUPT_BRANCH_JOB')))
local out=assert(io.open(cfg.output..'/events.tsv','w'))
local code=assert(io.open(cfg.output..'/interrupt_code.tsv','w'))
local hardware=assert(io.open(cfg.output..'/hardware.tsv','w'))
local access=assert(io.open(cfg.output..'/access.tsv','w'))
local phase='restore';local injected=false;local frame=0;local irq=nil;local serial=0
local rti=false;local lastpc=0;local ins=0;local resumed=0;local forced=false
local interrupt_exec;local interrupt_callback
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function hx(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function cpu(s)return string.format('a=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X',s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'])end
local function log(tag,extra)
 local s=emu.getState();out:write(string.format('%d\t%s\tpc=%02X%04X\t%s\tcontext=%s\tscope=%s\tmode=%02X\tmaster=%s\tnmi_enabled=%s\thirq=%s\tvirq=%s\tscanline=%s\thclock=%s\t%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],cpu(s),hx(0x129b,33),hx(0x1ff00,66),r(0x1684),tostring(s.masterClock),tostring(s['internalRegisters.enableNmi']),tostring(s['internalRegisters.enableHorizontalIrq']),tostring(s['internalRegisters.enableVerticalIrq']),tostring(s['ppu.scanline']),tostring(s['memoryManager.hClock']),extra or''));out:flush()
end
local function dump(name)
 local f=assert(io.open(cfg.output..'/'..name,'wb'));local t={}for i=0,0x1ffff do t[#t+1]=string.char(r(i))end;f:write(table.concat(t));f:close()
end
local function dumpwatch(name)
 local f=assert(io.open(cfg.output..'/'..name..'.watched.bin','wb'));local t={}
 for _,range in ipairs({{0x1200,0x1227},{0x129b,0x12bb},{0x1684,0x1684},{0x1ff00,0x1ff41}})do
  for a=range[1],range[2]do t[#t+1]=string.char(r(a))end
 end;f:write(table.concat(t));f:close()
end
local function finish(tag)
 if phase=='done'then return end
 log(tag,'interrupts='..serial..'\tforced='..tostring(forced)..'\tresumed='..resumed)
 dump('final.ram');phase='done';out:close();code:close();access:close();hardware:close();emu.stop()
end
local restore;restore=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(restore,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';log('RESTORED');dump('restored.ram')
 local s=emu.getState();local sf=assert(io.open(cfg.output..'/state_keys.tsv','w'))
 local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys)
 for _,k in ipairs(keys)do sf:write(k..'\t'..tostring(s[k])..'\n')end;sf:close()
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
-- Actual native hardware vector reads happen after CPU has stacked K/PC/P.
for _,entry in ipairs({{0xffea,'NMI'},{0xffee,'IRQ'}})do
 emu.addMemoryCallback(function()
  if phase~='run'then return end
  assert(irq==nil,'nested hardware interrupt outside this bounded observer')
  local s=emu.getState();assert(not s['cpu.emulationMode']);local sp=s['cpu.sp'];serial=serial+1
  irq={id=serial,kind=entry[2],pc=(r(sp+4)<<16)|(r(sp+2)|(r(sp+3)<<8)),p=r(sp+1),sp=sp+4}
  log('VECTOR','id='..serial..'\tkind='..entry[2]..string.format('\treturn_pc=%06X\treturn_p=%02X\treturn_sp=%04X',irq.pc,irq.p,irq.sp));dumpwatch('irq_'..serial..'_before')
  interrupt_callback=emu.addMemoryCallback(interrupt_exec,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end,emu.callbackType.read,entry[1],entry[1],emu.cpuType.snes,emu.memType.snesMemory)
end
local function watched(a)return (a>=0x129b and a<=0x12bb)or a==0x1684 or(a>=0x1ff00 and a<=0x1ff41)end
for _,kind in ipairs({'read','write'})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or (not irq and (not injected or not watched(a)))then return end
  local pc=lastpc;if not irq then local s=emu.getState();pc=(s['cpu.k']<<16)|s['cpu.pc']end
  access:write(string.format('%d\t%s\t%06X\t%02X\tpc=%06X\tirq=%d\n',frame,kind,a,v&255,pc,irq and irq.id or 0))
 end,emu.callbackType[kind],0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
end
-- CPU bus writes, including register mirrors; callbacks are observed before the write.
-- Keep state serialization off the general write fast path.
emu.addMemoryCallback(function(a,v)
 if phase~='run' or (a & 0x40ffff)~=0x4200 and (a & 0x40ffff)~=0x420b then return end
 local s=emu.getState()
 hardware:write(string.format('%d\t%06X\t%02X\tpc=%02X%04X\tp=%02X\tirq=%d\tinjected=%s\n',frame,a,v&255,s['cpu.k'],s['cpu.pc'],s['cpu.ps'],irq and irq.id or 0,tostring(injected)));hardware:flush()
end,emu.callbackType.write,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
interrupt_exec=function(pc,op)
 if phase~='run'then return end
 ins=ins+1;lastpc=pc
 if rti then
  local s=emu.getState();assert(irq~=nil)
  log('IRQ_RETURN','id='..irq.id..'\tkind='..irq.kind);dumpwatch('irq_'..irq.id..'_after')
  assert(pc==irq.pc and s['cpu.ps']==irq.p and s['cpu.sp']==irq.sp,'RTI return metadata differs')
  irq=nil;rti=false
  emu.removeMemoryCallback(interrupt_callback,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end
 if irq then
  local s=emu.getState();local bytes={}
  for i=0,3 do bytes[#bytes+1]=string.format('%02X',emu.read(pc+i,emu.memType.snesMemory))end
  code:write(string.format('%d\t%06X\t%s\t%s\n',irq.id,pc,table.concat(bytes),cpu(s)))
  if op==0x40 then rti=true;log('RTI','id='..irq.id..'\tkind='..irq.kind)end
 end
end
local hooks={[0xa17f]='NATIVE_BEGIN',[0xa184]='NATIVE_JSL',[0x01beb7]='NATIVE_INTERNAL',[0xa188]='NATIVE_RETURN',[0xa18d]='NATIVE_RESTORED',[0xa0d2]='EVENT_CONTINUE',[0x02bc18]='VIRQ_ENABLE_WRAPPER',[0x02bc1c]='VIRQ_ENABLE',[0x02bc51]='VIRQ_DISABLE',[0xa0a5]='DISPATCH_BOUNDARY',[0xb385]='CALL_BEGIN',[0xb399]='CALL_CHILD_CREATED',[0xa01a]='A01A',[0xa070]='RESOLVE_DONE',[0xa154]='RETURN_UNWIND',[0xa168]='RETURN_PARENT',[0xa172]='JUMP_CLASSIFY',[0x21bc00]='JUMP_HELPER',[0x21be00]='CALL_HELPER',[0xa0de]='EVENT_EXIT',[0x21b096]='ROOT_CLEAR_DONE',[0xb861]='ABORT'}
local function boundary(pc,op)
 if phase~='run'then return end
 if irq then log('REENTRY_HOOK','id='..irq.id)end
 if pc==0xa0a5 and not irq then
  if not injected and r(0x129b)==0 and r(0x1ff10)==0x5a and r(0x1ff11)==3 then
   log('INJECT_BEFORE');if cfg.minute>=0 then w(0x12f5,1);w(0x12f6,0);w(0x119e,cfg.minute)end;w(0x129c,cfg.ptr&255);w(0x129d,cfg.ptr>>8);w(0x129e,0x22);w(0x129f,cfg.finish&255);w(0x12a0,cfg.finish>>8);injected=true;log('INJECT_AFTER');dump('injected.ram')
  elseif injected then resumed=resumed+1;log('DISPATCH')end
 end
 if injected and hooks[pc]then
  log(hooks[pc]);if pc==0x21b096 then finish('FINISH')elseif pc==0xb861 then finish('UNEXPECTED_ABORT')end
 end
 if injected and pc==cfg.force_pc and not forced and not irq then
  local s=emu.getState();assert(not s['cpu.needNmi']and s['cpu.nmiFlagCounter']==0,'NMI already pending at intervention')
  log(cfg.raise_nmi and 'FORCE_PENDING_NMI' or 'NOOP_PENDING_NMI');dumpwatch('force_before')
  emu.setState({['cpu.needNmi']=cfg.raise_nmi});forced=true
 end
end
if cfg.force_pc>=0 and not hooks[cfg.force_pc]then hooks[cfg.force_pc]='FORCE_POINT'end
for pc in pairs(hooks)do emu.addMemoryCallback(boundary,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()if phase=='run'then emu.setInput({a=(cfg.kind~='native' or not injected)and(frame%30)<2},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frame=frame+1;if frame>(cfg.kind=='native'and 600 or 60)then finish('TIMEOUT')end end end,emu.eventType.endFrame)
