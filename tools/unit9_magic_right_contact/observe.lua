-- One bounded ordinary-input route. Never writes game RAM, ROM, CPU, or event state.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local shared=dofile(c.capture_helper)
local phase='restore';local frame=0;local phaseFrame=0;local execDepth=0
local stopping=false;local firstFailure=nil;local nativeReturn=0;local draws=0
local bag=nil;local actorRecords=nil;local lastxy=nil;local lastMove=0
local waypoint=1;local arrived=nil;local leaveCalls=0;local boardCalls=0;local inputCount=0
local trace=assert(io.open(c.output..'/trace.tsv','w'))
local goals={{0x451d,'down','SOUTH_WAYPOINT'},{0x4543,'right','EAST_WAYPOINT'},{0x3043,'up','NORTH_WAYPOINT'}}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local z={}for i=0,n-1 do z[#z+1]=string.char(r(a+i))end;return table.concat(z)end
local function log(tag)
 local s=emu.getState();trace:write(string.format('%d\t%s\tphase=%s\tCPU=%02X:%04X\tSP=%04X\tP=%02X\tD=%04X\tDB=%02X\tA=%04X\tX=%04X\tY=%04X\thero=%04X\tboat=%04X\tBF=%02X\tface=%02X\tmotion=%02X\tmap=%04X\tB8B9=%02X\tscope=%04X\n',frame,tag,phase,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.a'],s['cpu.x'],s['cpu.y'],rw(0x100b),rw(0x112b),r(0x10fc),r(0x11a0),r(0x1805),rw(0x15e0),r(0x10f9),rw(0x1ff10)));trace:flush()
end
local function saveState(name)
 assert(execDepth>0,'exec-only capture');local s=emu.getState();local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys)
 local f=assert(io.open(c.output..'/'..name..'.state.tsv','w'));for _,k in ipairs(keys)do f:write(k..'\t'..tostring(s[k])..'\n')end;f:close()
 return shared.capture(c.output,name)
end
local finish,fail
local function execLater(fn)
 local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);execDepth=execDepth+1;local ok,e=pcall(fn);execDepth=execDepth-1;if not ok then fail('OBSERVER_EXCEPTION',tostring(e))end end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
finish=function(tag)
 if stopping then return end;stopping=true
 local function terminal()
  log(tag);saveState('final')
  local result=string.format('{"result":%q,"terminal_phase":%q,"frames":%d,"native_frame_returns":%d,"native_draws":%d,"disembark_calls":%d,"vehicle_C056_calls":%d,"input_polls":%d,"hero":%d,"boat":%d,"BF":%d,"B8B9":%d,"scope":%d,"setup_game_writes":0,"ROM_edits":0,"state_loads":1,"grants_run":false,"historical_nonempty_bag":true}\n',tag,phase,frame,nativeReturn,draws,leaveCalls,boardCalls,inputCount,rw(0x100b),rw(0x112b),r(0x10fc),r(0x10f9),rw(0x1ff10))
  shared.finish(c.output,result,function()trace:flush();trace:close()end);phase='done'
 end
 if execDepth>0 then terminal()else execLater(terminal)end
end
fail=function(tag,detail)
 if firstFailure then return false end
 if stopping then
  firstFailure=tag;local f=assert(io.open(c.output..'/FAIL.json','w'));f:write(string.format('{"failure":%q,"detail":%q,"frame":%d,"terminal_capture_failed":true}\n',tag,detail or '',frame));f:flush();f:close();io.flush();emu.stop();return false
 end
 firstFailure=tag
 local s=emu.getState();local f=assert(io.open(c.output..'/FAIL.json','w'));f:write(string.format('{"failure":%q,"detail":%q,"frame":%d,"phase":%q,"pc":%q,"hero":%d}\n',tag,detail or '',frame,phase,string.format('%02X:%04X',s['cpu.k'],s['cpu.pc']),rw(0x100b)));f:flush();f:close();trace:flush();finish('FAIL_'..tag);return false
end
local function need(v,tag)if not v then return fail(tag)end;return true end
local function add(addr,fn)
 emu.addMemoryCallback(function()if stopping or phase=='restore'then return end;execDepth=execDepth+1;local ok,e=pcall(fn);execDepth=execDepth-1;if not ok then fail('OBSERVER_EXCEPTION',tostring(e))end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
local function records()return raw(0x147c+12,46)..raw(0x145d+6,23)end
local function protected()
 return need(raw(0x101d,128)==bag,'INVENTORY_CHANGED')and need(r(0x10f9)==0x2d and rw(0x1ff10)==0,'PROGRESS_OR_SCOPE_CHANGED')and need(rw(0x15e0)==0x90f4 and r(0x1684)==0 and r(0x129b)==0,'MAP_MODE_OR_DEPTH_CHANGED')and need(records()==actorRecords,'ORDINARY_ACTOR_RECORD_CHANGED')
end
local function motionDone()return r(0x1805)==0 and rw(0x14be)==0 and rw(0x14fc)==0 end
local function setPhase(name)phase=name;phaseFrame=frame;arrived=nil;lastMove=frame;lastxy=rw(0x100b);log('PHASE_'..name)end
local function corridor(xy)
 local x=xy&255;local y=xy>>8
 if not((x==0x1d and y>=0x30 and y<=0x45)or(y==0x45 and x>=0x1d and x<=0x43)or(x==0x43 and y>=0x30 and y<=0x45))then return fail('OUTSIDE_SEA_CORRIDOR')end
 local a=y*128+x;return need(r(0x2000+a)==0 and (r(0x6000+a)==0x61 or r(0x6000+a)==0x63),'SEA_TERRAIN_CHANGED')
end
add(0x0180ce,function()
 if phase~='native_wait'then return end;local s=emu.getState();nativeReturn=nativeReturn+1
 if not need(s['cpu.sp']==0x1f1f and s['cpu.d']==0x1800 and s['cpu.dbr']==1 and s['cpu.ps']==0x23 and s['cpu.a']==0x10 and s['cpu.x']==0 and s['cpu.y']==0x32,'NATIVE_FRAME_RETURN_ABI')or not protected()then return end
 log('NATURAL_FRAME_RETURN');setPhase('initial_idle')
end)
add(0x01d836,function()draws=draws+1 end)
add(0x018c9b,function()
 leaveCalls=leaveCalls+1;if not need(phase=='land_press'and leaveCalls==1 and rw(0x100b)==0x3043 and r(0x11a0)&0x30==0x30,'UNEXPECTED_DISEMBARK')then return end;log('NATIVE_DISEMBARK')
end)
add(0x01c056,function()boardCalls=boardCalls+1;need(phase=='land_press'and leaveCalls==1 and boardCalls==1,'UNEXPECTED_VEHICLE_C056');log('NATIVE_LANDING_C056')end)
add(0x0198cb,function()if not need(phase=='contact_press'and rw(0x100b)==0x3042 and rw(0x112b)==0x3043,'UNEXPECTED_BOAT_MATCH')then return end;log('RIGHT_BOAT_MATCH')end)
add(0x01c0d6,function()
 local s=emu.getState()
 if not protected()or not need(phase=='contact_press'and s['cpu.x']==0x72 and rw(0x100b)==0x3042 and rw(0x112b)==0x3043 and r(0x10fc)==0 and r(0x11a0)&0x30==0x20 and motionDone()and leaveCalls==1,'RIGHT_CONTACT_PRE_RESOLVER')then return end
 finish('PASS_RIGHT_CONTACT_ACQUIRED_PRE_RESOLVER')
end)
for _,a in ipairs({0x028000,0x21e400,0x21e100})do local addr=a;add(addr,function()fail('UNEXPECTED_SCENE_OR_BATTLE',string.format('%06X',addr))end)end
for _,z in ipairs({{0x101d,0x109c},{0x10f9,0x10f9},{0x1ff10,0x1ff11}})do
 emu.addMemoryCallback(function(a,v)if phase~='restore'and not stopping then fail('PROTECTED_WRITE',string.format('%05X=%02X',a,v))end end,emu.callbackType.write,z[1],z[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(function()
 if stopping or phase=='restore'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if phase=='sailing'and rw(0x100b)~=goals[waypoint][1]then inp[goals[waypoint][2]]=true
 elseif phase=='face_land'and r(0x11a0)&0x30~=0x30 then inp.left=true
 elseif phase=='land_press'and frame-phaseFrame<2 then inp.a=true
 elseif phase=='face_contact'and r(0x11a0)&0x30~=0x20 then inp.right=true
 elseif phase=='contact_press'and frame-phaseFrame<2 then inp.a=true end
 inputCount=inputCount+1;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if stopping or phase=='restore'then return end;frame=frame+1
 if not protected()then return end
 if frame>=c.frame_cap then fail('FRAME_CAP');return end
 if phase=='native_wait'then if frame>8 then fail('NATIVE_FRAME_RETURN_TIMEOUT')end;return end
 if phase=='initial_idle'then
  if not need(rw(0x100b)==0x301d and r(0x10fc)==3 and motionDone(),'INITIAL_FIELD_CHANGED')then return end
  if frame-phaseFrame>=12 then if not need(draws>0,'NO_NATIVE_DRAW')then return end;phase='start_capture';execLater(function()if stopping then return end;saveState('starting');setPhase('sailing')end)end;return
 end
 if phase=='sailing'then
  local xy=rw(0x100b);if not need(r(0x10fc)==3 and rw(0x112b)==xy,'SEA_VEHICLE_DIVERGED')or not corridor(xy)then return end
  if xy~=lastxy then lastxy=xy;lastMove=frame end
  if xy==goals[waypoint][1]and motionDone()then
   if not arrived then arrived=frame;log(goals[waypoint][3])end
   if frame-arrived>=8 then if waypoint<3 then waypoint=waypoint+1;setPhase('sailing')else setPhase('face_land')end end
  elseif frame-lastMove>32 then fail('SEA_POSITION_STALL')end;return
 end
 if phase=='face_land'then
  if not need(rw(0x100b)==0x3043 and r(0x10fc)==3 and r(0x3842)==0 and r(0x7842)==2,'LANDING_SOURCE_CHANGED')then return end
  if r(0x11a0)&0x30==0x30 and motionDone()then if not arrived then arrived=frame end;if frame-arrived>=4 then setPhase('land_press')end end
  if frame-phaseFrame>24 then fail('FACE_LAND_TIMEOUT')end;return
 end
 if phase=='land_press'then
  if not need(rw(0x100b)==0x3043 or rw(0x100b)==0x3042,'UNEXPECTED_LANDING_POSITION')then return end
  if r(0x10fc)==0 and rw(0x100b)==0x3042 and motionDone()then
   if not need(rw(0x112b)==0x3043 and r(0x1167)&0x40==0 and rw(0x1017)==0x3043 and leaveCalls==1 and boardCalls==1,'LANDED_BOAT_RECORD')then return end
   if not arrived then arrived=frame;log('NATIVE_LANDING_COMPLETE')end
   if frame-arrived>=12 then phase='landing_capture';execLater(function()if stopping then return end;saveState('landing');setPhase('face_contact')end)end
  end
  if frame-phaseFrame>60 then fail('LANDING_TIMEOUT')end;return
 end
 if phase=='face_contact'then
  if not need(rw(0x100b)==0x3042 and rw(0x112b)==0x3043 and r(0x10fc)==0,'CONTACT_POSITION_CHANGED')then return end
  if r(0x11a0)&0x30==0x20 and motionDone()then if not arrived then arrived=frame end;if frame-arrived>=4 then setPhase('contact_press')end end
  if frame-phaseFrame>24 then fail('FACE_CONTACT_TIMEOUT')end;return
 end
 if phase=='contact_press'and frame-phaseFrame>40 then fail('RIGHT_CONTACT_TIMEOUT')end
end,emu.eventType.endFrame)
execLater(function()
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not need(ok,'RESTORE')then return end
 f=assert(io.open(c.reference_ram,'rb'));local expected=f:read('*a');f:close();if not need(raw(0,0x20000)==expected,'EXACT_RESTORED_RAM')then return end
 local s=emu.getState();if not need(s['cpu.k']==0 and s['cpu.pc']==0x893e and s['cpu.sp']==0x1f12 and s['cpu.a']==1 and s['cpu.x']==0xf5 and s['cpu.y']==0x20 and s['cpu.ps']==0x20 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'RESTORED_FRAME_CPU')then return end
 if not need(r(0x1206)==1 and rw(0x100b)==0x301d and rw(0x112b)==0x301d and r(0x10fc)==3 and r(0x11a0)==0xb4 and r(0x1167)==0xb4 and motionDone()and rw(0x180a)==0 and rw(0x18f6)==0,'RESTORED_FIELD_CONTRACT')then return end
 bag=raw(0x101d,128);actorRecords=records();phase='native_wait';log('EXACT_RESTORE_NATIVE_WAIT');saveState('restored')
end)
