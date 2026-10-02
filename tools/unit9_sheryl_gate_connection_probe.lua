-- Setup changes only possession/progress fixtures. Conversation/selection
-- thereafter uses native controller input; no PC/cursor/choice injection.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_GATE_CONNECTION_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore';local frame=0;local wait=nil;local returned=nil
local gates=0;local battles=0;local choices=0;local inputs=0;local begun=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function slot()local b=0x129c+r(0x129b)*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function log(tag)
 local s=emu.getState();local y=s['cpu.y']&65535
 out:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tdepth=%02X\tslot=%s\tscope=%02X%02X\tchoice=%02X\tcount=%02X\tB8B9=%02X\tmode=%02X\tscratch=%02X%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x129b),slot(),r(0x1ff10),r(0x1ff11),r(0x1614+y),r(0x1616+y),r(0x10f9),r(0x1684),r(s['cpu.d']+0x2a),r(s['cpu.d']+0x2b)));out:flush()
end
local function shot(n)local f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
end
local function finish(result)
 if phase~='run'then return end;phase='saving';log(result);snapshot('final');shot('final');out:close()
 local f=assert(io.open(cfg.output..'/result.json','w'))
 f:write(string.format('{"result":"%s","frames":%d,"gates":%d,"battles":%d,"choices":%d,"inputs":%d,"scope":"%02X%02X","depth":%d,"mode":%d}\n',result,frame,gates,battles,choices,inputs,r(0x1ff10),r(0x1ff11),r(0x129b),r(0x1684)));f:close();phase='done';emu.stop()
end
local function request_finish(result)
 if phase~='run'then return end;phase='pending'
 local cb;cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  phase='run';finish(result)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 assert(r(0x119d)==1,'Fixture requires the recorded one-member party')
 assert(r(0x1ff10)==0 and r(0x1ff11)==0,'Fresh field scope required')
 for i,v in ipairs(cfg.inventory)do w(0x101c+i,v)end
 for i,v in ipairs(cfg.equipment)do w(0x44+i,v)end
 w(0x10f9,cfg.stage*16+13)
 phase='run';log('SETUP');snapshot('setup')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local hooks={[0x21b000]='NPC_WRAPPER',[0x21be00]='GATE_ENTRY',[cfg.gate_return]='GATE_RETURN',[cfg.native_delegate]='NATIVE_DELEGATE',[0x00980c]='NATIVE_DIALOGUE',[0x00a01a]='RESOLVER',[0x01c0da]='NPC_RETURN',[0x00b427]='CHOICE_BRANCH',[0x028000]='BATTLE_START'}
for addr,name in pairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='GATE_ENTRY'then gates=gates+1;snapshot('gate_entry')end
 if name=='GATE_RETURN'then snapshot('gate_return')end
 if name=='NPC_RETURN'then returned=frame end
 if name=='CHOICE_BRANCH'then choices=choices+1;shot('selection')end
 if name=='BATTLE_START'then battles=battles+1;finish('ACCEPT_BATTLE_START')end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()
 if phase~='run'then return end
 if slot():sub(1,5)=='22:BA' and not begun then begun=true;log('CHOICE_ROOT')end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run' or not begun or wait then return end
 local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))~=2 then return end
 wait=frame;log('CHOICE_WAIT');snapshot('choice_wait');shot('choice_wait')
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
 if wait then
  local t=frame-wait
  inp.down=cfg.mode=='decline' and t>=8 and t<10
  inp.a=cfg.mode~='idle' and t>=22 and t<24
 elseif not returned then inp.down=frame<4;inp.a=frame>=15 and frame%30<2 end
 inputs=inputs+1;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if returned and frame-returned>=30 then request_finish(begun and 'DECLINE_FIELD_RETURN' or 'ORIGINAL_FIELD_RETURN')
 elseif cfg.mode=='idle' and wait and frame-wait>=30 then request_finish('CHOICE_WAIT')
 elseif frame>=400 then request_finish('TIMEOUT')end
end,emu.eventType.endFrame)
