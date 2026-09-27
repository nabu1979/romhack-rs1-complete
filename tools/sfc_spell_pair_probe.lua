-- Artificial isolated loader-loop test. Original ROM code is executed.
-- Ten ROM reads are overridden by a callback, without changing the ROM file.
local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sheraha_spell_mapping/'
local out=assert(io.open(dst..'sfc_pair_probe.tsv','w'))
local phase='restore';local case=0;local steps=0;local seed
local data={0xa8,0xb1,0xa8,0x55,0xa8,0x41,0x28,0,0xa8,0x48}
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function w(a,v) emu.write(a,v&255,emu.memType.snesWorkRam) end
local function ww(a,v) w(a,v);w(a+1,v>>8) end
local function bytes(a,n) local t={};for i=a,a+n-1 do t[#t+1]=string.format('%02X',r(i)) end;return table.concat(t,' ') end
local function log(s) out:write(s..'\n');out:flush() end
local function begin()
 case=case+1;assert(emu.loadSavestate(seed));steps=0;data[7]=case==1 and 0x28 or 0xa8
 for _,a in ipairs({0x4200,0x420b,0x420c}) do emu.write(a,0,emu.memType.snesMemory) end
 for a=0x6026,0x6043 do w(a,0) end
 w(0x1801,0xf8);ww(0x1802,0x6000)
 emu.setState({['cpu.k']=9,['cpu.pc']=0xf19c,['cpu.d']=0x1800,['cpu.dbr']=0x7e,
  ['cpu.sp']=0x1eff,['cpu.ps']=0x24,['cpu.a']=0,['cpu.x']=0x9000,['cpu.y']=0x6026,
  ['cpu.emulationMode']=false,['cpu.needNmi']=false,['cpu.nmiFlagCounter']=0,
  ['cpu.irqSource']=0,['cpu.prevIrqSource']=0,['internalRegisters.enableNmi']=false})
 phase='run';log('CASE '..case..' fourth_first='..string.format('%02X',data[7]))
end
emu.addMemoryCallback(function(address,value)
 if phase=='run' then
  local i=address-0x1e9000+1;assert(i>=1 and i<=10,'Unexpected read mapping')
  log(string.format('READ %06X %02X->%02X',address,value,data[i]));return data[i]
 end
end,emu.callbackType.read,0xf1000,0xf1009,emu.cpuType.snes,emu.memType.snesPrgRom)
emu.addMemoryCallback(function()
 local ok,err=pcall(function()
  if phase=='restore' then
   local q=assert(io.open(root..'analysis/work/gray_verified_field_ready/last.mss','rb'));local b=q:read('*a');q:close()
   assert(emu.loadSavestate(b));seed=emu.createSavestate();begin();return
  end
  if phase=='next' then begin();return end
  if phase~='run' then return end
  steps=steps+1;assert(steps<1000,'Instruction budget exceeded')
  local s=emu.getState()
  if s['cpu.k']==9 and s['cpu.pc']==0xf1ca then
   log('RESULT '..case..' power='..bytes(0x6026,10)..' learned='..bytes(0x603a,10)..' steps='..steps)
   local q=assert(io.open(dst..'sfc_pair_case'..case..'.mss','wb'));q:write(emu.createSavestate());q:close()
   if case==1 then phase='next' else phase='done';log('SUCCESS TWO_CASES');out:close();emu.stop() end
  end
 end)
 if not ok then phase='failed';log('HARNESS_ERROR '..tostring(err));emu.stop() end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
