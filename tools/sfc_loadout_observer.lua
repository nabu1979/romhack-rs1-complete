-- Read-only observer. Pointer values are logged raw; no assumed school mapping.
local out=assert(io.open(work..'loadout.tsv','w'))
local reads=assert(io.open(work..'rom_reads.tsv','w'))
local function rb(a) return emu.read(a,emu.memType.snesWorkRam) end
local function rw(a) return rb(a)|(rb(a+1)<<8) end
local function raw(a,n)
 local t={};for p=a,a+n-1 do t[#t+1]=string.format('%02X',rb(p)) end;return table.concat(t,' ')
end
emu.addMemoryCallback(function()
 local s=emu.getState()
 local dp=s['cpu.d']
 local ptr=rw(dp+0x6f)
 if ptr<0xa456 or ptr>0xa581 then return end
 out:write(string.format('frame=%d vm=%02X:%04X dp=%04X data_bank=%02X id=%02X bb=%02X b4=%04X p96=%04X p98=%04X b7=%02X b8=%02X RAM=%s\n',s.frameCount,rb(0x1271),ptr,s['cpu.d'],rb(0x1648),rb(0x13b6),rb(0x13bb),rw(0x13b4),rw(0x1396),rw(0x1398),rb(0x13b7),rb(0x13b8),raw(0x16016,0x50)));out:flush()
end,emu.callbackType.exec,0x5dc1,0x5dc1,emu.cpuType.snes,emu.memType.snesPrgRom)
emu.addMemoryCallback(function(address,value)
 local s=emu.getState();local dp=s['cpu.d']
 reads:write(string.format('frame=%d addr=%06X value=%02X pc=%02X:%04X dp=%04X vm=%02X:%04X\n',s.frameCount,address,value or 0,s['cpu.k'],s['cpu.pc'],dp,rb(dp+0x71),rw(dp+0x6f)));reads:flush()
end,emu.callbackType.read,0xf0a08,0xf20a3,emu.cpuType.snes,emu.memType.snesPrgRom)
