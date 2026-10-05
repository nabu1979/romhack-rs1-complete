-- Bounded legacy-contact compatibility probe. No game-state writes or input injection.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local shared=dofile(c.capture_helper);local execDepth=0
local function addCallback(fn,kind,first,last,cpu,memory)
 if kind==emu.callbackType.exec then return emu.addMemoryCallback(function(...)execDepth=execDepth+1;fn(...);execDepth=execDepth-1 end,kind,first,last,cpu,memory)end
 return emu.addMemoryCallback(fn,kind,first,last,cpu,memory)
end
local active=false;local frames=0;local writes=0;local forbidden=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function write(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:close()end
local function memory(kind,n)local out={}for a=0,n-1 do out[#out+1]=string.char(emu.read(a,assert(emu.memType[kind],kind)))end;return table.concat(out)end
local function capture(tag)
 assert(execDepth>0,'capture requires exec callback')
 local state=emu.getState();local keys={};for k in pairs(state)do keys[#keys+1]=k end;table.sort(keys)
 local out={}for _,k in ipairs(keys)do out[#out+1]=k..'\t'..tostring(state[k])..'\n'end;write(tag..'.state.tsv',table.concat(out))
 write(tag..'.ram',memory('snesWorkRam',0x20000));write(tag..'.vram',memory('snesVideoRam',0x10000))
 write(tag..'.cgram',memory('snesCgRam',0x200));write(tag..'.oam',memory('snesSpriteRam',0x220))
 shared.capture(c.output,tag)
end
local function finish(tag)
 if execDepth==0 then
  active=false;local terminal;terminal=addCallback(function()
   emu.removeMemoryCallback(terminal,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);finish(tag)
  end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);return
 end
 active=false;capture('entry')
 shared.finish(c.output,string.format('{"result":%q,"frames":%d,"cpu_writes":%d,"forbidden_reads":%d,"setup_game_writes":0}\n',tag,frames,writes,forbidden),function()end)
end
for _,z in ipairs(c.changed_bus_spans)do
 for _,kind in ipairs({emu.callbackType.exec,emu.callbackType.read})do
  addCallback(function(a)if active then forbidden=forbidden+1;finish(string.format('FAIL_CHANGED_ROM_%06X',a))end end,kind,z[1],z[2],emu.cpuType.snes,emu.memType.snesMemory)
 end
end
addCallback(function()if active then writes=writes+1 end end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
addCallback(function()
 if not active or c.mode~='advance'then return end
 if r(0x129b)==0 and r(0x129e)==0x22 and rw(0x129c)==0xc400 then
  assert(rw(0x129f)==0xc442 and rw(0x15e0)&0xfff==0xf4 and rw(0x100b)==0x301e)
  assert(r(0x1880)&0x80==0 and r(0x1407)==0 and rw(0x14c8)==0 and rw(0x1506)==0)
  assert(r(0x1ff10)==0x5a and r(0x1ff11)==0x21 and r(0x10f9)==0x2d)
  finish('CURRENT_OR_LEGACY_UNFETCHED_RETURN_C400')
 end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if active then frames=frames+1;if frames>8 then finish('FAIL_ENTRY_FRAME_CAP')end end end,emu.eventType.endFrame)
local token;token=addCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local q=assert(io.open(c.reference_ram,'rb'));local expected=q:read('*a');q:close();assert(#expected==0x20000)
 for a=0,0x1ffff do assert(r(a)==expected:byte(a+1),'legacy RAM restore mismatch')end
 local state=emu.getState();assert(state['cpu.k']==1 and state['cpu.pc']==0xc0d6 and state['cpu.x']==0x72,'natural NPC_CALL source')
 assert(rw(0x15e0)&0xfff==0xf4 and rw(0x100b)==0x301e and r(0x10f9)==0x2d)
 active=true;if c.mode=='restore'then finish('LEGACY_CONTACT_RESTORE_ZERO_STEPS')end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
