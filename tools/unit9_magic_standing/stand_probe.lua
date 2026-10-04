-- Bounded Magic Island observer. Setup writes are explicit; gameplay uses inputs.
local cfg=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local pending={};local setup_writes={};local lastinput=nil;local phase='restore';local frame=0;local lines={};local lastpos=nil;local lastslot=nil
local wakeframe=nil;local waits=0;local waitframe=nil;local started=nil;local returned=nil;local tracecount=0;local events={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)assert(phase=='restore','setup write after initialization');setup_writes[#setup_writes+1]=string.format('%05X\t%02X\t%02X\n',a,r(a),v);emu.write(a,v,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function slot()local b=0x129c+r(0x129b)*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function log(tag)
 local s=emu.getState()
 lines[#lines+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tpos=%s\tmap=%s\tslot=%s\tB8B9=%02X\tdepth=%02X\tmode=%02X\tscope=%s\trequest=%s\tBF=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x100b,2),raw(0x15e0,2),slot(),r(0x10f9),r(0x129b),r(0x1684),raw(0x1ff10,2),raw(0x18f0,2),r(0x10fc))
 lines[#lines]=lines[#lines]:gsub('\n$',string.format('\tAAAB=%02X\trequestMode=%s\trequestFlags=%s\tboat=%s\tcontext=%s\n',r(0x10f2),raw(0x180a,2),raw(0x18f6,2),raw(0x1015,4),raw(0x1ff20,34)))
 lines[#lines]=lines[#lines]:gsub('\n$',string.format('\tactors=%s\tcursors=%s\therodraw=%s\tselected=%02X\tdir=%02X\tlocaldir=%02X\tactorbuffer=%s\n',raw(0x1127,64),raw(0x115f,32),raw(0x110f,24),r(0x15f9),r(0x15fa),r(0x128a),raw(0x13a7,16)))
end
local function snap(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function finish(tag)
 phase='saving';log(tag);snap('final')
 local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(lines));f:close()
 f=assert(io.open(cfg.output..'/result.json','w'));f:write(string.format('{"result":"%s","frames":%d,"pos":"%s","map":"%s","stage":%d,"flagbyte":%d,"scope":"%s","waits":%d}\n',tag,frame,raw(0x100b,2),raw(0x15e0,2),r(0x10f9)>>4,r(0x10f9),raw(0x1ff10,2),waits));f:close();phase='done';emu.stop()
end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();snap('restored')
 if cfg.stage then w(0x10f9,cfg.stage*16+13)end
 if cfg.inventory then for i,v in ipairs(cfg.inventory)do w(0x101c+i,v)end end
 for _,p in ipairs(cfg.setup or {})do w(p[1],p[2])end
 assert(not cfg.warp,'warp is prohibited for this endpoint test')
 local sw=assert(io.open(cfg.output..'/setup_writes.tsv','w'));sw:write('address\tbefore\tafter\n'..table.concat(setup_writes));sw:close()
 phase='run';if cfg.resume_dialogue then started=0 end;if cfg.initial_wait then waits=1;waitframe=0 end;log('RESTORED');snap('setup')
end)
for addr,name in pairs({[0x01c056]='VEHICLE_ENTER',[0x0198a6]='VEHICLE_CONTACT',[0x018c9b]='VEHICLE_LEAVE',[0x01c0d6]='NPC_CALL',[0x01c0da]='NPC_RETURN',[0x00980c]='EVENT_ENTRY',[0x009ff7]='RESOLVE',[0x00a172]='JUMP',[0x00b427]='CHOICE_BRANCH',[0x00b450]='ITEM_CHECK',[0x00dd7c]='COMMON_VM',[0x21e100]='MAGIC_JUMP',[0x21e000]='MAGIC_GATE',[0x21e400]='MAGIC_RESOLVER',[0x00b2ba]='ACTOR_COMMAND',[0x01c425]='ACTOR02',[0x01c43d]='COORD_WRITER',[0x00b385]='CHILD_CALL',[0x00a154]='CHILD_END',[0x00a168]='CHILD_RETURN'})do
 emu.addMemoryCallback(function()
  if phase~='run'then return end;log(name)
  if name=='COMMON_VM'then local st=emu.getState();log(string.format('COMMON_%02X_PTR_%04X',st['cpu.a']&255,rw(0x13fe)))end
  if name=='VEHICLE_ENTER'then snap('vehicle_enter')end
  if name=='NPC_CALL'then started=frame;snap('npc_call')end
  if name=='NPC_RETURN'then returned=frame;started=nil;waitframe=nil;snap('npc_return')end
  if name=='EVENT_ENTRY'then local s=emu.getState();events[#events+1]=s['cpu.x'];if cfg.event_snap then snap('event_'..string.format('%04X',s['cpu.x']))end end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'then return end
 local ptr=rw(0x129c+r(0x129b)*8);if r(0x129e+r(0x129b)*8)==0x22 then
 for name,addr in pairs(cfg.marks or {})do if ptr==addr then log('MARK_'..name);pending[#pending+1]=name;if name=='wake'then wakeframe=frame end;if name=='transform'then
 for i=7,12 do
  assert(r(0x1165+i)==0 and r(0x143e+i)==0 and r(0x145d+i)==0x68 and rw(0x147c+2*i)==0x2a8,'sleep actor fields')
  assert(r(0x1400+i)==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'sleep actor transient zero')
  assert(r(0xa400+16*i)==1 and r(0xa401+16*i)==0xf1,'sleep actor default queue')
 end
 snap('pre_transform')
 end end end end
 local k=slot();if k~=lastslot then lastslot=k;log('SLOT');if cfg.slots then snap('slot_'..k:gsub('[^%w]','_'))end end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or waitframe or not started then return end
 local s=emu.getState();local n=r(0x1616+(s['cpu.y']&65535));if n<2 then return end
 waits=waits+1;waitframe=frame;log('CHOICE_WAIT_'..waits);snap('choice_'..waits)
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end;log('STAGE_WRITE')
end,emu.callbackType.write,0x10f9,0x10f9,emu.cpuType.snes,emu.memType.snesWorkRam)
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 for _,p in ipairs(cfg.inputs or {})do if not returned and frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
 if cfg.dialogue and started and not returned and not wakeframe then
  if waitframe then
   local t=frame-waitframe;local pick=(cfg.choices or {})[waits]or 1
   if pick==0 then else
    for i=1,pick-1 do if t>=8*i and t<8*i+2 then inp.down=true end end
    if t>=28 and t<30 then inp.a=true end
    if t>=42 then waitframe=nil end
   end
  else inp.a=frame-started>=15 and (frame-started)%30<2 end
 end
 local keys={};for _,key in ipairs({'a','b','x','y','l','r','up','down','left','right','start','select'})do if inp[key]then keys[#keys+1]=key end end;local k=table.concat(keys,'+');if k~=lastinput then lastinput=k;log('INPUT_'..(k=='' and 'none'or k))end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addMemoryCallback(function(a,v)
 if phase=='run'then log(string.format('MAGE_COORD_WRITE_%05X_%02X',a,v))end
end,emu.callbackType.write,0x1133,0x1134,emu.cpuType.snes,emu.memType.snesWorkRam)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1;if wakeframe and (frame-wakeframe==30 or frame-wakeframe==90) then local n=frame-wakeframe;later(function()snap('held_'..n)end)end
 if #pending>0 then local names=pending;pending={};later(function()for _,n in ipairs(names)do snap(n)end end)end
 for _,f in ipairs(cfg.shots or {})do if frame==f then later(function()snap('frame_'..f)end)end end
 local p=raw(0x100b,2)..raw(0x15e0,2);if p~=lastpos then lastpos=p;log('POSITION')end
 if wakeframe and frame-wakeframe>=180 or frame>=cfg.frames or cfg.stop_choice and waits>=cfg.stop_choice and waitframe and frame-waitframe>=90 or cfg.stop_return and returned and frame-returned>=60 then phase='pending';later(function()phase='run';finish(wakeframe and 'HELD_WAKE_180'or returned and 'RETURN'or'BOUNDARY')end)end
end,emu.eventType.endFrame)

-- Observe writes made by the native test event, never write from this observer.
for _,p in ipairs({{0x116c,0x1171},{0x1445,0x144a},{0x1464,0x1469},{0x148a,0x1495}})do
 emu.addMemoryCallback(function(a,v)if phase=='run'then local s=emu.getState();if s['cpu.k']==0 and s['cpu.pc']>=0xaf68 and s['cpu.pc']<=0xaf7a then log(string.format('NATIVE47_%05X_%02X',a,v))end end end,emu.callbackType.write,p[1],p[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
for a,n in pairs({[0x01c170]='RESTORE_GFX_CALL',[0x01d18e]='GROUP_GFX_LOAD',[0x01d169]='VRAM_TRANSFER',[0x01d18d]='VRAM_TRANSFER_RETURN'})do
 emu.addMemoryCallback(function()if phase=='run'then log(n)end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
