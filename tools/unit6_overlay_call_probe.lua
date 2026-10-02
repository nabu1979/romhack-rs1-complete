-- Read-only observer after a single fixture initialization at A0A5.
-- No CPU mutation, source token, or resolver/return RAM injection.
local cfg=dofile(assert(os.getenv('RS1_ISSUE4_JOB')))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore';local frame=0;local injected=false;local resumed=0
local calls=0;local resolves=0;local installs=0;local unwinds=0
local snapshots={};local writes=assert(io.open(cfg.output..'/slot_writes.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function hex(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function slot(d)local b=0x129c+d*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function dump(name)
 local f=assert(io.open(cfg.output..'/'..name,'wb'));local t={}
 for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 f:write(table.concat(t));f:close()
end
local function log(tag,snapshot)
 local s=emu.getState();local d=r(0x129b)
 local source=rw(0x129c)-(tag=='CALL_BEGIN'and 0 or 3)
 local source_cpu=(r(0x129e)<<16)|(source&0xffff)
 local source_bytes={}
 for i=0,2 do source_bytes[#source_bytes+1]=string.format('%02X',emu.read(source_cpu+i,emu.memType.snesMemory))end
 out:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tdepth=%02X\tcurrent=%s\tparent=%s\tchild=%s\tmode=%02X\tscope=%s\tdp1c=%04X\tdp1f=%04X\tcontext=%s\n',
 frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],d,slot(d),slot(0),slot(1),r(0x1684),hex(0x1ff10,2),rw(0x121c),rw(0x121f),hex(0x129b,33)))
 out:flush()
 if tag=='CALL_BEGIN'or tag=='A01A'then
  local f=assert(io.open(cfg.output..'/'..tag..'_source.txt','w'))
  f:write(string.format('observed_source=%06X\nobserved_bytes=%s\n',source_cpu,table.concat(source_bytes)));f:close()
 end
 if snapshot and not snapshots[tag] then dump(tag..'.ram');snapshots[tag]=true end
end
local function finish(tag)
 if phase=='done'then return end
 log(tag,true)
 local f=assert(io.open(cfg.output..'/result.txt','w'))
 f:write(string.format('termination=%s\ninjected=%s\ncalls=%d\nresolves=%d\ninstalls=%d\nunwinds=%d\nparent_resumes=%d\n',tag,tostring(injected),calls,resolves,installs,unwinds,resumed));f:close()
 phase='done';out:close();writes:close();emu.stop()
end
local restore_cb;restore_cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(restore_cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 phase='run';log('RESTORED',true)
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)

emu.addMemoryCallback(function()
 if phase~='run'then return end
 local depth=r(0x129b)
 if not injected and depth==0 and r(0x1ff10)==0x5a and r(0x1ff11)==3 then
  log('INJECT_BEFORE',true)
  w(0x129c,cfg.ptr&255);w(0x129d,(cfg.ptr>>8)&255);w(0x129e,cfg.bank)
  w(0x129f,cfg.finish&255);w(0x12a0,(cfg.finish>>8)&255)
  if cfg.inactive then w(0x1ff10,0);w(0x1ff11,0)end
  injected=true;log('INJECT_AFTER',true)
 elseif injected and unwinds==1 and depth==0 and rw(0x129c)==cfg.ptr+3 and r(0x129e)==cfg.bank then
  resumed=resumed+1;log('PARENT_RESUMED',true)
 end
 log('DISPATCH',true)
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)

local hooks={
 [0x00b385]='CALL_BEGIN',[0x00b38e]='ARGUMENTS_READ',[0x00b392]='CURSOR_ADVANCED',
 [0x00b397]='DEPTH_INCREMENT_BEGIN',[0x00b399]='CALL_CHILD_CREATED',
 [0x009ff7]='RESOLVE_ENTRY',[0x00a01a]='A01A',[0x21be00]='HELPER_ENTRY',
 [cfg.install]='INSTALL_BEGIN',[cfg.delegate]='HELPER_DELEGATE',
 [0x21b200]='EXISTING_RESOLVER',[0x00a01f]='ORIGINAL_FORWARD',
 [0x00a070]='RESOLVE_DONE',[0x00a154]='RETURN_UNWIND',[0x00a168]='RETURN_PARENT',
 [0x00a0de]='EVENT_EXIT',[0x009fb0]='FIELD_RETURN',[0x00b861]='ABORT',
 [0x21b082]='ROOT_CLEAR_BEGIN',[0x21b096]='ROOT_CLEAR_DONE'
}
for addr,name in pairs(hooks)do
 emu.addMemoryCallback(function()
  if phase~='run' or not injected then return end
  if name=='CALL_BEGIN'then calls=calls+1 end
  if name=='A01A'then resolves=resolves+1 end
  if name=='INSTALL_BEGIN'then installs=installs+1 end
  if name=='RETURN_UNWIND'then unwinds=unwinds+1 end
  log(name,true)
  if name=='EXISTING_RESOLVER'and cfg.stop_delegate then finish('DELEGATED')end
  if name=='ABORT'then finish('UNEXPECTED_ABORT')end
  if name=='ROOT_CLEAR_DONE'then finish('FINISH')end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
-- These record actual CPU writes; they never alter a callback value or RAM.
emu.addMemoryCallback(function(address,value)
 if phase~='run' or not injected then return end
 local s=emu.getState()
 writes:write(string.format('%d\t%02X:%04X\t%06X\t%02X\n',frame,s['cpu.k'],s['cpu.pc'],address,value&255));writes:flush()
end,emu.callbackType.write,0x00129b,0x0012b3,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase=='run'then emu.setInput({a=(frame%30)<2},0,0)end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end
 frame=frame+1
 if frame>600 then finish('TIMEOUT')end
end,emu.eventType.endFrame)
