local root='/workspace/scratch/6feb9947d653/'
local d=root..'analysis/work/sfc_action_execution/'
local cfg=dofile(d..'config.lua')
local out=assert(io.open(d..cfg.name..'.tsv','w'))
local ready=false;local frames=0;local steps=0;local starts=1;local budget_pending=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function ww(a,v)w(a,v);w(a+1,v>>8)end
local function raw(a,n)local t={}for i=a,a+n-1 do t[#t+1]=string.format('%02X',r(i))end return table.concat(t)end
local function log(tag)
 local s=emu.getState();out:write(string.format('%s frame=%d CPU=%02X:%04X VM=%02X:%04X work=%s meta=%02X actor=%s playerHP=%d enemyHP=%d mana=%s rng=%s\n',tag,frames,s['cpu.k'],s['cpu.pc'],r(0x1271),rw(0x126f),raw(0x1370,8),r(0x13d0),raw(0x17065,8),rw(0x1600e),rw(0x1700e),raw(0x17026,10),raw(0x1ff08,2)));out:flush()
end
local function save(name)local f=assert(io.open(d..cfg.name..'_'..name..'.mss','wb'));f:write(emu.createSavestate());f:close()end
local function screen()
 local f=assert(io.open(d..cfg.name..'.ppm','wb'));f:write('P6\n256 239\n255\n');local t={}
 for _,v in ipairs(emu.getScreenBuffer())do t[#t+1]=string.char((v>>16)&255,(v>>8)&255,v&255)end;f:write(table.concat(t));f:close()
end
local function guard(fn)return function(...)
 local ok,res=pcall(fn,...);if not ok then log('ERROR '..tostring(res));ready=false;emu.stop()else return res end
end end
local cb;cb=emu.addMemoryCallback(guard(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(root..'analysis/work/sfc_action_compare/ai_entry.mss','rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local context={1,0,0,9,0xa5,1,9,0,cfg.x,cfg.y,0,0,0,0,0,0}
 for i,v in ipairs(context)do w(0x1feff+i,v)end
 w(0x130c,0xf5);w(0x1700a,0xf5);w(0x13b1,0);w(0x1324,80);w(0x17022,80)
 local mana={0,40,0,40,0,40,0,40,0,40};local mask={0,0xb1,0,0x55,0,0x41,0,0,0,0x48}
 for i=1,10 do w(0x1327+i,mana[i]);w(0x17025+i,mana[i]);w(0x1702f+i,mana[i]);w(0x133b+i,mask[i]);w(0x17039+i,mask[i])end
 for i=0,15 do w(0x1355+i,0xff);w(0x17053+i,0xff)end
 w(0x1355,0x64);w(0x1356,9);w(0x1367,1);w(0x17053,0x64);w(0x17054,9);w(0x17065,1)
 ww(0x1600e,10000);ww(0x16010,10000);ww(0x1700e,20000);ww(0x17010,40000)
 ready=true;log('ARTIFICIAL AI/ACTOR INPUT')
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(guard(function()
 if not ready then return end;steps=steps+1;local pc=rw(0x126f)
 if steps<180 then log('VM')end
 if r(0x1271)==0x1d and pc==0x8451 then
  starts=starts+1;log('AI ENTRY '..starts)
  if starts>=2 then save('next_ai');log('SUCCESS NEXT AI');screen();ready=false;out:close();emu.stop()end
 end
 if r(0x1271)==0x1d and pc==0x864c then log('SELECTED');save('selected')end
end),emu.callbackType.exec,0xdda2,0xdda2,emu.cpuType.snes,emu.memType.snesMemory)
for _,range in ipairs({{0x17026,0x1702f},{0x1600e,0x16011},{0x1700e,0x17011},{0x17065,0x1706c}})do
 emu.addMemoryCallback(guard(function(a,v)if ready then log(string.format('WRITE %06X %02X -> %02X',a,r(a&0x1ffff),v))end end),emu.callbackType.write,range[1],range[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(function()if ready then emu.setInput({a=frames%60<2},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(guard(function()
 if ready then frames=frames+1;if frames>=600 then budget_pending=true end end
end),emu.eventType.endFrame)
emu.addMemoryCallback(guard(function()if ready and budget_pending then log('BUDGET');save('budget');screen();ready=false;out:close();emu.stop()end end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
