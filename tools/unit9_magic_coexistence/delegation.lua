-- Prove acceptance miss delegates with the original CPU/live frame intact.
do
 local saved=nil
 local function ram(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(emu.read(a+i,emu.memType.snesWorkRam))end;return table.concat(t)end
 emu.addMemoryCallback(function()
  local s=emu.getState();saved={cpu=s,live=ram(s['cpu.sp']+1,0x1fff-s['cpu.sp']),slot=ram(0x129b,6)}
 end,emu.callbackType.exec,0x23e100,0x23e100,emu.cpuType.snes,emu.memType.snesMemory)
 emu.addMemoryCallback(function()
  assert(saved,'DELEGATION_MISSING_ENTRY');local s=emu.getState()
  for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do assert(s['cpu.'..k]==saved.cpu['cpu.'..k],'DELEGATION_CPU_'..k)end
  assert(ram(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==saved.live and ram(0x129b,6)==saved.slot,'DELEGATION_LIVE_OR_SLOT')
  local f=assert(io.open(dofile(assert(os.getenv('RS1_MAGIC_JOB'))).output..'/delegation.tsv','a'));f:write(string.format('%04X\t%04X\n',s['cpu.sp'],emu.read(0x129c,emu.memType.snesWorkRam)|emu.read(0x129d,emu.memType.snesWorkRam)<<8));f:close();saved=nil
 end,emu.callbackType.exec,0x21dd00,0x21dd00,emu.cpuType.snes,emu.memType.snesMemory)
end
