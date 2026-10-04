-- Read-only native Y/B graphics reload probe. No setup/actor/VRAM writes.
local cfg=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local phase='restore';local frame=0;local lines={};local hits={};local pending={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState();lines[#lines+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tmap=%s\tstack=%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x15e0,2),raw(s['cpu.sp']+1,10))
end
local function snap(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close();log('SNAP_'..n)
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
later(function()local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';snap('restored')end)
for addr,name in pairs({[0x01bd29]='MAP_GFX_CALL',[0x01c164]='FIELD_RESTORE',[0x01c170]='RESTORE_GFX_CALL',[0x01d18e]='GROUP_GFX_LOAD',[0x01d1c1]='MVN_GROUP',[0x01d169]='VRAM_TRANSFER',[0x01d18d]='VRAM_TRANSFER_RETURN',[0x00a0a5]='EVENT_DISPATCH'})do
 emu.addMemoryCallback(function()if phase~='run'then return end;hits[name]=(hits[name]or 0)+1;if name~='EVENT_DISPATCH' or hits[name]<=4 then if name~='MVN_GROUP' or emu.getState()['cpu.a']==0x1ff then log(name)end end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()if phase~='run'then return end;local t={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false};for _,p in ipairs(cfg.inputs)do if frame>=p[1]and frame<p[2]then t[p[3]]=true end end;emu.setInput(t,0,0)end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if frame==60 or frame==150 then local f=frame;later(function()snap('frame_'..f)end)end
 if frame>=180 then phase='pending';later(function()phase='saving';snap('final');local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(lines));f:close();f=assert(io.open(cfg.output..'/result.json','w'));f:write(string.format('{"frames":%d,"native_group_loads":%d,"native_vram_transfers":%d,"map_gfx_calls":%d,"restore_gfx_calls":%d}\n',frame,hits.GROUP_GFX_LOAD or 0,hits.VRAM_TRANSFER or 0,hits.MAP_GFX_CALL or 0,hits.RESTORE_GFX_CALL or 0));f:close();phase='done';emu.stop()end)end
end,emu.eventType.endFrame)
