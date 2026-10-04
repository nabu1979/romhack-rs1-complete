-- Read-only native idle observation from the saved NPC_RETURN boundary.
local cfg=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local phase='restore';local frame=0;local lines={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState();lines[#lines+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tactor12=%02X%02X\tstate12=%02X\trequest=%02X%02X\tflags=%02X%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],r(0x114b),r(0x114c),r(0x1450),r(0x180a),r(0x180b),r(0x18f6),r(0x18f7))
end
local function snap(n)local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(raw(0,0x20000));f:close()end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
later(function()local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();snap('restored');phase='run';log('RESTORED')end)
for _,a in ipairs({0x114b,0x114c,0x1450})do emu.addMemoryCallback(function(ad,v)if phase=='run'then log(string.format('WRITE_%06X_%02X',ad,v))end end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesWorkRam)end
emu.addEventCallback(function()if phase=='run'then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase~='run'then return end;frame=frame+1;if frame>=cfg.frames then phase='pending';later(function()phase='saving';log('END');snap('final');local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(lines));f:close();phase='done';emu.stop()end)end end,emu.eventType.endFrame)
