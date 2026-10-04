-- One read-only direction0 display observation from the accepted wake boundary.
local cfg=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local phase='restore';local frame=0;local lines={};local hits={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState()
 lines[#lines+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tgeometry1280=%s\tposition1293=%s\twindow1600=%s\tactors1100=%s\tfield15E0=%s\tselected=%02X\tdir=%02X\tlocaldir=%02X\tB8B9=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x1280,15),raw(0x1293,2),raw(0x1600,32),raw(0x1100,0x9e),raw(0x15e0,32),r(0x15f9),r(0x15fa),r(0x128a),r(0x10f9))
end
local function snap(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()
 log('SNAP_'..n)
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
later(function()local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';snap('restored')end)
for addr,name in pairs({[0x00c666]='OP13',[0x00c58b]='OP30',[0x00a498]='WINDOW_START',[0x009aaa]='EXPLICIT',[0x009af1]='GEOMETRY',[0x009b63]='TAIL',[0x009c51]='GEOMETRY_END',[0x008006]='DRAW_VM',[0x0099cd]='TAIL_DRAW',[0x00a0a5]='DISPATCH'})do
 emu.addMemoryCallback(function()if phase~='run'then return end;hits[name]=(hits[name]or 0)+1;if hits[name]<=8 then log(name)end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()if phase=='run'then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if frame==30 or frame==90 or frame==180 then local f=frame;later(function()snap('display_'..f)end)end
 if frame>=180 then phase='pending';later(function()phase='saving';log('END');local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(lines));f:close();f=assert(io.open(cfg.output..'/result.json','w'));f:write(string.format('{"result":"HELD_WAKE_DISPLAY","frames":%d,"dir":%d,"localdir":%d,"stage":%d,"op13":%d,"op30":%d,"explicit":%d}\n',frame,r(0x15fa),r(0x128a),r(0x10f9)>>4,hits.OP13 or 0,hits.OP30 or 0,hits.EXPLICIT or 0));f:close();phase='done';emu.stop()end)end
end,emu.eventType.endFrame)
