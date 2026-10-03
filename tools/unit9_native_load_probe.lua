-- Native reset -> title LOAD -> file/yes -> resumed field. Setup restores
-- an identified active state and installs a native-SAVE-generated SRAM once.
-- No CPU, VM cursor, selected choice, progress, inventory or result write
-- occurs after setup. The console reset uses the documented emu.reset API.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_NATIVE_LOAD_JOB')))
local phase='restore';local frame=0;local loads=0;local completed=nil
local inputs=0;local resets=0;local awards=0;local stores=0;local newroots=0
local records={};local legacy_records={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState()
 records[#records+1]=string.format('%d\t%s\tpc=%02X:%04X\tvm=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tscope=%s\tcontext=%s\tlegacy=%02X\tB8B9=%02X\tdepth=%02X\tmode=%02X\tpos=%s\tmap=%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],r(0x1271),r(0x126f)|(r(0x1270)<<8),s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x1ff10,2),raw(0x1ff00,16),r(0x1ff41),r(0x10f9),r(0x129b),r(0x1684),raw(0x100b,2),raw(0x15e0,2))
end
local function shot(n)local f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()end
local function dump(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 t={}for a=0,0x1fff do t[#t+1]=string.char(emu.read(0x700000+a,emu.memType.snesMemory))end
 f=assert(io.open(cfg.output..'/'..n..'.sram','wb'));f:write(table.concat(t));f:close()
end
local function later(fn)
 local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function finish(result)
 phase='saving';log(result);dump('final');shot('final')
 local trace=assert(io.open(cfg.output..'/trace.tsv','w'));trace:write(table.concat(records));trace:close()
 local accesses=assert(io.open(cfg.output..'/legacy.tsv','w'));accesses:write(table.concat(legacy_records));accesses:close()
 local f=assert(io.open(cfg.output..'/result.json','w'))
 f:write(string.format('{"result":"%s","frames":%d,"loads":%d,"inputs":%d,"reset_clear_entries":%d,"awards":%d,"stores":%d,"newroots":%d,"scope":"%s","flagbyte":%d,"depth":%d,"mode":%d}\n',result,frame,loads,inputs,resets,awards,stores,newroots,raw(0x1ff10,2),r(0x10f9),r(0x129b),r(0x1684)));f:close();phase='done';emu.stop()
end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 f=assert(io.open(cfg.sram,'rb'));local b=f:read('*a');f:close();assert(#b==0x2000)
 for a=0,0x1fff do emu.write(0x700000+a,b:byte(a+1),emu.memType.snesMemory)end
 phase='run';log('RESTORED');dump('before_reset')
end)
for a,n in pairs({[0x00818a]='RESET_CLEAR_ENTRY',[0x0081ca]='RESET_CLEAR_EXIT',[0x008797]='NATIVE_LOAD_ENTRY',[0x208604]='PATCH_LOAD_CLEARED',[0x00879c]='ORIGINAL_LOAD_BODY',[0x21c200]='AWARD_ENTRY',[cfg.storage]='STORE_ENTRY',[0x028000]='BATTLE_ENTRY',[0x21c500]='SHERYL_WRAPPER'})do
 emu.addMemoryCallback(function()
 if phase~='run'then return end;log(n)
 if n=='RESET_CLEAR_ENTRY'then resets=resets+1 end
 if n=='RESET_CLEAR_EXIT'then dump('reset_exit_'..resets)end
 if n=='AWARD_ENTRY'then awards=awards+1 end
 if n=='STORE_ENTRY'then stores=stores+1 end
 if n=='SHERYL_WRAPPER'and completed then newroots=newroots+1 end
 if n=='NATIVE_LOAD_ENTRY'then
  loads=loads+1;assert(loads<=4,'Unexpected extra LOAD')
  local index=loads;log('LOAD_'..index..'_ENTRY');dump('load_'..index..'_entry')
  local s=emu.getState();local sp=s['cpu.sp'];local ret=(r(sp+1)|(r(sp+2)<<8))+1
  local cb;cb=emu.addMemoryCallback(function()
   emu.removeMemoryCallback(cb,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
   log('LOAD_'..index..'_RETURN');dump('load_'..index..'_return')
   if index==4 then completed=frame end
  end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
 end
end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
for _,kind in ipairs({emu.callbackType.read,emu.callbackType.write})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'then return end;local s=emu.getState()
  legacy_records[#legacy_records+1]=string.format('%d\t%s\t%05X\t%02X\t%02X:%04X\n',frame,kind==emu.callbackType.read and 'read'or'write',a,v,s['cpu.k'],s['cpu.pc'])
 end,kind,0x1ff20,0x1ff41,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 -- Default title selection is LOAD when a valid slot exists, followed by
 -- slot1 and default Yes. Eight bounded A pulses, cancelled on actual LOAD.
 inp.a=not completed and frame>=60 and frame<482 and frame%60<2
 if inp.a then log('INPUT_A')end
 emu.setInput(inp,0,0);assert(emu.getInput(0,0).a==inp.a);inputs=inputs+1
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if frame==10 then log('CONSOLE_RESET_REQUEST');emu.reset()end
 if frame==300 or frame==360 or frame==400 then shot('screen_'..frame)end
 if completed and frame-completed>=95 then phase='pending';later(function()finish('NATIVE_LOAD_FIELD_RETURN')end)
 elseif frame>=650 then phase='pending';later(function()finish('TIMEOUT')end)end
end,emu.eventType.endFrame)
