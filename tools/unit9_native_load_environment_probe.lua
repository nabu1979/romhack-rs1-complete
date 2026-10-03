local cfg=dofile(assert(os.getenv('RS1_UNIT9_NATIVE_LOAD_JOB')))
local phase='restore';local frame=0;local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function snap()
 local s=emu.getState();local t={}
 for _,k in ipairs({'cpu.k','cpu.pc','cpu.a','cpu.x','cpu.y','cpu.d','cpu.dbr','cpu.ps','cpu.sp'})do t[#t+1]=k..'='..tostring(s[k])end
 for a=0x1200,0x13ff do t[#t+1]=string.format('%02X',r(a))end
 return table.concat(t,' ')
end
local function schedule(fn)
 local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
schedule(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run'
 if cfg.mode=='reload'then
  f=assert(io.open(cfg.expected,'r'));assert(f:read('*a')==snap());f:close()
  out:write('RELOAD_MATCH_PASS_STOP\n');out:close();emu.stop()
 else out:write('RESTORED\n')end
end)
emu.addEventCallback(function()
 if phase~='run'or cfg.mode=='reload'then return end
 local inp={right=frame>=2 and frame<5,a=frame>=8 and frame<11,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,start=false,select=false}
 emu.setInput(inp,0,0);local actual=emu.getInput(0,0);assert(actual.right==inp.right and actual.a==inp.a)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'or cfg.mode=='reload'then return end;frame=frame+1
 local dp={}for a=0x1200,0x121f do dp[#dp+1]=string.format('%02X',r(a))end
 out:write(string.format('%d\tjoy=%02X%02X\tdp=%s\n',frame,emu.read(0x4219,emu.memType.snesMemory),emu.read(0x4218,emu.memType.snesMemory),table.concat(dp)))
 if frame==14 then phase='pending';schedule(function()
  local f=assert(io.open(cfg.output..'/expected.txt','w'));f:write(snap());f:close()
  f=assert(io.open(cfg.output..'/final.mss','wb'));f:write(emu.createSavestate());f:close()
  out:write('PASS_STOP\n');out:close();emu.stop()
 end)end
end,emu.eventType.endFrame)
