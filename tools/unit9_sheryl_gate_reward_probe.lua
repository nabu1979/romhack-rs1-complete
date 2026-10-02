local cfg=dofile(assert(os.getenv('RS1_UNIT9_JOB')))
local out=assert(io.open(cfg.output,'w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function rec(base,i,id,count)w(base+i*2,id);w(base+i*2+1,count or 1)end
local stones={0x26,0xe0,0xe1,0xe2,0xe3,0xe6,0xe9}
local idx=0

local function setup(c)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 for i=0,14 do rec(0x45,i,0xff,0xff) end
 w(0x119d,1)
 for i=0,63 do rec(0x101d,i,0xff,0xff) end
 w(0x2a,0xa6);w(0x2b,0x5d)
 w(0x10f9,((c.stage or 0)<<4)|0x0d)

 if c.mode=='gate' then
  if c.layout=='inventory' then
   for i,id in ipairs(stones)do rec(0x101d,i-1,id,1)end
  elseif c.layout=='equipment' then
   for i,id in ipairs(stones)do rec(0x45,i-1,id,1)end
  elseif c.layout=='mix' then
   for i,id in ipairs(stones)do
    if i%2==0 then rec(0x45,i-1,id,1) else rec(0x101d,i-1,id,1) end
   end
  elseif c.layout=='missing' then
   local k=0
   for _,id in ipairs(stones)do
    if id~=c.missing then rec(0x101d,k,id,1);k=k+1 end
   end
  elseif c.layout=='full62' then
   for i=0,61 do rec(0x101d,i,0x40,1)end
   for i,id in ipairs(stones)do rec(0x45,i-1,id,1)end
  end
 else
  if c.layout=='free' then
   for i=0,3 do rec(0x101d,i,0x40,1)end
  elseif c.layout=='full62' then
   for i=0,61 do rec(0x101d,i,0x40,1)end
  end
 end

 local s=emu.getState()
 s['cpu.k']=0x30;s['cpu.pc']=c.entry;s['cpu.ps']=0x24
 s['cpu.d']=0;s['cpu.dbr']=0;s['cpu.sp']=0x1ef0
 s['cpu.a']=0;s['cpu.x']=0;s['cpu.y']=0
 emu.setState(s)
end

local first
first=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(first,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 idx=1;setup(cfg.cases[idx])
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)

for _,stop in ipairs({cfg.stop_gate,cfg.stop_reward})do
 emu.addMemoryCallback(function()
  local c=cfg.cases[idx]
  if not c or c.stop~=stop then return end
  local s=emu.getState()
  local found={}
  for i=0,61 do
   local id=r(0x101d+i*2)
   if id==0xe4 then found[#found+1]=string.format('%d:%02X',i,r(0x101e+i*2))end
  end
  out:write(string.format(
   '%s\tmode=%s\ta=%02X\tflagbyte=%02X\tdp2a=%02X\tdp2b=%02X\te4=%s\tslot62=%02X%02X\tslot63=%02X%02X\n',
   c.name,c.mode,s['cpu.a']&255,r(0x10f9),r(0x2a),r(0x2b),
   table.concat(found,','),r(0x1099),r(0x109a),r(0x109b),r(0x109c)))
  out:flush()
  idx=idx+1
  if idx>#cfg.cases then out:close();emu.stop() else setup(cfg.cases[idx]) end
 end,emu.callbackType.exec,stop,stop,emu.cpuType.snes,emu.memType.snesMemory)
end
