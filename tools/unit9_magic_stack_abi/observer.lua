-- Bounded Magic Island observer. Setup writes are explicit; gameplay uses inputs.
local cfg=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local pending={};local setup_writes={};local lastinput=nil;local phase='restore';local frame=0;local lines={};local lastpos=nil;local lastslot=nil
local waits=0;local waitframe=nil;local started=nil;local returned=nil;local tracecount=0;local events={}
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
 for name,addr in pairs(cfg.marks or {})do if ptr==addr then log('MARK_'..name);pending[#pending+1]=name end end end
 local k=slot();if k~=lastslot then lastslot=k;log('SLOT');if cfg.slots then snap('slot_'..k:gsub('[^%w]','_'))end end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or waitframe then return end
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
 if cfg.dialogue and started and not returned then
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
 if phase~='run'then return end;frame=frame+1
 if #pending>0 then local names=pending;pending={};later(function()for _,n in ipairs(names)do snap(n)end end)end
 for _,f in ipairs(cfg.shots or {})do if frame==f then later(function()snap('frame_'..f)end)end end
 local p=raw(0x100b,2)..raw(0x15e0,2);if p~=lastpos then lastpos=p;log('POSITION')end
 if frame>=cfg.frames or cfg.stop_choice and waits>=cfg.stop_choice and waitframe and frame-waitframe>=90 or cfg.stop_return and returned and frame-returned>=60 then phase='pending';later(function()phase='run';finish(returned and 'RETURN'or'BOUNDARY')end)end
end,emu.eventType.endFrame)

