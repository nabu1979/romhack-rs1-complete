-- Continue only a successfully captured own-ROM controller return; no game-state writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local shared=dofile(c.capture_helper)
local execDepth=0
local function addCallback(fn,kind,first,last,cpu,memory)
 if kind==emu.callbackType.exec then
  return emu.addMemoryCallback(function(...)execDepth=execDepth+1;fn(...);execDepth=execDepth-1 end,kind,first,last,cpu,memory)
 end
 return emu.addMemoryCallback(fn,kind,first,last,cpu,memory)
end
-- Capture is exec-only. endFrame may request completion, but must never save directly.
;local phase='restore';local frame=0;local returned=nil;local initial=nil
local calls={records=0,oam=0,motion=0,draw=0};local trace=assert(io.open(c.output..'/trace.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local q={}for i=0,n-1 do q[#q+1]=string.char(r(a+i))end;return table.concat(q)end
local function out(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:close()end
local function snapshot(n)
 assert(execDepth>0,'capture requires exec callback')
 shared.capture(c.output,n)
 local state=emu.getState();local keys={};for k in pairs(state)do keys[#keys+1]=k end;table.sort(keys);local z={}for _,k in ipairs(keys)do z[#z+1]=k..'\t'..tostring(state[k])..'\n'end;out(n..'.state.tsv',table.concat(z))
end
local function finish(tag)
 if phase=='done'or phase=='finish_pending'then return end;phase='finish_pending'
 local terminal;terminal=addCallback(function()
  emu.removeMemoryCallback(terminal,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  phase='done';trace:write(tag..'\n');trace:flush();snapshot(tag:sub(1,4)=='FAIL'and'failure'or'final')
  shared.finish(c.output,string.format('{"result":%q,"frames":%d,"record_loads":%d,"oam_clears":%d,"motion_initializations":%d,"destination_draws":%d,"map":%d,"hero":%d,"B8B9":%d,"scope":%d,"depth":%d,"mode":%d,"request_mode":%d,"request_flags":%d,"setup_game_writes":0}\n',tag,frame,calls.records,calls.oam,calls.motion,calls.draw,rw(0x15e0),rw(0x100b),r(0x10f9),rw(0x1ff10),r(0x129b),r(0x1684),rw(0x180a),rw(0x18f6)),function()trace:close()end)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function need(v,n)if not v then finish('FAIL_'..n);return false end;return true end
local function record(tag)local s=emu.getState();trace:write(string.format('%d\t%s\t%02X:%04X\tSP=%04X\tmap=%04X\tcount=%02X\tDP80=%02X\tactor07=%04X/%02X/%02X/%04X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],rw(0x15e0),r(0x187c),r(0x1880),rw(0x1135),r(0x1445),r(0x1464),rw(0x148a)));trace:flush()end
for name,a in pairs({records=0x01cf0d,oam=0x01d299,motion=0x01ceca,draw=0x01d836})do addCallback(function()
 if phase=='restore'or phase=='done'or rw(0x15e0)&0xfff~=0x15 then return end
 calls[name]=calls[name]+1;if calls[name]==1 then record('NATIVE_'..name)end
 if name=='records'then need(r(0x1880)&0x80==0 and r(0x187c)==6,'MAP_RECONSTRUCTION_ENTRY')end
end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
addCallback(function()
 if phase=='restore'or phase=='done'or rw(0x15e0)&0xfff~=0x15 then return end
 if not need(raw(0x1a00,0x200)==string.rep('\0',0x200)and raw(0x1c00,0x20)==string.rep('\0',0x20),'NATIVE_OAM_CLEAR')then return end;record('OAM_CLEARED')
end,emu.callbackType.exec,0x01bd38,0x01bd38,emu.cpuType.snes,emu.memType.snesMemory)
addCallback(function()
 if phase~='tail'then return end
 if not need(rw(0x15e0)==0x15 and rw(0x100b)==0x4e42 and r(0x10f9)==0x3d and rw(0x1ff10)==0,'NATIVE_RETURN')then return end
 if not need(calls.records==1 and calls.oam==1 and calls.motion==1,'RECONSTRUCTION_CALLS')then return end
 if not need(rw(0x1135)==0x443f and r(0x1445)==0x11 and r(0x1464)==0x12 and rw(0x148a)==0xff and rw(0x14c8)==0 and rw(0x1506)==0,'REBUILT_ACTOR07')then return end
 if not need(raw(0x101d,124)==initial.inventory,'INVENTORY_PRESERVED')then return end
 returned=frame;record('NPC_RETURN');snapshot('npc_return');phase='idle'
end,emu.callbackType.exec,0x01c0da,0x01c0da,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'then return end;emu.setInput({a=phase=='tail'and frame%30<2,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'then return end;frame=frame+1
 if frame>700 then finish('FAIL_FRAME_CAP');return end
 if phase=='idle'and frame-returned>=30 then
  if not need(r(0x129b)==0 and r(0x1684)==0 and rw(0x180a)==0 and rw(0x18f6)==0 and rw(0x1ff10)==0,'IDLE_QUIESCENCE')then return end
  finish('PASS_NATIVE_DESTINATION_RECONSTRUCTION')
 end
end,emu.eventType.endFrame)
local token;token=addCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not need(ok,'LOAD')then return end
 local ref=assert(io.open(c.reference_ram,'rb'));local expected=ref:read('*a');ref:close();if not need(raw(0,0x20000)==expected,'OWN_STATE_RAM')then return end
 local s=emu.getState();if not need(s['cpu.k']==0x21 and s['cpu.pc']==0xe29e and s['cpu.sp']==0x1f06 and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and rw(0x129c)==0xc639 and rw(0x129f)==0xc67d,'OWN_RETURN_BOUNDARY')then return end
 if not need(rw(0x1135)==(c.side=='candidate'and 0x2e1e or 0x2e1d)and rw(0x14c8)==0 and rw(0x1506)==0 and r(0x116c)==(c.side=='candidate'and 2 or 1),'POSITIVE_SOURCE')then return end
 initial={inventory=raw(0x101d,124)};phase='tail';record('RESTORE_OWN_POSITIVE_RETURN');snapshot('source')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
