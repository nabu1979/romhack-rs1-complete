-- Bounded resolver ABI probe. RS1_UNIT6_ABI_JOB names a generated Lua table.
-- One ID fixture is applied at the first NPC conversation entry; then one
-- controlled resolver input is set at 00:A01A. Stop at 00:A01F before any
-- downstream pointer use. No ROM or persistent-memory patch is made.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_ABI_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore';local frame=0;local npc=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&0xff,emu.memType.snesWorkRam)end
local function hex(a,n)local v={}for i=0,n-1 do v[#v+1]=string.format('%02X',r(a+i))end;return table.concat(v)end
local function log(tag)
 local s=emu.getState()
 out:write(string.format('%s\tframe=%d\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tscope=%s\tbackup=%02X\tindex=%s\tstack=%s\n',
 tag,frame,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],hex(0x1ff10,2),r(0x1ff41),hex(s['cpu.d']+0x1f,2),hex(0x1f00,0x100)))
 out:flush()
end
local function finish()
 local f=assert(io.open(cfg.output..'/ram.bin','wb'))
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end;f:write(table.concat(t));f:close()
 log('AFTER_5_BYTES');phase='done';out:close();emu.stop()
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 phase='run';log('RESTORED')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run' or npc then return end
 local s=emu.getState();assert(s['cpu.x']==0xff and s['cpu.d']==0x1800)
 assert(hex(0x1ff10,2)=='0000')
 log('NPC_BEFORE')
 s['cpu.x']=0x0204;emu.setState(s);npc=true
 log('NPC_FIXTURE_X0204')
end,emu.callbackType.exec,0x01c0d6,0x01c0d6,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run' or not npc then return end
 local s=emu.getState();assert(s['cpu.x']==0x0204 and s['cpu.d']==0x1200)
 assert(hex(0x1ff10,2)=='0000')
 log('RESOLVER_BEFORE')
 s['cpu.x']=cfg.id
 if cfg.a then s['cpu.a']=cfg.a end
 if cfg.y then s['cpu.y']=cfg.y end
 if cfg.p then s['cpu.ps']=cfg.p end
 if cfg.d then s['cpu.d']=cfg.d end
 if cfg.db then s['cpu.dbr']=cfg.db end
 emu.setState(s)
 local index=(cfg.id*2)&0xffff
 w(s['cpu.d']+0x1f,index);w(s['cpu.d']+0x20,index>>8)
 log('RESOLVER_FIXTURE')
 phase='resolving'
end,emu.callbackType.exec,0x00a01a,0x00a01a,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase=='resolving' then finish()end
end,emu.callbackType.exec,0x00a01f,0x00a01f,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase=='run' then
  local buttons={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
  if frame<30 then buttons.down=true elseif frame>=45 and frame<75 then buttons.left=true end
  emu.setInput(buttons,0,0)
 end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase=='run' or phase=='resolving' then frame=frame+1;assert(frame<150,'resolver not reached')end
end,emu.eventType.endFrame)
