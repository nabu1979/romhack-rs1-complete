-- Original equipment menu and native battle initialization; seed bag only once.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_STONES_JOB')))
local phase='restore';local frame=0;local wait=nil;local battle=nil;local inputs=0;local records={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for k=0,n-1 do t[#t+1]=string.format('%02X',r(a+k))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState()
 records[#records+1]=string.format('%d\t%s\tpc=%02X:%04X\tvm=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\thero=%s\tscope=%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],r(0x1271),rw(0x126f),s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x66,6)..'/'..raw(0x16066,6),raw(0x1ff10,2))
end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()
end
local function finish(result)
 phase='saving';log(result);snapshot('final')
 local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(records));f:close()
 f=assert(io.open(cfg.output..'/final.png','wb'));f:write(emu.takeScreenshot());f:close()
 f=assert(io.open(cfg.output..'/result.json','w'))
 f:write(string.format('{"result":"%s","frames":%d,"inputs":%d,"hero":"%s","scope":"%s"}\n',result,frame,inputs,raw(0x66,6)..'/'..raw(0x16066,6),raw(0x1ff10,2)));f:close();phase='done';emu.stop()
end
local function request_finish(result)
 phase='pending';local cb
 cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);finish(result)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 assert(r(0x119d)==1 and raw(0x1ff10,2)=='0000','Prepared field required')
 snapshot('source');if cfg.inventory then for i,v in ipairs(cfg.inventory)do w(0x101c+i,v)end end;phase='run';log('SETUP');snapshot('setup')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end;battle=frame;log('NATIVE_BATTLE_START');snapshot('battle_entry')
end,emu.callbackType.exec,0x028000,0x028000,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run' or cfg.mode~='battle' or wait or battle then return end
 local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))~=2 then return end
 wait=frame;log('CHOICE_WAIT')
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase=='run' then local s=emu.getState();if s['cpu.x']==cfg.item*5-0x280 then log(string.format('CLASS_CHECK_SLOT_%02X',r(0x1614)))end end
end,emu.callbackType.exec,0x00a83b,0x00a83b,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x66,0x67,0x68,0x69,0x6a,0x6b})do emu.addMemoryCallback(function(_,v)if phase=='run'then log(string.format('FIELD_WRITE_%04X_%02X',a,v))end end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesWorkRam)end
for _,a in ipairs({0x16066,0x16067,0x16068,0x16069,0x1606a,0x1606b})do emu.addMemoryCallback(function(_,v)if phase=='run'then log(string.format('ACTOR_WRITE_%05X_%02X',a,v))end end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesWorkRam)end
for a=0xedc80+cfg.item*5,0xedc80+cfg.item*5+4 do emu.addMemoryCallback(function(_,v)if phase=='run'then log(string.format('ITEM_READ_%06X_%02X',a,v))end end,emu.callbackType.read,a,a,emu.cpuType.snes,emu.memType.snesPrgRom)end
local function observe_vm()
 if phase~='run'then return end
 if r(0x1271)==0x1d then
  local pc=rw(0x126f)
  if pc>=0xd54d and pc<0xd626 then log('EQUIPMENT_VM')end
  if pc==0xd724 and cfg.mode=='battle' and battle and frame-battle>=100 then log('COMMAND_WAIT');finish('INITIALIZED_COMMAND_WAIT')end
 end
end
for _,a in ipairs({0x00a0a5,0x00dda2})do emu.addMemoryCallback(observe_vm,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
 for _,v in ipairs(cfg.buttons or {})do if frame>=v[1] and frame<v[2] then inp[v[3]]=true end end
 if cfg.mode=='battle' and not battle then
  if wait then local t=frame-wait;inp.a=t>=22 and t<24
  elseif frame>=220 then inp.a=frame%30<2 end
 end
 inputs=inputs+1;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if cfg.shot and frame==cfg.shot then local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);snapshot('menu_slot')end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
 if cfg.mode=='battle' and battle and frame-battle>=150 then request_finish('INITIALIZED_BATTLE')
 elseif frame>=cfg.frames then request_finish(cfg.mode=='equip' and 'EQUIPMENT_MENU_DONE' or 'TIMEOUT')end
end,emu.eventType.endFrame)

