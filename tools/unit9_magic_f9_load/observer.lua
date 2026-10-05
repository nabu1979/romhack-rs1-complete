-- Cold boot with an unchanged existing SRAM. Input and read-only observation only.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local phase='boot';local frame=0;local loads=0;local returns=0;local preview=nil;local completed=nil
local mapcalls=0;local menucalls=0;local groups=0;local descriptors=0;local mvns=0;local transfers=0;local transferreturns=0
local sramwrites=0;local saves=0;local first_failure=nil;local terminal=false
local trace=assert(io.open(c.output..'/trace.tsv','w'));trace:setvbuf('line')
local function readfile(p)local f=assert(io.open(p,'rb'));local b=f:read('*a');f:close();return b end
local expected=readfile(c.sram)
local source=assert(io.open(c.original,'rb'));source:seek('set',0x6ea00);local asset=source:read(512);source:close()
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n,kind)local t={}for i=0,n-1 do t[#t+1]=string.char(emu.read(a+i,kind or emu.memType.snesWorkRam))end;return table.concat(t)end
local function write(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:flush();f:close()end
local function log(tag)
 local s=emu.getState();trace:write(string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tmap=%04X\tpos=%04X\tB8B9=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],rw(0x15e0),rw(0x100b),r(0x10f9)))
end
local function result(tag)
 return string.format('{"result":%q,"frames":%d,"actual_load_frame":%d,"post_load_frames":%d,"loads":%d,"load_returns":%d,"map_calls":%d,"menu_calls":%d,"group_loads":%d,"target_descriptors":%d,"target_mvn_entries":%d,"transfers":%d,"transfer_returns":%d,"sram_writes":%d,"saves":%d,"observer_game_writes":0,"map":%d,"position":%d,"B8B9":%d}\n',tag,frame,completed or -1,completed and frame-completed or -1,loads,returns,mapcalls,menucalls,groups,descriptors,mvns,transfers,transferreturns,sramwrites,saves,rw(0x15e0),rw(0x100b),r(0x10f9))
end
local function need(x,tag)
 if x then return end
 if not first_failure then first_failure=tag;terminal=true;log('FAIL_'..tag);write('result.json',result('FAIL_'..tag));trace:flush();trace:close();emu.stop()end
 error('F9_LOAD_'..first_failure)
end
local function later(fn)local token;token=emu.addMemoryCallback(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);if not terminal then fn()end end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function snap(tag)
 log('SNAP_'..tag);capture.capture(c.output,tag);write(tag..'.vram',raw(0,65536,emu.memType.snesVideoRam));write(tag..'.sram',raw(0x700000,8192,emu.memType.snesMemory))
