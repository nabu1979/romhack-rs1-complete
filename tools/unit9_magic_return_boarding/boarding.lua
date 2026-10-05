-- One native boarding primitive. No observer game-state writes or forced PC changes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local shared=dofile(c.capture_helper)
local execDepth=0;local active=false;local stopping=false;local frame=0
local entered=0;local preMove=0;local returned=0;local rendered=0;local displayed=0;local returnedFrame=-1;local coordinateWrites=0;local bfWrites=0
local trace=assert(io.open(c.output..'/trace.tsv','w'));local initialInventory=nil
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function write(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:close()end
local function add(fn,kind,a,z,memory)
 if kind==emu.callbackType.exec then return emu.addMemoryCallback(function(...)execDepth=execDepth+1;fn(...);execDepth=execDepth-1 end,kind,a,z,emu.cpuType.snes,memory or emu.memType.snesMemory)end
 return emu.addMemoryCallback(fn,kind,a,z,emu.cpuType.snes,memory or emu.memType.snesMemory)
end
local function log(tag)
 local s=emu.getState();trace:write(string.format('%d\t%s\t%02X:%04X\tSP=%04X\tD=%04X\tDB=%02X\tA=%04X\tX=%04X\tpos=%04X\tBF=%02X\tboat=%04X/%02X\tDP05=%02X\tDP80=%02X\tslot=%02X:%04X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],s['cpu.d'],s['cpu.dbr'],s['cpu.a'],s['cpu.x'],rw(0x100b),r(0x10fc),rw(0x112b),r(0x1167),r(0x1805),r(0x1880),r(0x129e),rw(0x129c)));trace:flush()
end
local function finish(tag)
 if stopping then return end;stopping=true;active=false
 local function terminal()
  assert(execDepth>0,'capture must run only in an exec callback');log(tag)
  local s=emu.getState();local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);local a={}for _,k in ipairs(keys)do a[#a+1]=k..'\t'..tostring(s[k])..'\n'end;write('final.state.tsv',table.concat(a))
  shared.capture(c.output,'final')
  shared.finish(c.output,string.format('{"result":%q,"frames":%d,"boarding_entries":%d,"native_move_entries":%d,"boarding_returns":%d,"draw_calls_after_boarding":%d,"displayed_frames_after_draw":%d,"coordinate_writes":%d,"BF_writes":%d,"hero":%d,"BF":%d,"B8B9":%d,"inventory_equal":%s,"player_motion":%d,"setup_game_writes":0}\n',tag,frame,entered,preMove,returned,rendered,displayed,coordinateWrites,bfWrites,rw(0x100b),r(0x10fc),r(0x10f9),tostring(initialInventory==raw(0x101d,124)),r(0x1805)),function()trace:close()end)
 end
 if execDepth>0 then terminal()else local token;token=add(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);terminal()end,emu.callbackType.exec,0,0xffffff)end
end
local function need(v,n)if not v then finish('FAIL_'..n);return false end;return true end
local function unchanged()
 return need(raw(0x101d,124)==initialInventory and r(0x10f9)==0x2d and rw(0x15e0)&0xfff==0xf4,'PROTECTED_FIELDS')
end
add(function()
 if not active then return end;entered=entered+1;log('NATIVE_C056')
 need(entered==1 and rw(0x15f0)==0xf93 and r(0x10fc)==0 and rw(0x100b)==0x301e and rw(0x112b)==0x301d and r(0x1167)&0x40==0 and r(0x11a0)&0x30==0x30 and r(0x1805)==0,'BOARDING_ENTRY');unchanged()
end,emu.callbackType.exec,0x01c056,0x01c056)
add(function()if active then preMove=preMove+1;log('NATIVE_C07D');need(preMove==1,'ONE_NATIVE_MOVE')end end,emu.callbackType.exec,0x01c07d,0x01c07d)
add(function()if active then log('NATIVE_MOVE_DRAINED');need(rw(0x100b)==0x301d and r(0x1805)==0 and r(0x10fc)==0,'NATIVE_MOVE_FINISH')end end,emu.callbackType.exec,0x01c060,0x01c060)
add(function()
 if not active then return end;returned=returned+1;returnedFrame=frame;log('NATIVE_BF_COMMITTED')
 need(returned==1 and r(0x10fc)==3 and r(0x10fb)==3 and rw(0x100b)==0x301d and r(0x1805)==0,'BOARDING_RETURN');unchanged()
end,emu.callbackType.exec,0x01c076,0x01c076)
add(function()if active and returned>0 then rendered=rendered+1;if rendered==1 then log('NATIVE_ACTOR_DRAW_AFTER_BF')end end end,emu.callbackType.exec,0x01d836,0x01d836)
add(function(a,v)if active then coordinateWrites=coordinateWrites+1;log(string.format('NATIVE_PLAYER_WRITE_%04X_%02X',a,v));need(entered==1 and returned==0,'PLAYER_WRITE_PHASE')end end,emu.callbackType.write,0x100b,0x100c,emu.memType.snesWorkRam)
add(function(a,v)if active then bfWrites=bfWrites+1;log(string.format('NATIVE_BF_WRITE_%04X_%02X',a,v));need(entered==1 and returned==0 and v==3,'BF_WRITE_PHASE')end end,emu.callbackType.write,0x10fb,0x10fc,emu.memType.snesWorkRam)
add(function()if active then finish('FAIL_INVENTORY_WRITE')end end,emu.callbackType.write,0x101d,0x1098,emu.memType.snesWorkRam)
add(function()
 if not active or r(0x129e)~=0x22 then return end
 if rw(0x129c)==0xc400 then log('PRE_GRANT_C400');need(raw(0x101d,124)==initialInventory and rw(0x129f)==0xc442 and rw(0x1ff10)==0x215a,'PRE_GRANT_SCRIPT')
 elseif rw(0x129c)==0xc404 then
  log('WAIT_FINISHED_UNFETCHED_SENTINEL')
  if not unchanged()then return end
  if not need(entered==1 and preMove==1 and returned==1 and coordinateWrites>=1 and bfWrites==2 and rendered>=1 and displayed>=1 and frame>returnedFrame and r(0x10fc)==3 and rw(0x100b)==0x301d and r(0x1805)==0,'VISIBLE_FINISH')then return end
  finish('PASS_NATIVE_BOARDING_DISPLAY')
 end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5)
emu.addEventCallback(function()if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
-- endFrame only requests completion. Savestate creation is guarded by execDepth.
emu.addEventCallback(function()
 if not active then return end;frame=frame+1;if rendered>0 then displayed=displayed+1 end
 if not unchanged()then return end;if frame>c.frame_cap then finish('FAIL_FRAME_CAP')end
end,emu.eventType.endFrame)
local load;load=add(function()
 emu.removeMemoryCallback(load,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not need(ok,'RESTORE')then return end
 local ref=assert(io.open(c.reference_ram,'rb'));local expected=ref:read('*a');ref:close();if not need(raw(0,0x20000)==expected,'EXACT_SOURCE_RAM')then return end
 local s=emu.getState();if not need(s['cpu.k']==1 and s['cpu.pc']==0xc0d6 and s['cpu.x']==0x72,'PRE_RESOLVER_NPC_CALL')then return end
 initialInventory=raw(0x101d,124)
 if not need(initialInventory==string.rep(string.char(255),124)and r(0x10f9)==0x2d and rw(0x1ff10)==0 and r(0x10fc)==0 and rw(0x100b)==0x301e and rw(0x112b)==0x301d and r(0x1167)==0xa4 and r(0x11a0)==0x34 and r(0x1805)==0 and r(0x1880)&0x80==0 and rw(0x15e0)&0xfff==0xf4,'EXPLICIT_LEGACY_ENTRY_GUARDS')then return end
 active=true;log('RESTORED_PRE_GRANT_LEGACY_ENTRY');write('entry.png',emu.takeScreenshot())
end,emu.callbackType.exec,0,0xffffff)
