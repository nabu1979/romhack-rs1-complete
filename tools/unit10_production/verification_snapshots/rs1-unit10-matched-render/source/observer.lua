-- Separate bounded render completion after exact same-ROM MSS restoration.
-- Released inputs only. No game values edited; no extra SAVE, RESET, or LOAD.
local cfg=dofile(assert(os.getenv('RS1_RENDER_JOB')))
local active=false;local done=false;local frame=0;local start=os.time()
local copied=nil;local ready=nil;local first_end=nil;local rendered=0;local terminal=nil
local trace=assert(io.open(cfg.output..'/trace.tsv','w'));trace:setvbuf('line');io.stdout:setvbuf('no')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function file(n,b)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(b);f:close()end
local function record(tag)
 local s=emu.getState();local line=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tmap=%04X\txy=%04X\tdepth=%02X\tmode=%02X\tf1880=%02X\tf18F6=%02X\tf1832=%02X\tf11AD=%02X\tblank=%s\tbrightness=%s\tppuFrame=%s\tmasterClock=%s\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],rw(0x15e0),rw(0x100b),r(0x129b),r(0x1684),r(0x1880),r(0x18f6),r(0x1832),r(0x11ad),tostring(s['ppu.forcedBlank']),tostring(s['ppu.screenBrightness']),tostring(s['ppu.frameCount']),tostring(s.masterClock))
 trace:write(line);io.stdout:write('RS1_RENDER '..line)
end
local function snap(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end;file(n..'.ram',table.concat(t))
 t={}for a=0,0x1fff do t[#t+1]=string.char(emu.read(0x700000+a,emu.memType.snesMemory))end;file(n..'.sram',table.concat(t))
 file(n..'.mss',emu.createSavestate());file(n..'.png',emu.takeScreenshot())
 local s=emu.getState();local keys={}for k,v in pairs(s)do if type(v)~='table'then keys[#keys+1]=k end end;table.sort(keys)
 t={}for _,k in ipairs(keys)do t[#t+1]=k..'\t'..tostring(s[k])..'\n'end;file(n..'.state.tsv',table.concat(t))
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function conditions()
 local s=emu.getState();local blank=s['ppu.forcedBlank']
 return rw(0x15e0)==0x15 and rw(0x100b)==0x4e42 and r(0x129b)==0 and r(0x1684)==0 and r(0x1880)==0x12 and r(0x18f6)==0 and r(0x1832)==15 and (r(0x11ad)&3)==0 and (blank==false or blank==0) and s['ppu.screenBrightness']==15
end
local function finish(reason)
 if done then return end;done=true;active=false;record(reason);snap('final')
 file('result.json',string.format('{"result":"%s","frames":%d,"copy_return":%d,"field_ready":%d,"first_end_frame":%d,"complete_rendered_frames":%d,"state_restores":1,"game_value_writes":0,"input_pulses":0,"seconds":%d}\n',reason,frame,copied or -1,ready or -1,first_end or -1,rendered,os.time()-start));trace:close();emu.stop()
end
for _,pc in ipairs({0x008652,0x008797,0x00818a})do
 emu.addMemoryCallback(function()if active then terminal='UNEXPECTED_SAVE_LOAD_RESET';record(terminal)end end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()if active then terminal='UNEXPECTED_SRAM_WRITE';record(terminal)end end,emu.callbackType.write,0x700000,0x701fff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if active and not copied then copied=frame;record('NATIVE_COPY_RETURN_BD58')end
end,emu.callbackType.exec,0x01bd58,0x01bd58,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if not active then return end;local s=emu.getState()
 if copied and conditions()and s['cpu.d']==0x1800 and s['cpu.dbr']==1 and s['cpu.sp']==0x1f1f then
  if not ready then ready=frame;record('NATIVE_FIELD_FADE_COMPLETE');snap('fade_complete')end
  if rendered>=2 and not terminal then finish('RENDERED_NATIVE_FIELD_READY')end
 end
end,emu.callbackType.exec,0x0180ce,0x0180ce,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not active then return end;frame=frame+1
 if ready then
  if not conditions()then terminal='FIELD_LOST_AFTER_FADE'
  elseif not first_end then first_end=frame;record('FIRST_RENDER_BOUNDARY')
  else rendered=rendered+1;record('COMPLETE_RENDERED_FRAME')end
 end
 if frame>=120 or os.time()-start>=60 then terminal=terminal or 'FIXED_CAP'end
 if terminal then later(function()finish(terminal)end)end
end,emu.eventType.endFrame)
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 f=assert(io.open(cfg.ram,'rb'));local ref=f:read('*a');f:close();assert(#ref==0x20000,'Full source RAM')
 for a=0,0x1ffff do assert(r(a)==ref:byte(a+1),'Exact same-ROM restored RAM')end
 local s=emu.getState();for k,v in pairs(cfg.cpu)do assert(s['cpu.'..k]==v,'Exact captured CPU')end
 active=true;record('EXACT_MSS_RESTORED');snap('restored')
end)
