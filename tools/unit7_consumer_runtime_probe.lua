-- Unit 7 bounded B8 consumer classifier fixture.
local cfg=dofile(assert(os.getenv('RS1_UNIT7_CONSUMER_JOB')))
local out=assert(io.open(cfg.output..'/result.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local init
init=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(init,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 w(0x10f9,(cfg.stage<<4)|0x0d)
 local s=emu.getState();s['cpu.k']=0x30;s['cpu.pc']=0x8000;s['cpu.ps']=0x34;s['cpu.d']=0;s['cpu.dbr']=0;s['cpu.sp']=0x1ef0;s['cpu.a']=0
 emu.setState(s)
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 local s=emu.getState()
 out:write(string.format('stage=%d\tflagbyte=%02X\tmask=%02X\tpc=%02X:%04X\n',cfg.stage,r(0x10f9),s['cpu.a']&255,s['cpu.k'],s['cpu.pc']))
 out:close();emu.stop()
end,emu.callbackType.exec,cfg.stop,cfg.stop,emu.cpuType.snes,emu.memType.snesMemory)
