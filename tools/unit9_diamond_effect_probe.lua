-- Controlled existing selector inputs; native action/effect bytes remain unchanged.
-- No selected-action, HP-result or resistance writes after selection.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_DIAMOND_EFFECT_JOB')))
local phase='restore';local frame=0;local records={};local starts=0;local selected=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function ww(a,v)w(a,v);w(a+1,v>>8)end
local function raw(a,n)local t={}for k=0,n-1 do t[#t+1]=string.format('%02X',r(a+k))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState();records[#records+1]=string.format('%d\t%s\tpc=%02X:%04X\tvm=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\td=%04X\tp=%02X\theroHP=%d\tenemyHP=%d\tmask=%s\taction=%s\tmana=%s\tcc=%04X\tcb=%04X\n',frame,tag,s['cpu.k'],s['cpu.pc'],r(0x1271),rw(0x126f),s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.d'],s['cpu.ps'],rw(0x1600e),rw(0x1700e),raw(0x16068,2),raw(0x1373,2),raw(0x17026,10),rw(0x12cc),rw(0x12cb))
end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
end
local function finish(result)
 phase='saving';log(result);snapshot('final');local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(records));f:close()
 f=assert(io.open(cfg.output..'/final.png','wb'));f:write(emu.takeScreenshot());f:close()
 f=assert(io.open(cfg.output..'/result.json','w'));f:write(string.format('{"result":"%s","frames":%d,"starts":%d,"selected":%d,"HP":%d,"mask":"%s"}\n',result,frame,starts,selected,rw(0x1600e),raw(0x16068,2)));f:close();phase='done';emu.stop()
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 assert(raw(0x1ff10,2)=='5A05' and rw(0x17010)==40000)
 ww(0x1600e,10000);ww(0x16010,10000)
 for i=0,9 do local mana=i==cfg.school and 40 or 0;local mask=i==cfg.school and cfg.learned or 0;w(0x17026+i,mana);w(0x17030+i,mana);w(0x1703a+i,mask)end
 w(0x17022,80)
 phase='run';log('SETUP');snapshot('setup')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local selector_fixture=0
emu.addMemoryCallback(function()
 if phase~='run'then return end;selector_fixture=selector_fixture+1
 if selector_fixture==1 then
  w(0x1ff08,assert(cfg.rng));w(0x1ff09,0);w(0x1324,80);w(0x13b1,0)
  for i=0,9 do local mana=i==cfg.school and 40 or 0;local mask=i==cfg.school and cfg.learned or 0;w(0x1328+i,mana);w(0x133c+i,mask)end
  log('SELECTOR_INPUT_FIXTURE')
 end
end,emu.callbackType.exec,0x218000,0x218000,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run' or r(0x1271)~=0x1d then return end
 local pc=rw(0x126f)
 if pc==0x8451 then starts=starts+1;log('AI_ENTRY');if starts>=2 then finish('NEXT_AI');return end end
 if pc==0x864c then selected=selected+1;log('SELECTED')end
 if (pc>=0x9d50 and pc<=0x9dbc) or (pc>=0xa010 and pc<=0xa085) or (pc>=0xa2f4 and pc<=0xa325) then log('EFFECT_VM')end
end,emu.callbackType.exec,0x00dda2,0x00dda2,emu.cpuType.snes,emu.memType.snesMemory)
for _,pair in ipairs({{0x1600e,0x1600f},{0x16068,0x16069}})do
 emu.addMemoryCallback(function(a,v)if phase=='run'then log(string.format('READ_%05X_%02X',a&0x1ffff,v))end end,emu.callbackType.read,pair[1],pair[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
for _,pair in ipairs({{0x1600e,0x1600f},{0x17026,0x1702f}})do
 emu.addMemoryCallback(function(a,v)if phase=='run'then log(string.format('WRITE_%05X_%02X',a&0x1ffff,v))end end,emu.callbackType.write,pair[1],pair[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(function()
 if phase~='run'then return end
 emu.setInput({right=frame>=60 and frame<62 or frame>=120 and frame<122,a=frame>=180 and frame%45<2},0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if frame>=720 then phase='pending';local cb;cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);finish('ONE_ACTION_WINDOW')
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
end,emu.eventType.endFrame)
