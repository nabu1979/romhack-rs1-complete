-- Native approach and exact pre-pump guard. Only declared initial endpoint setup writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local capture=dofile(c.capture_helper)
local prefix_active=false;local prefix_pumps=0;local prefix_frames=0;local phase='restore';local frame=0;local started=nil;local waits=0;local waitframe=nil;local gfx=0;local transform=false;local native47=0;local native4a=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end return table.concat(t)end
local function log(s)local f=assert(io.open(c.output..'/guard.tsv','a'));f:write(frame..'\t'..s..'\n');f:close()end
local function save(n)return capture.capture(c.output,n)end
local function finish_now(tag)
 if phase=='done'then return end;phase='done';save(tag:sub(1,4)=='FAIL'and'failure'or'entry');local s=emu.getState();local f=assert(io.open(c.output..'/entry_cpu.json','w'));local t={}for k,v in pairs(s)do if k:sub(1,4)=='cpu.'then t[#t+1]=string.format('%q:%s',k,type(v)=='number'and tostring(v)or type(v)=='boolean'and tostring(v)or string.format('%q',tostring(v)))end end;f:write('{'..table.concat(t,',')..'}\n');f:close()
 f=assert(io.open(c.output..'/result.json','w'));f:write(string.format('{"result":"%s","frame":%d,"scheduler":%d,"gfx_reload":%d,"native47":%d,"native4a":%d}\n',tag,frame,r(0x187e),gfx,native47,native4a));f:close();log(tag);emu.stop()
end
local function finish(tag)
 if phase=='done'or phase=='failure_pending'then return end
 phase='failure_pending'
 local token;token=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  finish_now(tag)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function need(x,tag)if not x then finish('FAIL_'..tag);return false end return true end
local function actors(tag)
 for i=1,31 do log(string.format('%s_ACTOR\t%02X\txy=%s\tcursor=%02X\tsettings=%02X\tkind=%02X\tevent=%04X\tmotion=%02X/%04X/%04X\tqueue=%s',tag,i,raw(0x1127+i*2,2),r(0x1165+i),r(0x143e+i),r(0x145d+i),rw(0x147c+2*i),r(0x1400+i),rw(0x14ba+2*i),rw(0x14f8+2*i),raw(0xa400+16*i,16)))end
end
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 f=assert(io.open(c.output..'/setup_writes.tsv','w'));f:write('address\tbefore\tafter\n');for _,p in ipairs(c.setup)do f:write(string.format('%05X\t%02X\t%02X\n',p[1],r(p[1]),p[2]));emu.write(p[1],p[2],emu.memType.snesWorkRam)end;f:close();phase='run'
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or rw(0x129c)~=c.transform or r(0x129e)~=0x22 then return end
 transform=true;log('PRE_TRANSFORM');actors('PRE');save('pre_transform')
 for i=7,12 do
  if not need(r(0x1165+i)==0 and r(0x143e+i)==0 and r(0x145d+i)==0x68 and rw(0x147c+2*i)==0x2a8,'SLEEP_FIELDS')then return end
  if not need(r(0x1400+i)==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'SLEEP_TRANSIENT')then return end
  if not need(r(0xa400+16*i)==1 and r(0xa401+16*i)==0xf1,'SLEEP_QUEUE')then return end
 end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or rw(0x129c)~=c.sentinel or r(0x129e)~=0x22 then return end
 local s=emu.getState();log(string.format('ENTRY\tpc=%02X:%04X\tsp=%04X\tp=%02X\td=%04X\tdb=%02X\tscheduler=%02X\tslot=%s\tpending=%s/%s/%s\tguards=%s/%s/%s/%s',s['cpu.k'],s['cpu.pc'],s['cpu.sp'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],r(0x187e),raw(0x129b,6),raw(0x18f0,2),raw(0x18f6,2),raw(0x180a,2),raw(0x11ad,1),raw(0x1804,2),raw(0x1818,1),raw(0x1880,1)));actors('ENTRY')
 if not need(transform and gfx==1 and native47==0 and native4a==0,'NO_EARLY_CONVERSION')then return end
 if not need(r(0x187e)==2,'ACTUAL_SCHEDULER_PHASE')then return end
 if not need(s['cpu.emulationMode']==false and s['cpu.ps']&0x30==0x20 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'ENTRY_ABI')then return end
 if not need(rw(0x129f)==c.script_end and r(0x129b)==0 and raw(0x1ff10,2)=='5A20' and rw(0x15e0)&0xfff==0xf9 and r(0x10f9)==0x1d,'SOURCE')then return end
 if not need(r(0x11ad)==0 and r(0x1805)==0 and r(0x1818)==0 and r(0x1880)==0x32 and r(0x1804)&0x80~=0 and rw(0x180c)==0xffff and rw(0x180d)==0xff and rw(0x180e)==0 and rw(0x14ba)==0 and rw(0x14f8)==0 and r(0x1400)==0,'FIELD')then return end
 for i=7,12 do if not need(r(0x1165+i)==0 and r(0x143e+i)==0 and r(0x145d+i)==0x68 and rw(0x147c+2*i)==0x2a8 and r(0x1400+i)==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'SLEEPING_PRECONDITION')then return end end
 prefix_active=true;save('prefix_entry');log('FRESH_OWN_ROM_WAKE_PREFIX_STARTED')
end,emu.callbackType.exec,c.bridge_labels.entry,c.bridge_labels.entry,emu.cpuType.snes,emu.memType.snesMemory)
for _,addr in ipairs({0x01c170,0x01d18e,0x01d169,0x01d18d})do emu.addMemoryCallback(function()if phase=='run'then log(string.format('GFX_%06X',addr));if addr==0x01c170 then gfx=gfx+1 end end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
for addr,name in pairs({[0x00af68]='47',[0x00b2ba]='4A'})do emu.addMemoryCallback(function()if phase=='run'and transform then if name=='47'then native47=native47+1 else native4a=native4a+1 end;log('NATIVE_'..name)end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()if phase=='run'then started=frame;log('NPC_CALL')end end,emu.callbackType.exec,0x01c0d6,0x01c0d6,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or waitframe or not started then return end;local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))<2 then return end;waits=waits+1;waitframe=frame;log('CHOICE_'..waits)
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end;local inp={}
 if prefix_active then emu.setInput({},0,0);return end
 for _,p in ipairs(c.inputs)do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
 if started then if waitframe then local t=frame-waitframe;local pick=c.choices[waits]or 1;for i=1,pick-1 do if t>=8*i and t<8*i+2 then inp.down=true end end;if t>=28 and t<30 then inp.a=true end;if t>=42 then waitframe=nil end else inp.a=frame-started>=15 and(frame-started)%30<2 end end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frame=frame+1;if prefix_active then prefix_frames=prefix_frames+1;if prefix_frames>337 then finish('FAIL_PREFIX_FRAME_CAP')end elseif frame>=1200 then finish('FAIL_APPROACH_FRAME_CAP')end end end,emu.eventType.endFrame)

