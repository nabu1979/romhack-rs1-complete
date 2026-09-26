local root='/workspace/scratch/6feb9947d653/'
local work=root..'analysis/work/sfc_common_probe/'
local out=assert(io.open(work..'reload_trace.tsv','w'))
local ready=false;local frames=0;local pending=false
local function image(name)
 local f=assert(io.open(work..name..'.ppm','wb'));f:write('P6\n256 239\n255\n')
 for _,v in ipairs(emu.getScreenBuffer()) do f:write(string.char((v>>16)&255,(v>>8)&255,v&255)) end;f:close()
end
local function snapshot()
 local s=emu.getState();local t={}
 for _,k in ipairs({'cpu.k','cpu.pc','cpu.d','cpu.dbr','cpu.a','cpu.x','cpu.y','cpu.sp','cpu.ps'}) do t[#t+1]=k..'='..tostring(s[k]) end
 for a=0x1200,0x13ff do t[#t+1]=string.format('%02X',emu.read(a,emu.memType.snesWorkRam)) end
 return table.concat(t,' ')
end
local function save(name)
 local bytes=emu.createSavestate();assert(#bytes>0);local f=assert(io.open(work..name,'wb'));f:write(bytes);f:close();return bytes
end
local function schedule(f)
 local cb;cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);f()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
schedule(function()
 local f=assert(io.open(work..'after_input.mss','rb'));local b=f:read('*a');f:close();assert(emu.loadSavestate(b))
 local ef=assert(io.open(work..'expected.txt','r'));local expected=ef:read('*a');ef:close()
 local actual=snapshot();out:write('RELOADED '..actual..'\n');out:flush();assert(actual==expected,'saved registers/RAM differ')
 out:write('RELOAD_MATCH_PASS_STOP\n');out:close();emu.stop()
end)
