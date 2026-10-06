-- Five released-input frames from the exact current port MSS. Read-only detector samples.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local active=false;local done=false;local pending=false;local frame=0;local last=nil;local pcs={};local hits={};local seq=0
local out=assert(io.open(c.output..'/events.tsv','w'));out:setvbuf('line')
local samples=c.samples
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function state()return emu.getState()end
local function snap(tag)
 local rc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.readCount);local wc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.writeCount)
 for _,a in ipairs(samples)do out:write(string.format('COUNTER\t%s\t%d\t%05X\t%d\t%d\t%02X\n',tag,frame,a,rc[a],wc[a],r(a)))end
end
local function finish()
 if done then return end;done=true;active=false;snap('FINAL');local p={}for a in pairs(pcs)do p[#p+1]=a end;table.sort(p)
 local f=assert(io.open(c.output..'/executed_pcs.json','w'));f:write('['..table.concat(p,',')..']\n');f:close()
 local s=state();f=assert(io.open(c.output..'/result.json','w'));f:write(string.format('{"result":"BOUNDED_PORT_RESTORE_HISTORY_OBSERVATION","frames":%d,"first_sample_reads":%d,"game_value_writes":0,"input_pulses":0,"final_pc":%d}\n',frame,seq,s['cpu.k']*65536+s['cpu.pc']));f:close();out:close();emu.stop()
end
emu.addMemoryCallback(function(a)if active and not done then last=a;pcs[a]=true;if pending then finish()end end end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,offset in ipairs(samples)do local target=offset
 emu.addMemoryCallback(function(a,v)
  if not active or done or hits[target]then return end;hits[target]=true;seq=seq+1
  local wc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.writeCount);local rc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.readCount);local s=state()
  out:write(string.format('FIRST_READ\t%d\t%d\t%05X\t%06X\t%06X\t%02X\t%d\t%d\n',seq,frame,target,last or 0,s['cpu.k']*65536+s['cpu.pc'],v,rc[target],wc[target]))
 end,emu.callbackType.read,target,target,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(function()if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if active then frame=frame+1;if frame>=5 then pending=true end end end,emu.eventType.endFrame)
local token;token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 snap('BEFORE_LOAD');local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();f=assert(io.open(c.ram,'rb'));local reference=f:read('*a');f:close();assert(#reference==0x20000)
 for a=0,0x1ffff do assert(r(a)==reference:byte(a+1),'exact current port RAM')end
 local s=state();for k,v in pairs(c.cpu)do assert(s['cpu.'..k]==v,'exact current port CPU')end
 snap('AFTER_LOAD');active=true
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
