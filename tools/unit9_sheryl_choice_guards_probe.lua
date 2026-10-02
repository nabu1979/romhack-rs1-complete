-- Artificial classification boundary controls, paired against the PoC base.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_GUARD_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'));local phase='restore'
local nmi=assert(io.open(cfg.output..'/nmi.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 w(0x129b,cfg.depth);w(0x129c,cfg.source&255);w(0x129d,cfg.source>>8);w(0x129e,cfg.bank)
 w(0x1ff10,cfg.scope);w(0x1ff11,cfg.stage)
 local s=emu.getState();s['cpu.k']=0;s['cpu.pc']=0xa172;s['cpu.a']=0x100+cfg.a;s['cpu.x']=cfg.depth*8;s['cpu.y']=0x20;s['cpu.ps']=0x20;s['cpu.d']=0x1200;s['cpu.dbr']=0;s['cpu.sp']=0x1ef0
 emu.setState(s);phase='run'
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end;local s=emu.getState();local sp=s['cpu.sp']
 nmi:write(string.format('NMI\tsp=%04X\treturn_stack=%02X%02X%02X%02X\n',sp,r(sp+1),r(sp+2),r(sp+3),r(sp+4)));nmi:flush()
end,emu.callbackType.exec,0x008488,0x008488,emu.cpuType.snes,emu.memType.snesMemory)
for _,addr in ipairs({0x00a176,0x00a190})do emu.addMemoryCallback(function()
 if phase~='run'then return end;phase='saving';local s=emu.getState()
 out:write(string.format('BOUNDARY\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\n',s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp']));out:close();nmi:close()
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/final.ram','wb'));f:write(table.concat(t));f:close();phase='done';emu.stop()
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
