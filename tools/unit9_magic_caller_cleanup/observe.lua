-- Read-only continuation of the original SFC caller epilogue.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local active=false;local done=false;local frames=0;local inputs=0;local steps=0;local writes=0
local last=nil;local exec_token=nil
local trace=assert(io.open(c.output..'/instructions.tsv','w'))
local journal=assert(io.open(c.output..'/writes.tsv','w'))
trace:write('index\tkind\tpc\ta\tx\ty\tps\td\tdbr\tsp\temulation\tcycles\tneed_nmi\tirq_source\n')
journal:write('index\taddress\tbefore\tafter\topcode_pc\treported_pc\n')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function cpu()return emu.getState()end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function record(s,kind)
 trace:write(string.format('%d\t%s\t%06X\t%04X\t%04X\t%04X\t%02X\t%04X\t%02X\t%04X\t%d\t%.0f\t%d\t%d\n',steps,kind,pc(s),s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],s['cpu.emulationMode']and 1 or 0,s['cpu.cycleCount'],s['cpu.needNmi']and 1 or 0,s['cpu.irqSource']))
end
local function rawram(name)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(c.output..'/'..name..'.ram','wb'));f:write(table.concat(t));f:close()
end
local function finish(result)
 if done then return end;done=true;active=false
 if exec_token then emu.removeMemoryCallback(exec_token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
 trace:flush();journal:flush()
 -- Exactly one capture, after deactivating and removing the terminal callback.
 capture.capture(c.output,'final')
 capture.finish(c.output,string.format('{"result":%q,"frames":%d,"input_polls":%d,"exec_callbacks":%d,"writes":%d,"setup_writes":0,"input_calls":0}\n',result,frames,inputs,steps,writes),function()trace:close();journal:close()end)
end
emu.addEventCallback(function()if active then frames=frames+1;if frames>=c.frame_cap then finish('FAIL_FRAME_CAP')end end end,emu.eventType.endFrame)
emu.addEventCallback(function()if active then inputs=inputs+1 end end,emu.eventType.inputPolled)
emu.addMemoryCallback(function(a,v)
 if not active then return end
 if a>=0x7e0000 and a<=0x7fffff then a=a-0x7e0000 elseif (a&0xffff)<0x2000 then a=a&0x1fff end
 assert(a>=0 and a<0x20000,'WRAM address normalization')
 writes=writes+1
 journal:write(string.format('%d\t%05X\t%02X\t%02X\t%06X\t%06X\n',writes,a,r(a),v,last or 0,pc(cpu())))
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
local restore_token
restore_token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(restore_token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local s=cpu();assert(pc(s)==0x01c0da and s['cpu.sp']==0x1f14,'restore boundary')
 rawram('entry');record(s,'restore');last=pc(s)
 exec_token=emu.addMemoryCallback(function()
  if not active or done then return end
  local s=cpu();steps=steps+1;record(s,'exec')
  if pc(s)==0x01bec9 then finish('NATIVE_CALLER_CLEANUP_RETURN');return end
  if steps>=c.instruction_cap then finish('FAIL_INSTRUCTION_CAP');return end
  last=pc(s)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 active=true
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
