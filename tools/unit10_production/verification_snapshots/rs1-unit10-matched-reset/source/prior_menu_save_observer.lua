-- Ordinary field Y/menu SAVE/file/Yes, then optional console reset/title LOAD.
-- Restore the identified state once; input and observers only thereafter.
-- No CPU, VM, progress, inventory, SRAM, HP or outcome writes.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_MENU_SAVE_JOB')))
local phase='restore';local frame=0;local records={};local writes={}
local saves=0;local save_returns=0;local loads=0;local reset_requested=false
local awards=0;local stores=0;local completed=nil;local title_loads=0;local preview_ready=nil
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState();records[#records+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tvm=%02X:%04X\tscope=%s\tcontext=%s\tB8B9=%02X\tdepth=%02X\tmode=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x1271),rw(0x126f),raw(0x1ff10,2),raw(0x1ff00,16),r(0x10f9),r(0x129b),r(0x1684))
end
local function dump(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 t={}for a=0,0x1fff do t[#t+1]=string.char(emu.read(0x700000+a,emu.memType.snesMemory))end
 f=assert(io.open(cfg.output..'/'..n..'.sram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()
end
local function later(fn)
 local c;c=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(c,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function finish()
 phase='saving';log('STOP');dump('final')
 local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(records));f:close()
 f=assert(io.open(cfg.output..'/sram_writes.tsv','w'));f:write(table.concat(writes));f:close()
 f=assert(io.open(cfg.output..'/result.json','w'));f:write(string.format('{"frames":%d,"saves":%d,"save_returns":%d,"loads":%d,"title_loads":%d,"reset_requested":%s,"awards":%d,"stores":%d,"flagbyte":%d,"scope":"%s","depth":%d,"mode":%d}\n',frame,saves,save_returns,loads,title_loads,tostring(reset_requested),awards,stores,r(0x10f9),raw(0x1ff10,2),r(0x129b),r(0x1684)));f:close();phase='done';emu.stop()
end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local rf=assert(io.open(cfg.reference_ram,'rb'));local reference=rf:read('*a');rf:close()
 assert(#reference==0x20000,'full reference WRAM')
 for a=0,0x1ffff do assert(r(a)==reference:byte(a+1),'same-candidate port RAM')end
 local s=emu.getState();for k,v in pairs(cfg.restore_cpu)do assert(s['cpu.'..k]==v,'same-candidate port CPU')end
 phase='run';log('RESTORED');dump('setup')
end)
for addr,name in pairs({[0x008652]='SAVE_ENTRY',[0x008797]='LOAD_ENTRY',[0x00818a]='RESET_CLEAR',[0x21c200]='AWARD_ENTRY',[cfg.storage]='STORE_ENTRY'})do
 emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='AWARD_ENTRY'then awards=awards+1 end
 if name=='STORE_ENTRY'then stores=stores+1 end
 if name=='SAVE_ENTRY'or name=='LOAD_ENTRY'then
  local index;if name=='SAVE_ENTRY'then saves=saves+1;index=saves else loads=loads+1;index=loads;if reset_requested then title_loads=title_loads+1 end end
  local prefix=name=='SAVE_ENTRY'and'save'or'load';dump(prefix..'_'..index..'_entry')
  local s=emu.getState();local sp=s['cpu.sp'];local ret=(rw(sp+1)+1)&0xffff
  local c;c=emu.addMemoryCallback(function()
   if phase~='run'or emu.getState()['cpu.sp']~=sp+2 then return end
   emu.removeMemoryCallback(c,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
   log(prefix:upper()..'_'..index..'_RETURN');dump(prefix..'_'..index..'_return')
   if prefix=='save'then save_returns=save_returns+1 elseif reset_requested and title_loads==3 then preview_ready=frame elseif reset_requested and title_loads==4 then completed=frame end
  end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
 end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function(a,v)
 if phase~='run'then return end;local s=emu.getState();writes[#writes+1]=string.format('%d\t%06X\t%02X\t%02X:%04X\n',frame,a,v,s['cpu.k'],s['cpu.pc'])
end,emu.callbackType.write,0x700000,0x701fff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 for _,p in ipairs(cfg.inputs or {})do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
 if reset_requested and not completed then
  if preview_ready then
   local t=frame-preview_ready
   inp.right=(cfg.slot or 0)>=1 and t>=20 and t<22 or (cfg.slot or 0)>=2 and t>=40 and t<42
   inp.a=t>=80 and t<82 or t>=140 and t<142
  elseif frame>=cfg.reset_frame+50 and frame<cfg.reset_frame+482 then inp.a=(frame-cfg.reset_frame)%60<2 end
 end
 for k,v in pairs(inp)do if v then log('INPUT_'..k:upper())end end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if cfg.reset_frame and frame==cfg.reset_frame then log('CONSOLE_RESET_REQUEST');reset_requested=true;emu.reset()end
 local done=frame>=cfg.frames or completed and frame-completed>=95
 local shot=false;for _,n in ipairs(cfg.shots or {})do if frame==n then shot=true end end
 if done or shot then phase='pending';later(function()phase='run';if done then finish()else log('FRAME_'..frame);dump('frame_'..frame)end end)end
end,emu.eventType.endFrame)

