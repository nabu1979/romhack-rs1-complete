local root='/workspace/scratch/6feb9947d653/analysis/work/'
local o=assert(io.open(root..'sfc_call_context_v2.tsv','w'))
local f=0
local active=false
local count=0
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return r(a)+256*r(a+1) end
local function log(tag)
 local s=emu.getState();local d=s['cpu.d'];local depth=r(d+0x9b)
 local slots={}
 for i=0,3 do local a=0x129c+i*8;slots[#slots+1]=string.format('%d=%02X:%04X/%04X',i,r(a+2),word(a),word(a+3)) end
 o:write(string.format('%d\t%s\tD=%04X X=%04X Y=%04X P=%02X SP=%04X depth=%d slots=%s\n',f,tag,d,s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.sp'],depth,table.concat(slots,',')));o:flush()
end
for _,p in ipairs({0x00b385,0x00b399,0x009ff7,0x00a01a,0x00a070,0x00a154,0x00a168}) do
 emu.addMemoryCallback(function()
  if p==0x00b385 then active=true;count=count+1 end
  if active then log(string.format('PC=%06X',p)) end
  if active and p==0x00a168 then o:write('RETURN_OBSERVED\n');o:close();emu.stop() end
 end,emu.callbackType.exec,p-0x8000,p-0x8000,emu.cpuType.snes,emu.memType.snesPrgRom)
end
emu.addEventCallback(function() emu.setInput({a=f%20<2,start=f<120 and f%120<2},0,0) end,emu.eventType.inputPolled)
emu.addEventCallback(function() f=f+1;if f%120==0 then
 log('TICK')
 local q=assert(io.open(root..'sfc_call_context_screen.ppm','wb'));q:write('P6\n256 239\n255\n');local pixels=emu.getScreenBuffer();for _,v in ipairs(pixels) do q:write(string.char((v>>16)&255,(v>>8)&255,v&255)) end;q:close()
 end;if f>1600 then o:write('TIMEOUT\n');o:close();emu.stop() end end,emu.eventType.endFrame)
