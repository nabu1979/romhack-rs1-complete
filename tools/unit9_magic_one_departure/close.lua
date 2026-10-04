-- Verify only the existing native caller-register epilogue; no pump or render step.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local capture=dofile(c.capture_helper)
local active=false;local frames=0;local writes=0;local expected=nil
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
emu.addEventCallback(function()if active then frames=frames+1;error('closure must not cross frame')end end,emu.eventType.endFrame)
emu.addMemoryCallback(function()if active then writes=writes+1;error('pull-only closure must not write WRAM')end end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
local terminal_token;terminal_token=emu.addMemoryCallback(function()
 if not active then return end;active=false;emu.removeMemoryCallback(terminal_token,emu.callbackType.exec,c.gateway_labels.final_stop,c.gateway_labels.final_stop,emu.cpuType.snes,emu.memType.snesMemory);local s=emu.getState()
 assert(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0)
 for k,v in pairs(expected)do assert(s['cpu.'..k]==v,'restored register '..k)end
 capture.capture(c.output,'final')
 capture.finish(c.output,string.format('{"result":"NATIVE_CALLER_EPILOGUE_CLOSED_ZERO_PUMPS","frames":%d,"writes":%d,"sp":%d,"a":%d,"x":%d,"y":%d,"p":%d}\n',frames,writes,s['cpu.sp'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps']),function()end)
end,emu.callbackType.exec,c.gateway_labels.final_stop,c.gateway_labels.final_stop,emu.cpuType.snes,emu.memType.snesMemory)
local token;token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();local s=emu.getState()
 assert(s['cpu.k']*65536+s['cpu.pc']==c.gateway_labels.route_return and s['cpu.sp']==0x1f06)
 expected={y=rw(0x1f07),x=rw(0x1f09),a=rw(0x1f0b),ps=r(0x1f0d)};active=true
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
