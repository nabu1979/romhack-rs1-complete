-- Initial possession/progress fixtures only; subsequent conversation uses input.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_REVISIT_JOB')))
local phase='restore';local frame=0;local returned=nil;local wait=nil;local rootframe=nil
local classifications=0;local battles=0;local awards=0;local choices=0;local inputs=0;local roots=0;local rec={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function slot()local b=0x129c+r(0x129b)*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function log(tag)
 local s=emu.getState();local y=s['cpu.y']&65535
 rec[#rec+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tdepth=%02X\tslot=%s\tscope=%02X%02X\tB8B9=%02X\tmode=%02X\tscratch=%02X%02X\tchoice=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x129b),slot(),r(0x1ff10),r(0x1ff11),r(0x10f9),r(0x1684),r(s['cpu.d']+0x2a),r(s['cpu.d']+0x2b),r(0x1614+y))
end
local function shot(n)local f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
end
local function finish(result)
 if phase~='run'then return end;phase='saving';log(result);snapshot('final');shot('final')
 local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(rec));f:close()
 f=assert(io.open(cfg.output..'/result.json','w'))
 f:write(string.format('{"result":"%s","frames":%d,"classifications":%d,"battles":%d,"awards":%d,"choices":%d,"roots":%d,"inputs":%d,"scope":"%02X%02X","depth":%d,"mode":%d}\n',result,frame,classifications,battles,awards,choices,roots,inputs,r(0x1ff10),r(0x1ff11),r(0x129b),r(0x1684)));f:close();phase='done';emu.stop()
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
 assert(r(0x119d)==1 and r(0x1ff10)==0 and r(0x1ff11)==0,'Recorded field required')
 for i,v in ipairs(cfg.inventory)do w(0x101c+i,v)end
 for i,v in ipairs(cfg.equipment)do w(0x44+i,v)end
 w(0x10f9,cfg.stage*16+13);phase='run';log('SETUP');snapshot('setup')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local hooks={[0x21c500]='ROUTE_WRAPPER',[0x21c400]='CLASSIFIER_ENTRY',[cfg.classified]='CLASSIFIER_RETURN',[cfg.native]='NATIVE_DELEGATE',[cfg.accepted]='CHOICE_DELEGATE',[cfg.silent]='SILENT_RETURN',[0x00980c]='NATIVE_DIALOGUE',[0x01c0da]='NPC_RETURN',[0x00b427]='CHOICE_BRANCH',[0x028000]='BATTLE_START',[0x21c200]='AWARD_ENTRY'}
for addr,name in pairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='CLASSIFIER_ENTRY'then classifications=classifications+1;snapshot('classifier_entry')end
 if name=='CLASSIFIER_RETURN'then snapshot('classifier_return')end
 if name=='NPC_RETURN'then returned=frame end
 if name=='CHOICE_BRANCH'then choices=choices+1;shot('selection')end
 if name=='AWARD_ENTRY'then awards=awards+1 end
 if name=='BATTLE_START'then battles=battles+1;finish('ACCEPT_BATTLE_START')end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()
 if phase~='run'then return end
 local cur=slot()
 if cur:sub(1,7)=='22:BC00' and not rootframe then rootframe=frame;roots=roots+1;log('REVISIT_ROOT');snapshot('revisit_root')end
 if cur:sub(1,7)=='22:BC0E' then log('REVISIT_WAIT_COMMAND')end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run' or wait or slot():sub(1,5)~='22:BA'then return end
 local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))~=2 then return end
 wait=frame;log('CHOICE_WAIT');snapshot('choice_wait');shot('choice_wait')
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
 if wait then
  local t=frame-wait;inp.down=cfg.mode=='decline' and t>=8 and t<10
  inp.a=cfg.mode~='idle' and t>=22 and t<24
 elseif rootframe then
  inp.a=cfg.mode~='idle' and frame-rootframe>=100 and frame%30<2
 elseif not returned then inp.down=frame<4;inp.a=frame>=15 and frame%30<2 end
 inputs=inputs+1;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if rootframe and not returned and (frame-rootframe==45 or frame-rootframe==90)then shot('revisit_'..(frame-rootframe));log('REVISIT_CAPTURE')end
 if returned and frame-returned>=30 then request_finish('FIELD_RETURN')
 elseif cfg.mode=='idle' and wait and frame-wait>=30 then request_finish('CHOICE_WAIT')
 elseif cfg.mode=='idle' and rootframe and frame-rootframe>=120 then request_finish('REVISIT_IDLE_WAIT')
 elseif frame>=400 then request_finish('TIMEOUT')end
end,emu.eventType.endFrame)
