local root='/workspace/scratch/6feb9947d653/'
local work=root..'analysis/work/sfc_normal_call_fixture/'
local out=assert(io.open(work..'trace.tsv','w'))
local ready=false;local frames=0;local stop=false;local active=false;local baselineDepth=0;local returned=false
local injected=false
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function log(tag)
 local s=emu.getState();local depth=r(s['cpu.d']+0x9b);local parts={};out:write(string.format('AUX\tmode1684=%02X index=%04X\n',r(0x1684),r(s['cpu.d']+0x1f)+256*r(s['cpu.d']+0x20)))
 for i=0,3 do local bytes={};for j=0,7 do bytes[#bytes+1]=string.format('%02X',r(0x129c+i*8+j)) end;parts[#parts+1]=table.concat(bytes,'') end
 out:write(string.format('%d\t%s\tframe=%s PC=%02X:%04X D=%04X X=%04X Y=%04X P=%02X SP=%04X depth=%d slots=%s\n',frames,tag,tostring(s.frameCount),s['cpu.k'],s['cpu.pc'],s['cpu.d'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.sp'],depth,table.concat(parts,',')));out:flush()
end
local function save(name) local f=assert(io.open(work..name,'wb'));f:write(emu.createSavestate());f:close() end
local function stopnow()
 save('last.mss');log(returned and 'MATCHED_RETURN_STOP' or 'BOUNDED_STOP');out:close();emu.stop()
end
local function schedulestop()
 local once
 once=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(once,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  stopnow()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local cb
cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(root..'analysis/work/sfc_call_v10/last.mss','rb'));local b=f:read('*a');f:close();assert(emu.loadSavestate(b));ready=true;log('RESTORED')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,p in ipairs({0xb385,0xb399,0x9ff7,0xa01a,0xa070,0xa154,0xa168,0xa0a5}) do
 emu.addMemoryCallback(function()
  if not ready then return end
  if p==0xa01a and not injected and (r(0x1684)&1)==0 then
   local s=emu.getState()
   assert(s['cpu.x']==0x100 and s['cpu.d']==0x1200 and s['cpu.y']==0,'unexpected injection entry')
   assert(r(0x121f)==0 and r(0x1220)==2,'unexpected table index')
   log('FIXTURE_BEFORE');save('before_redirect.mss')
   emu.setState({['cpu.x']=0x46})
   emu.write(0x121f,0x8c,emu.memType.snesWorkRam)
   emu.write(0x1220,0,emu.memType.snesWorkRam)
   injected=true;log('FIXTURE_AFTER');save('after_redirect.mss')
  end
  if p==0xb385 and injected and not active and (r(0x1684)&1)==0 then active=true;baselineDepth=r(emu.getState()['cpu.d']+0x9b);save('call_entry.mss') end
  if active or (p==0xa01a and (r(0x1684)&1)==0) then log(string.format('WATCH_%04X',p)) end
  if active and p==0xa168 and r(emu.getState()['cpu.d']+0x9b)==baselineDepth then returned=true end
  if returned and p==0xa0a5 then log('PARENT_DISPATCH_RESUMED');stopnow() end
 end,emu.callbackType.exec,p-0x8000,p-0x8000,emu.cpuType.snes,emu.memType.snesPrgRom)
end
emu.addEventCallback(function()
 if ready then
  emu.setInput({a=frames%20<2,start=false},0,0)
  if frames%120<3 then local t=emu.getInput(0,0);out:write('INPUT\t'..frames..'\tA='..tostring(t.a)..' START='..tostring(t.start)..'\n');out:flush() end
 end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not ready then return end
 frames=frames+1
 if frames%60==0 then
  log('TICK')
  local f=assert(io.open(work..string.format('screen_%04d.ppm',frames),'wb'));f:write('P6\n256 239\n255\n');for _,v in ipairs(emu.getScreenBuffer()) do f:write(string.char((v>>16)&255,(v>>8)&255,v&255)) end;f:close()
 end
 if frames>=300 then schedulestop() end
end,emu.eventType.endFrame)
