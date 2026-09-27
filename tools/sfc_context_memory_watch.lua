-- Read-only WRAM window observation, from field through battle setup.
local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sfc_context_memory/'
local out=assert(io.open(dst..'watch.tsv','w'));local active=false;local frames=0
local stats={};local phase='field';local bytes={};local control=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function log(s)out:write(s..'\n');out:flush()end
local function guard(f)return function(...)local ok,res=pcall(f,...);if not ok then log('ERROR '..tostring(res));active=false;emu.stop()else return res end end end
local cb;cb=emu.addMemoryCallback(guard(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(root..'analysis/work/aisha_battle/field_ready/last.mss','rb'));assert(emu.loadSavestate(f:read('*a')));f:close();active=true
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,kind in ipairs({'read','write'})do
 emu.addMemoryCallback(function()if active then control=control+1 end end,emu.callbackType[kind],0x16000,0x1601f,emu.cpuType.snes,emu.memType.snesWorkRam)
 emu.addMemoryCallback(guard(function(addr,value)
  if not active then return end
  local s=emu.getState();local pc=(s['cpu.k']<<16)|s['cpu.pc'];local a=addr&0x1ffff
  local key=string.format('%s %s %06X D=%04X DB=%02X P=%02X',phase,kind,pc,s['cpu.d'],s['cpu.dbr'],s['cpu.ps'])
  local t=stats[key]or{n=0,min=a,max=a};t.n=t.n+1;t.min=math.min(t.min,a);t.max=math.max(t.max,a);stats[key]=t
  bytes[a]=(bytes[a]or 0)|((kind=='read')and 1 or 2)
 end),emu.callbackType[kind],0x1f000,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addMemoryCallback(function()if active then phase='battle_setup'end end,emu.callbackType.exec,0x02bd3e,0x02bd3e,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if not active or phase~='battle_setup'then return end
 if r(0x126f)==0xe2 and r(0x1270)==0x80 and r(0x1271)==0x1d then
  active=false
  local keys={}for k in pairs(stats)do keys[#keys+1]=k end;table.sort(keys)
  for _,k in ipairs(keys)do local t=stats[k];log(string.format('%s n=%d min=%05X max=%05X',k,t.n,t.min,t.max))end
  local f=assert(io.open(dst..'access_mask.bin','wb'));local t={}for a=0x1f000,0x1ffff do t[#t+1]=string.char(bytes[a]or 0)end;f:write(table.concat(t));f:close()
  assert(control>0,'positive control never fired')
  log('SUCCESS observed field and battle setup frames='..frames..' positive_control='..control);out:close();emu.stop()
 end
end),emu.callbackType.exec,0xdda2,0xdda2,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if active then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if active then frames=frames+1;if frames>300 then log('BUDGET');active=false;emu.stop()end end end,emu.eventType.endFrame)
