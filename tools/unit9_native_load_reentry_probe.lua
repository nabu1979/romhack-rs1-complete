-- Read-only setup: continue the field state obtained by actual native LOAD.
-- A new Sheryl conversation is allowed; distinguish it from old continuation.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_NATIVE_LOAD_JOB')))
local phase='restore';local frame=0;local wait=nil;local ended=nil
local wrappers=0;local awards=0;local stores=0;local battles=0;local branches=0
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function slot()local b=0x129c+r(0x129b)*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function log(tag)
 local s=emu.getState();local y=s['cpu.y']&65535
 out:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tslot=%s\tscope=%02X%02X\tchoice=%02X\tcount=%02X\tB8B9=%02X\tdepth=%02X\tmode=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],slot(),r(0x1ff10),r(0x1ff11),r(0x1614+y),r(0x1616+y),r(0x10f9),r(0x129b),r(0x1684)));out:flush()
end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
end
local function later(fn)
 local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 assert(r(0x10f9)==cfg.stage*16+13 and r(0x1ff10)==0 and r(0x1ff11)==0)
 phase='run';log('RESTORED');snapshot('setup')
end)
for a,n in pairs({[0x21c500]='NEW_WRAPPER',[0x21c200]='AWARD_ENTRY',[0x21bd04]='AWARD_RETURN',[cfg.storage]='STORE_ENTRY',[0x028000]='BATTLE_ENTRY',[0x00b427]='CHOICE_BRANCH',[0x01c0da]='NPC_RETURN'})do
 emu.addMemoryCallback(function()
 if phase~='run'then return end;log(n)
 if n=='NEW_WRAPPER'then wrappers=wrappers+1 end
 if n=='AWARD_ENTRY'then awards=awards+1 end
 if n=='STORE_ENTRY'then stores=stores+1 end
 if n=='BATTLE_ENTRY'then battles=battles+1 end
 if n=='CHOICE_BRANCH'then branches=branches+1 end
 if n=='NPC_RETURN'and wrappers>0 then ended=frame end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local rootseen={}
emu.addMemoryCallback(function()
 if phase~='run'then return end;local sl=slot()
 local root=sl:sub(1,5)
 if (root=='22:BA'or root=='22:BC')and not rootseen[root]then rootseen[root]=true;log('NEW_ROOT_'..root);snapshot('new_root')end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or wait or cfg.stage~=0 then return end
 local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))~=2 then return end
 assert(wrappers>0 and rootseen['22:BA']);wait=frame;log('NEW_CHOICE_WAIT');snapshot('choice_wait')
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not ended then
  if wait then local t=frame-wait;inp.down=t>=8 and t<10;inp.a=t>=22 and t<24
  else inp.a=frame>=15 and frame%30<2 end
 end
 if inp.a or inp.down then log(inp.a and 'INPUT_A'or'INPUT_DOWN')end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if ended and frame-ended>=30 or frame>=400 then
 phase='pending';later(function()
  phase='saving';log(ended and 'FRESH_CONVERSATION_END'or'TIMEOUT');snapshot('final')
  local f=assert(io.open(cfg.output..'/final.png','wb'));f:write(emu.takeScreenshot());f:close()
  out:close();f=assert(io.open(cfg.output..'/result.json','w'))
  f:write(string.format('{"result":"%s","frames":%d,"wrappers":%d,"awards":%d,"stores":%d,"battles":%d,"branches":%d,"flagbyte":%d,"scope":"%02X%02X","depth":%d,"mode":%d}\n',ended and 'FRESH_CONVERSATION_END'or'TIMEOUT',frame,wrappers,awards,stores,battles,branches,r(0x10f9),r(0x1ff10),r(0x1ff11),r(0x129b),r(0x1684)));f:close();emu.stop()
 end)end
end,emu.eventType.endFrame)
