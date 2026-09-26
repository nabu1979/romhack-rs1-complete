local root='/workspace/scratch/6feb9947d653/'
local work=root..'analysis/work/sfc_common_probe/'
local out=assert(io.open(work..'trace.tsv','w'))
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
 local f=assert(io.open(root..'field_restored/analysis/work/sfc_call_v14/last.mss','rb'));local b=f:read('*a');f:close()
 assert(emu.loadSavestate(b));ready=true;out:write('RESTORED '..snapshot()..'\n');out:flush()
end)
emu.addEventCallback(function()
 if not ready then return end
 local pressed=frames>=2 and frames<10
 emu.setInput({right=pressed,a=false,b=false,x=false,y=false,start=false,select=false,left=false,up=false,down=false},0,0)
 local input=emu.getInput(0,0);assert(input.right==pressed)
 out:write(string.format('INPUT frame=%d right=%s\n',frames,tostring(input.right)));out:flush()
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not ready then return end;frames=frames+1
 if frames==1 then image('before') end
 if frames==14 and not pending then
  pending=true;image('after')
  schedule(function()
   local expected=snapshot();save('after_input.mss');local ef=assert(io.open(work..'expected.txt','w'));ef:write(expected);ef:close()
   out:write('SAVE_EXPECTED '..expected..'\n');out:write('PASS_STOP\n');out:close();emu.stop()
  end)
 end
end,emu.eventType.endFrame)
