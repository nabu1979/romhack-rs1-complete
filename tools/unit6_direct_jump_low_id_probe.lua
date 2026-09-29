-- Supplemental observation only; execute the existing direct-jump probe unchanged.
-- Register snapshots first so the final one precedes its emu.stop callback.
local cfg=dofile(assert(os.getenv('RS1_UNIT6_DIRECT_JUMP_JOB')))
local seen={}
local function dump(name)
 local f=assert(io.open(cfg.output..'/'..name..'.ram','wb'))
 local t={}
 for a=0,0x1ffff do t[#t+1]=string.char(emu.read(a,emu.memType.snesWorkRam))end
 f:write(table.concat(t));f:close()
end
for addr,name in pairs({[0x00a172]='classify',[0x00a190]='low_branch',[0x00a070]='resolved',[0x21b096]='clear_done'})do
 emu.addMemoryCallback(function()
  if not seen[name]then seen[name]=true;dump(name)end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(cfg.base_observer))
