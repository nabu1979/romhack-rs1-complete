local root='/workspace/scratch/6feb9947d653/'
local d=root..'analysis/work/sfc_definition_loader/'
local out=assert(io.open(d..'combined.tsv','w'));local phase='restore';local frames=0;local forced=0;local load_calls=0
local reads={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for j=a,a+n-1 do t[#t+1]=string.format('%02X',r(j))end return table.concat(t)end
local function log(s)out:write(s..' frame='..frames..' context='..raw(0x1ff00,16)..'\n');out:flush()end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then log('ERROR '..tostring(res));phase='failed';emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase~='restore'then return end
 local f=assert(io.open(root..'restored/analysis/work/sfc_normal_call_fixture/before_redirect.mss','rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local s=emu.getState();s['cpu.k']=0;s['cpu.pc']=0xa01a;s['cpu.x']=0x800;emu.setState(s)
 w(0x121f,0);w(0x1220,0x10);phase='run';log('ARTIFICIAL EVENT 0800 ENTRY')
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if phase~='run'then return end
 local s=emu.getState();local base=rw(s['cpu.d']+5)
 assert(base==0x7000 and forced==0,'unexpected actor fixture');assert(r(0x1ff04)==0xa5,'no active added battle')
 log(string.format('FIXTURE ID actor=%04X %02X -> F5',base,r(0x10000+base+10)))
 w(0x10000+base+10,0xf5);forced=forced+1
end),emu.callbackType.exec,0x09f3b4,0x09f3b4,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()if phase=='run'then load_calls=load_calls+1;log('NATIVE DEFINITION LOADER')end end),emu.callbackType.exec,0x219000,0x219000,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function(a,v)
 if phase~='run'then return end;reads[a]=v;log(string.format('ROM READ %06X %02X',a,v))
end),emu.callbackType.read,0x110100,0x11010e,emu.cpuType.snes,emu.memType.snesPrgRom)
emu.addMemoryCallback(guard(function()
 if phase~='run'or r(0x1271)~=0x1d then return end
 local pc=rw(0x126f)
 if pc==0x80e2 then log('STARTUP RETURN HP='..rw(0x1700e))end
 if pc==0x8451 then
  log('AI INPUT id='..raw(0x130c,1)..' stat='..r(0x1324)..' rank='..r(0x13b1)..' mana='..raw(0x1328,10)..' mask='..raw(0x133c,10)..' actions='..raw(0x1355,16))
  assert(r(0x130c)==0xf5 and r(0x1324)==80,'actor identity/stat')
  assert(raw(0x1328,10)=='00280028002800280028','mana')
  assert(raw(0x133c,10)=='00B10055004100000048','learned')
  assert(raw(0x1355,16)=='6409FFFFFFFFFFFFFFFFFFFFFFFFFFFF'and r(0x1367)==1,'actions')
 end
 if pc==0x864c then
  assert(forced==1 and load_calls==1,'loader count');local n=0;for _ in pairs(reads)do n=n+1 end;assert(n==15,'definition bytes not all read')
  log('SUCCESS COMBINED action='..raw(0x1373,2)..' HP='..rw(0x1700e)..'/'..rw(0x17010))
  local f=assert(io.open(d..'combined_selected.mss','wb'));f:write(emu.createSavestate());f:close()
  local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end;f=assert(io.open(d..'combined_ram.bin','wb'));f:write(table.concat(t));f:close()
  phase='done';out:close();emu.stop()
 end
end),emu.callbackType.exec,0xdda2,0xdda2,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if phase=='run'then emu.setInput({a=frames>142 and frames%60<2},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(guard(function()if phase=='run'then frames=frames+1;assert(frames<500,'frame budget')end end),emu.eventType.endFrame)