emu.addMemoryCallback(function()
 if phase~='run'or not prefix_active then return end;prefix_pumps=prefix_pumps+1;if not need(prefix_pumps<=336,'PREFIX_CAP')then return end
end,emu.callbackType.exec,c.prefix_labels.pump,c.prefix_labels.pump,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end
 local z=emu.getState()
 if not need(prefix_active and prefix_pumps==336 and native4a==12 and native47==36,'FRESH_PREFIX_COUNTS')then return end
 if not need(rw(0x129c)==c.departure_sentinel and rw(0x129f)==c.script_end and z['cpu.sp']==0x1f06,'OWN_DEPARTURE_IDENTITY')then return end
 log('PREFIX_COMPLETE\tpumps='..prefix_pumps..'\t4A='..native4a..'\t47='..native47)
 finish_now('FRESH_OWN_ROM_ROUTE_ENTRY_BEFORE_FIRST_PUMP')
end,emu.callbackType.exec,c.gateway_labels.route_entry,c.gateway_labels.route_entry,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()if phase=='run'and prefix_active then finish('FAIL_PREFIX_EMITTED_CONTROLLER')end end,emu.callbackType.exec,c.prefix_labels.fail,c.prefix_labels.fail,emu.cpuType.snes,emu.memType.snesMemory)
