-- One continuous cold boot -> actual title LOAD -> ordinary menu SAVE ->
-- console reset -> actual title LOAD. Input/reset and read-only observation.
-- No state restore, RAM/CPU/ROM/SRAM value edit, fixture, or recurring retry.
local cfg=dofile(assert(os.getenv('RS1_MATCHED_JOB')))
local phase='cold';local frame=0;local phasebase=0;local bootbase=0
local wallstart=os.time();local phasewall=wallstart;local preview=nil;local actual=nil
local menu_base=nil;local cold_actual=nil;local reset_frame=nil;local final_actual=nil
local loads=0;local titleloads=0;local menuloads=0;local saves=0;local savereturns=0;local resets=0
local done=false;local failure=nil;local active={};local read_epoch='cold';local read_hits={}
local seq=0;local files={}
io.stdout:setvbuf('no')
for _,n in ipairs({'trace.tsv','counters.tsv','selected_reads.tsv','sram_writes.tsv'})do
 local f=assert(io.open(cfg.output..'/'..n,'w'));f:setvbuf('line');files[n]=f
end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function file(n,data)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(data);f:close()end
local function log(tag,extra)
 local s=emu.getState();seq=seq+1
 io.stdout:write(string.format('RS1_MARKER frame=%d phase=%s tag=%s masterClock=%s memoryClock=%s\n',frame,phase,tag,tostring(s.masterClock),tostring(s['memoryManager.masterClock'])))
 files['trace.tsv']:write(string.format('%d\t%s\tseq=%d\tphase=%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tstack4=%s\tB8B9=%02X\tmap=%04X\txy=%04X\tdepth=%02X\tmode=%02X\tscope=%s\tcontext=%s\tvm=%s\t%s\n',frame,tag,seq,phase,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(s['cpu.sp']+1,4),r(0x10f9),rw(0x15e0),rw(0x100b),r(0x129b),r(0x1684),raw(0x1ff10,2),raw(0x1ff00,16),raw(0x126f,3),(extra or 'detail=none')..'\tmasterClock='..tostring(s.masterClock)..'\tmemoryClock='..tostring(s['memoryManager.masterClock'])))
end
local function counters(tag)
 local rc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.readCount)
 local wc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.writeCount)
 local s=emu.getState()
 for _,a in ipairs(cfg.samples)do files['counters.tsv']:write(string.format('%d\t%s\t%05X\t%d\t%d\t%02X\t%02X:%04X\n',frame,tag,a,rc[a],wc[a],r(a),s['cpu.k'],s['cpu.pc']))end
