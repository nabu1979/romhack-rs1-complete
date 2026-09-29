-- Unit 6 bounded active-overlay lifetime fixture.
-- Starts from the reviewed 9/23 postbattle overlay conversation state.
-- At the first safe event-dispatch point, redirects only the active slot to a
-- private mini-script in expansion ROM. No persistent save is written.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_NATIVE_ABORT_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore'
local frame=0
local injected=false
local saw_b861=false
local parent_resurrected=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function hex(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function dump(name)
 local f=assert(io.open(cfg.output..'/'..name,'wb'))
 local t={} for a=0,0x1ffff do t[#t+1]=string.char(r(a)) end
 f:write(table.concat(t));f:close()
end
local function log(tag)
 local s=emu.getState()
 out:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tdepth=%02X\tptr=%02X:%04X\tend=%04X\tmode=%02X\tscope=%s\tbackup=%02X\tcontext=%s\n',
  frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],
  r(0x129b),r(0x129e),rw(0x129c),rw(0x129f),r(0x1684),hex(0x1ff10,2),r(0x1ff41),hex(0x129b,33)))
 out:flush()
end
local function finish(tag)
 if phase=='done'then return end
 log(tag);dump('final.ram')
 local f=assert(io.open(cfg.output..'/result.txt','w'))
 f:write(string.format('mode=%s\ninjected=%s\nsaw_b861=%s\nparent_resurrected=%s\nscope=%s\ndepth=%02X\n',cfg.mode,tostring(injected),tostring(saw_b861),tostring(parent_resurrected),hex(0x1ff10,2),r(0x129b)))
 f:close();phase='done';out:close();emu.stop()
end
local restore_cb;restore_cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(restore_cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 phase='run';log('RESTORED');dump('restored.ram')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)

-- A0A5 is the reviewed event interpreter dispatch point. The callback runs
-- before the instruction, so replacing the active slot here avoids changing
-- the in-progress text engine state in the source savestate.
emu.addMemoryCallback(function()
 if phase~='run'then return end
 if not injected and r(0x1ff10)==0x5a and r(0x1ff11)==0x03 and r(0x129b)==0 then
  log('INJECT_BEFORE')
  w(0x129c,cfg.ptr & 255);w(0x129d,(cfg.ptr>>8)&255);w(0x129e,0x22)
  w(0x129f,cfg.finish & 255);w(0x12a0,(cfg.finish>>8)&255)
  if cfg.scope_control then w(0x1ff10,0);w(0x1ff11,0) end
  if cfg.backup_fixture then
   for a=0x1ff20,0x1ff40 do w(a,(a-0x1ff20+0x40)&255) end
   w(0x1ff41,0x5a)
  end
  injected=true;log('INJECT_AFTER');dump('injected.ram')
 elseif saw_b861 and r(0x129e)==0x22 and rw(0x129c)>=cfg.ptr and rw(0x129c)<=cfg.finish then
  parent_resurrected=true;log('PARENT_RESURRECTED')
 end
 log('HOOK_A0A5')
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)

local hooks={
 [0x00a17f]='NATIVE_BEGIN', [0x00a184]='NATIVE_JSL', [0x01beb7]='NATIVE_INTERNAL',
 [0x00a188]='NATIVE_RETURN', [0x00a18d]='NATIVE_RESTORED', [0x00a0d2]='EVENT_CONTINUE',
 [0x00b385]='CALL_BEGIN', [0x00b399]='CALL_CHILD_CREATED', [0x009ff7]='RESOLVE_ENTRY', [0x00a01a]='RESOLVE_CORE',
 [0x00b861]='ABORT_B861', [0x00a154]='RETURN_UNWIND', [0x00a168]='RETURN_PARENT',
 [0x00a0de]='EVENT_EXIT', [0x009fb0]='FIELD_RETURN', [0x00893c]='FIELD_LOOP', [0x21b082]='WRAPPER_CLEAR_BEGIN', [0x21b096]='WRAPPER_CLEAR_DONE'
}
for addr,name in pairs(hooks)do
 emu.addMemoryCallback(function()
  if phase~='run'then return end
  if name=='ABORT_B861'then saw_b861=true end
  log(name)
  if name=='WRAPPER_CLEAR_DONE'then finish('FINISH') end
  if name=='FIELD_LOOP' and saw_b861 and r(0x1ff10)==0 and r(0x1ff11)==0 then finish('ABORT_FIELD_FINISH') end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end

emu.addEventCallback(function()
 if phase~='run'then return end
 -- The saved postbattle text is waiting for acknowledgement. Pulse A only
 -- until the A0A5 injection has occurred; the fixture itself then receives no input.
 emu.setInput({a=(not injected and (frame%30)<2)},0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end
 frame=frame+1
 if saw_b861 and cfg.finish_after_abort and frame>=5 then finish('ABORT_OBSERVED_FINISH'); return end
 if saw_b861 and r(0x1ff10)==0 and r(0x1ff11)==0 and frame>=5 then finish('ABORT_FIELD_FINISH'); return end
 if frame%60==0 then log('OBSERVE') end
 if frame>600 then finish('TIMEOUT') end
end,emu.eventType.endFrame)