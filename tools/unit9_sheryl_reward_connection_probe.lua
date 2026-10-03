-- Continue a recorded, naturally accepted native battle entry. Fixture setup
-- may seed nonzero combat HP/stats/RNG once, never HP0 or a battle result.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_REWARD_JOB')))
local phase='restore';local frame=0;local ended=nil;local cleanup=nil;local setups=0
local awards=0;local records={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a,v)emu.write(a,v&255,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function ww(a,v)w(a,v&255);w(a+1,v>>8)end
local function log(tag)
 local s=emu.getState()
 records[#records+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tscope=%02X%02X\tactive=%02X%02X%02X\tB8B9=%02X\tresult=%04X\thero=%d\tenemy=%d\tmaxenemy=%d\tvm=%02X:%04X\tmode=%02X\tdepth=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x1ff10),r(0x1ff11),r(0x1ff04),r(0x1ff05),r(0x1ff06),r(0x10f9),rw(0x15f2),rw(0x1600e),rw(0x1700e),rw(0x17010),r(0x1271),rw(0x126f),r(0x1684),r(0x129b))
end
local function shot(n)local f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
end
local function finish(result)
 if phase~='run'then return end;phase='saving';log(result);snapshot('final');shot('final');local trace=assert(io.open(cfg.output..'/trace.tsv','w'));assert(trace:write(table.concat(records)));trace:close()
 local f=assert(io.open(cfg.output..'/result.json','w'))
 f:write(string.format('{"result":"%s","frames":%d,"awards":%d,"setup_count":%d,"scope":"%02X%02X","flagbyte":%d}\n',result,frame,awards,setups,r(0x1ff10),r(0x1ff11),r(0x10f9)));f:close();phase='done';emu.stop()
end
local function request_finish(result)
 if phase~='run'then return end;phase='pending'
 local cb;cb=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  phase='run';finish(result)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 if cfg.equipment then for i,v in ipairs(cfg.equipment)do w(0x44+i,v)end end
 if cfg.setup then
  assert(rw(0x17010)==40000 and r(0x1ff11)==5,'Initialized scoped battle required')
  ww(0x1600e,cfg.mode=='defeat' and 1 or 999);ww(0x16010,999)
  for k=0,7 do local v=k==3 and 4 or 99;w(0x16016+k,v);w(0x1601e+k,v)end
  w(0x16054,15);ww(0x1700e,cfg.mode=='defeat' and 40000 or 50)
  w(0x1ff08,83);w(0x1ff09,9);setups=1
 end
 if cfg.guard then
  if cfg.guard=='full62' then for i=0,61 do w(0x101d+2*i,0x40);w(0x101e+2*i,1)end
  elseif cfg.guard=='completed' then w(0x10f9,0x1d)
  elseif cfg.guard=='inactive' then w(0x1ff10,0)
  elseif cfg.guard=='accepted_only' then w(0x1ff11,4)
  elseif cfg.guard=='initialized_only' then w(0x1ff11,5)
  elseif cfg.guard=='nonvictory_cleanup' then w(0x1ff11,7)
  elseif cfg.guard=='consumed' then w(0x1ff11,8)
  elseif cfg.guard=='wrong_result' then w(0x15f2,r(0x15f2)&0xfe)
  else error('Unknown guard')end
 end
 phase='run';log('RESTORED_SETUP');snapshot('setup')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local hooks={[0x028000]='NATIVE_INIT',[0x21c000]='ARM_ENTRY',[cfg.arm_return]='ARM_RETURN',[0x02c001]='NATIVE_CLEANUP',[0x21c100]='QUALIFICATION_ENTRY',[0x208640+4]='QUALIFICATION_RETURN',[0x21c200]='AWARD_ENTRY',[0x21bd04]='AWARD_RETURN',[0x01c139]='NATIVE_FIELD_RESTORE',[0x01c0da]='NPC_RETURN',[0x00818a]='ORIGINAL_INIT'}
for addr,name in pairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='ARM_RETURN'then snapshot('armed')end
 if name=='NATIVE_CLEANUP'then cleanup=frame end
 if name=='QUALIFICATION_ENTRY'then snapshot('qualification_entry')end
 if name=='QUALIFICATION_RETURN'then snapshot('qualified')end
 if name=='AWARD_ENTRY'then awards=awards+1;if awards==1 then snapshot('award_entry')end end
 if name=='AWARD_RETURN'then snapshot('award_return');shot('award_return');if cfg.guard then finish('GUARD_RETURN')end end
 if name=='NPC_RETURN'then ended=frame end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
-- Observe only native result/HP changes, no write callback mutates data.
for _,a in ipairs({0x15f2,0x1700e,0x1600e})do
 emu.addMemoryCallback(function(_,value)
  if phase=='run'then log(string.format('ENGINE_WRITE_%05X_%02X',a,value))end
 end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
 local t=(cfg.input_offset or 0)+frame
 if cfg.mode~='prepare' and not cfg.guard and not ended then
  inp.right=cfg.setup and (t>=60 and t<62 or t>=120 and t<122)
  inp.a=t>=180 and t%45<2
 end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
local last=''
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 local st=string.format('%d/%d/%04X/%02X%02X',rw(0x1600e),rw(0x1700e),rw(0x15f2),r(0x1ff10),r(0x1ff11))
 if st~=last then last=st;log('CHANGE')end
 if ended and frame-ended>=30 then request_finish('FIELD_RETURN')
 elseif cfg.mode=='defeat' and cleanup and frame-cleanup>=90 then request_finish('DEFEAT_AFTER_CLEANUP')
 elseif frame>=(cfg.frames or 360) then request_finish(cfg.mode=='prepare' and 'PREPARED_BATTLE' or 'CONTINUE')end
end,emu.eventType.endFrame)
