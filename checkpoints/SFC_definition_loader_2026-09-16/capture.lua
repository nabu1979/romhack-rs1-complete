local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sfc_definition_loader/'
local out=assert(io.open(dst..'capture.tsv','w'))
local phase='next';local frames=0;local seed_x;local seed_y
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=a,a+n-1 do t[#t+1]=string.format('%02X',r(i))end return table.concat(t)end
local function log(tag)
 local s=emu.getState();out:write(string.format('%s frame=%d cpu=%02X:%04X A=%04X X=%04X Y=%04X D=%04X DB=%02X P=%02X SP=%04X context=%s command=%s slot=%s vm=%s\n',tag,frames,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.d'],s['cpu.dbr'],s['cpu.ps'],s['cpu.sp'],raw(0x1ff00,16),raw(0x15f0,2),raw(0x129c,8),raw(0x126f,3)));out:flush()
end
local function save(name)local f=assert(io.open(dst..name..'.mss','wb'));f:write(emu.createSavestate());f:close()end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then log('ERROR '..tostring(res));phase='failed';emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase~='next'then return end
 local f=assert(io.open(root..'restored/analysis/work/sfc_normal_call_fixture/before_redirect.mss','rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local s=emu.getState();s['cpu.k']=0;s['cpu.pc']=0xa01a;s['cpu.x']=0x0800;emu.setState(s)
 w(0x121f,0);w(0x1220,0x10);phase='run';log('ARTIFICIAL RESOLVER INPUT')
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,pc in ipairs({0x00a184,0x018005,0x208400,0x218400,0x028000,0x09f0ce,0x09f15d,0x09f1ec,0x09f3b4})do
 emu.addMemoryCallback(guard(function()
  if phase~='run'then return end;log('ENTRY');local q=emu.getState();out:write(string.format('LOADER XDATA=%s YDATA=%s\n',raw(q['cpu.x'],8),raw(0x10000+q['cpu.y'],16)));out:flush()
  if pc==0x218400 then seed_x=r(0x1210);seed_y=r(0x1211)&15;log(string.format('SEED INPUT %02X:%02X',seed_x,seed_y))end
  if pc==0x028000 then assert(r(0x1ff08)==seed_x and r(0x1ff09)==seed_y,'seed mismatch');assert(r(0x1210)==seed_x and r(0x1211)==seed_y,'global RNG changed at seeding')end
  if pc==0x09f3b4 then save('loader_entry');log('SUCCESS LOADER ENTRY');phase='done';out:close();emu.stop();return end
  if pc==0x00a184 then save('field_bridge_entry')end
  if pc==0x208400 then save('battle_bridge_entry')end
 end),emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(guard(function()
 if phase=='run' and r(0x126f)==0xe2 and r(0x1270)==0x80 and r(0x1271)==0x1d then
  assert(r(0x1ff02)==0 and r(0x1ff04)==0xa5 and r(0x1ff05)==1 and r(0x1ff06)==9,'context mismatch')
  save('after_startup');log('SUCCESS START RETURN BEFORE AI');phase='done';out:close();emu.stop()
 end
end),emu.callbackType.exec,0x00dda2,0x00dda2,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if phase=='run'then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(guard(function()if phase=='run'then frames=frames+1;assert(frames<220,'frame budget')end end),emu.eventType.endFrame)
