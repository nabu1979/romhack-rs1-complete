-- Read-only observation of an already authorized encounter checkpoint.
local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sfc_battle_hook_design/'
local out=assert(io.open(dst..'context_trace.tsv','w'))
local ready=false;local frames=0;local hits=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n)local t={} for i=a,a+n-1 do t[#t+1]=string.format('%02X',r(i))end return table.concat(t)end
local function log(tag)
 local s=emu.getState();local sp=s['cpu.sp']
 out:write(string.format('%s frame=%d cpu=%02X:%04X A=%04X X=%04X Y=%04X D=%04X DB=%02X P=%02X SP=%04X stack=%s depth=%02X slots=%s battle=%s vm=%s mode=%02X\n',tag,frames,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.d'],s['cpu.dbr'],s['cpu.ps'],sp,raw(sp+1,24),r(0x129b),raw(0x129c,32),raw(0x15f0,16),raw(0x126f,3),r(0x16cd)));out:flush()
end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then out:write('ERROR '..tostring(res)..'\n');out:flush();emu.stop()else return res end
end end
local cb;cb=emu.addMemoryCallback(guard(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(root..'analysis/work/aisha_battle/field_ready/last.mss','rb'));assert(emu.loadSavestate(f:read('*a')));f:close();ready=true;log('RESTORE')
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,pc in ipairs({0x028060,0x02bd3e,0x02bd63,0x02bd88,0x02bed8,0x02bf5f,0x02b82a,0x02c066,0x02c140,0x00dd7d})do
 emu.addMemoryCallback(guard(function()
  if not ready then return end;hits=hits+1;if hits>100 then return end;log('ENTRY')
  if pc==0x02c066 then local f=assert(io.open(dst..'battle_native_entry.mss','wb'));f:write(emu.createSavestate());f:close();log('START CAPTURE')end
 end),emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(guard(function()
 if not ready or frames<200 then return end
 if r(0x126f)==0xe2 and r(0x1270)==0x80 and r(0x1271)==0x1d then log('SUCCESS START RETURN BEFORE AI');out:close();ready=false;emu.stop() end
end),emu.callbackType.exec,0x00dda2,0x00dda2,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if ready then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if ready then frames=frames+1;if frames>400 then log('BUDGET');out:close();ready=false;emu.stop()end end end,emu.eventType.endFrame)
