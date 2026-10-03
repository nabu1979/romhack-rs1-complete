-- Counterfactual qualification/storage controls from the real award-entry
-- state. No PC/stack/choice injection; no screenshot needed at this boundary.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_REWARD_JOB')))
local phase='restore';local records={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v,emu.memType.snesWorkRam)end
local function log(tag)
 local s=emu.getState()
 records[#records+1]=string.format('0\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tscope=%02X%02X\tB8B9=%02X\tresult=%04X\n',tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x1ff10),r(0x1ff11),r(0x10f9),r(0x15f2)|(r(0x15f3)<<8))
end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));assert(f:write(table.concat(t)));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));assert(f:write(emu.createSavestate()));f:close()
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local s=emu.getState();assert(s['cpu.k']==0x21 and s['cpu.pc']==0xc200)
 local g=cfg.guard
 if g=='full62' then for i=0,61 do w(0x101d+i*2,0x40);w(0x101e+i*2,1)end
 elseif g=='completed' then w(0x10f9,0x1d)
 elseif g=='inactive' then w(0x1ff10,0)
 elseif g=='accepted_only' then w(0x1ff11,4)
 elseif g=='initialized_only' then w(0x1ff11,5)
 elseif g=='nonvictory_cleanup' then w(0x1ff11,7)
 elseif g=='consumed' then w(0x1ff11,8)
 elseif g=='wrong_result' then w(0x15f2,r(0x15f2)&0xfe)
 else error('Unknown guard')end
 phase='run';log('RESTORED_SETUP');snapshot('setup')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end;phase='done';log('AWARD_RETURN');snapshot('final')
 local f=assert(io.open(cfg.output..'/trace.tsv','w'));assert(f:write(table.concat(records)));f:close()
 f=assert(io.open(cfg.output..'/result.json','w'));f:write(string.format('{"result":"GUARD_RETURN","scope":"%02X%02X","flagbyte":%d}\n',r(0x1ff10),r(0x1ff11),r(0x10f9)));f:close();emu.stop()
end,emu.callbackType.exec,0x21bd04,0x21bd04,emu.cpuType.snes,emu.memType.snesMemory)
