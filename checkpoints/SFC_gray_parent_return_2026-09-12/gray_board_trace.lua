local root='/workspace/scratch/6feb9947d653/'
local work=root..'analysis/work/gray_board_trace/'
local out=assert(io.open(work..'trace.tsv','w'))
local ready=false;local active=false;local done=false;local frames=0;local steps=0;local entrySP=nil;local beginSP=nil;local lastDP=nil;local seen={}
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function hexram(a,n) local t={};for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i)) end;return table.concat(t) end
local function log(tag)
 local s=emu.getState()
 out:write(string.format('%s\tframe=%s PC=%02X:%04X D=%04X X=%04X Y=%04X A=%04X P=%02X SP=%04X DB=%s mode=%02X command=%s context=%s\n',tag,tostring(s.frameCount),s['cpu.k'],s['cpu.pc'],s['cpu.d'],s['cpu.x'],s['cpu.y'],s['cpu.a'],s['cpu.ps'],s['cpu.sp'],tostring(s['cpu.dbr']),r(0x1684),hexram(0x15f0,2),hexram(0x129b,33)));out:flush()
end
local function save(n) local f=assert(io.open(work..n,'wb'));f:write(emu.createSavestate());f:close() end
local function dump(n) local f=assert(io.open(work..n,'wb'));for a=0x1200,0x13ff do f:write(string.char(r(a))) end;f:close() end
local function stop(tag) if done then return end;done=true;log(tag);save('last.mss');out:close();emu.stop() end
local cb
cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(root..'analysis/work/gray_board_selected/last.mss','rb'));local b=f:read('*a');f:close();assert(emu.loadSavestate(b));ready=true;log('RESTORED')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local parent=0;local returning=false
for _,p in ipairs({0x9fb0,0xa0de,0x9f28,0x9ff7,0xa01a,0xa070,0xb385,0xb399,0xa154,0xa168,0xa0a5}) do
 emu.addMemoryCallback(function()
  if not ready or done then return end
  if p~=0xa0a5 or returning then log(string.format('WATCH_%04X',p)) end
  if p==0xb385 and parent==nil and (r(0x1684)&1)==0 then parent=r(0x129b);save('call_entry.mss') end
  if parent~=nil and p==0xa168 and r(0x129b)==parent then returning=true end
  if returning and p==0xa0a5 then assert(hexram(0x129c,5)=='A7E81A00EB');dump('ram_parent.bin');stop('PARENT_RESUMED') end
 end,emu.callbackType.exec,p-0x8000,p-0x8000,emu.cpuType.snes,emu.memType.snesPrgRom)
end
emu.addEventCallback(function()
 if not ready or done then return end
 local right=false;local a=frames>=2 and frames<4;local down=false;local up=false
 emu.setInput({right=right,a=a,b=false,x=false,y=false,l=false,r=false,up=up,down=down,left=false,start=false,select=false},0,0)
 local i=emu.getInput(0,0);assert(i.right==right and i.a==a)
 out:write(string.format('INPUT frame=%d right=%s a=%s\n',frames,tostring(i.right),tostring(i.a)));out:flush()
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not ready or done then return end;frames=frames+1
 out:write(string.format('RECEIVE frame=%d joy=%02X%02X dp00_20=%s\n',frames,emu.read(0x4219,emu.memType.snesMemory),emu.read(0x4218,emu.memType.snesMemory),hexram(0x1200,32)));out:flush()
 if frames==1 or frames==240 then
 log('TICK')
 local f=assert(io.open(work..string.format('screen_%03d.ppm',frames),'wb'));f:write('P6\n256 239\n255\n');local pixels={};for _,v in ipairs(emu.getScreenBuffer()) do pixels[#pixels+1]=string.char((v>>16)&255,(v>>8)&255,v&255) end;f:write(table.concat(pixels));f:close()
 end
 if frames>=240 then
  local endcb;endcb=emu.addMemoryCallback(function()
   emu.removeMemoryCallback(endcb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);stop('BOUNDED_STOP')
  end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end
end,emu.eventType.endFrame)
