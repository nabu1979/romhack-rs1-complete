-- Restore one state, provide neutral input, and capture a bounded frame sequence.
local root='/workspace/scratch/6feb9947d653/'
local cfg=assert(loadfile(arg and arg[1] or root..'analysis/work/capture_noinput_config.lua'))()
local work=root..cfg.work..'/'
local log=assert(io.open(work..'sequence.tsv','w'))
local ready=false;local done=false;local ticks=0
local function rb(a) return emu.read(a,emu.memType.snesWorkRam) end
local function rw(a) return rb(a)|(rb(a+1)<<8) end
local function capture(n)
 local f=assert(io.open(work..string.format('frame_%03d.ppm',n),'wb'));f:write('P6\n256 239\n255\n')
 for _,v in ipairs(emu.getScreenBuffer()) do f:write(string.char((v>>16)&255,(v>>8)&255,v&255)) end;f:close()
 log:write(string.format('%d\tplayer0=%d/%d:s%02X\tplayer1=%d/%d:s%02X\n',n,rw(0x1600e),rw(0x16010),rb(0x1600d),rw(0x1610e),rw(0x16110),rb(0x1610d)));log:flush()
end
local function once(fn)
 local cb;cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
once(function()
 local f=assert(io.open(root..cfg.source,'rb'));local b=f:read('*a');f:close();assert(emu.loadSavestate(b));ready=true;capture(0)
end)
emu.addEventCallback(function()
 if not ready or done then return end
 emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not ready or done then return end;ticks=ticks+1
 if ticks%cfg.interval==0 then capture(ticks) end
 if ticks>=cfg.frames then done=true;once(function()
  local f=assert(io.open(work..'last.mss','wb'));f:write(emu.createSavestate());f:close();log:close();emu.stop()
 end) end
end,emu.eventType.endFrame)
