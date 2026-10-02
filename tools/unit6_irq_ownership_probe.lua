-- Selected battle/native ownership trace. No IRQ/state-flag forcing.
-- Initial parent redirection is the existing fixture technique. After battle
-- intro, set enemy slot16 current HP=1 (max40000 retained) and player slots0..5
-- current/max HP=9999 once, then use ordinary A input through native cleanup.
-- This controlled battle is not a natural-strength/full-content playthrough.
-- Bus-write callbacks report the PC and IRQ flags BEFORE register mutation.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_OWNERSHIP_JOB')))
local out=assert(io.open(cfg.output..'/events.tsv','w'))
local phase='restore';local injected=false;local frame=0;local irq=false;local nmi=false
local irqcount=0;local nmicount=0;local damaged=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function hx(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function log(tag,extra)
 local s=emu.getState()
 out:write(string.format('%d\t%s\tpc=%02X%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tcontext=%s\tscope=%s\tmode=%02X\tshadow=%02X\tlease=%02X\tnmi_enabled=%s\thirq=%s\tvirq=%s\tin_irq=%s\tin_nmi=%s\t%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],hx(0x129b,33),hx(0x1ff00,66),r(0x1684),r(0x1802a),r(0x18026),tostring(s['internalRegisters.enableNmi']),tostring(s['internalRegisters.enableHorizontalIrq']),tostring(s['internalRegisters.enableVerticalIrq']),tostring(irq),tostring(nmi),extra or''));out:flush()
end
local function finish(tag)
 if phase=='done'then return end
 log(tag,'irq_count='..irqcount..'\tnmi_count='..nmicount)
 local f=assert(io.open(cfg.output..'/final.ram','wb'));local t={}for i=0,0x1ffff do t[#t+1]=string.char(r(i))end;f:write(table.concat(t));f:close()
 phase='done';out:close();emu.stop()
end
local restore;restore=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(restore,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';log('RESTORED')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,entry in ipairs({{0xffea,'NMI'},{0xffee,'IRQ'}})do
 emu.addMemoryCallback(function()
  if phase~='run'then return end
  if entry[2]=='IRQ'then irq=true;irqcount=irqcount+1 else nmi=true;nmicount=nmicount+1 end
 end,emu.callbackType.read,entry[1],entry[1],emu.cpuType.snes,emu.memType.snesMemory)
end
local hooks={[0xa0a5]='DISPATCH',[0xa01a]='RESOLVE',[0xa17f]='NATIVE_BEGIN',[0xa18d]='NATIVE_RESTORED',[0xa0de]='EVENT_EXIT',[0x21b096]='ROOT_CLEAR_DONE',[0x028000]='BATTLE_INIT',[0x028004]='BATTLE_CLEANUP',[0x02c001]='CLEANUP',[0x02bc1c]='ENABLE_BEGIN',[0x02bc4c]='ENABLE_END',[0x02bc51]='DISABLE_BEGIN',[0x02bc84]='DISABLE_END',[0x02c066]='BATTLE_INTRO',[0x02c0ee]='INTRO_RETURN',[0x21be00]='CALL_HELPER',[0x21beb6]='CALL_INSTALL',[0x21becd]='CALL_INSTALLED',[0x21bc00]='JUMP_HELPER',[0x21bc21]='JUMP_INSTALL',[0x21bc38]='JUMP_INSTALLED',[0x01c139]='FIELD_RETURN',[0x02c2d2]='MODAL_ENTRY',[0x02800f]='IRQ_RTI',[0x0084ab]='NMI_RTI'}
for pc,tag in pairs(hooks)do
 emu.addMemoryCallback(function()
  if phase~='run'then return end
  if tag=='IRQ_RTI'then irq=false;return elseif tag=='NMI_RTI'then nmi=false;return end
  if pc==0xa0a5 and not injected and r(0x129b)==0 and r(0x1ff10)==0x5a and r(0x1ff11)==3 then
   log('INJECT_BEFORE');w(0x129c,0);w(0x129d,0xb9);w(0x129e,0x22);w(0x129f,4);w(0x12a0,0xb9);injected=true;log('INJECT_AFTER')
  end
  if injected then local s=emu.getState();local sp=s['cpu.sp'];log(tag,string.format('stack_return=%04X',r(sp+1)|(r(sp+2)<<8)))end
  if tag=='INTRO_RETURN'and not damaged then
   local found=0
   for slot=0,31 do
    local a=0x16000+slot*0x100
    if r(a+0x10)+(r(a+0x11)<<8)==40000 then
     assert(r(a+0x0e)+(r(a+0x0f)<<8)==40000);log('HP_SETUP_BEFORE','slot='..slot..'\tcurrent=40000\tmaximum=40000')
     w(a+0x0e,1);w(a+0x0f,0);found=found+1;log('HP_SETUP_AFTER','slot='..slot..'\tcurrent=1\tmaximum=40000')
    end
   end
   assert(found==1,'expected one Sheraha slot');for slot=0,5 do local a=0x1600e+slot*0x100;log('PLAYER_HP_BEFORE',string.format('slot=%d\tbytes=%s',slot,hx(a,4)));w(a,15);w(a+1,39);w(a+2,15);w(a+3,39)end;log('PLAYER_HP_SETUP','slots=0..5\tcurrent_max=9999');damaged=true
  end
  if injected and pc==0x21b096 then finish('FINISH')end
 end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function(a,v)
 if phase=='run'and (a&0x40ffff)==0x4200 then log('WRITE_4200',string.format('address=%06X\tvalue=%02X',a,v&255))end
end,emu.callbackType.write,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x18026,0x1802a,0x1700e,0x1700f})do
 emu.addMemoryCallback(function(addr,v)if phase=='run'then log('SHADOW_WRITE',string.format('address=%06X\tvalue=%02X',addr,v&255))end end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(function()if phase=='run'then emu.setInput({a=(frame%30)<2},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frame=frame+1;if frame>1200 then finish('TIMEOUT')end end end,emu.eventType.endFrame)
