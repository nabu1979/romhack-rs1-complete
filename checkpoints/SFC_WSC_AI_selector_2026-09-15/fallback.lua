local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sfc_wsc_ai/'
local f=assert(io.open(dst..'mode.txt'));local mode=f:read('*l');f:close()
local out=assert(io.open(dst..mode..'.tsv','w'))
local function readfile(p)local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
local seed=readfile(root..'analysis/work/sfc_action_compare/ai_entry.mss')
local start=readfile(dst..'after_startup.mss')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=a,a+n-1 do t[#t+1]=string.format('%02X',r(i))end return table.concat(t)end
local function log(s)out:write(s..'\n');out:flush()end
local cases={
 {name='valid',valid=true},{name='ordinary_F5',zero=true},{name='active_wrong',patch={{4,0xa4}}},
 {name='definition_wrong',patch={{5,2}}},{name='battle_selector_wrong',patch={{6,8}}},
 {name='request_selector_wrong',patch={{3,8}}},{name='pending_unconsumed',patch={{2,0xc7}}},
 {name='bridge_still_live',patch={{7,1}}},{name='other_enemy',id=0x7d},
 {name='ordinary_F5_rank15',zero=true,rank=15},{name='other_enemy_rank15',id=0x7d,rank=15},
 {name='valid_rank15',valid=true,rank=15}
}
local phase='capture';local idx=0;local context;local steps=0;local nativeBefore
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then phase='failed';log('ERROR '..tostring(res));emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase=='capture'then
  assert(emu.loadSavestate(start));context={};for j=0,15 do context[j+1]=r(0x1ff00+j)end
  log('CAPTURE FROM ROM STARTUP context='..raw(0x1ff00,16));phase='next';return
 end
 if phase~='next'then return end;idx=idx+1
 if idx>#cases then log('SUCCESS '..#cases..' CASES');phase='done';out:close();emu.stop();return end
 assert(emu.loadSavestate(seed));local c=cases[idx]
 for j=0,15 do w(0x1ff00+j,c.zero and 0 or context[j+1])end
 for _,p in ipairs(c.patch or {})do w(0x1ff00+p[1],p[2])end
 w(0x130c,c.id or 0xf5);w(0x13b1,c.rank or 0);w(0x13d0,0x55);w(0x1210,0x37);w(0x1211,5)
 steps=0;nativeBefore=nil;phase='run';log('CASE '..idx..' '..c.name..' context='..raw(0x1ff00,16))
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if phase=='run'then nativeBefore=emu.getState()end
end),emu.callbackType.exec,0x208800,0x208800,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if phase~='run'then return end
 local s=emu.getState();local pc=r(0x126f)|(r(0x1270)<<8);local bank=r(0x1271);steps=steps+1;assert(steps<1000,'VM budget')
 local suffix=string.format('action=%s metadata=%02X RNG=%s SP=%04X VMSTACK=%s DATA=%02X context=%s',raw(0x1373,4),r(0x13d0),raw(0x1210,2),s['cpu.sp'],raw(0x1658,2),r(0x1648),raw(0x1ff00,16))
 if pc==0x8459 and bank==0x1d then
  log('FALLBACK '..idx..' '..suffix)
  local f=assert(io.open(dst..mode..'_'..idx..'_action_ram.bin','wb'));local t={}for a=0x1300,0x13ff do t[#t+1]=string.char(r(a))end;f:write(table.concat(t));f:close()
 end
 if pc==0x864c and bank==0x1d then log('RESULT '..idx..' '..suffix);phase='next'end
end),emu.callbackType.exec,0x00dda2,0x00dda2,emu.cpuType.snes,emu.memType.snesMemory)
