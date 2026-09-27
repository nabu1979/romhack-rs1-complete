-- Local native routine probes only: no player save is loaded or overwritten.
local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sfc_context_memory/'
local f=assert(io.open(dst..'mode.txt','r'));local mode=f:read('*l');f:close()
local out=assert(io.open(dst..mode..'.tsv','w'))
f=assert(io.open(root..'analysis/work/sfc_action_compare/ai_entry.mss','rb'));local seed=f:read('*a');f:close()
local phase='init'
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for p=a,a+n-1 do t[#t+1]=string.format('%02X',r(p))end return table.concat(t)end
local function pattern(v)for i=0,15 do w(0x1ff00+i,v+i)end;w(0x1feff,0x69);w(0x1ff10,0x96)end
local function log(tag)
 local s=emu.getState();out:write(string.format('%s phase=%s cpu=%02X:%04X A=%04X P=%02X SP=%04X D=%04X DB=%02X context=%s neighbors=%02X:%02X\n',tag,phase,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.ps'],s['cpu.sp'],s['cpu.d'],s['cpu.dbr'],raw(0x1ff00,16),r(0x1feff),r(0x1ff10)));out:flush()
end
local function enter(pc,db)
 emu.write(0x4200,0,emu.memType.snesMemory)
 emu.setState({['cpu.k']=pc>>16,['cpu.pc']=pc&65535,['cpu.a']=0,['cpu.ps']=0x24,['cpu.d']=0x1200,['cpu.dbr']=db or 0,['cpu.sp']=0x1f00})
end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then out:write('ERROR '..tostring(res)..'\n');out:flush();phase='failed';emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase=='init'then
  assert(emu.loadSavestate(seed));pattern(0xa0);phase='save';enter(0x8652);log('ENTER');return
 elseif phase=='next_load'then
  pattern(0xb0);phase='load';enter(0x8797);log('ENTER');return
 elseif phase=='next_invalid'then
  pattern(0xc0);emu.write(0x7009fc,0x5a,emu.memType.snesMemory);emu.write(0x7009fd,0xa5,emu.memType.snesMemory)
  phase='invalid';enter(0x8797);log('ENTER');return
 elseif phase=='next_reset'then
  assert(emu.loadSavestate(seed));pattern(0xd0);phase='reset';enter(0x818a);log('ENTER');return
 elseif phase=='next_cleanup'then
  assert(emu.loadSavestate(seed));pattern(0xe0);phase='cleanup';enter(0x02c001,0x7f);log('ENTER');return
 end
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,endpoint in ipairs({0x8701,0x8859,0x885f,0x81cb,0x02c023})do
emu.addMemoryCallback(guard(function()
 local s=emu.getState();local pc=(s['cpu.k']<<16)|s['cpu.pc']
 if phase=='save'and pc==0x8701 then
  log('RESULT');assert(emu.read(0x7009fe,emu.memType.snesMemory)==0xcd,'save signature')
  local q=assert(io.open(dst..mode..'_save.srm','wb'));local t={}for a=0,8191 do t[#t+1]=string.char(emu.read(0x700000+a,emu.memType.snesMemory))end;q:write(table.concat(t));q:close();phase='next_load'
 elseif phase=='load'and pc==0x8859 then log('RESULT');assert((s['cpu.a']&255)==255,'load result');phase='next_invalid'
 elseif phase=='invalid'and pc==0x885f then log('RESULT');assert((s['cpu.a']&255)==1,'checksum rejection');phase='next_reset'
 elseif phase=='reset'and pc==0x81cb then log('RESULT');phase='next_cleanup'
 elseif phase=='cleanup'and pc==0x02c023 then log('RESULT');out:write('SUCCESS 5 ROUTINES\n');out:close();phase='done';emu.stop()
 end
end),emu.callbackType.exec,endpoint,endpoint,emu.cpuType.snes,emu.memType.snesMemory)
end
