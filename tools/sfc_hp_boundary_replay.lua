-- Replay an existing artificial case; no reconstruction of game progress.
local root='/workspace/scratch/6feb9947d653/'
local w=root..'analysis/work/sfc_hp_boundary/'
local ready=false;local done=false;local steps=0
local out=assert(io.open(w..'replay.tsv','w'))
local function rb(a) return emu.read(a,emu.memType.snesWorkRam) end
local function rw(a) return rb(a)|(rb(a+1)<<8) end
emu.addMemoryCallback(function()
 if done then return end
 local ok,err=pcall(function()
  if not ready then
   local f=assert(io.open(w..'case_26_start.mss','rb'));local b=f:read('*a');f:close()
   assert(emu.loadSavestate(b));ready=true
   local s=emu.getState()
   assert(s['cpu.pc']==0xdda2 and s['cpu.d']==0x1200)
   assert(rw(0x1700e)==40000 and rw(0x17010)==40000 and rw(0x13d7)==7233)
   out:write('RESTORED case26 hp=40000 max=40000 amount=7233\n');out:flush();return
  end
  steps=steps+1;assert(steps<3000,'Instruction budget exceeded')
  local s=emu.getState()
  if s['cpu.k']==0 and s['cpu.pc']==0xdda2 and rw(0x126f)==0x990f then
   assert(rw(0x1700e)==32767 and rw(0x138d)==32767 and rw(0x17010)==40000)
   assert(rw(0x1658)==0x165a and s['cpu.sp']==0x1eff)
   out:write(string.format('PASS case26 hp=32767 max=40000 branch=positive steps=%d\n',steps));out:close()
   local f=assert(io.open(w..'replay_end.mss','wb'));f:write(emu.createSavestate());f:close()
   done=true;emu.stop()
  end
 end)
 if not ok then done=true;out:write('FAIL '..tostring(err)..'\n');out:flush();emu.stop() end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
