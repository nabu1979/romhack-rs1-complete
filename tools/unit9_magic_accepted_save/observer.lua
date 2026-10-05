-- Continue the latest accepted-six endpoint, then ordinary SAVE/reset/title LOAD.
-- One same-ROM state restore, input/reset only thereafter. No game memory writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local phase='restore';local frame=0;local terminal=false;local inside_exec=false
local saves=0;local save_returns=0;local loads=0;local load_returns=0;local title_loads=0
local reset_requested=false;local preview_ready=nil;local completed=nil;local menu_return=nil
local stable=0;local signature=nil;local caller_return=false;local first_visible=nil
local map_calls=0;local record_loads=0;local menu_calls=0;local sram_writes=0
local current_capture=nil;local active_save=false;local flags_writes=0
local files={}
for _,n in ipairs({'trace.tsv','actor_writes.tsv','sram_writes.tsv'})do files[n]=assert(io.open(c.output..'/'..n,'w'));files[n]:setvbuf('line')end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n,kind)local t={}for i=0,n-1 do t[#t+1]=string.char(emu.read(a+i,kind or emu.memType.snesWorkRam))end;return table.concat(t)end
local function hx(b)return(b:gsub('.',function(v)return string.format('%02X',v:byte())end))end
local function write(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:flush();f:close()end
local function readfile(p)local f=assert(io.open(p,'rb'));local b=f:read('*a');f:close();return b end
local function actors()
 local t={}for i=6,30 do t[#t+1]=string.format('%02X:%04X/%02X/%02X/%04X',i,rw(0x1127+2*i),r(0x143e+i),r(0x145d+i),rw(0x147c+2*i))end;return table.concat(t,',')
end
local function sixsig()return hx(raw(0x1135,12)..raw(0x1445,6)..raw(0x1464,6)..raw(0x148a,12))end
local function visible()
 local t={}for i=6,30 do
  local xy=rw(0x1127+2*i);local kind=r(0x145d+i);local event=rw(0x147c+2*i)
  local target=(kind==0x68 and event==0x2a8)or(i>=7 and i<=12 and kind==0x0a and event==0xff)
  if target and xy&0x8080==0 and xy~=0x7f7f then t[#t+1]=i end
 end;return t
end
local function field()return r(0x15e0)==0xf9 and r(0x129b)==0 and r(0x1684)==0 and rw(0x1ff10)==0 and r(0x1600)==0 end
local function log(tag)
 local s=emu.getState();files['trace.tsv']:write(string.format('%d\t%s\tphase=%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tmap=%04X\tpos=%04X\tB8B9=%02X\tdepth=%02X\tmode=%02X\tscope=%04X\twindow=%02X\tpending=%s\tactors=%s\n',frame,tag,phase,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],rw(0x15e0),rw(0x100b),r(0x10f9),r(0x129b),r(0x1684),rw(0x1ff10),r(0x1600),hx(raw(0x18f0,16)),actors()))
end
local function result(tag)
 return string.format('{"result":%q,"phase":%q,"frames":%d,"saves":%d,"save_returns":%d,"loads":%d,"load_returns":%d,"title_loads":%d,"reset_requested":%s,"actual_load_frame":%d,"menu_return_frame":%d,"stable_frames":%d,"first_visible_frame":%d,"visible_original_six":%d,"map_calls":%d,"record_loads":%d,"menu_calls":%d,"sram_writes":%d,"flag_writes":%d,"observer_game_writes":0,"map":%d,"position":%d,"B8B9":%d,"scope":%d,"depth":%d,"mode":%d}\n',tag,phase,frame,saves,save_returns,loads,load_returns,title_loads,tostring(reset_requested),completed or -1,menu_return or -1,stable,first_visible or -1,#visible(),map_calls,record_loads,menu_calls,sram_writes,flags_writes,rw(0x15e0),rw(0x100b),r(0x10f9),rw(0x1ff10),r(0x129b),r(0x1684))
end
local function snap(tag)
 assert(inside_exec,'Capture outside CPU exec boundary')
 log('SNAP_'..tag)
 if current_capture then capture.write(c.output,tag,current_capture)else current_capture=capture.capture(c.output,tag)end
 write(tag..'.sram',raw(0x700000,8192,emu.memType.snesMemory))
 return current_capture
end
local function finish(tag)
 if terminal then return end
 log(tag);if inside_exec then snap(tag:sub(1,4)=='PASS'and'final'or'failure')end
 terminal=true;capture.finish(c.output,result(tag),function()for _,f in pairs(files)do f:flush();f:close()end end)
end
local function need(ok,tag)if not ok then finish('FAIL_'..tag);error(tag)end end
local function guarded(fn,isexec)return function(...)
 if terminal then return end
 inside_exec=isexec;current_capture=nil
 local ok,err=pcall(fn,...)
 if not ok and not terminal then finish('FAIL_OBSERVER_'..tostring(err))end
 inside_exec=false;current_capture=nil
end end
local function exec(a,fn)return emu.addMemoryCallback(guarded(function()if phase~='restore'then fn()end end,true),emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
local function later(fn)local token;token=emu.addMemoryCallback(guarded(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,true),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
later(function()
 need(emu.loadSavestate(readfile(c.state)),'RESTORE')
 need(raw(0,0x20000)==readfile(c.ram),'EXACT_RESTORED_WRAM')
 local s=emu.getState();need(s['cpu.k']==1 and s['cpu.pc']==0xc0da and s['cpu.sp']==0x1f14,'EXACT_CALLER_CPU')
 need(r(0x10f9)==0x2d and rw(0x100b)==0x4a75 and #visible()==0,'DEPARTED_ENTRY')
 phase='caller_continuation';log('RESTORED_CURRENT_SCENE');snap('entry')
end)
exec(0x01bec9,function()if not caller_return and phase=='caller_continuation'then caller_return=true;log('NATIVE_CALLER_EPILOGUE_RETURN');snap('caller_return')end end)
exec(0x01cf0d,function()record_loads=record_loads+1;log('NATIVE_RECORD_LOADER_FRESH')end)
exec(0x01cf1b,function()record_loads=record_loads+1;log('NATIVE_RECORD_LOADER_RESTORE')end)
exec(0x01bd29,function()map_calls=map_calls+1;log('MAP_GFX_CALL')end)
exec(0x01c170,function()menu_calls=menu_calls+1;log('MENU_GFX_CALL');snap('menu_gfx_'..menu_calls)end)
exec(0x008652,function()
 saves=saves+1;need(not reset_requested and phase=='menu_save'and saves==1,'SAVE_COUNT_STAGE');active_save=true;log('SAVE_ENTRY');snap('save_entry')
 local sp=emu.getState()['cpu.sp'];local ret=(rw(sp+1)+1)&65535;local token
 token=exec(ret,function()if emu.getState()['cpu.sp']~=sp+2 then return end;emu.removeMemoryCallback(token,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory);active_save=false;save_returns=save_returns+1;log('SAVE_RETURN');snap('save_return')end)
end)
exec(0x008797,function()
 loads=loads+1;if reset_requested then title_loads=title_loads+1 end
 need(loads<=10 and title_loads<=4,'LOAD_COUNT');local i=loads;local ti=title_loads
 log('LOAD_'..i..'_ENTRY');if reset_requested and ti==4 then snap('actual_load_entry')end
 local sp=emu.getState()['cpu.sp'];local ret=(rw(sp+1)+1)&65535;local token
 token=exec(ret,function()
  if emu.getState()['cpu.sp']~=sp+2 then return end
  emu.removeMemoryCallback(token,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
  load_returns=load_returns+1;need(load_returns==i,'LOAD_RETURN_ORDER');log('LOAD_'..i..'_RETURN')
  if reset_requested and ti==3 then preview_ready=frame elseif reset_requested and ti==4 then completed=frame;phase='actual_load_return';signature=nil;stable=0;first_visible=nil;snap('actual_load_return')end
 end)
end)
for _,a in ipairs({0x21c200,0x21be56})do exec(a,function()need(false,'UNEXPECTED_AWARD_OR_STORAGE')end)end
local watch={}
for i=6,30 do for _,a in ipairs({0x1127+2*i,0x1128+2*i,0x143e+i,0x145d+i,0x147c+2*i,0x147d+2*i})do watch[a]=i end end
emu.addMemoryCallback(guarded(function(a,v)
 if phase=='restore'then return end
 if watch[a]and r(a)~=v then local s=emu.getState();files['actor_writes.tsv']:write(string.format('%d\t%s\t%02X\t%05X\t%02X\t%02X\t%02X:%04X\n',frame,phase,watch[a],a,r(a),v,s['cpu.k'],s['cpu.pc']))end
 if a==0x10f9 and r(a)~=v then flags_writes=flags_writes+1;log('B8B9_WRITE_'..string.format('%02X_%02X',r(a),v))end
end,false),emu.callbackType.write,0x1000,0x14ff,emu.cpuType.snes,emu.memType.snesWorkRam)
emu.addMemoryCallback(guarded(function(a,v)
 if phase=='restore'then return end;sram_writes=sram_writes+1
 local s=emu.getState();files['sram_writes.tsv']:write(string.format('%d\t%06X\t%02X\t%02X:%04X\n',frame,a,v,s['cpu.k'],s['cpu.pc']))
 need(active_save,'SRAM_WRITE_OUTSIDE_SAVE')
end,false),emu.callbackType.write,0x700000,0x701fff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(guarded(function()
 if phase=='restore'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not reset_requested then for _,p in ipairs(c.inputs)do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
 elseif not completed then if preview_ready then local t=frame-preview_ready;inp.a=t>=80 and t<82 or t>=140 and t<142 else local t=frame-c.reset_frame;inp.a=t>=60 and t<482 and t%60<2 end end
 for k,v in pairs(inp)do if v then log('INPUT_'..k:upper())end end
 emu.setInput(inp,0,0)
end,false),emu.eventType.inputPolled)
emu.addEventCallback(guarded(function()
 if phase=='restore'then return end;frame=frame+1
 later(function()
  local sig=sixsig();local isfield=field();local n=#visible()
  if sig~=signature then signature=sig;stable=0;log('SIX_STATE_CHANGED')end
  if isfield then stable=stable+1 else stable=0 end
  local testing=phase=='caller_continuation'or phase=='field_before_save'or phase=='field_after_menu'or phase=='actual_load_return'or phase=='field_after_load'
  if testing and isfield and n>0 then
   if not first_visible then first_visible=frame;log('FIRST_VISIBLE_ORIGINAL_SIX');snap('first_visible')end
   if stable>=30 then finish('FAIL_SIX_REAPPEARED_'..phase);return end
  end
  if frame==120 then
   need(caller_return and isfield and stable>=30,'INITIAL_FIELD_NOT_STABLE')
   need(n==0 and r(0x10f9)==0x2d and rw(0x100b)==0x4a75,'INITIAL_FIELD_CONTRACT')
   phase='field_before_save';log('STABLE_FIELD_BEFORE_SAVE');snap('field_before_save')
  elseif frame==150 then need(isfield and n==0 and r(0x10f9)==0x2d,'PRE_MENU_FIELD');phase='menu_save';signature=nil;stable=0;first_visible=nil
  elseif phase=='menu_save'and frame>=782 and isfield then
   need(saves==1 and save_returns==1,'MENU_RETURN_SAVE_COUNT');phase='field_after_menu';menu_return=frame;signature=sig;stable=1;first_visible=nil;log('FIELD_RETURN_AFTER_MENU');snap('menu_return')
  elseif frame==c.reset_frame then
   need(phase=='field_after_menu'and isfield and stable>=30 and n==0,'PRE_RESET_FIELD_CONTRACT')
   need(r(0x10f9)==0x2d and rw(0x100b)==0x4a75,'PRE_RESET_PROGRESS_POSITION')
   log('STABLE_FIELD_AFTER_MENU');snap('field_after_menu');phase='title_load';reset_requested=true;signature=nil;stable=0;first_visible=nil;log('CONSOLE_RESET_REQUEST');emu.reset()
  end
  local expected_depth=({[300]=1,[360]=1,[540]=2,[600]=1,[660]=1,[720]=2,[780]=1})[frame]
  if expected_depth then
   need(phase=='menu_save'and r(0x1684)==1 and r(0x129b)==expected_depth,'UNEXPECTED_MENU_STATE_BEFORE_INPUT_'..frame)
   if frame==540 then need(loads==3 and load_returns==3,'THREE_MENU_PREVIEWS')end
   if frame==660 then need(saves==1 and save_returns==1,'SAVE_FINISHED_BEFORE_NEXT_INPUT')end
   if frame==720 then need(loads==6 and load_returns==6,'SIX_MENU_PREVIEWS')end
   log('EXPECTED_MENU_STATE_BEFORE_INPUT_'..frame)
  end
  if completed and isfield and phase=='actual_load_return'then phase='field_after_load';signature=sig;stable=1;log('FIELD_RETURN_AFTER_LOAD');snap('load_field_return')end
  if completed and frame-completed>=180 then
   need(phase=='field_after_load'and isfield and stable>=30 and n==0,'FINAL_FIELD_CONTRACT')
   need(saves==1 and save_returns==1 and loads==load_returns and title_loads==4,'FINAL_COUNTS')
   need(r(0x10f9)==0x2d and rw(0x100b)==0x4a75 and raw(0x101d,124)==string.rep('\255',124),'FINAL_PROGRESS_POSITION_BAG')
   finish('PASS_CURRENT_ACCEPTED_SIX_SAVE_LOAD');return
  end
  if frame>=c.frames then finish('FAIL_FRAME_CAP_'..c.frames)end
 end)
end,false),emu.eventType.endFrame)
