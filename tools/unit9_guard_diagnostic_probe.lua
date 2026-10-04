-- Read-only observation around the frozen scoped guard observer.
-- No emulated writes beyond the original observer's declared FF11 mutation.
local cfg=dofile(assert(os.getenv('RS1_SHERAHA_MUSIC_JOB')))
local trace=assert(io.open(cfg.output..'/read_trace.tsv','wb'))
local lastPC=nil
local execs=0
local reads=0
local sampled={0x126f,0x1270,0x1271,0x1ff00,0x1ff02,0x1ff03,0x1ff07,0x1ff10,0x1ff11,0x10000,0x10001,0x10002}
local function counters(name)
 local f=assert(io.open(cfg.output..'/'..name,'wb'))
 for _,kind in ipairs({'readCount','writeCount','lastReadClock','lastWriteClock'})do
  local v=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType[kind])
  assert(v[0]~=nil and v[0x1ffff]~=nil and v[0x20000]==nil,'Counter table geometry')
  for _,a in ipairs(sampled)do f:write(string.format('%s\t%05X\t%d\n',kind,a,v[a]))end
 end
 f:close()
end
local function statefile(name)
 local f=assert(io.open(cfg.output..'/'..name,'wb'))
 local t={}for k,v in pairs(emu.getState())do t[#t+1]=k..'='..tostring(v)..'\n'end;table.sort(t);f:write(table.concat(t));f:close()
end
emu.addMemoryCallback(function(a)
 execs=execs+1;lastPC=a
 if execs==1 then statefile('boot.state');counters('boot_counters.tsv')end
 if execs==2 then statefile('loaded.state');counters('loaded_counters.tsv')end
 if a==0x048004 then counters('service_counters.tsv')end
 if execs<=20000 then
  local s=emu.getState()
  trace:write(string.format('EXEC\t%d\t%06X\t%06X\t%d\n',execs,a,((s['cpu.k']or 0)<<16)|(s['cpu.pc']or 0),s['cpu.cycleCount']or -1));trace:flush()
 end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function(a,v)
 reads=reads+1
 if reads<=60000 then
  local s=emu.getState()
  trace:write(string.format('READ\t%d\t%06X\t%02X\t%06X\t%06X\t%d\n',reads,a,v,lastPC or 0,((s['cpu.k']or 0)<<16)|(s['cpu.pc']or 0),s['cpu.cycleCount']or -1));trace:flush()
 end
end,emu.callbackType.read,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
dofile(assert(cfg.base_observer))

emu.addMemoryCallback(function()trace:write('AFTER_SERVICE_STOP_CALLBACK\n');trace:flush()end,emu.callbackType.exec,0x048004,0x048004,emu.cpuType.snes,emu.memType.snesMemory)
