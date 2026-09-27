local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sfc_wsc_ai/'
local cases=dofile(dst..'cases.lua')
local f=assert(io.open(root..'analysis/work/sfc_action_compare/ai_entry.mss','rb'));local seed=f:read('*a');f:close()
local out=assert(io.open(dst..'replay.tsv','w'))
local phase='next';local idx=0;local c;local calls=0;local steps=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function log(s)out:write(s..'\n');out:flush()end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then phase='failed';log('ERROR case='..idx..' '..tostring(res));emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase~='next'then return end;idx=idx+1
 if idx>#cases then log('SUCCESS '..#cases..' CASES');phase='done';out:close();emu.stop();return end
 assert(emu.loadSavestate(seed));c=cases[idx];calls=0;steps=0
 local context={1,0,0,9,0xa5,1,9,0,c.x,c.y,0,0,0,0,0,0}
 for i,v in ipairs(context)do w(0x1feff+i,v)end
 w(0x130c,0xf5);w(0x13b1,c.rank);w(0x1324,c.stat)
 for i,v in ipairs(c.mana)do w(0x1327+i,v)end
 for i,v in ipairs({0,0xb1,0,0x55,0,0x41,0,0,0,0x48})do w(0x133b+i,v)end
 for i=0x1355,0x1364 do w(i,0xff)end;w(0x1355,0x64);w(0x1356,9);w(0x1367,1)
 w(0x1210,0x37);w(0x1211,5);w(0x1feff,0x69);w(0x1ff10,0x96);phase='run'
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local sym=dofile(dst..'symbols.lua')
emu.addMemoryCallback(guard(function()
 if phase~='run'then return end;calls=calls+1
 local z=assert(c.expected.rng_calls[calls],'extra RNG draw');local actual={r(0x1ff0f),emu.getState()['cpu.a']&255,r(0x1ff08),r(0x1ff09)}
 for k=1,4 do assert(actual[k]==z[k],'RNG draw '..calls..' component '..k..' got '..actual[k]..' expected '..z[k])end
end),emu.callbackType.exec,sym.rng_return,sym.rng_return,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if phase~='run'then return end;steps=steps+1;assert(steps<100,'VM budget')
 if r(0x126f)==0x4c and r(0x1270)==0x86 and r(0x1271)==0x1d then
  local z=c.expected
  assert(r(0x1373)==z.action[1] and r(0x1374)==z.action[2],'action mismatch')
  assert(r(0x1ff08)==z.rng_end[1] and r(0x1ff09)==z.rng_end[2],'RNG end')
  assert(calls==#z.rng_calls,'draw count')
  assert(r(0x1210)==0x37 and r(0x1211)==5,'original RNG changed')
  assert(r(0x1feff)==0x69 and r(0x1ff10)==0x96,'neighbor changed')
  assert(r(0x1ff04)==0xa5 and r(0x1ff05)==1,'active identity changed')
  log(string.format('PASS %d %s action=%02X:%02X rng=%02X:%02X calls=%d global=37:05',idx,c.label,r(0x1373),r(0x1374),r(0x1ff08),r(0x1ff09),calls));phase='next'
 end
end),emu.callbackType.exec,0xdda2,0xdda2,emu.cpuType.snes,emu.memType.snesMemory)
