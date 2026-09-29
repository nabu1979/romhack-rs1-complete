-- Local routine fixture: native save -> scoped original/PoC load -> RTS stop.
-- No menu traversal, ROM patch, or persistent user-save edit is performed.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_SCOPE_LOAD_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore'
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function busr(a)return emu.read(a,emu.memType.snesMemory)end
local function busw(a,v)emu.write(a,v&255,emu.memType.snesMemory)end
local function hex(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function dump(name,read,n)
 local f=assert(io.open(cfg.output..'/'..name,'wb'));local t={}
 for a=0,n-1 do t[#t+1]=string.char(read(a))end;f:write(table.concat(t));f:close()
end
local function sram(name)dump(name,function(a)return busr(0x700000+a)end,0x2000)end
local function log(tag)
 local s=emu.getState()
 out:write(string.format('%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tcontext=%s\n',tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],hex(0x1feff,0x44)))
 out:flush()
end
local function enter(pc)
 -- Native mode is inherited from the identified field state. IRQ/NMI/DMA off.
 busw(0x004200,0);busw(0x00420b,0);busw(0x00420c,0)
 local s=emu.getState();s['cpu.k']=0;s['cpu.pc']=pc;s['cpu.a']=0xB700+cfg.slot
 s['cpu.x']=0;s['cpu.y']=0;s['cpu.ps']=4;s['cpu.d']=0;s['cpu.dbr']=0;s['cpu.sp']=0x1eff
 w(0x1f00,0xfe);w(0x1f01,0x8f) -- artificial RTS return to 00:8FFF
 emu.setState(s)
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 log('RESTORED')
 for a=0,0x1fff do busw(0x700000+a,0)end
 phase='save';enter(0x8652);log('SAVE_FIXTURE')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase=='save'then
  log('SAVE_RETURN');sram('saved.sram')
  -- Nonzero controlled marks/payload. These do not claim naturally reachable states.
  w(0x1feff,0x69)
  for a=0x1ff00,0x1ff42 do w(a,0x30+(a-0x1ff00))end
  local ctx={1,8,0xc7,9,0xa5,1,9,1,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88}
  for i,v in ipairs(ctx)do w(0x1feff+i,v)end
  w(0x1ff10,0x5a);w(0x1ff11,cfg.scope_phase);w(0x1ff20,1);w(0x1ff41,0x5a);w(0x1ff42,0x96)
  local base=0x700000+cfg.slot*0xa00
  if cfg.reject=='checksum'then busw(base+0x9fc,busr(base+0x9fc)~1)end
  if cfg.reject=='terminator'then busw(base+0x9fe,0)end
  sram('load_input.sram')
  phase='load';enter(0x8797);log('LOAD_FIXTURE')
  dump('before_load.ram',r,0x20000)
 elseif phase=='load'then
  log('LOAD_RETURN');dump('after_load.ram',r,0x20000);sram('after_load.sram')
  phase='done';out:close();emu.stop()
 end
end,emu.callbackType.exec,0x008fff,0x008fff,emu.cpuType.snes,emu.memType.snesMemory)
for _,addr in ipairs({0x008797,0x218000+0x3800,0x208700,0x208604,0x00879c,0x00885a,0x008860})do
 emu.addMemoryCallback(function()if phase=='load'then log(string.format('HOOK_%06X',addr))end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
