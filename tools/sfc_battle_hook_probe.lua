-- Historical local PoC. Restore only before each case; ROM instructions perform tested dispatch.
local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sfc_battle_hook_design/'
local mode=assert(io.open(dst..'test_mode.txt','r'));local modeval=mode:read('*l');mode:close()
local patched=modeval=='patched'
local out=assert(io.open(dst..modeval..'.tsv','w'))
local f=assert(io.open(root..'analysis/work/sfc_action_compare/ai_entry.mss','rb'));local seed=f:read('*a');f:close()
local cases={}
for _,p in ipairs({0,15})do
 for _,t in ipairs({{id=0xf5,ctx=0},{id=0x7d,ctx=1},{id=0xf5,ctx=0xff}})do cases[#cases+1]={id=t.id,ctx=t.ctx,rank=p} end
end
if patched then cases[#cases+1]={id=0xf5,ctx=1,rank=0,selected=true};cases[#cases+1]={id=0xf5,ctx=2,rank=0,selected=true}end
local phase='next';local idx=0;local steps=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=a,a+n-1 do t[#t+1]=string.format('%02X',r(i))end return table.concat(t)end
local function log(s)out:write(s..'\n');out:flush()end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then phase='failed';log('ERROR '..tostring(res));emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase~='next'then return end
 idx=idx+1
 if idx>#cases then log('SUCCESS '..#cases..' CASES');phase='done';out:close();emu.stop();return end
 assert(emu.loadSavestate(seed));local c=cases[idx]
 w(0x130c,c.id);w(0x1ff00,c.ctx);w(0x13b1,c.rank);w(0x13d0,0x55);w(0x1210,0x37);w(0x1211,5)
 log(string.format('CASE %d id=%02X context=%02X rank=%d',idx,c.id,c.ctx,c.rank));steps=0;phase='run'
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,pc in ipairs({0x208000,0x208080})do
 emu.addMemoryCallback(guard(function()
  if phase=='run'then local s=emu.getState();log(string.format('NATIVE %d pc=%06X SP=%04X D=%04X DB=%02X P=%02X',idx,pc,s['cpu.sp'],s['cpu.d'],s['cpu.dbr'],s['cpu.ps']))end
 end),emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(guard(function()
 if phase~='run'then return end
 local s=emu.getState();local pc=rw(0x126f);local bank=r(0x1271);steps=steps+1;assert(steps<1000,'VM budget')
 if steps<8 or pc==0x864c then log(string.format('VM %d %02X:%04X SP=%04X VMSTACK=%04X DATA=%02X',idx,bank,pc,s['cpu.sp'],rw(0x1658),r(0x1648)))end
 if pc==0x8459 and bank==0x1d then
  log(string.format('FALLBACK %d pointer=%s RNG=%s SP=%04X VMSTACK=%04X DATA=%02X',idx,raw(0x1396,3),raw(0x1210,2),s['cpu.sp'],rw(0x1658),r(0x1648)))
  local q=assert(io.open(dst..modeval..'_'..idx..'_fallback_ram.bin','wb'));local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end;q:write(table.concat(t));q:close()
 end
 if pc==0x864c and bank==0x1d then
  log(string.format('RESULT %d action=%s metadata=%02X RNG=%s SP=%04X VMSTACK=%04X DATA=%02X',idx,raw(0x1373,4),r(0x13d0),raw(0x1210,2),s['cpu.sp'],rw(0x1658),r(0x1648)));phase='next'
 end
end),emu.callbackType.exec,0x00dda2,0x00dda2,emu.cpuType.snes,emu.memType.snesMemory)
