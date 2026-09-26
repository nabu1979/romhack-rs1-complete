-- Read-only limited HP/VM trace; appended to the existing step script.
local audit=assert(io.open(work..'hp_vm.tsv','w'))
local function br(a) return emu.read(a,emu.memType.snesWorkRam) end
local function wr(a) return br(a)|(br(a+1)<<8) end
local function snap(tag)
 local s=emu.getState();local dp=s['cpu.d'];local t={}
 for slot=0,23 do
  local a=0x16000+slot*256
  t[#t+1]=string.format('%02X:%04X/%04X:s%02X',slot,wr(a+14),wr(a+16),br(a+13))
 end
 audit:write(string.format('%s frame=%s PC=%02X:%04X DP=%04X VM=%02X:%04X target=%02X workhp=%04X slots=%s\n',tag,s.frameCount,s['cpu.k'],s['cpu.pc'],dp,br(dp+0x71),wr(dp+0x6f),br(0x1375),wr(0x138d),table.concat(t,',')));audit:flush()
end
local watches={[0xc6da]=true,[0xc6f3]=true,[0x98fa]=true,[0x9902]=true,[0x9909]=true,[0x990f]=true,[0xc6f4]=true,[0xcf8a]=true,[0xd030]=true}
emu.addMemoryCallback(function()
 local p=wr(0x126f)
 if watches[p] then snap('VM') end
end,emu.callbackType.exec,0x5da2,0x5da2,emu.cpuType.snes,emu.memType.snesPrgRom)
local ticks=0
emu.addEventCallback(function()
 ticks=ticks+1
 if ticks==1 or ticks%60==0 then snap('SAMPLE') end
end,emu.eventType.endFrame)
