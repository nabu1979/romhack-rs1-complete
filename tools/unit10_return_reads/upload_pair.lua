-- One saved native upload. Read-only; stop before the caller resumes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local shared=dofile(c.capture_helper)
local active,done=false,false
local frames,reads,nmi,rti,resumed,execs=0,0,0,0,0,0
local lastExec=nil;local nmiState=nil;local returnState=nil;local errorTag=nil
local sequence={};local firstInstruction,secondInstruction=0,0
local initial=nil;local reference=nil;local minStack=0x1ef5;local restoreChecks=0
local trace=assert(io.open(c.output..'/events.tsv','w'));trace:setvbuf('line')
local counters=assert(io.open(c.output..'/counters.tsv','w'));counters:setvbuf('line')
counters:write('boundary\tmaster_clock\toffset\treadCount\twriteCount\tlastReadClock\tlastWriteClock\tvalue\n')
local samples={0x10000,0x10010,0x10200,0x10b48,0x11b48,0x1a800,0x1a00,0x1f06,0x1ff00}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n,kind)local b={}for i=0,n-1 do b[#b+1]=string.char(emu.read(a+i,kind or emu.memType.snesWorkRam))end;return table.concat(b)end
local function write(name,b)local f=assert(io.open(c.output..'/'..name,'wb'));f:write(b);f:close()end
local function state(name)
 local s=emu.getState();local keys={};for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys)
 local b={}for _,k in ipairs(keys)do b[#b+1]=k..'\t'..tostring(s[k])..'\n'end;write(name..'.state.tsv',table.concat(b));return s
end
local function event(tag,s)
 s=s or emu.getState();trace:write(string.format('%s\t%d\t%06X\t%d\tSP=%04X\treads=%d\n',tag,frames,s['cpu.k']*65536+s['cpu.pc'],s['memoryManager.masterClock'],s['cpu.sp'],reads));trace:flush()
end
local function sample(tag)
 local v={};for _,a in ipairs(samples)do v[a]={}end
 for _,kind in ipairs({'readCount','writeCount','lastReadClock','lastWriteClock'})do
  local t=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType[kind]);assert(t[0]~=nil and t[0x1ffff]~=nil and t[0x20000]==nil,'counter geometry')
  for _,a in ipairs(samples)do v[a][kind]=t[a]end
 end
 local s=emu.getState();for _,a in ipairs(samples)do local t=v[a];counters:write(string.format('%s\t%d\t%05X\t%d\t%d\t%d\t%d\t%02X\n',tag,s['memoryManager.masterClock'],a,t.readCount,t.writeCount,t.lastReadClock,t.lastWriteClock,r(a)))end;counters:flush()
end
local function irqQuiet(s)
 return s['cpu.irqSource']==0 and s['cpu.prevIrqSource']==0 and s['internalRegisters.needIrq']==0 and not s['internalRegisters.irqFlag'] and not s['internalRegisters.irqLevel'] and not s['internalRegisters.enableHorizontalIrq'] and not s['internalRegisters.enableVerticalIrq']
end
local function need(value,tag)if not value and not errorTag then errorTag='FAIL_'..tag end;return value end
local function finish(tag)
 if done then return end;done=true;active=false
 local s=state('final');event(tag,s);sample('FINAL');write('reads.bin',table.concat(sequence));write('final.vram',raw(0,0x10000,emu.memType.snesVideoRam))
 shared.capture(c.output,'final')
 local j=string.format('{"result":%q,"frames":%d,"reads":%d,"first_instruction_reads":%d,"second_instruction_reads":%d,"nmi":%d,"rti":%d,"resumed":%d,"exec_callbacks":%d,"min_stack_write":%d,"restore_fields_checked":%d,"game_writes":0,"input_pulses":0}\n',tag,frames,reads,firstInstruction,secondInstruction,nmi,rti,resumed,execs,minStack,restoreChecks)
 shared.finish(c.output,j,function()trace:close();counters:close()end)
end
local function allowed(a)
 return a>=0x01d169 and a<=0x01d18d or a>=0x008488 and a<=0x008587 or a>=0x00860f and a<=0x00861c or a>=0x00862e and a<=0x008651 or a>=0x0082ac and a<=0x0082ea
