
-- Additional read-only hardware observation. No memory/register writes.
local dma_log=assert(io.open(cfg.output..'/dma_start.tsv','w'))
dma_log:write('frame\tchannel\tregisters\tvram_word_address\tvram_increment\tincrement_after_high\tcpu_pc\n')
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then
 local addr=bank*0x10000+0x420b
 emu.addMemoryCallback(function(a,v)
  if phase~='run' or v==0 then return end
  local s=emu.getState()
  for i=0,7 do if v&(1<<i)~=0 then
   local reg={}for j=0,15 do reg[#reg+1]=string.format('%02X',emu.read(0x4300+i*16+j,emu.memType.snesMemory))end
   dma_log:write(string.format('%d\t%d\t%s\t%04X\t%d\t%s\t%02X%04X\n',frame,i,table.concat(reg),s['ppu.vramAddress'],s['ppu.vramIncrementValue'],tostring(s['ppu.vramAddrIncrementOnSecondReg']),s['cpu.k'],s['cpu.pc']))
  end end
  dma_log:flush()
 end,emu.callbackType.write,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end end
