-- Native pub walking/contact/A. Optional possession/progress and one native
-- warp request are test setup. No actor/CPU/cursor/choice/result writes.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_APPROACH_JOB')))
local phase='restore';local frame=0;local rows={};local wait=nil;local ended=nil
local counts={wrappers=0,sheryl=0,native=0,returns=0,choices=0,battles=0,awards=0,stores=0}
local moved={};local lastpos=nil;local lastnpc=nil;local started=nil;local talk=nil
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function sheryladdr()
 for i=0,math.min(r(0x187c),31)-1 do if r(0x145d+i)==0x48 and rw(0x147c+2*i)==0xff then return 0x1127+2*i end end
 return nil
end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function sherylxy()local a=sheryladdr();return a and raw(a,2)or'----'end
local function slot()local b=0x129c+r(0x129b)*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function log(tag)
 if tag:sub(1,6)=='INPUT_' and not cfg.log_all_inputs then return end
 local s=emu.getState();local npc=r(0x15f9)
 rows[#rows+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tpos=%s\tmap=%s\tnpc=%02X\tkind=%02X\tevent=%04X\tslot=%s\tscope=%s\tcontext=%s\tB8B9=%02X\tdepth=%02X\tmode=%02X\tjoy=%s\thw=%04X\txy=%s\tsherylxy=%s\tfield=%s\tface=%02X\tquery=%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x100b,2),raw(0x15e0,2),npc,r(0x145d+npc),rw(0x147c+npc*2),slot(),raw(0x1ff10,2),raw(0x1ff00,16),r(0x10f9),r(0x129b),r(0x1684),raw(0x1200,2),emu.read(0x004218,emu.memType.snesMemory)|emu.read(0x004219,emu.memType.snesMemory)<<8,raw(0x15e4,4),sherylxy(),raw(0x1880,4),r(0x11a0),raw(0x18aa,1)..raw(0x18ac,1))
end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function finish(reason)
 phase='saving';log(reason);snapshot('final')
 local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(rows));f:close()
 f=assert(io.open(cfg.output..'/movement.tsv','w'));f:write(table.concat(moved));f:close()
 local p={}for k,v in pairs(counts)do p[#p+1]=string.format('"%s":%d',k,v)end;table.sort(p)
 f=assert(io.open(cfg.output..'/result.json','w'));f:write('{"result":"'..reason..'","frames":'..frame..','..table.concat(p,',')..',"pos":"'..raw(0x100b,2)..'","scope":"'..raw(0x1ff10,2)..'","flagbyte":'..r(0x10f9)..',"depth":'..r(0x129b)..',"mode":'..r(0x1684)..'}\n');f:close();phase='done';emu.stop()
end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 assert(r(0x1ff10)==0 and r(0x1ff11)==0,'Fresh scope source required')
 if cfg.inventory then for i,v in ipairs(cfg.inventory)do w(0x101c+i,v)end end
 if cfg.equipment then for i,v in ipairs(cfg.equipment)do w(0x44+i,v)end end
 if cfg.stage then w(0x10f9,cfg.stage*16+13)end
 if cfg.native_warp then w(0x18f0,cfg.native_warp&255);w(0x18f1,cfg.native_warp>>8);w(0x18f6,0x41);w(0x18f7,0);w(0x180a,4);w(0x180b,0)end
 phase='run';log('RESTORED');snapshot('setup')
end)
for addr,name in pairs({[0x0194cc]='NPC_QUERY',[0x01c0d6]='NPC_CALL',[0x21c500]='WRAPPER',[0x00980c]='NATIVE_DIALOGUE',[0x01c0da]='NPC_RETURN',[0x00b427]='CHOICE_BRANCH',[0x028000]='BATTLE_ENTRY',[0x21c200]='AWARD_ENTRY',[cfg.storage]='STORE_ENTRY'})do
 emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='WRAPPER'then counts.wrappers=counts.wrappers+1
  if r(0x145d+r(0x15f9))==0x48 and rw(0x147c+r(0x15f9)*2)==0xff then counts.sheryl=counts.sheryl+1;started=frame end
 end
 if name=='NATIVE_DIALOGUE'then counts.native=counts.native+1 end
 if name=='NPC_CALL'and cfg.dialogue_all then started=frame end
 if name=='NPC_CALL'and cfg.capture_call then snapshot('npc_call')end
 if name=='NATIVE_DIALOGUE'and cfg.capture_call then snapshot('native_dialogue')end
 if name=='NPC_RETURN'and cfg.capture_call then snapshot('npc_return')end
 if name=='NPC_CALL'and cfg.stop_call then finish('NPC_CALL_BOUNDARY');return end
 if name=='NPC_RETURN'then counts.returns=counts.returns+1;if started and not cfg.ignore_return then ended=frame end end
 if name=='CHOICE_BRANCH'then counts.choices=counts.choices+1 end
 if name=='AWARD_ENTRY'then counts.awards=counts.awards+1 end
 if name=='STORE_ENTRY'then counts.stores=counts.stores+1 end
 if name=='BATTLE_ENTRY'then counts.battles=counts.battles+1;finish('NATIVE_BATTLE_ENTRY')end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
