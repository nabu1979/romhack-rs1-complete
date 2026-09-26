-- Screen-driven repetition of the user-specified retreat action.
-- No CPU/HP/flag writes. Stop on defeat and preserve the following transition.
local root='/workspace/scratch/6feb9947d653/'
local cfg=assert(loadfile(root..'analysis/work/aisha_rescue_auto_config.lua'))()
local work=root..cfg.work..'/'
local log=assert(io.open(work..'control.tsv','w'))
local ready=false;local done=false;local ticks=0;local phase='await_hp'
local pending=nil;local pulse=0;local last=-100;local action=-100;local stable=0
local turns=0;local zeroAt=nil;local menuSince=nil
local function rb(a) return emu.read(a,emu.memType.snesWorkRam) end
local function rw(a) return rb(a)|(rb(a+1)<<8) end
local function note(s) log:write(string.format('%d\t%s\thp=%d\tphase=%s\n',ticks,s,rw(0x1600e),phase));log:flush() end
local function once(fn)
 local cb;cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function screen(name)
 local f=assert(io.open(work..name..'.ppm','wb'));f:write('P6\n256 239\n255\n')
 for _,v in ipairs(emu.getScreenBuffer()) do f:write(string.char((v>>16)&255,(v>>8)&255,v&255)) end;f:close()
end
local function stop(reason)
 if done then return end;done=true;pending=nil;note(reason);screen('screen')
 once(function()
  local s=emu.getState();note(string.format('STOP frame=%d PC=%02X:%04X',s.frameCount,s['cpu.k'],s['cpu.pc']))
  local f=assert(io.open(work..'last.mss','wb'));f:write(emu.createSavestate());f:close();log:close();emu.stop()
 end)
end
local function press(key) pending=key;pulse=2;last=ticks;note('PRESS '..key) end
once(function()
 local f=assert(io.open(root..cfg.source,'rb'));local b=f:read('*a');f:close()
 assert(emu.loadSavestate(b));ready=true;note('RESTORED')
end)
local watch={[0xc6da]=true,[0xc6f3]=true,[0x9902]=true,[0xc6f4]=true,[0xcf8a]=true,[0xd030]=true}
emu.addMemoryCallback(function()
 if not ready or done then return end
 local ptr=rw(0x126f)
 if watch[ptr] then
  local s=emu.getState()
  note(string.format('VM=%04X DP=%04X target=%02X workhp=%04X status=%02X enemyhp=%d',ptr,s['cpu.d'],rb(0x1375),rw(0x138d),rb(0x1600d),rw(0x1700e)))
  if ptr==0xc6f3 and rb(0x1375)==0 and rw(0x1600e)==0 and not zeroAt then
   zeroAt=ticks;phase='defeat';pending=nil;note('HP_ZERO')
  end
 end
end,emu.callbackType.exec,0x5da2,0x5da2,emu.cpuType.snes,emu.memType.snesPrgRom)
emu.addEventCallback(function()
 if not ready then return end
 local t={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not done and pending and pulse>0 then t[pending]=true;pulse=pulse-1;if pulse==0 then pending=nil end end
 emu.setInput(t,0,0)
 local got=emu.getInput(0,0);for k,v in pairs(t) do assert(got[k]==v) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not ready or done then return end;ticks=ticks+1
 if ticks%300==0 then note('PROGRESS') end
 if zeroAt then
  if (ticks-zeroAt)%60==0 then screen(string.format('defeat_%04d',ticks-zeroAt)) end
  if ticks-zeroAt>=300 then stop('DEFEAT_TRANSITION_CHECKPOINT') end;return
 end
 if ticks>=cfg.max_frames then stop('FRAME_BUDGET_CHECKPOINT');return end
 if ticks%4~=0 or ticks-last<20 then return end
 local pix=emu.getScreenBuffer()
 local function rgb(x,y) local v=pix[y*256+x+1];return (v>>16)&255,(v>>8)&255,v&255 end
 local function cyan(x,y) local r,g,b=rgb(x,y);return r==214 and g==255 and b==255 end
 local panel=cyan(30,60);local menu=panel and cyan(30,105)
 if phase=='await_hp' or phase=='action' then
  local white=0
  for y=65,80 do for x=182,235 do local r,g,b=rgb(x,y);if r>240 and g>240 and b>240 then white=white+1 end end end
  if white>20 and not panel and ticks-action>180 then stable=stable+4 else stable=0 end
  if stable>=24 then
   if cfg.max_turns and turns>=cfg.max_turns then stop('TURN_LIMIT_CHECKPOINT');return end
   press('r');phase='await_panel';stable=0
  end
 elseif phase=='await_panel' then
  if menu then phase='menu';menuSince=ticks
  elseif panel then press('r');phase='await_menu' end
 elseif phase=='await_menu' then
  if menu then phase='menu';menuSince=ticks end
 elseif phase=='menu' then
  if not menu then stop('UNEXPECTED_MENU_CLOSED');return end
  local selected=nil
  for row=0,3 do
   local n=0
   for y=61+row*16,68+row*16 do for x=30,104 do local r,g,b=rgb(x,y);if r>200 and g<155 and b<155 then n=n+1 end end end
   if n>10 then selected=row end
  end
  if selected==3 then
   turns=turns+1;screen(string.format('selected_%02d',turns));note('RETREAT_SELECTED')
   press('a');phase='action';action=ticks;stable=0
  elseif selected~=nil then press('down');menuSince=ticks
  elseif ticks-menuSince>=40 then press('down');menuSince=ticks end
 end
 if ticks-last>240 and phase~='action' then stop('NO_UI_PROGRESS_CHECKPOINT') end
end,emu.eventType.endFrame)
