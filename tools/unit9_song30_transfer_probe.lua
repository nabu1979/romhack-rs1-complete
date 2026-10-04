-- Original native service observation. Only explicit four-byte WRAM request setup.
-- No SPC RAM/port writes, CPU forcing, or payload substitution by this observer.
local cfg=dofile(assert(os.getenv('RS1_SONG30_JOB')))
local frame=0;local phase='initial';local index=0;local active=nil;local lastreturn=nil
local rows={};local setup={};local unsolicited={};local bootstrap=0;local spcCounts={};local allPortWrites=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function hexraw(a,n,kind)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',emu.read(a+i,kind or emu.memType.snesWorkRam))end;return table.concat(t)end
local function writefile(n,b)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(b);f:close()end
local function dumpmem(n,kind,size)local t={}for i=0,size-1 do t[#t+1]=string.char(emu.read(i,kind))end;writefile(n,table.concat(t))end
local function cpustate(s)local t={}for _,k in ipairs({'k','pc','a','x','y','ps','d','dbr','sp','cycleCount'})do t[#t+1]=k..'='..tostring(s['cpu.'..k])end;return table.concat(t,'\t')end
local function log(tag,extra)rows[#rows+1]=string.format('%d\t%d\t%s\t%s\t%s\n',index,frame,tag,cpustate(emu.getState()),extra or'')end
local function snap(n)
 -- Catch SPC up before taking its backing RAM/DSP views.
 writefile(n..'.mss',emu.createSavestate())
 dumpmem(n..'.ram',emu.memType.snesWorkRam,0x20000)
 dumpmem(n..'.spcram',emu.memType.spcRam,0x10000)
 dumpmem(n..'.dsp',emu.memType.spcDspRegisters,128)
 local s=emu.getState();local t={};for k,v in pairs(s)do if k:match('^spc%.')or k:match('^cpu%.')then t[#t+1]=k..'='..tostring(v)..'\n'end end;table.sort(t);writefile(n..'.state',table.concat(t))
end
local function later(fn)local c;c=emu.addMemoryCallback(function()emu.removeMemoryCallback(c,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function flush()
 writefile('trace.tsv',table.concat(rows));writefile('setup.tsv',table.concat(setup));writefile('unsolicited.tsv',table.concat(unsolicited))
end
local function finish()
 log('FINAL','request='..hexraw(0x1700,16)..'\tmap='..hexraw(0x15e0,2)..'\tpos='..hexraw(0x100b,2));snap('final');writefile('final.png',emu.takeScreenshot());flush()
 writefile('result.json',string.format('{"frames":%d,"requests":%d,"returns":%d,"bootstrap_entries":%d,"all_port_writes":%d,"api_pass":true}\n',frame,index,lastreturn and index or 0,bootstrap,allPortWrites));phase='done';emu.stop()
end
assert(emu.memType.spcRam and emu.cpuType.spc and emu.memType.spcDspRegisters)
assert(emu.getMemorySize(emu.memType.spcRam)==65536 and emu.getMemorySize(emu.memType.spcDspRegisters)==128)
for _,key in ipairs({'spc.pc','spc.cpuRegs[0]','spc.outputReg[0]','spc.dspReg','spc.romEnabled'})do assert(emu.getState()[key]~=nil,key)end
later(function()
 if cfg.state then local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();snap('restored')end
 phase='run';log('START');flush()
end)
emu.addMemoryCallback(function()bootstrap=bootstrap+1;log('BOOTSTRAP')end,emu.callbackType.exec,0x048000,0x048000,emu.cpuType.snes,emu.memType.snesMemory)
for addr,name in pairs({[0x0481ce]='SEQUENCE',[0x048256]='SAMPLES',[0x0484c6]='METADATA',[0x048538]='TERMINATE'})do
 emu.addMemoryCallback(function()
  if active then active.markers[#active.markers+1]=string.format('%s\t%d\t%d\n',name,#active.writes/2,#active.reads/2);log(name);if name=='TERMINATE'then snap(string.format('request%02d_complete',index))end end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
for addr,name in pairs({[0x13ce]='MUSIC',[0x1863]='DISPATCH',[0x18a1]='COPY2',[0x1883]='COPY3',[0x18d8]='MOVE'})do
 emu.addMemoryCallback(function()if active then active.spc[name]=(active.spc[name]or 0)+1 end end,emu.callbackType.exec,addr,addr,emu.cpuType.spc,emu.memType.spcMemory)
end
emu.addMemoryCallback(function(a,v)
 allPortWrites=allPortWrites+1;if active then active.writes[#active.writes+1]=string.char(a&3);active.writes[#active.writes+1]=string.char(v&255)end
end,emu.callbackType.write,0x042140,0x042143,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function(a,v)
 if active then active.readcount=active.readcount+1;local p=a&3;if active.lastread[p]~=v then active.lastread[p]=v;active.reads[#active.reads+1]=string.char(p);active.reads[#active.reads+1]=string.char(v&255)end end
end,emu.callbackType.read,0x042140,0x042143,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end
 if active or index>=#cfg.songs then unsolicited[#unsolicited+1]=string.format('%d\t%s\t%s\n',frame,cpustate(emu.getState()),hexraw(0x1700,4));return end
 index=index+1;local song=cfg.songs[index];local s=emu.getState();local sp=s['cpu.sp'];local ret=(rw(sp+1)+1)&65535 | (r(sp+3)<<16)
 log('BEFORE','song='..string.format('%02X',song)..'\trequest='..hexraw(0x1700,4)..'\treturn='..string.format('%06X',ret));snap(string.format('request%02d_before',index))
 for i,v in ipairs({1,song,15,0})do local addr=0x16ff+i;setup[#setup+1]=string.format('%d\t%d\t%04X\t%02X\t%02X\n',index,frame,addr,r(addr),v);emu.write(addr,v,emu.memType.snesWorkRam)end
 log('REQUEST','request='..hexraw(0x1700,4))
 active={writes={},reads={},markers={},readcount=0,lastread={},spc={}}
 local c;c=emu.addMemoryCallback(function()
  if not active or emu.getState()['cpu.sp']~=sp+3 then return end
  emu.removeMemoryCallback(c,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
  log('RETURN','request='..hexraw(0x1700,16));snap(string.format('request%02d_return',index))
  local p=string.format('request%02d',index);writefile(p..'_writes.bin',table.concat(active.writes));writefile(p..'_reads.bin',table.concat(active.reads));writefile(p..'_markers.tsv',table.concat(active.markers))
  local t={'read_callbacks='..active.readcount..'\n'};for k,v in pairs(active.spc)do t[#t+1]=k..'='..v..'\n'end;table.sort(t);writefile(p..'_counts.txt',table.concat(t));active=nil;lastreturn=frame;flush()
 end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
end,emu.callbackType.exec,0x048004,0x048004,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 local inp={y=false,b=false,down=false,up=false}
 if cfg.state then
  inp.y=frame>=20 and frame<22
  if index<#cfg.songs then local t=frame-100;inp.down=t>=0 and t%80<2;inp.up=t>=40 and t%80>=40 and t%80<42 end
  if index>=#cfg.songs and lastreturn then inp.b=frame-lastreturn>=40 and frame-lastreturn<42 end
 end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if frame>=cfg.frames or index>=#cfg.songs and lastreturn and frame-lastreturn>=90 then phase='pending';later(function()finish()end)end
end,emu.eventType.endFrame)
