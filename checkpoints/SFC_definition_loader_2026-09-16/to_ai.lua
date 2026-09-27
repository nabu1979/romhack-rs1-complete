local root='/workspace/scratch/6feb9947d653/'
local d=root..'analysis/work/sfc_definition_loader/'
local out=assert(io.open(d..'to_ai.tsv','w'));local ready=false;local frames=0;local loads=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for j=a,a+n-1 do t[#t+1]=string.format('%02X',r(j))end return table.concat(t)end
local function log(tag)
 out:write(string.format('%s frame=%d vm=%02X:%04X id=%02X HP=%d/%d actorMana=%s workMana=%s mask=%s actions=%s count=%d stat=%d context=%s\n',tag,frames,r(0x1271),rw(0x126f),r(0x130c),rw(0x1700e),rw(0x17010),raw(0x17026,10),raw(0x1328,10),raw(0x133c,10),raw(0x1355,16),r(0x1367),r(0x1324),raw(0x1ff00,16)));out:flush()
end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then log('ERROR '..tostring(res));ready=false;emu.stop()else return res end
end end
local cb;cb=emu.addMemoryCallback(guard(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(d..'loaded.mss','rb'));assert(emu.loadSavestate(f:read('*a')));f:close();ready=true;log('RESTORE ROM-LOADED ACTOR')
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()if ready then loads=loads+1;log('UNEXPECTED RELOAD')end end),emu.callbackType.exec,0x219000,0x219000,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if not ready or r(0x1271)~=0x1d then return end;local pc=rw(0x126f)
 if pc==0x8451 then
  log('AI INPUT');assert(r(0x130c)==0xf5 and r(0x1324)==80,'identity/stat')
  assert(raw(0x1328,10)=='00280028002800280028','current mana')
  assert(raw(0x133c,10)=='00B10055004100000048','learned')
  assert(raw(0x1355,16)=='6409FFFFFFFFFFFFFFFFFFFFFFFFFFFF' and r(0x1367)==1,'action slots')
 end
 if pc==0x864c then
  assert(loads==0,'definition read outside initialization');log('SUCCESS SELECTED '..raw(0x1373,2))
  local f=assert(io.open(d..'selected.mss','wb'));f:write(emu.createSavestate());f:close()
  local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end;f=assert(io.open(d..'selected_ram.bin','wb'));f:write(table.concat(t));f:close()
  ready=false;out:close();emu.stop()
 end
end),emu.callbackType.exec,0xdda2,0xdda2,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if ready then emu.setInput({a=frames%60<2},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(guard(function()if ready then frames=frames+1;assert(frames<600,'frame budget')end end),emu.eventType.endFrame)
