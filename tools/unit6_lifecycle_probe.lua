-- Lifecycle observer; run with RS1_UNIT6_JOB pointing to a Lua table.
-- cfg: source, output (absolute paths), frames, inputs={first,last,buttons}.
-- Optional stop_on_target/root counts bound the experiment.
-- fixture_x, when explicit, changes only X at the first NPC call (logged).
-- Without fixture_x, this observer performs no ROM/CPU/RAM injection.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_JOB'),'RS1_UNIT6_JOB required'))
local out=assert(io.open(cfg.output..'/trace.tsv','w'))
local phase='restore'
local frame=0
local rows=0
local target_count=0
local roots=0
local injected=false
local ended=nil
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function rw(a) return r(a)|(r(a+1)<<8) end
local function hexrange(a,n)
  local t={} for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i)) end
  return table.concat(t)
end
local function log(tag)
  rows=rows+1;assert(rows<4000,'trace bound exceeded')
  local s=emu.getState()
  out:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tdepth=%02X\tmode=%02X\tfield=%04X\tpos=%02X:%02X\tface=%02X\towner=%s\tscope=%s\tbackup=%02X\tslots=%s\tnpc=%04X\n',
    frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],
    r(0x129b),r(0x1684),rw(0x180a),r(0x100b),r(0x100c),r(0x11a0),hexrange(0x1ff00,16),hexrange(0x1ff10,2),r(0x1ff41),hexrange(0x129c,32),rw(0x15f9)))
  out:flush()
end
local function finish(tag)
  phase='saving';log(tag)
  local f=assert(io.open(cfg.output..'/state.mss','wb'));f:write(emu.createSavestate());f:close()
  local t={} for a=0,0x1ffff do t[#t+1]=string.char(r(a)) end
  f=assert(io.open(cfg.output..'/ram.bin','wb'));f:write(table.concat(t));f:close()
  f=assert(io.open(cfg.output..'/screen.png','wb'));f:write(emu.takeScreenshot());f:close()
  log('SAVED');phase='done';out:close();emu.stop()
end
local cb
cb=emu.addMemoryCallback(function()
  if phase~='restore' then return end
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  local f=assert(io.open(cfg.source,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
  phase='run';log('RESTORED')
  if cfg.frames==0 then finish('ROUNDTRIP') end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local hooks={0x01c0d6,0x21b000,0x00980c,0x009ff7,0x00a01a,0x00a070,0x00a154,0x00a168,0x00a0de,0x009fb0,0x00b861,0x008797,0x21b800,0x02c001}
for _,addr in ipairs(hooks) do
  emu.addMemoryCallback(function()
    if phase~='run' then return end
    if addr==0x01c0d6 and cfg.fixture_x and not injected then
      log('FIXTURE_BEFORE')
      local s=emu.getState();s['cpu.x']=cfg.fixture_x;emu.setState(s)
      injected=true;log('FIXTURE_X_ONLY')
    end
    log('HOOK')
    if addr==0x009fb0 then ended=frame end
    if addr==0x01c0d6 then roots=roots+1 end
    if addr==0x00a070 then
      local s=emu.getState();local y=s['cpu.y']
      if r(0x129e+y)==0x22 then target_count=target_count+1 end
      if (cfg.stop_on_target and target_count>=cfg.stop_on_target) or (cfg.stop_on_roots and roots>=cfg.stop_on_roots) then finish('ROOT_RESOLVED') end
    end
  end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
  if phase~='run' then return end
  local buttons={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
  for _,step in ipairs(cfg.inputs or {}) do
    if frame>=step.first and frame<step.last then for k,v in pairs(step.buttons) do buttons[k]=v end end
  end
  emu.setInput(buttons,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
  if phase~='run' then return end
  frame=frame+1
  if frame%30==0 then log('FRAME') end
  if frame>=cfg.frames or (ended and cfg.finish_after_end and frame-ended>=cfg.finish_after_end) then
    phase='save_pending'
    emu.addMemoryCallback(function() if phase=='save_pending' then finish('FRAME_LIMIT') end end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  end
end,emu.eventType.endFrame)
