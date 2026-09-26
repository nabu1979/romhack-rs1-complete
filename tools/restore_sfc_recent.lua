-- Packaging helper only; not yet executed. Restores then stops; no gameplay advance.
local root='/workspace/scratch/6feb9947d653/'
local id
id=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(id,emu.callbackType.exec)
 local o=assert(io.open(root..'checkpoint/sfc_recent_restore.tsv','w'))
 local f=assert(io.open(root..'checkpoint/sfc_recent_recovery/Savestate.mss','rb'))
 local b=f:read('*a');f:close()
 local ok=emu.loadSavestate(b)
 o:write('RESTORE\t'..tostring(ok)..'\n');o:flush()
 if ok then
  local s=emu.getState()
  for _,k in ipairs({'frameCount','cpu.pc','cpu.k','cpu.d','cpu.sp'}) do o:write(k..'\t'..tostring(s[k])..'\n') end
 end
 o:close();emu.stop()
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes)
