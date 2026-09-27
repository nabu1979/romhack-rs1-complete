local root='/workspace/scratch/6feb9947d653/'
local d=root..'analysis/work/sfc_definition_loader/'
local f=assert(io.open(d..'mode.txt'));local mode=f:read('*l');f:close()
f=assert(io.open(d..'loader_entry.mss','rb'));local seed=f:read('*a');f:close()
local out=assert(io.open(d..mode..'.tsv','w'));local phase='next';local idx=0
local cases={{name='valid',id=0xf5},{name='original_enemy',id=0x6d},{name='ordinary_F5',id=0xf5,patch={{4,0}}},{name='wrong_definition',id=0xf5,patch={{5,2}}},{name='wrong_selector',id=0xf5,patch={{6,8}}},{name='pending',id=0xf5,patch={{2,0xc7}}},{name='bridge_live',id=0xf5,patch={{7,1}}},{name='request_selector',id=0xf5,patch={{3,8}}}}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for j=a,a+n-1 do t[#t+1]=string.format('%02X',r(j))end return table.concat(t)end
local function log(s)out:write(s..'\n');out:flush()end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then phase='failed';log('ERROR '..tostring(res));emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase~='next'then return end;idx=idx+1
 if idx>#cases then phase='done';log('SUCCESS '..#cases..' CASES');out:close();emu.stop();return end
 assert(emu.loadSavestate(seed));local c=cases[idx];w(0x1700a,c.id)
 for _,p in ipairs(c.patch or {})do w(0x1ff00+p[1],p[2])end
 log('CASE '..idx..' '..c.name);phase='run'
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if phase~='run'then return end
 local s=emu.getState();log(string.format('RESULT %d A=%04X X=%04X Y=%04X D=%04X DB=%02X P=%02X SP=%04X context=%s actor=%s',idx,s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.d'],s['cpu.dbr'],s['cpu.ps'],s['cpu.sp'],raw(0x1ff00,16),raw(0x17000,128)))
 local f=assert(io.open(d..mode..'_'..idx..'_actor.bin','wb'));local t={}for a=0x17000,0x170ff do t[#t+1]=string.char(r(a))end;f:write(table.concat(t));f:close()
 if idx==1 and mode=='patched'then f=assert(io.open(d..'loaded.mss','wb'));f:write(emu.createSavestate());f:close()end
 phase='next'
end),emu.callbackType.exec,0x09f3b8,0x09f3b8,emu.cpuType.snes,emu.memType.snesMemory)
