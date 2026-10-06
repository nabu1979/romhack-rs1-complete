-- Forward cold boot / native LOAD; optional explicitly declared historical combat fixture only.
local cfg=dofile(assert(os.getenv('RS1_UNIT10_JOB')))
local phase=cfg.state and'restore'or'run';local frame=0;local loads=0;local loaded=nil;local preview=nil
local started=nil;local talk=nil;local wait=nil;local battle=nil;local returned=nil;local reset_request=nil;local bootbase=0;local private_frame=nil
local counts={};local rows={};local legacy={};local writes={};local snaps={};local setup={};local combat_prepared=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function file(n,data)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(data);f:close()end
local function log(tag)
 local s=emu.getState();rows[#rows+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tstack=%s\tdepth=%02X\tslot=%s\tscope=%s\tcontext=%s\tresult=%s\tB8B9=%02X\tmap=%s\txy=%s\tnpc=%02X\tcommand=%s\tvm=%s\tmusic=%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(s['cpu.sp']+1,24),r(0x129b),raw(0x129c,8),raw(0x1ff10,2),raw(0x1ff00,16),raw(0x15f2,2),r(0x10f9),raw(0x15e0,2),raw(0x100b,2),r(0x15f9),raw(0x15f0,2),raw(0x126f,3),raw(0x1700,12))
end
local function snap(n)
 file(n..'.mss',emu.createSavestate());local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end;file(n..'.ram',table.concat(t));file(n..'.png',emu.takeScreenshot())
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function fixture_write(a,v,label)setup[#setup+1]=string.format('%d\t%s\t%05X\t%02X\t%02X\n',frame,label,a,r(a),v&255);emu.write(a,v&255,emu.memType.snesWorkRam)end
local function fixture_word(a,v,label)fixture_write(a,v,label);fixture_write(a+1,v>>8,label)end
local firstreads={};local priorwrites={};local sampled={}
local function flush()file('trace.tsv',table.concat(rows));file('legacy.tsv',table.concat(legacy));file('lifetime.tsv',table.concat(writes));file('first_reads.tsv',table.concat(firstreads));file('setup.tsv',table.concat(setup))end
for _,range in ipairs({{0x1760,0x1761},{0xa4e2,0xa4ef}})do
 emu.addMemoryCallback(function(a,v)local k=a&0x1ffff;local st=emu.getState();priorwrites[k]=string.format('%d:%02X:%04X:%02X',frame,st['cpu.k'],st['cpu.pc'],v)end,emu.callbackType.write,range[1],range[2],emu.cpuType.snes,emu.memType.snesWorkRam)
 emu.addMemoryCallback(function(a,v)local k=a&0x1ffff;if sampled[k]then return end;sampled[k]=true;local st=emu.getState();local wc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.writeCount);firstreads[#firstreads+1]=string.format('%d\t%05X\t%02X\t%02X:%04X\twrites=%d\tprior=%s\tX=%04X\tD=%04X\tDB=%02X\n',frame,k,v,st['cpu.k'],st['cpu.pc'],wc[k],priorwrites[k]or'none',st['cpu.x'],st['cpu.d'],st['cpu.dbr'])end,emu.callbackType.read,range[1],range[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
local function finish(reason)
 phase='saving';log(reason);snap('final');flush()
 local c={}for k,v in pairs(counts)do c[#c+1]=string.format('"%s":%d',k,v)end;table.sort(c)
 file('result.json',string.format('{"result":"%s","frames":%d,"loads":%d,"scope":"%s","B8B9":%d,"counts":{%s}}\n',reason,frame,loads,raw(0x1ff10,2),r(0x10f9),table.concat(c,',')));phase='done';emu.stop()
end
if cfg.state then later(function()local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();loaded=0;phase='run';log('SAME_ROM_CONTINUATION');snap('continuation');flush()end)end
for _,kind in ipairs({emu.callbackType.read,emu.callbackType.write})do emu.addMemoryCallback(function(a,v)
 if phase~='run'then return end
 local s=emu.getState();legacy[#legacy+1]=string.format('%d\t%s\t%05X\t%02X\t%02X:%04X\n',frame,kind==emu.callbackType.read and'read'or'write',a,v,s['cpu.k'],s['cpu.pc'])
end,kind,0x1ff20,0x1ff41,emu.cpuType.snes,emu.memType.snesWorkRam)end
emu.addMemoryCallback(function(a,v)
 if phase~='run'then return end
 local s=emu.getState();writes[#writes+1]=string.format('%d\t%05X\t%02X\t%02X:%04X\n',frame,a,v,s['cpu.k'],s['cpu.pc'])
end,emu.callbackType.write,0x1ff00,0x1ff11,emu.cpuType.snes,emu.memType.snesWorkRam)
emu.addMemoryCallback(function(a,v)if phase=='run'then local st=emu.getState();setup[#setup+1]=string.format('%d\tNATIVE_RESULT_WRITE\t%06X\t%02X\tpc=%02X:%04X vm=%s\n',frame,a,v,st['cpu.k'],st['cpu.pc'],raw(0x126f,3))end end,emu.callbackType.write,0x15f2,0x15f3,emu.cpuType.snes,emu.memType.snesWorkRam)
local hooks={[0x008797]='LOAD',[0x21b000]='SHERYL',[0x01c0d6]='NPC_CONTACT',[0x01c0da]='FIELD_RETURN',[0x028000]='BATTLE',[0x208400]='STARTUP',[0x02c001]='CLEANUP',[0x01c139]='NPC_KEEP',[0x21c200]='AWARD',[0x21be56]='STORAGE',[0x00818a]='RESET',[0x248004]='MUSIC'}
for addr,tag in pairs(cfg.hooks or{})do hooks[tonumber(addr)]=tag end
for addr,tag in pairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end;counts[tag]=(counts[tag]or 0)+1;log(tag)
 if tag=='SHERYL'or cfg.original and tag=='NPC_CONTACT'then started=frame end
 if tag=='BATTLE'then battle=frame
  if (cfg.fixture=='legacy_victory'or cfg.fixture=='legacy_escape')then
   snap('before_equipment');local eq={255,255,129,1,255,255,255,255,255,255,255,255,255,255,4,15,8,0,255,255,255,255,255,255,255,255,255,255,255,255}
   for i,v in ipairs(eq)do fixture_write(0x44+i,v,'existing_equipment_recipe')end;snap('after_equipment')
  end
 end
 if tag=='PRIVATE_CALL'then private_frame=frame end
 if tag=='FIELD_RETURN'and started then returned=frame end
 if tag=='RESET'and battle and not reset_request then returned=frame;counts.DEFEAT=1 end
 if tag=='LOAD'then
  loads=loads+1;local index=loads;local sp=emu.getState()['cpu.sp'];local ret=(rw(sp+1)+1)&65535
  local cb;cb=emu.addMemoryCallback(function()
   if phase~='run'or emu.getState()['cpu.sp']~=sp+2 then return end
   emu.removeMemoryCallback(cb,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory);log('LOAD_RETURN_'..index)
   if index%4==3 then preview=frame elseif index%4==0 then loaded=frame;snap('loaded_'..index);flush()end
  end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
 end
 if tag=='CONVERSATION_RETURN'or tag=='PRIVATE_CALL'or tag=='PRIVATE_RETURN'or tag=='BATTLE'or tag=='NPC_KEEP'then
  if not snaps[tag]then snaps[tag]=true;snap(tag);flush()end
 end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()
 if phase~='run'or wait or r(0x1ff10)~=0x5a or r(0x1ff11)~=1 then return end
 local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))~=2 then return end
 wait=frame;log('CHOICE_WAIT');snap('choice');flush()
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
local function sheryl()
 for n=0,30 do if r(0x145d+n)==0x48 and rw(0x147c+n*2)==0xff and (r(0x1165+n)&0x40)==0 then return 0x1127+n*2 end end
 return nil
end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not loaded then
  if preview then local t=frame-preview;inp.a=t>=80 and t<82 or t>=140 and t<142
  else local t=frame-bootbase;inp.a=t>=60 and t<482 and t%60<2 end
 elseif cfg.mode~='load'and not returned and not reset_request then
  if not started then
   local t=frame-loaded;inp.up=t>=160 and t<162
   local n=sheryl();if not talk and t>=190 and n and r(n)==r(0x100b)and r(n+1)+2==r(0x100c)then talk=frame;log('FRONT_A')end
   inp.a=talk and frame-talk<2 or false
  elseif not battle then
   if wait and r(0x1ff11)==1 then local t=frame-wait;inp.down=cfg.mode=='decline'and t>=8 and t<10;inp.a=cfg.mode~='idle'and t>=22 and t<24
   elseif wait then inp.a=cfg.mode~='idle'and frame-wait>=50 and(frame-wait)%30<2
   else inp.a=frame-started>=15 and(frame-started)%30<2 end
  elseif cfg.mode=='escape'then
   local t=frame-battle;inp.right=t>=210 and t<212;inp.down=t>=270 and t<272;inp.a=t>=330 and(t-330)%45<2
  elseif cfg.mode=='defeat'or cfg.mode=='victory'then
   local t=frame-battle;inp.right=t>=240 and t<242 or t>=300 and t<302;inp.a=t>=360 and t%45<2
  end
 end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 local reason=nil
 if (cfg.fixture=='legacy_victory'or cfg.fixture=='legacy_escape')and battle and frame-battle>=180 and not combat_prepared then
  combat_prepared=true;phase='pending';later(function()
   assert(rw(0x17010)==40000 and r(0x1ff04)==0xa5 and r(0x1ff05)==1 and r(0x1ff06)==9,'Owned initialized full-max-HP battle required')
   snap('before_combat_fixture');fixture_word(0x1600e,999,'existing_combat_recipe');fixture_word(0x16010,999,'existing_combat_recipe')
   for k=0,7 do local v=k==3 and 4 or 99;fixture_write(0x16016+k,v,'existing_combat_recipe');fixture_write(0x1601e+k,v,'existing_combat_recipe')end
   fixture_write(0x16054,15,'existing_combat_recipe');fixture_word(0x1700e,cfg.fixture=='legacy_victory'and 50 or 40000,'existing_combat_recipe');fixture_write(0x1ff08,83,'existing_combat_rng');fixture_write(0x1ff09,9,'existing_combat_rng')
   snap('after_combat_fixture');flush();phase='run'
  end);return
 end
 local reset_due=cfg.mode=='reset_pending'and private_frame and frame-private_frame>=1 or cfg.mode=='reset_battle'and battle and frame-battle>=180
 if reset_due and not reset_request then reset_request=frame;bootbase=frame;loaded=nil;preview=nil;log('CONSOLE_RESET');flush();emu.reset()end
 if reset_request and loads>=8 and loaded and frame-loaded>=180 then reason='INTERRUPTED_COLD_LOAD_FIELD'
 elseif cfg.mode=='load'and loaded and frame-loaded>=180 then reason='COLD_LOAD_FIELD'
 elseif cfg.mode=='accept'and battle and frame-battle>=180 then reason='OWNED_BATTLE_STARTED'
 elseif cfg.mode=='idle'and wait and frame-wait>=90 then reason='CHOICE_IDLE'
 elseif returned and frame-returned>=60 then reason=counts.DEFEAT and'DEFEAT_RESET'or'FIELD_RETURN'
 elseif frame>=cfg.frames then reason='FRAME_LIMIT'end
 if reason then phase='pending';later(function()finish(reason)end)end
end,emu.eventType.endFrame)
