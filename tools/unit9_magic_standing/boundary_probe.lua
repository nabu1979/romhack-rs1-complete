-- Read-only same-original-PC capture from held native dialogue states.
local cfg=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local phase='restore';local frames=0
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run'
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end;phase='saving'
 local s=emu.getState();local t={}for a=0,0x1ffff do t[#t+1]=string.char(emu.read(a,emu.memType.snesWorkRam))end
 local f=assert(io.open(cfg.output..'/boundary.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/result.json','w'));f:write(string.format('{"frames":%d,"pc":"%02X:%04X","a":%d,"x":%d,"y":%d,"p":%d,"d":%d,"db":%d,"sp":%d}\n',frames,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp']));f:close();phase='done';emu.stop()
end,emu.callbackType.exec,0x008488,0x008488,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if phase=='run'then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frames=frames+1;assert(frames<3,'same-PC boundary not reached')end end,emu.eventType.endFrame)
