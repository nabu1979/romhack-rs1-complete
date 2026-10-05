-- Shared capture/terminal path. A capture contains exactly one savestate call.
-- Reuse its returned bytes for aliases at the same CPU boundary; never recapture.
local M={}
function M.write(output,name,data)
 for _,ext in ipairs({'ram','png','mss'})do
  local f=assert(io.open(output..'/'..name..'.'..ext,'wb'));f:write(assert(data[ext]));f:close()
 end
end
function M.capture(output,name)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(emu.read(a,emu.memType.snesWorkRam))end
 local data={ram=table.concat(t),png=emu.takeScreenshot(),mss=emu.createSavestate()}
 M.write(output,name,data);return data
end
function M.finish(output,result_json,flush_and_close)
 local f=assert(io.open(output..'/result.json','w'));f:write(result_json);f:flush();f:close()
 flush_and_close();emu.stop()
end
return M
