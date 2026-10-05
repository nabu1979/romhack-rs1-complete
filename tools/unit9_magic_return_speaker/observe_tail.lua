-- Actor06/text/outward-step component from a genuine post-nine seam.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local shared=dofile(c.capture_helper)
local phase='restore';local frame=0;local phaseStart=0;local depth=0;local stopping=false;local updates=0;local sweeps=0;local nmi=0;local rti=0;local nmiDepth=0
local init47=0;local init4a=0;local moves=0;local coordWrites=0;local new86=0;local loads=0;local clears=0;local motion=0;local draws=0;local inventory=nil;local sweep=nil;local body=nil;local holdFrame=nil;local dialogShot=false;local textConfigSeen=false
local trace=assert(io.open(c.output..'/trace.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n,kind)local z={}for i=0,n-1 do z[#z+1]=string.char(emu.read(a+i,kind or emu.memType.snesWorkRam))end;return table.concat(z)end
local function out(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:close()end
local function record(tag)local s=emu.getState();trace:write(string.format('%d\t%d\t%s\t%02X:%04X\tSP=%04X\thero=%04X\tactor06=%04X/%02X/%02X/%02X\tmap=%04X\tslot=%02X:%04X/%04X\n',frame,updates,tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],rw(0x100b),rw(0x1133),r(0x116b),r(0x1444),r(0x1463),rw(0x15e0),r(0x129e),rw(0x129c),rw(0x129f)));trace:flush()end
local finish
local function add(fn,kind,a,z)
 return emu.addMemoryCallback(function(...)
  local ex=kind==emu.callbackType.exec;if ex then depth=depth+1 end
  local ok,err=pcall(fn,...);if not ok then trace:write('LUA_ERROR\t'..tostring(err)..'\n');trace:flush();finish('FAIL_LUA_EXCEPTION')end
  if ex then depth=depth-1 end
 end,kind,a,z,emu.cpuType.snes,kind==emu.callbackType.write and emu.memType.snesWorkRam or emu.memType.snesMemory)
end
local function cb(a,fn)add(function()if phase~='restore'and phase~='done'and phase~='stopping'then fn()end end,emu.callbackType.exec,a,a)end
local function json(t)local z={}for k,v in pairs(t)do z[#z+1]=string.format('%q',k)..':'..(type(v)=='string'and string.format('%q',v)or tostring(v))end;table.sort(z);return'{'..table.concat(z,',')..'}'end
finish=function(tag)
 if stopping then return end;stopping=true;local ended=phase;phase='stopping'
 local function terminal()
  assert(depth>0,'SNES exec capture only');record(tag);local s=emu.getState();local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);local z={}for _,k in ipairs(keys)do z[#z+1]=k..'\t'..tostring(s[k])..'\n'end;out('final.state.tsv',table.concat(z));out('final.oam',raw(0,0x220,emu.memType.snesSpriteRam));shared.capture(c.output,'final')
  shared.finish(c.output,json({result=tag,terminal_phase=ended,frames=frame,actor_updates=updates,sweeps=sweeps,nmi=nmi,rti=rti,native47=init47,native4a=init4a,outward_calls=moves,player_coordinate_writes=coordWrites,new86_requests=new86,record_loads=loads,oam_clears=clears,motion_initializations=motion,destination_draws=draws,dialogue_image_captured=dialogShot,map=rw(0x15e0),hero=rw(0x100b),B8B9=r(0x10f9),scope=rw(0x1ff10),setup_game_writes=0,EF_and_flash_adopted=false,runtime_side='west',visual_review='pending'})..'\n',function()trace:close()end);phase='done'
 end
 if depth>0 then terminal()else local id;id=add(function()emu.removeMemoryCallback(id,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);terminal()end,emu.callbackType.exec,0,0xffffff)end
end
local function need(v,n)if not v then finish('FAIL_'..n);return false end;return true end
local function nextPhase(p)phase=p;phaseStart=frame end
local function same(a,b)for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if a['cpu.'..k]~=b['cpu.'..k]then return false,k end end;return true end
local function scratch()local z={}for _,a in ipairs(c.scratch)do z[#z+1]=string.char(r(0x1800+a))end;return table.concat(z)end
local function pending()return raw(0x180a,2)..raw(0x18f0,2)..raw(0x18f6,2)..raw(0x1883,5)..raw(0xa300,16)end
local function protected(expectedX)
 return need(raw(0x101d,124)==inventory and r(0x10f9)==0x2d and rw(0x1ff10)==0x215a and rw(0x15e0)&0xfff==0xf4 and rw(0x100b)==expectedX and rw(0x112b)==expectedX and r(0x10fc)==3,'F4_PLAYER_ITEMS_SCOPE')
end
cb(c.G.fail,function()finish('FAIL_PRIVATE_GATE')end);cb(c.L.fail,function()finish('FAIL_ACTOR_CONTROLLER')end)
cb(c.G.compatibility_transition,function()need(rw(0x129c)==0xca41 and rw(0x129f)==0xca83,'OLD_BOUNDS_RETAINED_UNTIL_CPU_TRANSITION');record('CPU_TRANSITION_FROM_UNFETCHED_SEAM')end)
cb(0x00af68,function()if phase=='prefix'then init47=init47+1 end end);cb(0x00b2ba,function()if phase=='prefix'then init4a=init4a+1 end end)
cb(c.G.actor_entry,function()
 if not protected(0x301c)then return end
 if not need(init47==12 and init4a==1 and rw(0x1133)==0x8080 and r(0x116b)==0 and r(0x1444)==4 and r(0x1463)==0x14 and rw(0x1488)==0xff and raw(0xa460,6)==string.char(5,0,0,0,0,0),'NATIVE_ACTOR06_INIT')then return end
 local s=emu.getState();need(s['cpu.sp']==0x1f06 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'ACTOR_ENTRY_ABI');body={pending=pending(),boat=raw(0x1127,12)..raw(0x1165,6)..raw(0x143e,6),BGM=raw(0x1702,6)};nextPhase('actor');record('ACTOR06_NATIVE_RECORD_READY')
end)
cb(c.L.locals_ready,function()local s=emu.getState();need(s['cpu.sp']==0x1ef4 and raw(0x1ef5,12)==c.frame_bytes,'STACK12')end)
cb(c.L.pump,function()
 if phase~='actor'then return end;updates=updates+1;if not need(updates<=13,'ACTOR_UPDATE_CAP')or not protected(0x301c)then return end
 local s=emu.getState();need(r(0x1880)&0x80==0 and r(0x1805)==0 and pending()==body.pending and raw(0x1127,12)..raw(0x1165,6)..raw(0x143e,6)==body.boat and raw(0x1702,6)==body.BGM and not s['internalRegisters.enableHorizontalIrq']and not s['internalRegisters.enableVerticalIrq']and s['cpu.irqSource']==0,'ACTOR_FIELD_ABI')
end)
cb(c.L.sweep_before,function()local s=emu.getState();sweep={cpu=s,scratch=scratch(),stack=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])}end)
cb(c.L.sweep_saved,function()need(emu.getState()['cpu.sp']==sweep.cpu['cpu.sp']-21,'NATIVE_SAVE21')end)
cb(c.L.sweep_restored,function()local s=emu.getState();local ok,k=same(sweep.cpu,s);if not need(ok,'NATIVE_CPU_'..tostring(k))or not need(scratch()==sweep.scratch and raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==sweep.stack,'NATIVE_SCRATCH_STACK')then return end;sweeps=sweeps+1 end)
cb(c.G.actor_return,function()
 if not protected(0x301c)then return end
 if not need(updates==13 and sweeps==13 and nmi==rti and nmiDepth==0 and rw(0x1133)==0x301e and r(0x116b)==5 and r(0x1444)==6 and r(0x1463)==0x14 and rw(0x1488)==0xff,'ACTOR_POSITION_FACE_EMPTY')then return end
 local o=raw(0x60,16,emu.memType.snesSpriteRam);need(o==raw(0x1a60,16),'FRESH_ACTOR06_OAM')
 for i=0,3 do if not need(o:byte(i*4+2)<0xe0 and o:byte(i*4+3)>=0xa0 and o:byte(i*4+3)<=0xaf and o:byte(i*4+4)&1==1,'NATIVE_GRAPHIC11_VISIBLE')then return end end
 out('actor_ready.png',emu.takeScreenshot());out('actor06.oam',o);record('ACTOR06_VISIBLE_LEFT_FACING');nextPhase('presentation')
end)
cb(0x00a0a5,function()
 if r(0x129e)~=0x22 then return end
 if rw(0x129c)==c.west then record('WEST_NATIVE_DIALOGUE_BRANCH')end
 if rw(0x129c)==c.west_hold then holdFrame=frame;record('LATER_DIALOGUE_TIMED_HOLD')end
end)
cb(0x00c59d,function()if phase=='presentation'then textConfigSeen=need(r(0x128e)==1 and r(0x1293)==0xb and r(0x1294)==8,'NATIVE_WEST30_PLACEMENT');record('NATIVE30_B8_APPLIED')end end)
cb(0x008003,function()
 if phase=='presentation'and holdFrame and frame>=holdFrame+2 and not dialogShot then
  if not protected(0x301c)or not need(textConfigSeen and rw(0x1133)==0x301e,'WEST_TEXT_POSITION')then return end
  dialogShot=true;out('later_dialogue.png',emu.takeScreenshot());record('LATER_DIALOGUE_IMAGE')
 end
end)
cb(0x01c03d,function()
 if phase=='presentation'then if not need(dialogShot and rw(0x15f0)==0xf31,'FINAL_OUTWARD_LEFT')then return end;moves=moves+1;nextPhase('outward');record('NATIVE_FINAL_OUTWARD_STEP')end
end)
cb(c.G.outward_drained,function()
 if not protected(0x301b)or not need(moves==1 and coordWrites==1 and r(0x1805)==0 and rw(0x1133)==0x301e,'OUTWARD_DRAINED')then return end
 record('OUTWARD_FINISHED_BEFORE0072');nextPhase('exit')
end)
cb(0x048004,function()if r(0x1700)==1 and r(0x1701)==0x86 then new86=new86+1;finish('FAIL_UNADOPTED_NEW86')end end)
add(function()if phase~='restore'and phase~='done'and phase~='stopping'then finish('FAIL_INVENTORY_WRITE')end end,emu.callbackType.write,0x101d,0x1098)
add(function(a,v)
 if phase=='actor'or phase=='presentation'then finish('FAIL_EARLY_PLAYER_MOVE')elseif phase=='outward'then coordWrites=coordWrites+1;need((a&0xffff)==0x100b and v==0x1b and emu.getState()['cpu.k']==1 and emu.getState()['cpu.pc']==0x8bfc,'NATIVE_OUTWARD_WRITER')end
end,emu.callbackType.write,0x100b,0x100c)
add(function()if phase=='actor'then finish('FAIL_STACK_FLOOR')end end,emu.callbackType.write,0x1e00,0x1ea7)
cb(0x008488,function()if phase=='actor'then need(nmiDepth==0 and r(0x1980)==8,'NMI_DOMAIN');nmiDepth=1;nmi=nmi+1 end end)
cb(0x0084ab,function()if phase=='actor'then need(nmiDepth==1,'NMI_RETURN');nmiDepth=0;rti=rti+1 end end)
for _,a in ipairs({0x00898f,0x00811b,0x00818a,0x008797,0x00980c,0x028000,0x01c0d6})do cb(a,function()if phase=='actor'then finish('FAIL_NONLOCAL_ACTOR_EVENT')end end)end
for name,a in pairs({records=0x01cf0d,oam=0x01d299,motion=0x01ceca,draw=0x01d836})do cb(a,function()if phase~='exit'or rw(0x15e0)&0xfff~=0x15 then return end;if name=='records'then loads=loads+1 elseif name=='oam'then clears=clears+1 elseif name=='motion'then motion=motion+1 else draws=draws+1 end end)end
cb(0x01c0da,function()
 if phase~='exit'then return end
 if not need(rw(0x15e0)==0x15 and rw(0x100b)==0x4e42 and r(0x10f9)==0x3d and rw(0x1ff10)==0 and r(0x129b)==0 and rw(0x180a)==0 and rw(0x18f6)==0 and raw(0x101d,124)==inventory,'NATIVE_RETURN_STATE')then return end
 if not need(loads==1 and clears==1 and motion==1 and draws>0 and r(0x187c)==0x0e and rw(0x1702)==0x4f0f and rw(0x1706)==0x4f0f,'NATIVE_RECONSTRUCTION_AUDIO')then return end
 if not need(raw(0x1133,2)..raw(0x1444,1)..raw(0x1463,1)..raw(0x1488,2)==c.destination_actor06,'NATIVE_ACTOR06_REBUILT')then return end
 finish('PASS_ACTOR06_TEXT_STEP_EXIT_VISUAL_REVIEW_PENDING')
end)
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'or phase=='stopping'then return end
 local press=(phase=='prefix'or phase=='exit')and(frame-phaseStart)%30<2
 emu.setInput({a=press,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)
end,emu.eventType.inputPolled)
-- Only request termination here. Shared savestate capture occurs in SNES exec.
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'or phase=='stopping'then return end;frame=frame+1
 local cap=({prefix=140,actor=16,presentation=280,outward=32,exit=256})[phase]
 if frame>768 or(cap and frame-phaseStart>cap)then finish('FAIL_'..phase..'_FRAME_CAP')end
end,emu.eventType.endFrame)
local load;load=add(function()
 emu.removeMemoryCallback(load,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not need(ok,'RESTORE')then return end
 local q=assert(io.open(c.reference_ram,'rb'));local expected=q:read('*a');q:close();if not need(raw(0,0x20000)==expected,'EXACT_SEAM_RAM')then return end
 local s=emu.getState();if not need(s['cpu.k']==0 and s['cpu.pc']==0xa0a5 and s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and rw(0x129c)==0xca41 and rw(0x129f)==0xca83 and raw(0x1f0e,7)==string.char(0xaf,0x9f,0x47,0x93,0xd9,0xc0,1),'UNFETCHED_NATIVE_LIVE_FRAME')then return end
 inventory=raw(0x101d,124);if not protected(0x301c)then return end;nextPhase('prefix');record('RESTORED_COMPATIBLE_POST_NINE_SEAM')
end,emu.callbackType.exec,0,0xffffff)
