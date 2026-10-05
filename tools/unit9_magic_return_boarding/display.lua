-- Display only from the captured post-boarding boundary. No setup writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local shared=dofile(c.capture_helper)
local active=false;local stopping=false;local depth=0;local frame=0;local actorDraw=0;local playerDraw=0;local displayFrames=0;local rendered=false;local inventory=nil;local boat=nil
local trace=assert(io.open(c.output..'/trace.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n,kind)local x={}for i=0,n-1 do x[#x+1]=string.char(emu.read(a+i,kind or emu.memType.snesWorkRam))end;return table.concat(x)end
local function out(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:close()end
local function add(fn,kind,a,z,memory)
 if kind==emu.callbackType.exec then return emu.addMemoryCallback(function(...)depth=depth+1;fn(...);depth=depth-1 end,kind,a,z,emu.cpuType.snes,memory or emu.memType.snesMemory)end
 return emu.addMemoryCallback(fn,kind,a,z,emu.cpuType.snes,memory or emu.memType.snesMemory)
end
local function log(tag)local s=emu.getState();trace:write(string.format('%d\t%s\t%02X:%04X\tSP=%04X\tpos=%04X\tBF=%02X\tDP05=%02X\tDP80=%02X\tqueue=%02X/%02X/%02X\tslot=%02X:%04X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],rw(0x100b),r(0x10fc),r(0x1805),r(0x1880),r(0xa300),r(0xa301),r(0xa302),r(0x129e),rw(0x129c)));trace:flush()end
local function hidden(a,kind)for k=0,3 do if emu.read(a+1+k*4,kind)~=0xf0 then return false end end;return true end
local function finish(tag)
 if stopping then return end;stopping=true;active=false
 local function terminal()
  assert(depth>0,'capture requires exec callback');log(tag)
  out('final.oam',raw(0,0x220,emu.memType.snesSpriteRam));local s=emu.getState();local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);local t={}for _,k in ipairs(keys)do t[#t+1]=k..'\t'..tostring(s[k])..'\n'end;out('final.state.tsv',table.concat(t))
  shared.capture(c.output,'final')
  shared.finish(c.output,string.format('{"result":%q,"frames":%d,"native_actor_draws":%d,"native_player_draws":%d,"display_frames_after_draw":%d,"hero":%d,"BF":%d,"B8B9":%d,"inventory_equal":%s,"boat_WRAM_group_preserved":%s,"boat_hardware_matches_WRAM":%s,"hero_WRAM_hidden":%s,"hero_hardware_hidden":%s,"setup_game_writes":0,"boarding_replay":false}\n',tag,frame,actorDraw,playerDraw,displayFrames,rw(0x100b),r(0x10fc),r(0x10f9),tostring(raw(0x101d,124)==inventory),tostring(raw(0x1a20,16)==boat),tostring(raw(0x20,16,emu.memType.snesSpriteRam)==raw(0x1a20,16)),tostring(hidden(0x1bf0,emu.memType.snesWorkRam)and hidden(0x1a50,emu.memType.snesWorkRam)),tostring(hidden(0x1f0,emu.memType.snesSpriteRam)and hidden(0x50,emu.memType.snesSpriteRam))),function()trace:close()end)
 end
 if depth>0 then terminal()else local token;token=add(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);terminal()end,emu.callbackType.exec,0,0xffffff)end
end
local function need(v,n)if not v then finish('FAIL_'..n);return false end;return true end
local function guard()return need(rw(0x100b)==0x301d and r(0x10fc)==3 and r(0x10fb)==3 and r(0x10f9)==0x2d and raw(0x101d,124)==inventory and rw(0x15e0)&0xfff==0xf4 and r(0x1805)==0 and r(0x1880)&0x80==0,'PROTECTED_STATE')end
add(function()if active then actorDraw=actorDraw+1;log('NATIVE_D836')end end,emu.callbackType.exec,0x01d836,0x01d836)
add(function()if active then playerDraw=playerDraw+1;log('NATIVE_D2DC');if actorDraw>0 then rendered=true end end end,emu.callbackType.exec,0x01d2dc,0x01d2dc)
for _,a in ipairs({0x01c056,0x01c07d})do add(function()if active then finish('FAIL_BOARDING_REPLAY')end end,emu.callbackType.exec,a,a)end
for _,v in ipairs({{0x100b,0x100c},{0x10fb,0x10fc},{0x101d,0x1098}})do add(function()if active then finish('FAIL_PROTECTED_WRITE')end end,emu.callbackType.write,v[1],v[2],emu.memType.snesWorkRam)end
add(function()
 if not active or r(0x129e)~=0x22 then return end
 if rw(0x129c)==0xc404 then log('UNFETCHED_NATIVE_DISPLAY_ENTRY')
 elseif rw(0x129c)==0xc408 then
  log('UNFETCHED_DISPLAY_TERMINAL');if not guard()then return end
  if not need(actorDraw>=1 and playerDraw>=1 and displayFrames>=1 and raw(0x1a20,16)==boat and raw(0x20,16,emu.memType.snesSpriteRam)==boat and hidden(0x1bf0,emu.memType.snesWorkRam)and hidden(0x1a50,emu.memType.snesWorkRam)and hidden(0x1f0,emu.memType.snesSpriteRam)and hidden(0x50,emu.memType.snesSpriteRam),'FRESH_OAM_OWNERSHIP')then return end
  finish('PASS_NATIVE_BOAT_DISPLAY_CONTINUATION')
 end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5)
emu.addEventCallback(function()if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
-- Only request a terminal action here; the capture itself always runs in exec.
emu.addEventCallback(function()if active then frame=frame+1;if rendered then displayFrames=displayFrames+1 end;if not guard()then return end;if frame>c.frame_cap then finish('FAIL_FRAME_CAP')end end end,emu.eventType.endFrame)
local load;load=add(function()
 emu.removeMemoryCallback(load,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not need(ok,'RESTORE')then return end
 local q=assert(io.open(c.reference_ram,'rb'));local expected=q:read('*a');q:close();if not need(raw(0,0x20000)==expected,'OWN_RAM')then return end
 local s=emu.getState();inventory=raw(0x101d,124);boat=raw(0x1a20,16)
 if not need(s['cpu.k']==0 and s['cpu.pc']==0xa0a5 and s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and rw(0x129c)==0xc404 and r(0x129e)==0x22 and rw(0x129f)==0xc442 and raw(0xa300,3)==string.char(0x11,0x30,0)and rw(0x1ff10)==0x215a,'UNFETCHED_POST_BOARDING_BOUNDARY')then return end
 if not guard()then return end;active=true;log('RESTORE_OWN_POST_BOARDING')
end,emu.callbackType.exec,0,0xffffff)
