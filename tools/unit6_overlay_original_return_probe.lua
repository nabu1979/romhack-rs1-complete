-- Unit 6 bounded overlay -> original child -> overlay parent return fixture.
-- Starts from the reviewed 9/23 postbattle active-overlay state and redirects the
-- active slot once at A0A5 to a private expansion-ROM mini-script.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_OVERLAY_ORIGINAL_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore'
local frame=0
local injected=false
local child_resolved=false
local child_returned=false
local parent_resumed=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function hex(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function slot(depth)
 local b=0x129c+depth*8
 return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))
end
local function dump(name)
 local f=assert(io.open(cfg.output..'/'..name,'wb'));local t={}
 for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 f:write(table.concat(t));f:close()
end
local function log(tag)
 local s=emu.getState();local depth=r(0x129b)
 out:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tdepth=%02X\tcurrent=%s\tmode=%02X\tscope=%s\tcontext=%s\n',
 frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],depth,slot(depth),r(0x1684),hex(0x1ff10,2),hex(0x129b,33)))
 out:flush()
end
local function finish(tag)
 if phase=='done'then return end
 log(tag);dump('final.ram')
 local f=assert(io.open(cfg.output..'/result.txt','w'))
 f:write(string.format('injected=%s\nchild_resolved=%s\nchild_returned=%s\nparent_resumed=%s\nscope=%s\ndepth=%02X\n',
  tostring(injected),tostring(child_resolved),tostring(child_returned),tostring(parent_resumed),hex(0x1ff10,2),r(0x129b)))
 f:close();phase='done';out:close();emu.stop()
end
local restore_cb;restore_cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(restore_cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 phase='run';log('RESTORED');dump('restored.ram')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)

-- Inject parent script before A0A5 executes. The parent is CPU 22:B900..B904:
-- opcode1B call original 002E, then opcode15 end.
emu.addMemoryCallback(function()
 if phase~='run'then return end
 local depth=r(0x129b)
 if not injected and depth==0 and r(0x1ff10)==0x5a and r(0x1ff11)==0x03 then
  log('INJECT_BEFORE')
  w(0x129c,cfg.ptr&255);w(0x129d,(cfg.ptr>>8)&255);w(0x129e,0x22)
  w(0x129f,cfg.finish&255);w(0x12a0,(cfg.finish>>8)&255)
  if cfg.scope_control then w(0x1ff10,0);w(0x1ff11,0)end
  injected=true;log('INJECT_AFTER');dump('injected.ram')
 elseif child_returned and depth==0 and r(0x129e)==0x22 and rw(0x129c)==cfg.ptr+3 and rw(0x129f)==cfg.finish then
  parent_resumed=true;log('PARENT_RESUMED')
 end
 log('HOOK_A0A5')
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)

local hooks={
 [0x00b385]='CALL_BEGIN',[0x00b399]='CALL_CHILD_CREATED',[0x009ff7]='RESOLVE_ENTRY',[0x00a01a]='RESOLVE_CORE',
 [0x00a154]='RETURN_UNWIND',[0x00a168]='RETURN_PARENT',[0x00a0de]='EVENT_EXIT',[0x009fb0]='FIELD_RETURN',
 [0x00b861]='ABORT_B861',[0x21b082]='WRAPPER_CLEAR_BEGIN',[0x21b096]='WRAPPER_CLEAR_DONE'
}
for addr,name in pairs(hooks)do
 emu.addMemoryCallback(function()
  if phase~='run'then return end
  if name=='RESOLVE_ENTRY' then
   local s=emu.getState();if s['cpu.x']==0x002e then child_resolved=true end
  elseif name=='RETURN_PARENT' and child_resolved then child_returned=true end
  log(name)
  if name=='WRAPPER_CLEAR_DONE'then finish('FINISH')end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end

emu.addEventCallback(function()
 if phase=='run'then emu.setInput({a=(frame%30)<2},0,0)end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end
 frame=frame+1
 if frame%60==0 then log('OBSERVE')end
 if frame>600 then finish('TIMEOUT')end
end,emu.eventType.endFrame)