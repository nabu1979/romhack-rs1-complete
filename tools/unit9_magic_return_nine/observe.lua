-- Lean native acceptance observer. All game changes come from the ROM/CPU.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local shared=dofile(c.capture_helper)
local phase='restore';local frames=0;local bodyFrame=0;local tailFrame=0;local depth=0;local stopping=false
local pumps=0;local sweeps=0;local nmi=0;local rti=0;local irq=0;local nmiDepth=0;local init47=0;local init4a=0
local board=0;local preMove=0;local terrainCalls=0;local requests=0;local driverReturns=0;local accepted=0;local logical08=0;local musicKon=0;local effectKon=0;local dspreg=0
local records=0;local motionInit=0;local oamClear=0;local destinationDraw=0;local grantWrites=0;local coordinateWrites=0;local minsp=65535
local source=nil;local initial=nil;local sweep=nil;local terrainCpu=nil;local audioCpu=nil;local audioPair=nil;local audioCache=nil;local origin=nil;local frameBase=nil;local shot=false
local trace=assert(io.open(c.output..'/trace.tsv','w'));local events={};local actorDone={};local actorTiles={};local publicationCounts={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n,kind)local z={}for i=0,n-1 do z[#z+1]=string.char(emu.read(a+i,kind or emu.memType.snesWorkRam))end;return table.concat(z)end
local function output(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:close()end
local function state()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function record(tag)local s=state();trace:write(string.format('%d\t%d\t%s\t%02X:%04X\tSP=%04X\txy=%04X\tmap=%04X\tBF=%02X\tB8B9=%02X\n',frames,pumps,tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],rw(0x100b),rw(0x15e0),r(0x10fc),r(0x10f9)));trace:flush()end
local finish
local function add(fn,kind,a,z,cpu,memory)
 return emu.addMemoryCallback(function(...)
  local isexec=kind==emu.callbackType.exec and(cpu==nil or cpu==emu.cpuType.snes);if isexec then depth=depth+1 end
  local ok,err=pcall(fn,...)
  if not ok then trace:write('LUA_ERROR\t'..tostring(err)..'\n');trace:flush();finish('FAIL_LUA_EXCEPTION')end
  if isexec then depth=depth-1 end
 end,kind,a,z,cpu or emu.cpuType.snes,memory or emu.memType.snesMemory)
end
local function json(v)
 local k=type(v)
 if k=='string'then return string.format('%q',v)elseif k=='number'or k=='boolean'then return tostring(v)elseif k=='nil'then return'null'end
 local z={};for key,x in pairs(v)do z[#z+1]=string.format('%q',tostring(key))..':'..json(x)end;table.sort(z);return'{'..table.concat(z,',')..'}'
end
finish=function(tag)
 if stopping then return end;stopping=true;local endedPhase=phase;phase='stopping'
 local function terminal()
  assert(depth>0,'shared capture requires an exec callback');record(tag)
  local s=state();local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);local z={}for _,k in ipairs(keys)do z[#z+1]=k..'\t'..tostring(s[k])..'\n'end;output('final.state.tsv',table.concat(z));output('final.oam',raw(0,0x220,emu.memType.snesSpriteRam))
  shared.capture(c.output,'final') -- Exactly one terminal MSS; no endFrame save.
  shared.finish(c.output,json({result=tag,terminal_phase=endedPhase,frames=frames,pumps=pumps,sweeps=sweeps,nmi=nmi,rti=rti,irq=irq,min_observed_sp=minsp,native47=init47,native4a=init4a,boarding_calls=board,pre_move_calls=preMove,terrain_suffix_calls=terrainCalls,logical08=logical08,sound_requests=requests,driver_returns=driverReturns,SPC_acceptances=accepted,lower_music_KON=musicKon,upper_voice_KON=effectKon,grant_writes=grantWrites,player_coordinate_writes=coordinateWrites,record_loads=records,motion_initializations=motionInit,oam_clears=oamClear,destination_draws=destinationDraw,map=rw(0x15e0),hero=rw(0x100b),B8B9=r(0x10f9),scope=rw(0x1ff10),actor_completions=actorDone,actor_tile_writes=actorTiles,publication_counts=publicationCounts,transfer_events=events,setup_game_writes=0,later_actor06_staged=false})..'\n',function()trace:close()end)
  phase='done'
 end
 if depth>0 then terminal()else local token;token=add(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);terminal()end,emu.callbackType.exec,0,0xffffff)end
end
local function need(v,n)if not v then finish('FAIL_'..n);return false end;return true end
local function cb(a,fn)add(function()if phase~='restore'and phase~='done'and phase~='stopping'then fn()end end,emu.callbackType.exec,a,a)end
local function sameCpu(a,b)for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if a['cpu.'..k]~=b['cpu.'..k]then return false,k end end;return true end
local function pending()local t={}for _,a in ipairs({0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad})do t[#t+1]=string.char(r(a))end;return table.concat(t)end
local function scratch()local t={}for _,a in ipairs(c.scratch)do t[#t+1]=string.char(r(0x1800+a))end;return table.concat(t)end
local function actors05()local t={}for _,v in ipairs({{0x1127,12},{0x1165,6},{0x1400,6},{0x143e,6},{0x145d,6},{0x147c,12},{0x14ba,12},{0x14f8,12}})do t[#t+1]=raw(v[1],v[2])end;return table.concat(t)end
local function guards()
 local s=state()
 return need(r(0x1880)&0x80==0 and r(0x1805)==0 and rw(0x180a)==0 and rw(0x18f6)==0,'FIELD_DOMAIN')and
 need(not s['internalRegisters.enableHorizontalIrq']and not s['internalRegisters.enableVerticalIrq']and s['cpu.irqSource']==0 and r(0x18020)==0,'IRQ_DOMAIN')and
 need(rw(0x100b)==origin and rw(0x112b)==origin and r(0x10fc)==3 and r(0x10f9)==0x2d and rw(0x15e0)&0xfff==0xf4 and rw(0x1ff10)==0x215a,'BODY_SCOPE')and
 need(raw(0x101d,124)==source.inventory and actors05()==initial.actors and pending()==initial.pending and raw(0x1883,5)..raw(0xa300,16)==initial.player and r(0x1705)==initial.BGM,'BODY_PROTECTED_FIELDS')and
 need(raw(frameBase,2)==string.char(0xa5,0x5a)and raw(frameBase+34,6)==string.char(0x96,0x3c,0xc3,0x69,0x5a,0xa5),'LOCAL_CANARIES')
end
for _,labels in ipairs({c.bridge,c.scene,c.audio})do cb(labels.fail,function()finish('FAIL_ROM_GUARD')end)end
for _,a in ipairs(c.actors)do
 actorTiles[a.actor]=0;publicationCounts[a.actor]=0;cb(a.labels.fail,function()finish('FAIL_ACTOR_'..a.actor)end)
 for name,addr in pairs(a.labels)do
  if name=='publish_spawn'or name:match('^publish_%d+$')then cb(addr,function()if phase=='body'then publicationCounts[a.actor]=publicationCounts[a.actor]+1 end end)end
 end
 cb(a.labels.logical08,function()
  if phase~='body'then return end;logical08=logical08+1;events[tostring(logical08)]={actor=a.actor,update=pumps,frame=frames};record('LOGICAL08_'..a.actor)
  if not need(rw(0x1127+2*a.actor)==(((origin>>8)+a.arrival[2])<<8)|((origin&255)+a.arrival[1]),'TRANSFER_ENDPOINT')then return end
  if not shot then shot=true;output('birds_first_transfer.png',emu.takeScreenshot())end
 end)
 cb(a.labels.empty_write,function()if phase=='body'then actorDone[a.actor]=pumps;record('BIRD_EMPTY_'..a.actor)end end)
end
cb(c.bridge.ownership_begin,function()if not need(raw(0x101d,124)==source.inventory and r(0x10fc)==0,'PRE_GRANT_OWNERSHIP')then return end;record('OWNERSHIP_BEGIN')end)
cb(c.bridge.ownership_done,function()for a=6,28 do if not need(r(0x1165+a)&0x40~=0,'ORDINARY_HIDDEN')then return end end;record('ORDINARY_HIDDEN_BEFORE_BOARDING')end)
cb(0x01c056,function()if phase~='prefix'then return end;board=board+1;need(board==1 and rw(0x15f0)==0xf93,'NATIVE_BOARD_ONCE');record('NATIVE_BOARDING')end)
cb(c.bridge.direction,function()need(board==1 and r(0x10fc)==3 and rw(0x100b)==0x301d and rw(0x112b)==0x301d and r(0x1805)==0,'NATIVE_BOARDING_DRAINED');record('BOARDING_DRAINED')end)
cb(c.bridge.terrain_entry,function()terrainCpu=state()end)
cb(0x0198db,function()terrainCalls=terrainCalls+1;local s=state();need(terrainCalls==1 and s['cpu.d']==0x1800 and s['cpu.dbr']==1 and s['cpu.ps']&0x30==0x20,'TERRAIN_NATIVE_ABI');record('NATIVE_TERRAIN_SUFFIX')end)
cb(c.bridge.terrain_return,function()local ok,k=sameCpu(terrainCpu,state());if not need(ok,'TERRAIN_RESTORE_'..tostring(k))then return end;need(r(0x11a0)==0xb4,'NATIVE_TERRAIN_B4');record('TERRAIN_RECOMPUTED')end)
cb(0x01c03d,function()if phase~='prefix'then return end;preMove=preMove+1;need(preMove==1 and rw(0x15f0)==0xf31,'SOURCE_SELECTED_PREMOVE');record('PREMOVE_LEFT')end)
cb(c.bridge.pre_move_drained,function()need(preMove==1 and coordinateWrites==2 and rw(0x100b)==0x301c and rw(0x112b)==0x301c and r(0x1805)==0,'PREMOVE_DRAINED');record('PREMOVE_DRAINED')end)
cb(0x00af68,function()if phase=='prefix'then init47=init47+1 end end)
cb(0x00b2ba,function()if phase=='prefix'then init4a=init4a+1 end end)
cb(c.bridge.controller_entry,function()
 if not need(init47==108 and init4a==9 and raw(0x101d,124)==source.inventory and r(0x10f9)==0x2d,'NATIVE_INITIALIZATION')then return end
 local s=state();if not need(s['cpu.sp']==0x1f06 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'SCENE_ENTRY_ABI')then return end
 for _,a in ipairs(c.actors)do if not need(rw(0x1127+2*a.actor)==0x8080 and r(0x1165+a.actor)==0 and r(0x143e+a.actor)==0x1c and r(0x145d+a.actor)==0x42 and rw(0x147c+2*a.actor)==0xff,'NATIVE_BIRD_RECORD')then return end end
 origin=rw(0x100b);initial={actors=actors05(),pending=pending(),player=raw(0x1883,5)..raw(0xa300,16),BGM=r(0x1705)};phase='body';bodyFrame=frames;record('NINE_RECORDS_READY')
end)
cb(c.scene.locals_ready,function()if phase=='body'then local s=state();frameBase=s['cpu.sp']+1;need(s['cpu.sp']==0x1ed8 and raw(frameBase,40)==c.frame_bytes,'STACK40_INITIALIZATION')end end)
cb(c.scene.pump,function()if phase=='body'then pumps=pumps+1;if not need(pumps<=c.update_cap,'SOURCE_UPDATE_CAP')then return end;guards()end end)
cb(c.scene.sweep_before,function()if phase=='body'then local s=state();sweep={cpu=s,scratch=scratch(),live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])}end end)
cb(c.scene.sweep_saved,function()if phase=='body'then need(state()['cpu.sp']==sweep.cpu['cpu.sp']-21,'SAVED_NATIVE_ABI')end end)
cb(c.scene.sweep_restored,function()
 if phase~='body'then return end;local s=state();local ok,k=sameCpu(sweep.cpu,s)
 if not need(ok,'NATIVE_CPU_RESTORE_'..tostring(k))or not need(scratch()==sweep.scratch and raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==sweep.live,'NATIVE_SCRATCH_STACK_RESTORE')then return end;sweeps=sweeps+1
end)
cb(c.audio.operation_entry,function()if phase=='body'then audioCpu=state();audioPair=rw(0x1702);audioCache=rw(0x1706)end end)
cb(c.audio.driver_call,function()if phase=='body'then requests=requests+1;need(c.side=='candidate'and raw(0x1700,4)==string.char(1,0x86,0x11,0xf8),'SELECTED86_PACKET')end end)
cb(c.audio.driver_return,function()if phase=='body'and c.side=='candidate'then driverReturns=driverReturns+1;local ok,k=sameCpu(audioCpu,state());if not need(ok and r(0x1700)==0,'AUDIO_ABI_'..tostring(k))then return end;need(rw(0x1702)==audioPair and rw(0x1706)==audioCache,'AUDIO_PARAMETERS_RESTORED')end end)
add(function()if phase=='body'then accepted=accepted+1;need(c.side=='candidate'and emu.read(0xa0,emu.memType.spcRam)==6 and emu.read(0x8f,emu.memType.spcRam)~=0 and accepted<=requests,'SPC86_ACCEPTANCE')end end,emu.callbackType.exec,0x15f6,0x15f6,emu.cpuType.spc,emu.memType.spcMemory)
add(function(_,v)dspreg=v&127 end,emu.callbackType.write,0xf2,0xf2,emu.cpuType.spc,emu.memType.spcMemory)
add(function(_,v)if phase=='body'and dspreg==0x4c then if v&0x3f~=0 then musicKon=musicKon+1 end;if v&0xc0~=0 then effectKon=effectKon+1 end end end,emu.callbackType.write,0xf3,0xf3,emu.cpuType.spc,emu.memType.spcMemory)
cb(c.bridge.controller_return,function()
 if not guards()then return end
 if not need(sweeps==pumps and nmi==rti and nmiDepth==0 and irq==0 and logical08==9 and requests==(c.side=='candidate'and 9 or 0)and driverReturns==requests and accepted==requests and musicKon>0 and(c.side=='control'or effectKon>0),'BODY_COUNTS_AUDIO_MUSIC')then return end
 for _,a in ipairs(c.actors)do if not need(actorDone[a.actor]and actorDone[a.actor]<=a.update_cap and rw(0x1127+2*a.actor)==0x8080 and r(0x1165+a.actor)==a.count and actorTiles[a.actor]==a.total_tiles,'ALL_NINE_NATIVE_ROUTES')then return end end
 phase='grant_ready';record('NINE_HIDDEN_EMPTY_BEFORE_GRANT')
end)
cb(c.bridge.grant_begin,function()need(phase=='grant_ready'and raw(0x101d,124)==source.inventory,'DELAYED_GRANT_ORDER');phase='grant';record('GRANT_BEGIN')end)
cb(c.bridge.grant_done,function()
 if not need(grantWrites==18,'NINE_INSERTIONS')then return end
 for i,id in ipairs({0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9})do if not need(r(0x101d+2*(i-1))==id and r(0x101e+2*(i-1))==1,'GRANTED_ITEMS')then return end end
 source.granted=raw(0x101d,124);phase='tail';tailFrame=frames;record('EXISTING_TEXT_EXIT_TAIL')
end)
add(function()if phase=='restore'or phase=='done'or phase=='stopping'then return end;if phase~='grant'then finish('FAIL_EARLY_OR_EXTERNAL_INVENTORY_WRITE')else grantWrites=grantWrites+1 end end,emu.callbackType.write,0x101d,0x1098,emu.cpuType.snes,emu.memType.snesWorkRam)
add(function()if phase=='body'then finish('FAIL_PLAYER_POSITION_WRITE')elseif phase=='prefix'then coordinateWrites=coordinateWrites+1 end end,emu.callbackType.write,0x100b,0x100c,emu.cpuType.snes,emu.memType.snesWorkRam)
add(function(a,v)
 if phase~='body'then return end;a=a&0xffff;local id=(a-0x1127)//2;if id<7 or id>15 then return end
 local old=r(a);if old==v then return end;local s=state();local nextpc=s['cpu.k']*65536+s['cpu.pc']
 if v==0x80 or old==0x80 then return end
 if not need(s['cpu.k']==1 and s['cpu.pc']>=0xc46f and s['cpu.pc']<0xc62b and math.abs(v-old)==1,'CARDINAL_NATIVE_WRITER')then return end;actorTiles[id]=actorTiles[id]+1
end,emu.callbackType.write,0x1135,0x1146,emu.cpuType.snes,emu.memType.snesWorkRam)
add(function()if phase=='body'then finish('FAIL_STACK_FLOOR')end end,emu.callbackType.write,0x1e00,0x1ea7,emu.cpuType.snes,emu.memType.snesWorkRam)
cb(0x008488,function()if phase=='body'then if not need(nmiDepth==0 and r(0x1980)==8,'NMI_DOMAIN')then return end;nmiDepth=1;nmi=nmi+1 end end)
cb(0x0084ab,function()if phase=='body'then if not need(nmiDepth==1 and state()['cpu.needNmi']==false,'NMI_RETURN')then return end;nmiDepth=0;rti=rti+1 end end)
for _,a in ipairs({0x00898f,0x00811b,0x00818a,0x008797,0x00980c,0x028000,0x01c0d6})do cb(a,function()if phase=='body'then if a==0x00898f then irq=irq+1 end;finish('FAIL_NONLOCAL_FIELD_EVENT')end end)end
for name,a in pairs({records=0x01cf0d,motion=0x01ceca,oam=0x01d299,draw=0x01d836})do cb(a,function()
 if phase~='tail'or rw(0x15e0)&0xfff~=0x15 then return end
 if name=='records'then records=records+1;record('DESTINATION_RECORDS')elseif name=='motion'then motionInit=motionInit+1 elseif name=='oam'then oamClear=oamClear+1 else destinationDraw=destinationDraw+1 end
end)end
cb(0x01c0da,function()
 if phase~='tail'then return end
 if not need(rw(0x15e0)==0x15 and rw(0x100b)==0x4e42 and r(0x10f9)==0x3d and rw(0x1ff10)==0 and r(0x129b)==0 and rw(0x180a)==0 and rw(0x18f6)==0,'NATIVE_EXIT_STATE')then return end
 if not need(records==1 and motionInit==1 and oamClear==1 and destinationDraw>0 and r(0x187c)==0x0e and rw(0x1135)==0x443f and r(0x1445)==0x11 and r(0x1464)==0x12 and raw(0x101d,124)==source.granted,'DESTINATION_RECONSTRUCTION')then return end
 if not need(rw(0x1702)==0x4f0f and rw(0x1706)==0x4f0f,'DESTINATION_NATIVE_BGM_PARAMETERS')then return end
 finish('PASS_UNIFIED_NINE_RETURN_COMPONENTS')
end)
emu.addEventCallback(function()if phase~='restore'and phase~='done'and phase~='stopping'then emu.setInput({a=phase=='tail'and(frames-tailFrame)%30<2,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
-- endFrame may only request an exec terminal callback; never create a savestate here.
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'or phase=='stopping'then return end;frames=frames+1
 if phase=='prefix'and frames>128 then finish('FAIL_PREFIX_FRAME_CAP')elseif phase=='body'and frames-bodyFrame>c.update_cap+2 then finish('FAIL_BODY_FRAME_CAP')elseif phase=='tail'and frames-tailFrame>256 then finish('FAIL_TAIL_FRAME_CAP')end
end,emu.eventType.endFrame)
local load;load=add(function()
 emu.removeMemoryCallback(load,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not need(ok,'RESTORE')then return end
 local q=assert(io.open(c.reference_ram,'rb'));local expected=q:read('*a');q:close();if not need(raw(0,0x20000)==expected,'LEGACY_ENTRY_RAM')then return end
 local s=state();if not need(s['cpu.k']==1 and s['cpu.pc']==0xc0d6 and s['cpu.x']==0x72 and rw(0x100b)==0x301e and rw(0x112b)==0x301d and r(0x11a0)==0x34 and r(0x10fc)==0 and r(0x10f9)==0x2d and rw(0x1ff10)==0,'PRE_GRANT_INPUT')then return end
 source={inventory=raw(0x101d,124)};if not need(source.inventory==string.rep(string.char(255),124),'ARTIFICIAL_EMPTY_BAG_LINEAGE')then return end
 phase='prefix';dspreg=emu.read(0xf2,emu.memType.spcMemory)&127;record('LEGACY_NPC_CALL_RESTORED')
end,emu.callbackType.exec,0,0xffffff)