-- ABI-only instrumentation: game writes remain initialization-only.
local active=nil;local episodes={};local instruction_cb=nil;local stacklines={};local report={};local expectresume=nil;local reset_requested=false;local reset_tx=nil;local reset_frame=nil;local stale_resume=0;local saves=0
local function cp(s)return string.format('%02X:%04X',s['cpu.k'],s['cpu.pc'])end
local function statecopy(s)local z={}for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do z[k]=s['cpu.'..k]end return z end
local basefinish=finish
finish=function(tag)
 if tag=='BOUNDARY'then tag='FAIL_TIMEOUT'end
 if tag=='RETURN'and(#episodes~=2 or active)then tag='FAIL_INCOMPLETE_RETURN'end
 local f=assert(io.open(cfg.output..'/abi.tsv','w'));f:write(table.concat(report));f:close()
 f=assert(io.open(cfg.output..'/stack_writes.tsv','w'));f:write(table.concat(stacklines));f:close()
 basefinish(tag)
end
local function fail(why)report[#report+1]='FAIL\t'..why..'\n';finish('FAIL_'..why)end
local function sameframe()
 if not active or not active.base then return true end
 for i,w in ipairs(cfg.local_words)do if i~=2 and rw(active.base+2*(i-1))~=w then fail('LOCAL_CLOBBER');return false end end
 return true
end
local function begin(s)
 if active then fail('REENTRY');return end
 local e=statecopy(s);e.source=rw(0x129c);e.minsp=e.sp;e.nmi=0;e.irq=0;e.calls=0;e.pumps=0;e.services=0;e.instructions=0;e.live=raw(e.sp+1,0x1fff-e.sp);active=e
 report[#report+1]=string.format('ENTRY\tframe=%d\tsource=%04X\tsp=%04X\tp=%02X\td=%04X\tdb=%02X\ta=%04X\tx=%04X\ty=%04X\t1880=%02X\t1804=%02X\t11AD=%02X\t1805=%02X\t1818=%02X\tconstants=%s\tplayer=%s\n',frame,e.source,e.sp,e.ps,e.d,e.dbr,e.a,e.x,e.y,r(0x1880),r(0x1804),r(0x11ad),r(0x1805),r(0x1818),raw(0x180c,4),raw(0x1883,5))
 if e.emulationMode~=false or e.ps&0x30~=0x20 or e.d~=0x1200 or e.dbr~=0 or rw(0x129f)~=0xc2d3 or r(0x129b)~=0 or raw(0x1ff10,2)~='5A20'or rw(0x15e0)&0x0fff~=0xf9 or r(0x10f9)~=0x1d then fail('ENTRY_ABI');return end
 if r(0x11ad)~=0 or r(0x1805)~=0 or r(0x1818)~=0 or r(0x1880)~=0x32 or r(0x1804)&0x80==0 or rw(0x180c)~=0xffff or rw(0x180d)~=0xff or rw(0x180e)~=0 then fail('FIELD_GUARD');return end
 if rw(0x14ba)~=0 or rw(0x14f8)~=0 or r(0x1400)~=0 then fail('PLAYER_MOTION');return end
 e.player=raw(0x1883,5)..raw(0xa300,16)
 instruction_cb=emu.addMemoryCallback(function()
  if not active or phase~='run'then return end
  local t=emu.getState();active.instructions=active.instructions+1;active.minsp=math.min(active.minsp,t['cpu.sp'])
  if t['cpu.sp']<0x1e00 then fail('OBSERVATION_RANGE_EXCEEDED')end
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'or r(0x129e)~=0x22 or(rw(0x129c)~=0xc2ac and rw(0x129c)~=0xc2c8)then return end
 begin(emu.getState())
end,emu.callbackType.exec,0x21e100,0x21e100,emu.cpuType.snes,emu.memType.snesMemory)
for key,addr in pairs(cfg.scene)do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local t=emu.getState()
  if key=='locals_ready'then
   active.base=t['cpu.sp']+1
   if t['cpu.sp']~=active.sp-53 then fail('FRAME_SIZE');return end
   if not sameframe()then return end
   report[#report+1]=string.format('LOCALS\tbase=%04X\tsp=%04X\tbytes=40\n',active.base,t['cpu.sp'])
  elseif key=='pump'then
   active.pumps=active.pumps+1
   if t['cpu.d']~=0x1800 or t['cpu.dbr']~=1 or t['cpu.ps']&0x30~=0x20 then fail('PUMP_ABI');return end
   if not sameframe()then return end
   if cfg.mode=='reset'and not reset_requested then reset_requested=true;reset_frame=frame;cfg.dialogue=false;cfg.inputs={};started=nil;waitframe=nil;report[#report+1]='RESET_REQUEST\tsp='..t['cpu.sp']..'\n';emu.reset()end
  elseif key=='pump_done'then
   if not sameframe()then return end
  elseif key=='locals_done'then
   if not sameframe()then return end
   if rw(active.base+2)~=0 or active.pumps~=4 then fail('PUMP_COUNT');return end
   if raw(0x1883,5)..raw(0xa300,16)~=active.player then fail('PLAYER_PENDING_CLOBBER');return end
   active.base=nil
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if reset_requested then stale_resume=stale_resume+1;fail('STALE_RESUME');return end
 if phase~='run'or not active then return end
 if raw(0x1ff10,2)~='5A20' or rw(0x15e0)&0x0fff~=0xf9 then fail('SCOPE_LOST');return end
 local t=emu.getState();for k,v in pairs(statecopy(t))do if active[k]~=v then fail('RETURN_'..k);return end end
 if raw(active.sp+1,0x1fff-active.sp)~=active.live then fail('LIVE_STACK');return end
 report[#report+1]=string.format('RETURN\tsource=%04X\tsp=%04X\tminsp=%04X\tnmi=%d\tirq=%d\tpumps=%d\tcalls=%d\tservices=%d\tinstructions=%d\n',active.source,active.sp,active.minsp,active.nmi,active.irq,active.pumps,active.calls,active.services,active.instructions)
 episodes[#episodes+1]=active;expectresume=active.source==0xc2ac and 0xc2ae or 0xc2ca;active=nil
 emu.removeMemoryCallback(instruction_cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end,emu.callbackType.exec,cfg.bridge.resume_jump,cfg.bridge.resume_jump,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not expectresume then return end
 if rw(0x129c)~=expectresume or rw(0x129f)~=0xc2d3 or r(0x129e)~=0x22 or r(0x10f9)~=0x1d then fail('EVENT_CONTINUATION');return end
 report[#report+1]=string.format('CONTINUATION\t%04X\n',expectresume);expectresume=nil
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x01815d,0x01ef27,0x01d836,0x01d2dc,0x01c38d})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local t=emu.getState();active.calls=active.calls+1
  if t['cpu.d']~=0x1800 or t['cpu.dbr']~=1 or t['cpu.ps']&0x30~=0x20 then fail('CALLEE_ENTRY_ABI');return end
  if a==0x01c38d then active.services=active.services+1;report[#report+1]=string.format('SERVICE\tactor=%02X\tframe=%d\n',r(0x187e),frame)end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
for _,a in ipairs({0x008488,0x00898f})do
 emu.addMemoryCallback(function()if phase=='run'and active then if a==0x008488 then active.nmi=active.nmi+1 else active.irq=active.irq+1 end end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end
 local t=emu.getState()
 if a>=0x1e00 and a<=active.sp then stacklines[#stacklines+1]=string.format('%d\t%05X\t%02X\t%s\t%04X\n',frame,a,v,cp(t),t['cpu.sp'])end
 if active.base and a>=active.base and a<active.base+40 and not(a>=active.base+2 and a<active.base+4 and t['cpu.k']==0x21)then fail('LOCAL_WRITE')end
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
-- Detect a non-local event/lifecycle entry while the private frame is live.
for _,a in ipairs({0x00818a,0x00a0de,0x008797,0x00980c,0x028000})do
 emu.addMemoryCallback(function()if phase=='run'and active and not reset_requested then fail('NONLOCAL_TRANSITION')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'or not reset_requested then return end
 local t=emu.getState();reset_tx=t['cpu.sp'];report[#report+1]=string.format('RESET_TXS\tsp=%04X\n',reset_tx)
 if reset_tx~=0x1f1f then fail('RESET_SP');return end
 active=nil;if instruction_cb then emu.removeMemoryCallback(instruction_cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
end,emu.callbackType.exec,0x00812b,0x00812b,emu.cpuType.snes,emu.memType.snesMemory)

emu.addMemoryCallback(function()if phase=='run'then saves=saves+1 end end,emu.callbackType.exec,0x008652,0x008652,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'or not reset_requested or not reset_frame or frame-reset_frame<180 then return end
 if reset_tx~=0x1f1f or raw(0x1ff10,2)~='0000' or r(0x10f9)~=0 or active or stale_resume~=0 or saves~=0 then fail('RESET_LIFETIME');return end
 report[#report+1]=string.format('RESET_HOLD\tframes=%d\tscope=%s\tB8B9=%02X\tstale=%d\tsaves=%d\n',frame-reset_frame,raw(0x1ff10,2),r(0x10f9),stale_resume,saves)
 finish('RESET_ABANDONED_FRAME')
end,emu.eventType.endFrame)