end
local function cb(a,fn)emu.addMemoryCallback(function()if phase~='boot'and not terminal then fn()end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
later(function()
 need(#expected==8192 and #asset==512,'INPUT_LENGTH')
 need(emu.memType.snesVideoRam~=nil,'VRAM_API')
 need(raw(0x700000,8192,emu.memType.snesMemory)==expected,'COLD_BOOT_SRAM_IDENTITY')
 phase='title';log('COLD_BOOT');write('initial.sram',raw(0x700000,8192,emu.memType.snesMemory))
end)
cb(0x008797,function()
 loads=loads+1;need(loads<=4,'LOAD_COUNT');local i=loads;log('LOAD_'..i..'_ENTRY')
 if i==4 then snap('actual_load_entry')end
 local sp=emu.getState()['cpu.sp'];local ret=(rw(sp+1)+1)&65535;local token
 token=emu.addMemoryCallback(function()
  if terminal or emu.getState()['cpu.sp']~=sp+2 then return end
  emu.removeMemoryCallback(token,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
  returns=returns+1;need(returns==i,'LOAD_RETURN_ORDER');log('LOAD_'..i..'_RETURN')
  if i==3 then preview=frame elseif i==4 then completed=frame;phase='field';snap('actual_load_return')end
 end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
end)
cb(0x008652,function()saves=saves+1;need(false,'UNREQUESTED_SAVE')end)
cb(0x01bd29,function()if completed then mapcalls=mapcalls+1;log('MAP_GFX_CALL');need(r(0x15e0)==0xf9,'F9_MAP_CALL')end end)
cb(0x01c170,function()if completed then menucalls=menucalls+1;log('MENU_GFX_CALL');need(false,'MENU_REFRESH')end end)
cb(0x01d18e,function()if completed then groups=groups+1;log('GROUP_GFX_LOAD');need(mapcalls==1 and groups==1,'MAP_GROUP_CALLER')end end)
cb(0x01d1a9,function()
 if not completed then return end
 local s=emu.getState();if s['cpu.x']~=0x494 then return end
 descriptors=descriptors+1;log('GROUP18_TYPE0A_DESCRIPTOR')
 need(emu.read(0x19fc94,emu.memType.snesMemory)==0xb5 and emu.read(0x19fc95,emu.memType.snesMemory)==6,'DESCRIPTOR_06B5')
end)
cb(0x01d1c0,function()
 if not completed then return end
 local s=emu.getState();if s['cpu.y']~=0xc000 or s['cpu.a']~=0x1ff then return end
 mvns=mvns+1;log('TYPE0A_MVN_INSTRUCTION_START');need(s['cpu.x']==0xea00 and descriptors==1,'MVN_SOURCE_DESTINATION')
end)
cb(0x01d169,function()
 if not completed then return end
 transfers=transfers+1;log('VRAM_TRANSFER');need(groups==1 and descriptors==1 and mvns==1,'NATIVE_GROUP_COMPLETE')
 need(raw(0x1c000,512)==asset,'STAGING_ASSET');snap('before_transfer')
end)
cb(0x01d18d,function()
 if not completed then return end
 transferreturns=transferreturns+1;log('VRAM_TRANSFER_RETURN');need(transfers==1 and transferreturns==1,'TRANSFER_ORDER')
 need(raw(0x1c000,512)==asset and raw(0xe000,512,emu.memType.snesVideoRam)==asset,'NATIVE_VRAM_ASSET');snap('after_transfer')
end)
emu.addMemoryCallback(function(a,v)if phase~='boot'and not terminal then sramwrites=sramwrites+1;log('SRAM_WRITE_'..string.format('%06X_%02X',a,v));need(false,'SRAM_WRITE')end end,emu.callbackType.write,0x700000,0x701fff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase=='boot'or terminal then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not completed then if preview then local t=frame-preview;inp.a=t>=80 and t<82 or t>=140 and t<142 else inp.a=frame>=60 and frame<482 and frame%60<2 end end
 if inp.a then log('INPUT_A')end;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase=='boot'or terminal then return end;frame=frame+1
 if completed and frame-completed>=180 then
  terminal=true;local token;token=emu.addMemoryCallback(function()
   emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);terminal=false
   need(loads==4 and returns==4 and mapcalls==1 and groups==1 and descriptors==1 and mvns==1 and transfers==1 and transferreturns==1 and menucalls==0,'FINAL_COUNTS')
   need(r(0x15e0)==0xf9 and rw(0x100b)==0x4a75 and r(0x10f9)==0x2d,'RESTORED_LOCATION_STAGE')
   need(r(0x129b)==0 and r(0x1684)==0 and rw(0x1ff10)==0,'FIELD_CONTEXT')
   need(raw(0x700000,8192,emu.memType.snesMemory)==expected and sramwrites==0 and saves==0,'FINAL_SRAM_UNCHANGED')
   need(raw(0x1c000,512)==asset and raw(0xe000,512,emu.memType.snesVideoRam)==asset,'FINAL_ASSET')
   snap('final');terminal=true;capture.finish(c.output,result('NATIVE_TITLE_LOAD_F9_ASSET_PASS'),function()trace:flush();trace:close()end)
  end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 elseif frame>=750 then later(function()snap('timeout');need(false,'FRAME_CAP_750')end)end
end,emu.eventType.endFrame)
