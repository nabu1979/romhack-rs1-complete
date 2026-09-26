local root='/workspace/scratch/6feb9947d653/'
local work=root..'analysis/work/sfc_native_boundary/'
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
 local f=assert(io.open(root..'restored/analysis/work/sfc_call_v10/last.mss','rb'));local b=f:read('*a');f:close();assert(emu.loadSavestate(b));ready=true;log('RESTORED')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,p in ipairs({0xa17f,0xa184,0xa188,0xa18d,0xa0d2}) do
 emu.addMemoryCallback(function()
  if not ready or done then return end
  local s=emu.getState()
  if p==0xa17f and not active and (r(0x1684)&1)==0 then
   active=true;beginSP=s['cpu.sp'];log('NATIVE_BEGIN');save('entry.mss');dump('entry_ram.bin')
   local stepcb;stepcb=emu.addMemoryCallback(function()
    if not active or done then return end
    local q=emu.getState();steps=steps+1;local pc=q['cpu.k']*65536+q['cpu.pc']
    if steps<180 or q['cpu.d']~=lastDP or (q['cpu.k']==1 and not seen[pc] and steps<1000) then log('STEP');seen[pc]=true end
    lastDP=q['cpu.d'];if steps>=180 then emu.removeMemoryCallback(stepcb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory) end
   end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  end
  if active then
   log(string.format('WATCH_%04X',p))
   if p==0xa184 and entrySP==nil then entrySP=s['cpu.sp'];log('JSL_ENTRY') end
   if p==0xa188 and s['cpu.sp']==entrySP then log('MATCHED_NATIVE_RETURN') end
   if p==0xa18d and s['cpu.sp']==beginSP then log('REGISTERS_RESTORED');dump('return_ram.bin');save('return.mss') end
   if p==0xa0d2 and entrySP~=nil and s['cpu.sp']==beginSP then stop('EVENT_CONTINUATION') end
  end
 end,emu.callbackType.exec,p-0x8000,p-0x8000,emu.cpuType.snes,emu.memType.snesPrgRom)
end
emu.addEventCallback(function() if ready and not done then emu.setInput({a=frames%20<2,start=false},0,0) end end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not ready or done then return end;frames=frames+1
 if frames%60==0 then log('TICK') end
 if frames>=240 then
  local endcb;endcb=emu.addMemoryCallback(function()
   emu.removeMemoryCallback(endcb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);stop('BOUNDED_STOP')
  end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end
end,emu.eventType.endFrame)