end
local function epoch(tag)read_epoch=tag;read_hits={};counters(tag)end
local function dump(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end;file(n..'.ram',table.concat(t))
 t={}for a=0,0x1fff do t[#t+1]=string.char(emu.read(0x700000+a,emu.memType.snesMemory))end;file(n..'.sram',table.concat(t))
 file(n..'.mss',emu.createSavestate());file(n..'.png',emu.takeScreenshot());counters(n)
end
local function protect()
 for _,v in ipairs(cfg.protected)do if raw(v[1],#v[2]/2)~=v[2]then return 'PROTECTED_'..v[3]end end
 return nil
end
local function fieldcheck()
 local e=protect();if e then return e end
 if rw(0x15e0)~=0x15 or rw(0x100b)~=0x4e42 or r(0x129b)~=0 or r(0x1684)~=0 then return 'FIELD_CONTEXT'end
 return nil
end
local function finish(reason)
 if done then return end;done=true;log(reason);dump('final')
 file('result.json',string.format('{"result":"%s","frames":%d,"loads":%d,"menu_loads":%d,"last_title_loads":%d,"saves":%d,"save_returns":%d,"resets":%d,"cold_actual":%d,"menu_base":%d,"reset_frame":%d,"final_actual":%d,"game_value_writes":0,"state_restores":0,"wall_seconds":%d}\n',reason,frame,loads,menuloads,titleloads,saves,savereturns,resets,cold_actual or -1,menu_base or -1,reset_frame or -1,final_actual or -1,os.time()-wallstart))
 for _,f in pairs(files)do f:close()end;emu.stop()
end
local function later(fn)
 local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function fail(reason)if not failure then failure=reason;log('STOP_REQUEST','reason='..reason)end end
for _,offset in ipairs(cfg.samples)do local a=offset
 emu.addMemoryCallback(function(addr,v)
  if done or read_hits[a]then return end;read_hits[a]=true
  local s=emu.getState();local rc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.readCount);local wc=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType.writeCount)
  files['selected_reads.tsv']:write(string.format('%d\t%s\t%05X\t%02X\t%02X:%04X\t%d\t%d\tx=%04X\td=%04X\tdb=%02X\n',frame,read_epoch,a,v,s['cpu.k'],s['cpu.pc'],rc[a],wc[a],s['cpu.x'],s['cpu.d'],s['cpu.dbr']))
 end,emu.callbackType.read,a,a,emu.cpuType.snes,emu.memType.snesWorkRam)
end
for addr,kind in pairs({[0x008652]='SAVE',[0x008797]='LOAD'})do
 emu.addMemoryCallback(function()
  if done or failure then return end
  local s=emu.getState();local sp=s['cpu.sp'];local ret=(rw(sp+1)+1)&65535;local index;local classification
  if kind=='SAVE'then
   saves=saves+1;index=saves;classification='native_menu_save'
   if phase~='menu' or saves~=1 or ret~=0xc8a6 then fail('SAVE_ROUTE_MISMATCH');return end
   local e=protect();if e then fail(e);return end
  else
   loads=loads+1;index=loads
   if phase=='cold' or phase=='reboot'then
    titleloads=titleloads+1;classification=titleloads<=3 and 'title_preview' or 'title_actual'
    local expected=({0,1,2,0})[titleloads]
    if expected==nil or (s['cpu.a']&3)~=expected or ret~=0xc8b4 or sp~=0x1f15 then fail('TITLE_LOAD_ROUTE_MISMATCH');return end
   elseif phase=='menu'then
    menuloads=menuloads+1;classification='menu_preview'
    if menuloads>6 or (s['cpu.a']&3)~=(menuloads-1)%3 or ret~=0xc8b4 then fail('MENU_LOAD_ROUTE_MISMATCH');return end
   else fail('UNEXPECTED_LOAD_PHASE');return end
  end
  local n=kind:lower()..'_'..index
  log(kind..'_ENTRY','classification='..classification..'\tindex='..index..'\treturn_pc='..string.format('%04X',ret));dump(n..'_entry')
  local callphase=phase;local ti=titleloads;active[n]=true
  local cb;cb=emu.addMemoryCallback(function()
   if done or not active[n] or emu.getState()['cpu.sp']~=sp+2 then return end
   emu.removeMemoryCallback(cb,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory);active[n]=nil
   log(kind..'_RETURN','classification='..classification..'\tindex='..index);dump(n..'_return')
   if kind=='SAVE'then savereturns=savereturns+1;epoch('save_return')
   elseif callphase=='cold' or callphase=='reboot'then
    if ti==3 then preview=frame
    elseif ti==4 then
     actual=frame;local e=protect();if e then fail(e);return end
     if callphase=='cold'then cold_actual=frame else final_actual=frame end
     epoch(callphase..'_actual_return')
    end
   end
  end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()if not done then log('NATIVE_RESET_CLEAR');counters('native_reset_clear')end end,emu.callbackType.exec,0x00818a,0x00818a,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function(a,v)
 if done then return end;local s=emu.getState();files['sram_writes.tsv']:write(string.format('%d\t%06X\t%02X\t%02X:%04X\t%s\n',frame,a,v,s['cpu.k'],s['cpu.pc'],phase))
 if phase~='menu' or not active.save_1 then fail('SRAM_WRITE_OUTSIDE_NATIVE_SAVE')end
end,emu.callbackType.write,0x700000,0x701fff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if done then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not failure then
  if phase=='cold' or phase=='reboot'then
   if not actual then
    if preview then local t=frame-preview;inp.a=t>=80 and t<82 or t>=140 and t<142
    else local t=frame-bootbase;inp.a=t>=60 and t<482 and t%60<2 end
   end
  elseif phase=='menu'then
   local t=frame-menu_base;for _,p in ipairs(cfg.menu_inputs)do if t>=p[1]and t<p[2]then inp[p[3]]=true end end
  end
 end
 for k,v in pairs(inp)do if v then log('INPUT_'..k:upper())end end;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if done then return end;frame=frame+1
 if failure then later(function()finish(failure)end);return end
 if frame>=cfg.frames or os.time()-wallstart>=cfg.seconds then fail('OVERALL_CAP')
 elseif frame-phasebase>=cfg.phase_frames[phase] or os.time()-phasewall>=cfg.phase_seconds[phase]then fail('PHASE_CAP_'..phase)end
 if failure then later(function()finish(failure)end);return end
 if phase=='cold' and actual and frame-actual>=180 then
  local e=fieldcheck();if e then fail(e);return end
  later(function()
   phase='menu';menu_base=frame;phasebase=frame;phasewall=os.time();log('COLD_FIELD_MENU_BASE');dump('cold_field');epoch('menu_start')
  end)
 elseif phase=='menu' and frame-menu_base==750 then
  local e=fieldcheck();if e then fail(e);return end
  if saves~=1 or savereturns~=1 or menuloads~=6 or next(active)then fail('INCOMPLETE_MENU_SAVE');return end
  later(function()
   log('CONSOLE_RESET_REQUEST');dump('pre_reset');epoch('pre_reset')
   phase='reboot';reset_frame=frame;phasebase=frame;bootbase=frame;phasewall=os.time();preview=nil;actual=nil;titleloads=0;resets=resets+1
   emu.reset();epoch('post_reset_call')
  end)
 elseif phase=='reboot' and actual and frame-actual>=95 then
  local e=fieldcheck();if e then fail(e);return end
  later(function()finish('MATCHED_COLD_SAVE_RESET_LOAD_FIELD')end)
 end
end,emu.eventType.endFrame)
later(function()log('COLD_BOOT_FIRST_EXEC');epoch('cold_first_exec')end)