local roots={}
emu.addMemoryCallback(function()
 if phase~='run'then return end;local root=slot():sub(1,5)
 if(root=='22:BA'or root=='22:BC')and not roots[root]then roots[root]=true;log('ROOT_'..root);snapshot('root')end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or wait or not roots['22:BA']then return end;local s=emu.getState()
 if r(0x1616+(s['cpu.y']&65535))~=2 then return end
 wait=frame;log('CHOICE_WAIT');snapshot('choice_wait')
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not ended then
  for _,p in ipairs(cfg.inputs or {})do if frame>=p[1]and frame<p[2] and not(cfg.stop_input_on_talk and started)then inp[p[3]]=true end end
  if cfg.counter_talk and not started and sheryladdr()then
   if not talk and frame>=70 and ((cfg.talk_alignment=='away'and r(0x100b)~=r(sheryladdr()))or(cfg.talk_alignment~='away'and r(0x100b)==r(sheryladdr()))) and ((cfg.counter_facing=='down' and r(sheryladdr()+1)==r(0x100c)+2)or(cfg.counter_facing~='down' and r(0x100c)==r(sheryladdr()+1)+2)) then talk=frame;log('COUNTER_FRONT_INPUT')end
   if talk and frame-talk<2 then inp[cfg.counter_talk]=true end
  end
  if cfg.dialogue and started then
   if wait then local t=frame-wait;inp.down=cfg.dialogue=='decline'and t>=8 and t<10;inp.a=cfg.dialogue~='idle'and t>=22 and t<24
   else inp.a=frame-started>=15 and(frame-started)%30<2 end
  end
 end
 for k,v in pairs(inp)do if v then log('INPUT_'..k:upper())end end;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 local np=sherylxy();if np~=lastnpc then lastnpc=np;log('SHERYL_POSITION')end
 local pos=raw(0x100b,2)..':'..raw(0x15e4,4)
 if pos~=lastpos then lastpos=pos;log('POSITION');moved[#moved+1]=frame..'\t'..pos..'\n'end
 local shot=false;for _,f in ipairs(cfg.shots or {})do if frame==f then shot=true end end
 local done=frame>=cfg.frames or ended and frame-ended>=30 or cfg.dialogue=='idle'and wait and frame-wait>=90
 if shot or done then phase='pending';later(function()phase='run';if done then finish(ended and 'NPC_FIELD_RETURN'or wait and 'CHOICE_IDLE_WAIT'or'BOUNDARY')else log('FRAME_'..frame);snapshot('frame_'..frame)end end)end
end,emu.eventType.endFrame)
