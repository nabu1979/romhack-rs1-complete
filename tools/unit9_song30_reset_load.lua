-- One native console-reset/title/file/Yes LOAD from naturally initialized battle.
-- One pinned savestate restore is the only setup. No memory/CPU/SRAM writes.
local cfg=dofile(assert(os.getenv('RS1_SONG30_RESET_LOAD_JOB')))
local phase='restore';local frame=0;local loads=0;local completed=nil;local preview=nil
local resets=0;local awards=0;local stores=0;local battles=0;local roots=0;local saves=0
local music=0;local active=nil;local records={};local writes={};local legacy={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function file(n,b)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(b);f:close()end
local function log(tag)
 local s=emu.getState();records[#records+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tscope=%s\tcontext=%s\tlegacy=%02X\tB8B9=%02X\tdepth=%02X\tmode=%02X\trequest=%s\tfieldmusic=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x1ff10,2),raw(0x1ff00,16),r(0x1ff41),r(0x10f9),r(0x129b),r(0x1684),raw(0x1700,12),r(0x1121))
end
local function dumpkind(n,kind,size)local t={}for i=0,size-1 do t[#t+1]=string.char(emu.read(i,kind))end;file(n,table.concat(t))end
local function snap(n)
 file(n..'.mss',emu.createSavestate());dumpkind(n..'.ram',emu.memType.snesWorkRam,0x20000);dumpkind(n..'.spcram',emu.memType.spcRam,0x10000);dumpkind(n..'.dsp',emu.memType.spcDspRegisters,128)
 local t={}for a=0,0x1fff do t[#t+1]=string.char(emu.read(0x700000+a,emu.memType.snesMemory))end;file(n..'.sram',table.concat(t))
 file(n..'.png',emu.takeScreenshot())
 local st={}for k,v in pairs(emu.getState())do if k:match('^cpu%.')or k:match('^spc%.')then st[#st+1]=k..'='..tostring(v)..'\n'end end;table.sort(st);file(n..'.state',table.concat(st))
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function flush()file('trace.tsv',table.concat(records));file('sram_writes.tsv',table.concat(writes));file('legacy.tsv',table.concat(legacy))end
local function finish(reason)
 phase='saving';log(reason);snap('final');flush()
 file('result.json',string.format('{"result":"%s","frames":%d,"loads":%d,"reset_clear_entries":%d,"awards":%d,"stores":%d,"battles":%d,"roots":%d,"saves":%d,"music_calls":%d,"scope":"%s","flagbyte":%d,"depth":%d,"mode":%d}\n',reason,frame,loads,resets,awards,stores,battles,roots,saves,music,raw(0x1ff10,2),r(0x10f9),r(0x129b),r(0x1684)));phase='done';emu.stop()
end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 phase='run';log('RESTORED');snap('setup');flush()
 assert(r(0x1705)==cfg.initial_song and r(0x1700)==0,'Expected idle native music request with selected battle song')
 assert(r(0x1ff04)==0xa5 and r(0x1ff10)==0x5a and r(0x1ff11)==5,'Expected natural active Sheraha context')
 local valid=0
 for slot=0,2 do local base=0x700000+slot*0xa00;local sum=0
  for i=0,0x9fa,2 do sum=(sum+emu.read(base+i,emu.memType.snesMemory)+(emu.read(base+i+1,emu.memType.snesMemory)<<8))&65535 end
  local stored=emu.read(base+0x9fc,emu.memType.snesMemory)|(emu.read(base+0x9fd,emu.memType.snesMemory)<<8)
  if stored==sum and emu.read(base+0x9fe,emu.memType.snesMemory)==0xcd and emu.read(base+0x9ff,emu.memType.snesMemory)==0xcd then valid=valid+1;log('VALID_EXISTING_SLOT_'..slot)end
 end
 flush();assert(valid==1,'No unique valid existing save; stop without modifying SRAM')
end)
for addr,name in pairs({[0x00818a]='RESET_CLEAR_ENTRY',[0x0081ca]='RESET_CLEAR_EXIT',[0x008797]='LOAD_ENTRY',[0x008652]='SAVE_ENTRY',[0x208604]='PATCH_LOAD_CLEARED',[0x00879c]='ORIGINAL_LOAD_BODY',[0x21c200]='AWARD_ENTRY',[0x21be56]='STORE_ENTRY',[0x028000]='BATTLE_ENTRY',[0x21c500]='SHERYL_WRAPPER'})do
 emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='RESET_CLEAR_ENTRY'then resets=resets+1 end
 if name=='RESET_CLEAR_EXIT'then snap('reset_exit_'..resets)end
 if name=='AWARD_ENTRY'then awards=awards+1 end
 if name=='STORE_ENTRY'then stores=stores+1 end
 if name=='BATTLE_ENTRY'then battles=battles+1 end
 if name=='SHERYL_WRAPPER'then roots=roots+1 end
 if name=='SAVE_ENTRY'then saves=saves+1 end
 if name=='LOAD_ENTRY'then
  loads=loads+1;assert(loads<=4,'Unexpected extra LOAD');local i=loads;log('LOAD_'..i..'_ENTRY');snap('load_'..i..'_entry')
  local sp=emu.getState()['cpu.sp'];local ret=(rw(sp+1)+1)&65535
  local cb;cb=emu.addMemoryCallback(function()
   if phase~='run'or emu.getState()['cpu.sp']~=sp+2 then return end
   emu.removeMemoryCallback(cb,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
   log('LOAD_'..i..'_RETURN');snap('load_'..i..'_return');flush()
   if i==3 then preview=frame elseif i==4 then completed=frame end
  end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
 end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'then return end;assert(not active,'Nested audio service');music=music+1;local i=music
 local sp=emu.getState()['cpu.sp'];local ret=((rw(sp+1)+1)&65535)|(r(sp+3)<<16);active=i
 log('MUSIC_'..i..'_ENTRY');snap('music_'..i..'_entry')
 local cb;cb=emu.addMemoryCallback(function()
  if phase~='run'or emu.getState()['cpu.sp']~=sp+3 then return end
  emu.removeMemoryCallback(cb,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
  log('MUSIC_'..i..'_RETURN');snap('music_'..i..'_return');active=nil;flush()
 end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
end,emu.callbackType.exec,0x048004,0x048004,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function(a,v)if phase~='run'then return end;local s=emu.getState();writes[#writes+1]=string.format('%d\t%06X\t%02X\t%02X:%04X\n',frame,a,v,s['cpu.k'],s['cpu.pc'])end,emu.callbackType.write,0x700000,0x701fff,emu.cpuType.snes,emu.memType.snesMemory)
for _,kind in ipairs({emu.callbackType.read,emu.callbackType.write})do emu.addMemoryCallback(function(a,v)if phase~='run'then return end;local s=emu.getState();legacy[#legacy+1]=string.format('%d\t%s\t%05X\t%02X\t%02X:%04X\n',frame,kind==emu.callbackType.read and'read'or'write',a,v,s['cpu.k'],s['cpu.pc'])end,kind,0x1ff20,0x1ff41,emu.cpuType.snes,emu.memType.snesWorkRam)end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not completed then
  if preview then local t=frame-preview;inp.a=t>=80 and t<82 or t>=140 and t<142
  else inp.a=frame>=60 and frame<482 and frame%60<2 end
 end
 if inp.a then log('INPUT_A')end;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if frame==10 then log('CONSOLE_RESET_REQUEST');flush();emu.reset()end
 if completed and frame-completed>=180 then phase='pending';later(function()finish('NATIVE_LOAD_FIELD_RETURN')end)
 elseif frame>=750 then phase='pending';later(function()finish('TIMEOUT')end)end
end,emu.eventType.endFrame)
