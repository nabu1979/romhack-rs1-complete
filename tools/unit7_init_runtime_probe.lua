-- Unit 7 bounded original initialization fixture for event flag B8 byte $10F9.
local cfg=dofile(assert(os.getenv('RS1_UNIT7_INIT_JOB')))
local out=assert(io.open(cfg.output..'/result.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function busw(a,v)emu.write(a,v&255,emu.memType.snesMemory)end
local init
init=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(init,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 w(0x10f9,0xAD)
 busw(0x004200,0);busw(0x00420b,0);busw(0x00420c,0)
 local s=emu.getState();s['cpu.k']=0;s['cpu.pc']=0x818a;s['cpu.a']=0;s['cpu.x']=0;s['cpu.y']=0;s['cpu.ps']=4;s['cpu.d']=0;s['cpu.dbr']=0;s['cpu.sp']=0x1eff
 w(0x1f00,0xfe);w(0x1f01,0x8f)
 out:write(string.format('ENTRY\tflagbyte=%02X\n',r(0x10f9)));out:flush();emu.setState(s)
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 local s=emu.getState();out:write(string.format('RETURN\tpc=%02X:%04X\tflagbyte=%02X\tsp=%04X\n',s['cpu.k'],s['cpu.pc'],r(0x10f9),s['cpu.sp']));out:close();emu.stop()
end,emu.callbackType.exec,0x008fff,0x008fff,emu.cpuType.snes,emu.memType.snesMemory)
