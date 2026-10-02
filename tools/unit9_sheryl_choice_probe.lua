-- Bounded native-input connection. No selected-choice, victory, inventory or
-- B8 writes: setup restores a recorded state; inputs use the original engine.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_CHOICE_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore';local frame=0;local choice_frame=nil;local cleared=nil
local choice_count=0;local battles=0;local input_count=0;local entered=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function slot()local d=r(0x129b);local b=0x129c+d*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function log(tag)
 local s=emu.getState();local y=s['cpu.y']&65535
 out:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tdepth=%02X\tslot=%s\tscope=%02X%02X\tchoice=%02X\tcount=%02X\tflag=%02X\tB8B9=%02X\tmode=%02X\tpos=%02X:%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x129b),slot(),r(0x1ff10),r(0x1ff11),r(0x1614+y),r(0x1616+y),r(0x1615+y),r(0x10f9),r(0x1684),r(0x100b),r(0x100c)));out:flush()
end
local function shot(name)local f=assert(io.open(cfg.output..'/'..name..'.png','wb'));f:write(emu.takeScreenshot());f:close()end
local function snapshot(name)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..name..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..name..'.mss','wb'));f:write(emu.createSavestate());f:close()
end
local function finish(result)
 if phase~='run'then return end
 phase='saving'
 log(result);snapshot('final');shot('final');out:close()
 local f=assert(io.open(cfg.output..'/result.json','w'))
 f:write(string.format('{"result":"%s","frames":%d,"choice_count":%d,"battles":%d,"input_count":%d,"scope":"%02X%02X","depth":%d,"flagbyte":%d,"mode":%d}\n',result,frame,choice_count,battles,input_count,r(0x1ff10),r(0x1ff11),r(0x129b),r(0x10f9),r(0x1684)));f:close()
 phase='done';emu.stop()
end
local function request_finish(result)
 if phase~='run'then return end
 phase='pending'
 local cb;cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  phase='run';finish(result)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 phase='run';log('RESTORED');snapshot('restored')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local hooks={[0x21b000]='NPC_WRAPPER',[0x21b200]='RESOLVER',[0x00a01a]='ORIGINAL_RESOLVER',[0x00b427]='CHOICE_BRANCH',[0x21bc00]='JUMP_HELPER',[0x02c001]='BATTLE_CLEANUP',[0x21b096]='SCOPE_CLEARED',[0x028000]='BATTLE_START'}
for addr,name in pairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end
 log(name)
 if name=='CHOICE_BRANCH'then choice_count=choice_count+1;shot('selection')end
 if name=='SCOPE_CLEARED' then cleared=frame end
 if name=='BATTLE_START' then battles=battles+1;finish('ACCEPT_BATTLE_START')end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()
 if phase~='run'then return end
 if slot():sub(1,5)=='22:BA' and not entered then entered=true;cleared=nil;log('CHOICE_ROOT')end
 if slot()=='22:B012-B015'then log('ACCEPT_TARGET')end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run' or not entered or choice_frame then return end
 local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))~=2 then return end
 choice_frame=frame;log('CHOICE_WAIT');snapshot('choice_wait');shot('choice_wait')
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
 if cfg.mode=='prepare'then inp.a=frame%30<2
 elseif choice_frame then
  local t=frame-choice_frame
  inp.down=(cfg.mode=='decline' or cfg.mode=='down_up') and t>=8 and t<10
  inp.up=cfg.mode=='down_up' and t>=14 and t<16
  inp.a=cfg.mode~='idle' and t>=22 and t<24
 else
  inp.down=frame<4
  inp.a=frame>=15 and frame%30<2
 end
 input_count=input_count+1
 if inp.a or inp.down or inp.up then log('INPUT_'..(inp.a and 'A' or inp.down and 'DOWN' or 'UP'))end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if cfg.mode=='prepare' and cleared and frame-cleared>=30 then request_finish('FIELD_READY')
 elseif entered and cleared and frame-cleared>=30 then request_finish('DECLINE_FIELD_RETURN')
 elseif cfg.mode=='idle' and choice_frame and frame-choice_frame>=90 then request_finish('IDLE_WAIT')
 elseif frame>=900 then request_finish('TIMEOUT')end
end,emu.eventType.endFrame)
