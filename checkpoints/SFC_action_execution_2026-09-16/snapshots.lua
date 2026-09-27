local root='/workspace/scratch/6feb9947d653/'
local d=root..'analysis/work/sfc_action_execution/'
local names={'healing_selected','healing_next_ai','drain_selected','drain_next_ai','watergun_selected','watergun_next_ai'}
local i=0;local out=assert(io.open(d..'snapshots.tsv','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function raw(a,n)local t={}for j=a,a+n-1 do t[#t+1]=string.format('%02X',r(j))end return table.concat(t)end
emu.addMemoryCallback(function()
 local ok,err=pcall(function()
  i=i+1;if i>#names then out:write('SUCCESS '..#names..' SNAPSHOTS\n');out:close();emu.stop();return end
  local f=assert(io.open(d..names[i]..'.mss','rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
  local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
  f=assert(io.open(d..names[i]..'_ram.bin','wb'));f:write(table.concat(t));f:close()
  out:write(names[i]..' workMana='..raw(0x1328,10)..' actorMana='..raw(0x17026,10)..' context='..raw(0x1ff00,16)..'\n');out:flush()
 end)
 if not ok then out:write('ERROR '..tostring(err)..'\n');out:flush();emu.stop()end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
