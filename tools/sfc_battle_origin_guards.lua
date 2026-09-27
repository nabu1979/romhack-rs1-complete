local dst='/workspace/scratch/6feb9947d653/analysis/work/sfc_battle_origin/'
local out=assert(io.open(dst..'guards.tsv','w'))
local phase='next';local idx=0;local before;local frames=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for i=a,a+n-1 do t[#t+1]=string.format('%02X',r(i))end return table.concat(t)end
local function log(t)out:write(t..'\n');out:flush()end
local cases={}
local function add(kind,name,patch,valid)cases[#cases+1]={kind=kind,name=name,patch=patch or {},valid=valid or false}end
add('field','valid',{},true)
add('field','owner',{{0x1ff00,0}})
add('field','owner_slot',{{0x1ff01,8}})
add('field','slot_bank',{{0x129e,0x1a}})
add('field','cursor',{{0x129c,3}})
add('field','end',{{0x129f,4}})
add('field','command_low',{{0x15f0,8}})
add('field','command_high',{{0x15f1,9}})
add('begin','valid',{},true)
add('begin','pending_absent',{{0x1ff02,0}})
add('begin','pending_wrong',{{0x1ff02,0xc6}})
add('begin','expected_selector',{{0x1ff03,8}})
add('begin','owner',{{0x1ff00,0}})
add('begin','live_absent',{{0x1ff07,0}})
add('begin','slot_depth',{{0x129b,1}})
add('begin','slot_bank',{{0x129e,0x1a}})
add('begin','vm_bank',{{0x1271,0x20}})
add('begin','vm_cursor',{{0x126f,0xe3}})
add('begin','consumed_token',{{0x1ff02,0},{0x1ff04,0xa5},{0x1ff07,0}})
add('cleanup','clear')
add('load','clear')
add('alternate','clear')
local seeds={}
for _,name in ipairs({'field_bridge_entry','battle_bridge_entry','after_startup'})do
 local f=assert(io.open(dst..name..'.mss','rb'));seeds[name]=f:read('*a');f:close()
end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then phase='failed';log('ERROR '..tostring(res));emu.stop()else return res end
end end
emu.addMemoryCallback(guard(function()
 if phase~='next'then return end;idx=idx+1
 if idx>#cases then log('SUCCESS '..#cases..' CASES');phase='done';out:close();emu.stop();return end
 local c=cases[idx]
 local seed=c.kind=='field' and 'field_bridge_entry' or ((c.kind=='begin' or c.kind=='alternate')and 'battle_bridge_entry' or 'after_startup')
 assert(emu.loadSavestate(seeds[seed]));for _,p in ipairs(c.patch)do w(p[1],p[2])end
 w(0x1feff,0x69);w(0x1ff10,0x96)
 if c.kind=='cleanup' or c.kind=='load'then
  emu.write(0x4200,0,emu.memType.snesMemory)
  local s=emu.getState();s['cpu.k']=c.kind=='cleanup' and 2 or 0;s['cpu.pc']=c.kind=='cleanup' and 0xc001 or 0x8797
  s['cpu.ps']=0x24;s['cpu.d']=0x1200;s['cpu.sp']=0x1f00;s['cpu.dbr']=c.kind=='cleanup' and 0x7f or 0;emu.setState(s)
 elseif c.kind=='alternate'then local s=emu.getState();s['cpu.k']=0x20;s['cpu.pc']=0x8500;emu.setState(s)end
 before=emu.getState();phase='run';log(string.format('CASE %d %s %s before=%s',idx,c.kind,c.name,raw(0x1ff00,16)))
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for _,pc in ipairs({0x018005,0x028000,0x02c023,0x00879c,0x028050})do
 emu.addMemoryCallback(guard(function()
  if phase~='run'then return end;local c=cases[idx]
  local target={field=0x018005,begin=0x028000,cleanup=0x02c023,load=0x00879c,alternate=0x028050}
  if pc~=target[c.kind]then return end
  if c.kind=='field'then
   assert(r(0x1ff02)==(c.valid and 0xc7 or 0),'pending');assert(r(0x1ff07)==(c.valid and 1 or 0),'live')
  elseif c.kind=='begin'then
   assert(r(0x1ff02)==0,'consume');assert(r(0x1ff04)==(c.valid and 0xa5 or 0),'active')
  else for a=0x1ff00,0x1ff0f do assert(r(a)==0,'clear')end end
  assert(r(0x1feff)==0x69 and r(0x1ff10)==0x96,'neighbor overwrite')
  local reg='not-applicable'
  if c.kind=='field' or c.kind=='begin' or c.kind=='alternate'then
   local s=emu.getState()
   for _,k in ipairs({'cpu.a','cpu.x','cpu.y','cpu.d','cpu.dbr','cpu.ps'})do assert(s[k]==before[k],k..' mismatch '..tostring(s[k])..' '..tostring(before[k]))end
   assert(s['cpu.sp']==before['cpu.sp']-(c.kind=='field' and 6 or 3),'stack mismatch');reg='PASS'
  end
  log(string.format('PASS %d %s %s delegate=%06X registers=%s context=%s neighbors=%s/%s',idx,c.kind,c.name,pc,reg,raw(0x1ff00,16),raw(0x1feff,1),raw(0x1ff10,1)));phase='next'
 end),emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(guard(function()frames=frames+1;assert(frames<100,'frame budget')end),emu.eventType.endFrame)
