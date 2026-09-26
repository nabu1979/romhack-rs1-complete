-- Artificial unit fixture: execute unmodified ROM VM paths, not a battle.
local root='/workspace/scratch/6feb9947d653/'
local work=root..'analysis/work/sfc_hp_boundary/'
local cfg=assert(loadfile(work..'cases.lua'))()
local trace=assert(io.open(work..'trace.tsv','w'))
local results=assert(io.open(work..'results.tsv','w'))
results:write('id\tkind\thp\tmax\tamount\tobserved_hp\tobserved_max\tresult_138d\tamount_after\tbranch\tsteps\n')
local function rb(a) return emu.read(a,emu.memType.snesWorkRam) end
local function rw(a) return rb(a)|(rb(a+1)<<8) end
local function wb(a,v) emu.write(a,v&255,emu.memType.snesWorkRam) end
local function ww(a,v) wb(a,v);wb(a+1,v>>8) end
local function store(name,b) local f=assert(io.open(work..name,'wb'));f:write(b);f:close() end
local function loadfilebytes(name) local f=assert(io.open(name,'rb'));local b=f:read('*a');f:close();return b end
local source=loadfilebytes(root..'analysis/work/gray_verified_field_ready/last.mss')
local phase='restore';local frames=0;local polls=0;local wantStart=false
local index=0;local steps=0;local active=nil;local seed=nil
local dp=0x1200
local function log(tag)
 local s=emu.getState()
 trace:write(string.format('%s\tcase=%d\tPC=%02X:%04X\tDP=%04X\tSP=%04X\tP=%02X\tVM=%02X:%04X\tstack=%04X\thp=%d\tmax=%d\td7=%d\t8d=%d\n',tag,index,s['cpu.k'],s['cpu.pc'],s['cpu.d'],s['cpu.sp'],s['cpu.ps'],rb(dp+0x71),rw(dp+0x6f),rw(0x1658),rw(0x1700e),rw(0x17010),rw(0x13d7),rw(0x138d)))
 trace:flush()
end
local function beginCase()
 index=index+1
 if index>#cfg then
  phase='done';log('ALL_CASES_COMPLETE');store('last.mss',emu.createSavestate())
  trace:close();results:close();emu.stop();return
 end
 assert(emu.loadSavestate(seed))
 active=cfg[index];steps=0
 emu.write(0x4200,0,emu.memType.snesMemory)
 emu.write(0x420b,0,emu.memType.snesMemory)
 emu.write(0x420c,0,emu.memType.snesMemory)
 for a=dp+0x69,dp+0x71 do wb(a,0) end
 for a=0x1648,0x165b do wb(a,0) end
 wb(0x1648,0x1d);ww(0x1658,0x165a)
 ww(dp+0x6f,active.kind=='damage' and 0x98f7 or 0x9e92)
 wb(dp+0x71,0x1d);wb(dp+0x6b,0x1d)
 wb(0x1375,0x10);ww(0x13d7,active.amount)
 ww(0x138d,0);ww(0x138f,0);ww(0x1396,0);ww(0x1398,0)
 wb(0x1700d,0x45);ww(0x1700e,active.hp);ww(0x17010,active.max);wb(0x17012,0x67)
 emu.setState({['cpu.k']=0,['cpu.pc']=0xdda2,['cpu.d']=dp,['cpu.dbr']=0,
  ['cpu.sp']=0x1eff,['cpu.ps']=0x24,['cpu.a']=0,['cpu.x']=0,['cpu.y']=0,
  ['cpu.emulationMode']=false,['cpu.needNmi']=false,['cpu.nmiFlagCounter']=0,
  ['cpu.irqSource']=0,['cpu.prevIrqSource']=0,['internalRegisters.enableNmi']=false})
 local s=emu.getState();assert(s['cpu.pc']==0xdda2 and s['cpu.d']==dp and s['cpu.ps']==0x24)
 phase='case';log('CASE_BEGIN');store(string.format('case_%02d_start.mss',index),emu.createSavestate())
end
local function finishCase(branch)
 log('CASE_END_'..branch)
 assert(rb(0x1700d)==0x45 and rb(0x17012)==0x67,'Adjacent bytes altered')
 results:write(string.format('%d\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%s\t%d\n',index,active.kind,active.hp,active.max,active.amount,rw(0x1700e),rw(0x17010),rw(0x138d),rw(0x13d7),branch,steps));results:flush()
 store(string.format('case_%02d_end.mss',index),emu.createSavestate())
 phase='next'
end
local function execute()
 if phase=='next' then beginCase();return end
 if phase=='restore' then
  assert(emu.loadSavestate(source));phase='preflight';log('SOURCE_RESTORED')
  assert(emu.getState().frameCount==2493,'Source fixture changed')
  return
 end
 if phase=='preflight' and wantStart then
  log('PREFLIGHT_INPUT_OK');assert(polls>0,'No input polling')
  local s=emu.getState();local original=rb(0x1ff8)
  wb(0x1ff8,0xa5);local saved=emu.createSavestate();wb(0x1ff8,0x5a)
  assert(emu.loadSavestate(saved));assert(rb(0x1ff8)==0xa5)
  local q=emu.getState();assert(q['cpu.pc']==s['cpu.pc'] and q['cpu.sp']==s['cpu.sp'] and q['cpu.d']==s['cpu.d'])
  wb(0x1ff8,original);seed=emu.createSavestate();store('preflight_seed.mss',seed)
  log('PREFLIGHT_SAVE_RESTORE_OK');beginCase();return
 end
 if phase~='case' then return end
 steps=steps+1;assert(steps<20000,'Unit instruction budget exceeded')
 local s=emu.getState();local pc=s['cpu.k']*65536+s['cpu.pc']
 if pc==0xdda2 then
  local ptr=rw(dp+0x6f);log('VM_DISPATCH')
  if active.kind=='damage' and (ptr==0x990f or ptr==0x9902) then
   finishCase(ptr==0x990f and 'positive' or 'zero');return
  elseif active.kind=='heal' and ptr==0x9eac then finishCase('writeback');return end
 elseif pc==0xe59d or pc==0xe4de then log('ARITH_NATIVE') end
end
emu.addMemoryCallback(function()
 local ok,err=pcall(execute)
 if not ok then phase='failed';trace:write('HARNESS_ERROR '..tostring(err)..'\n');trace:flush();results:flush();emu.stop() end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='preflight' then return end
 local input={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 emu.setInput({a=true},0,0);assert(emu.getInput(0,0).a==true)
 emu.setInput(input,0,0);assert(emu.getInput(0,0).a==false);polls=polls+1
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase=='preflight' then frames=frames+1;if frames>=2 then wantStart=true end end
end,emu.eventType.endFrame)
