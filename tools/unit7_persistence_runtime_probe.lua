-- Unit 7 bounded native SAVE/LOAD persistence fixture.
local cfg=dofile(assert(os.getenv('RS1_UNIT7_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore'
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function busr(a)return emu.read(a,emu.memType.snesMemory)end
local function busw(a,v)emu.write(a,v&255,emu.memType.snesMemory)end
local function sramword(a)return busr(a) | (busr(a+1)<<8) end
local function log(tag)
 local s=emu.getState()
 out:write(string.format('%s\tpc=%02X:%04X\ta=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tflagbyte=%02X\tff00=%02X\tff0f=%02X\tff10=%02X\tff11=%02X\tff12=%02X\tslotbyte=%02X\n',
   tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],
   r(0x10f9),r(0x1ff00),r(0x1ff0f),r(0x1ff10),r(0x1ff11),r(0x1ff12),busr(0x700000+cfg.slot*0xa00+0x8f9)))
 out:flush()
end
local function enter(pc)
 busw(0x004200,0);busw(0x00420b,0);busw(0x00420c,0)
 local s=emu.getState();s['cpu.k']=0;s['cpu.pc']=pc;s['cpu.a']=0xB700+cfg.slot
 s['cpu.x']=0;s['cpu.y']=0;s['cpu.ps']=4;s['cpu.d']=0;s['cpu.dbr']=0;s['cpu.sp']=0x1eff
 w(0x1f00,0xfe);w(0x1f01,0x8f)
 emu.setState(s)
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 for a=0,0x1fff do busw(0x700000+a,0) end
 w(0x10f9,(cfg.b8<<4)|cfg.b9)
 w(0x1fef,0x6a); w(0x1ff12,0x96)
 phase='save';log('SAVE_FIXTURE');enter(0x8652)
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase=='save'then
   log('SAVE_RETURN')
   local base=0x700000+cfg.slot*0xa00
   local sum=0
   for i=0,0x9fb,2 do sum=(sum+sramword(base+i))&0xffff end
   local f=assert(io.open(cfg.output..'/slot_check.txt','w'))
   f:write(string.format('slotbyte=%02X\nchecksum_calc=%04X\nchecksum_stored=%04X\nterm=%02X%02X\n',busr(base+0x8f9),sum,sramword(base+0x9fc),busr(base+0x9fe),busr(base+0x9ff))); f:close()
   w(0x10f9,0xE4)
   for a=0x1ff00,0x1ff11 do w(a,0x40+((a-0x1ff00)&0x0f)) end
   w(0x1ff10,0x5a); w(0x1ff11,0x03); w(0x1ff12,0x96)
   phase='load';log('LOAD_FIXTURE');enter(0x8797)
 elseif phase=='load'then
   log('LOAD_RETURN')
   phase='done';out:close();emu.stop()
 end
end,emu.callbackType.exec,0x008fff,0x008fff,emu.cpuType.snes,emu.memType.snesMemory)
