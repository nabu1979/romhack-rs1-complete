local cfg=dofile(assert(os.getenv('RS1_UNIT9_NATIVE_LOAD_JOB')))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function br(a)return emu.read(a,emu.memType.snesMemory)end
local function bw(a,v)emu.write(a,v,emu.memType.snesMemory)end
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 for a=0,0x1fff do bw(0x700000+a,0)end
 w(0x10f9,cfg.stage*16+13)
 for i,v in ipairs(cfg.inventory)do w(0x101c+i,v)end
 bw(0x4200,0);bw(0x420b,0);bw(0x420c,0)
 local s=emu.getState();s['cpu.k']=0;s['cpu.pc']=0x8652;s['cpu.a']=0xB700
 s['cpu.x']=0;s['cpu.y']=0;s['cpu.ps']=4;s['cpu.d']=0;s['cpu.dbr']=0;s['cpu.sp']=0x1eff
 w(0x1f00,0xfe);w(0x1f01,0x8f);emu.setState(s)
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 local t={}for a=0,0x1fff do t[#t+1]=string.char(br(0x700000+a))end
 local f=assert(io.open(cfg.output..'/saved.sram','wb'));f:write(table.concat(t));f:close()
 t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 f=assert(io.open(cfg.output..'/saved.ram','wb'));f:write(table.concat(t));f:close();emu.stop()
end,emu.callbackType.exec,0x008fff,0x008fff,emu.cpuType.snes,emu.memType.snesMemory)
