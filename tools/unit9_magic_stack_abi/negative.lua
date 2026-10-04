-- Isolated negative guard fixture. One declared setup byte, never gameplay.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local phase='restore';local entry=nil;local before=nil;local frames=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw()local t={}for a=0,0x1ffff do t[a+1]=r(a)end return t end
local function log(s)local f=assert(io.open(c.output..'/abi.tsv','a'));f:write(s..'\n');f:flush();f:close()end
local function finish(tag,diffs)
 if phase=='done'then return end;phase='done';diffs=diffs or{}
 log('END\t'..tag)
 local f=assert(io.open(c.output..'/result.json','w'));f:write(string.format('{"result":"%s","case":"%s","frames":%d,"changed_addresses":[%s]}\n',tag,c.name,frames,table.concat(diffs,',')));f:close();emu.stop()
end
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 entry=emu.getState();assert(entry['cpu.k']==0x21 and entry['cpu.pc']==0xe100)
 local old=r(c.address);emu.write(c.address,c.value,emu.memType.snesWorkRam)
 log(string.format('EXPLICIT_NEGATIVE_SETUP\t%s\taddress=%05X\tbefore=%02X\tafter=%02X',c.name,c.address,old,c.value))
 before=raw();phase='run'
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end
 local s=emu.getState();for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if s['cpu.'..k]~=entry['cpu.'..k]then finish('FAIL_CPU_'..k);return end end
 local diffs={};for a=0,0x1ffff do if before[a+1]~=r(a)then diffs[#diffs+1]=a;if a>entry['cpu.sp'] or a<entry['cpu.sp']-6 then finish('FAIL_NONSTACK_WRITE',diffs);return end end end
 log(string.format('DELEGATE\tpc=21:E800\tsp=%04X\tP_A16_X_Y_DP_DB_SP_identical=true\tlive_stack_identical=true\tother_wram_identical=true',s['cpu.sp']))
 finish('ISOLATED_GUARD_DELEGATION',diffs)
end,emu.callbackType.exec,0x21e800,0x21e800,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()if phase=='run'then finish('FAIL_SCENE_CAPTURE')end end,emu.callbackType.exec,0x21ea00,0x21ea00,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if phase=='run'then frames=frames+1;if frames>=2 then finish('FAIL_FRAME_TIMEOUT')end end end,emu.eventType.endFrame)
