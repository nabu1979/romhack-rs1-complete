-- Zero-step auxiliary only. Capture is permitted only inside this exec callback.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local shared=dofile(c.capture_helper)
local frames=0;local token
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function stop(tag)shared.finish(c.output,string.format('{"result":%q,"emulated_frames":%d,"setup_game_writes":0,"new_field_replay":false}\n',tag,frames),function()end)end
-- An endFrame callback never captures or creates a savestate.
emu.addEventCallback(function()frames=frames+1 end,emu.eventType.endFrame)
token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not ok then stop('FAIL_RESTORE');return end
 local ref=assert(io.open(c.reference_ram,'rb'));local expected=ref:read('*a');ref:close();local s=emu.getState()
 if raw(0,0x20000)~=expected or s['cpu.k']~=1 or s['cpu.pc']~=0xc0da or s['cpu.sp']~=0x1f14 or s['cpu.d']~=0x1200 or s['cpu.dbr']~=0 or s['cpu.ps']~=0x22 then stop('FAIL_BOUNDARY');return end
 if rw(0x15e0)~=0x15 or rw(0x100b)~=0x4e42 or r(0x10f9)~=0x3d or rw(0x1ff10)~=0 then stop('FAIL_FIELDS');return end
 local keys={};for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);local out={}for _,k in ipairs(keys)do out[#out+1]=k..'\t'..tostring(s[k])..'\n'end
 local z=assert(io.open(c.output..'/final.state.tsv','w'));z:write(table.concat(out));z:close()
 shared.capture(c.output,'final') -- Exactly one safe-exec capture.
 stop('PASS_ZERO_STEP_SAFE_EXEC_CAPTURE_FLUSH_STOP')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
