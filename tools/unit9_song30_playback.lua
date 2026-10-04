-- Read-only SPC/DSP observer, except one explicit original-caller WRAM request.
-- No song/driver/sample edits, SPC writes, port writes or CPU forcing.
local cfg=dofile(assert(os.getenv('RS1_SONG30_PLAYBACK_JOB')))
local frame=0;local phase='initial';local requested=false;local returned=nil;local started=false
local trace={};local service={};local setup={};local dspreg=0;local dsp={};local startcount=0;local unsolicited=0
local function r(a,k)return emu.read(a,k or emu.memType.spcRam)end
local function rw(a,k)return r(a,k)|(r(a+1,k)<<8)end
local function wr(a)return r(a,emu.memType.snesWorkRam)end
local function write(n,b)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(b);f:close()end
local function dump(n,k,size)local t={}for i=0,size-1 do t[#t+1]=string.char(r(i,k))end;write(n,table.concat(t))end
local function flush()write('playback.tsv',table.concat(trace));write('service.tsv',table.concat(service));write('setup.tsv',table.concat(setup))end
local function snap(n)
 write(n..'.mss',emu.createSavestate())
 dump(n..'.spcram',emu.memType.spcRam,65536);dump(n..'.dsp',emu.memType.spcDspRegisters,128);dump(n..'.ram',emu.memType.snesWorkRam,131072)
 local t={};for k,v in pairs(emu.getState())do if k:match('^spc%.')or k:match('^cpu%.')then t[#t+1]=k..'='..tostring(v)..'\n'end end;table.sort(t);write(n..'.state',table.concat(t))
end
local function later(fn)local c;c=emu.addMemoryCallback(function()emu.removeMemoryCallback(c,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
assert(emu.getMemorySize(emu.memType.spcRam)==65536 and emu.getMemorySize(emu.memType.spcDspRegisters)==128)
later(function()if cfg.state then local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();snap('restored')end;phase='run'end)
emu.addMemoryCallback(function()
 if not requested then return end
 startcount=startcount+1;started=true;dsp={};local s=emu.getState();trace[#trace+1]=string.format('S\t%d\t%d\n',s['spc.cycle'],frame)
end,emu.callbackType.exec,0x14b6,0x14b6,emu.cpuType.spc,emu.memType.spcMemory)
for _,pc in ipairs({0x0a62,0x0a8f,0x0ae6,0x0c0b,0x100f})do
 emu.addMemoryCallback(function()
  if not started then return end
  local s=emu.getState();local x=s['spc.x']
  trace[#trace+1]=string.format('C\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n',s['spc.cycle'],pc,s['spc.a'],x,r(5),r(0x57+x),rw(7+x),r(0x78),r(0x201+x),r(0x241+x),r(0x3c1+x),r(0xa6+x),r(0xcb),rw(0x5c0+x),r(0x3a0+x),r(0x3a1+x))
 end,emu.callbackType.exec,pc,pc,emu.cpuType.spc,emu.memType.spcMemory)
end
emu.addMemoryCallback(function(a,v)dspreg=v&127 end,emu.callbackType.write,0xf2,0xf2,emu.cpuType.spc,emu.memType.spcMemory)
emu.addMemoryCallback(function(a,v)
 if not started then return end
 local reg=dspreg;local key=reg==0x4c or reg==0x5c
 if key or (reg&15)<=7 or reg==0x4d or reg==0x6c or reg==0x7d or reg==0x6d or reg==0x0d or reg==0x2c or reg==0x3c or (reg&15)==15 then
  if (key and v~=0) or (not key and dsp[reg]~=v) then local s=emu.getState();trace[#trace+1]=string.format('D\t%d\t%d\t%d\n',s['spc.cycle'],reg,v)end
  dsp[reg]=v
 end
end,emu.callbackType.write,0xf3,0xf3,emu.cpuType.spc,emu.memType.spcMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end
 if requested then unsolicited=unsolicited+1;return end
 requested=true;local s=emu.getState();local sp=s['cpu.sp'];local ret=(rw(sp+1,emu.memType.snesWorkRam)+1)&65535 | (wr(sp+3)<<16)
 service[#service+1]=string.format('BEFORE\t%d\t%d\t%d\t%d\n',frame,s['cpu.cycleCount'],sp,ret);snap('before')
 for i,v in ipairs({1,0x30,15,0})do local a=0x16ff+i;setup[#setup+1]=string.format('%d\t%d\t%d\n',a,wr(a),v);emu.write(a,v,emu.memType.snesWorkRam)end
 local cb;cb=emu.addMemoryCallback(function()
  local t=emu.getState();if t['cpu.sp']~=sp+3 then return end
  emu.removeMemoryCallback(cb,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
  returned=frame;service[#service+1]=string.format('RETURN\t%d\t%d\t%d\t%d\n',frame,t['cpu.cycleCount'],t['cpu.sp'],ret);snap('return');flush()
 end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
end,emu.callbackType.exec,0x048004,0x048004,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 emu.setInput({y=cfg.state~=nil and frame>=20 and frame<22,b=cfg.state~=nil and returned~=nil and frame-returned>=40 and frame-returned<42},0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if frame%600==0 then flush();write('progress.json',string.format('{"frames":%d,"rows":%d,"starts":%d}\n',frame,#trace,startcount))end
 if frame>=cfg.frames then phase='pending';later(function()snap('final');flush();write('result.json',string.format('{"frames":%d,"requested":%s,"returned":%s,"starts":%d,"unsolicited":%d,"current_song":%d,"api_pass":true}\n',frame,tostring(requested),tostring(returned~=nil),startcount,unsolicited,wr(0x1705)));emu.stop()end)end
end,emu.eventType.endFrame)