end
local function guard(a)
 if not active or done then return end;execs=execs+1
 if errorTag then finish(errorTag);return end
 if a==0x01bd35 then
  local s=emu.getState();need(reads==16384 and firstInstruction==8192 and secondInstruction==8192,'READ_COUNT');need(nmi==rti and rti==resumed and not nmiState and not returnState,'NMI_BALANCE')
  need(irqQuiet(s) and r(0x1980)==8,'FINAL_IRQ_DOMAIN');need(s['cpu.sp']==initial['cpu.sp']+2 and s['cpu.d']==0x1800 and s['cpu.dbr']==1 and s['cpu.x']==0x4000 and s['cpu.y']==initial['cpu.y'],'RETURN_ABI')
  need(raw(initial['cpu.sp']+1,0x1fff-initial['cpu.sp'])==reference:sub(initial['cpu.sp']+2,0x2000),'LIVE_STACK')
  for _,range in ipairs({{0,0x600},{0x101d,0x101},{0x1127,0xd9},{0x180a,2},{0x1883,5},{0x18f0,2},{0x18f6,2},{0x1a000,0x4000},{0x1ff00,0x42}})do need(raw(range[1],range[2])==reference:sub(range[1]+1,range[1]+range[2]),string.format('PROTECTED_%05X',range[1]))end
  need(raw(0xc000,0x4000,emu.memType.snesVideoRam)==reference:sub(0x1a001,0x1e000),'VRAM_UPLOAD')
  finish(errorTag or 'PASS_BOUNDED_NATIVE_UPLOAD');return
 end
 if not allowed(a)then finish(string.format('FAIL_UNEXPECTED_EXEC_%06X',a));return end
 if returnState then
  local s=emu.getState();need(a==returnState.pc and s['cpu.sp']==returnState.sp,'RTI_PC_SP')
  for _,k in ipairs({'a','x','y','d','dbr'})do need(s['cpu.'..k]==returnState.s['cpu.'..k],'RTI_'..k)end
  need(s['cpu.ps']==returnState.ps and irqQuiet(s),'RTI_STATUS_IRQ');resumed=resumed+1;event('POST_RTI',s);returnState=nil;nmiState=nil
 end
 if a==0x008488 then
  local s=emu.getState();need(not nmiState and r(0x1980)==8 and irqQuiet(s),'NMI_DOMAIN');nmi=nmi+1;nmiState=s;event('NMI_ENTRY',s)
 elseif a==0x0084ab then
  local s=emu.getState();need(nmiState~=nil and s['cpu.sp']==nmiState['cpu.sp'] and irqQuiet(s),'RTI_ENTRY');rti=rti+1
  local sp=s['cpu.sp'];returnState={pc=r(sp+2)|(r(sp+3)<<8)|(r(sp+4)<<16),ps=r(sp+1),sp=sp+4,s=nmiState};event('RTI',s)
 elseif a==0x00857e then need(r(0x1980)==8,'NMI_SELECTOR')end
 lastExec=a
 if errorTag then finish(errorTag)end
end
emu.addMemoryCallback(guard,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function(a,v)
 if not active or done then return end
 local physical=a&0x1ffff
 if not need(physical==0x1a000+reads,'READ_ORDER')or not need(lastExec==0x01d178 or lastExec==0x01d180,'READ_INSTRUCTION')then return end
 if lastExec==0x01d178 then firstInstruction=firstInstruction+1 else secondInstruction=secondInstruction+1 end
 sequence[#sequence+1]=string.char(v);reads=reads+1
end,emu.callbackType.read,0x1a000,0x1dfff,emu.cpuType.snes,emu.memType.snesWorkRam)
emu.addMemoryCallback(function(a)
 if not active or done then return end;local p=a&0x1ffff;if p<minStack then minStack=p end;need(p>=0x1ee2,'STACK_FLOOR')
end,emu.callbackType.write,0x1e00,0x1fff,emu.cpuType.snes,emu.memType.snesWorkRam)
local function release()emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end
emu.addEventCallback(function()if active then release()end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if active then frames=frames+1;if frames>=8 then errorTag=errorTag or 'FAIL_FRAME_CAP'end end end,emu.eventType.endFrame)
local load;load=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(load,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 state('before_load');sample('BEFORE_LOAD')
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();need(ok,'LOAD')
 initial=state('after_load');sample('AFTER_LOAD')
 local ref=assert(io.open(c.ram,'rb'));reference=ref:read('*a');ref:close()
 need(raw(0,0x20000)==reference,'RESTORED_FULL_WRAM');write('after_load.ram',raw(0,0x20000));write('after_load.vram',raw(0,0x10000,emu.memType.snesVideoRam))
 for line in io.lines(c.state_tsv)do
  local key,value=line:match('^([^\t]+)\t(.*)$')
  if key:match('^cpu%.')or key:match('^ppu%.')or key:match('^dmaController%.')or key:match('^internalRegisters%.')or key:match('^memoryManager%.')or key:match('^controlManager%.')or key=='masterClock'or key=='frameCount'or key=='clockRate'or key=='region'or key=='consoleType'then
   restoreChecks=restoreChecks+1;need(tostring(initial[key])==value,'RESTORED_'..key)
  end
 end
 need(initial['cpu.k']==1 and initial['cpu.pc']==0xd169 and initial['cpu.sp']==0x1ef5 and initial['cpu.d']==0x1800 and initial['cpu.ps']&0x30==0x20 and not initial['cpu.emulationMode'] and irqQuiet(initial) and r(0x1980)==8,'CAPTURE_PREREQUISITES')
 event('RESTORED',initial);release()
 if errorTag then finish(errorTag)else active=true end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
