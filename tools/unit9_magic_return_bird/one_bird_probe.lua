-- Read-only one-bird observer. Runtime writes come from the probe/native CPU only.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local shared=dofile(c.capture_helper)
local execDepth=0
local function addCallback(fn,kind,first,last,cpu,memory)
 if kind==emu.callbackType.exec then
  return emu.addMemoryCallback(function(...)execDepth=execDepth+1;fn(...);execDepth=execDepth-1 end,kind,first,last,cpu,memory)
 end
 return emu.addMemoryCallback(fn,kind,first,last,cpu,memory)
end
-- Capture is exec-only. endFrame may request completion, but must never save directly.

local phase='restore';local frames=0;local pumps=0;local init47=0;local init4a=0;local increments=0
local nmi=0;local rti=0;local nmiDepth=0;local irq=0;local minsp=0xffff;local sweep=nil;local sweeps=0
local returned=nil;local source=nil;local bodyInitial=nil;local lastInput='';local log=assert(io.open(c.output..'/trace.tsv','w'))
local writes=assert(io.open(c.output..'/writes.tsv','w'));writes:write('phase\tpump\taddress\tbefore\tvalue\tpc\n')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function state()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function output(name,b)local f=assert(io.open(c.output..'/'..name,'wb'));f:write(b);f:close()end
local function record(tag)local s=state();log:write(string.format('%d\t%d\t%s\t%02X:%04X\tsp=%04X\txy=%04X\tmotion=%04X/%04X\tcursor=%02X\tmap=%04X\n',frames,pumps,tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],rw(0x1135),rw(0x14c8),rw(0x1506),r(0x116c),rw(0x15e0)))end
local function capture(name)
 assert(execDepth>0,'capture requires exec callback')
 log:flush();writes:flush();shared.capture(c.output,name)
 local z=state();local keys={}for k in pairs(z)do keys[#keys+1]=k end;table.sort(keys);local lines={}for _,k in ipairs(keys)do lines[#lines+1]=k..'\t'..tostring(z[k])..'\n'end;output(name..'.state.tsv',table.concat(lines))
end
local function finish(tag)
 if phase=='done'or phase=='finish_pending'then return end;phase='finish_pending'
 local terminal;terminal=addCallback(function()
  emu.removeMemoryCallback(terminal,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  phase='done';record(tag);capture(tag:sub(1,4)=='FAIL'and'failure'or'final')
  shared.finish(c.output,string.format('{"result":%q,"frames":%d,"pumps":%d,"native47":%d,"native4a":%d,"x_increments":%d,"sweeps":%d,"nmi":%d,"rti":%d,"irq":%d,"min_sp":%d,"map":%d,"hero":%d,"B8B9":%d,"scope":%d,"setup_game_writes":0}\n',tag,frames,pumps,init47,init4a,increments,sweeps,nmi,rti,irq,minsp,rw(0x15e0),rw(0x100b),r(0x10f9),rw(0x1ff10)),function()log:close();writes:close()end)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function need(v,n)if not v then finish('FAIL_'..n);return false end;return true end
local pending={0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad}
local function pendingImage()local z={}for _,a in ipairs(pending)do z[#z+1]=string.char(r(a))end;return table.concat(z)end
local function scratchImage()local z={}for _,a in ipairs(c.scratch_dp)do z[#z+1]=string.char(r(0x1800+a))end;return table.concat(z)end
local function sameCpu(a,b)
 for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if a['cpu.'..k]~=b['cpu.'..k]then return false,k end end;return true
end
local function guards()
 local s=state()
 return need(r(0x1880)&0x80==0 and r(0x1407)==0,'DP80_OR_TERRAIN')and
 need(s['internalRegisters.enableHorizontalIrq']==false and s['internalRegisters.enableVerticalIrq']==false and s['cpu.irqSource']==0 and r(0x18020)==0,'UNEXPECTED_IRQ_DOMAIN')and
 need(rw(0x100b)==0x301e and rw(0x15e0)&0xfff==0xf4 and r(0x10f9)==0x2d and rw(0x1ff10)==0x215a,'SOURCE_SCOPE')and
 need(raw(0x101d,124)==bodyInitial.inventory and raw(0x1883,5)..raw(0xa300,16)==bodyInitial.player and pendingImage()==bodyInitial.pending,'PROTECTED_BODY_FIELDS')
end
local token;token=addCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();if not need(ok,'LOAD')then return end
 local q=assert(io.open(c.reference_ram,'rb'));local expected=q:read('*a');q:close()
 if not need(raw(0,0x20000)==expected,'RESTORED_RAM')then return end
 local s=state();if not need(s['cpu.k']==0 and s['cpu.pc']==0xa0a5 and s['cpu.sp']==0x1f0d and rw(0x129c)==0xc400 and rw(0x129f)==0xc442,'UNFETCHED_C400')then return end
 if not need(r(0x1880)==0x32 and r(0x1407)==0 and rw(0x14c8)==0 and rw(0x1506)==0,'QUIET_INPUT')then return end
 phase='init';source={inventory=raw(0x101d,124),flags=raw(0x10f9,1),player=raw(0x100b,2)};record('RESTORE');capture('source')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for a,name in pairs({[0x00af68]='47',[0x00b2ba]='4A'})do addCallback(function()
 if phase~='init'then return end;if name=='47'then init47=init47+1 else init4a=init4a+1 end;record('NATIVE_'..name)
end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
for name,a in pairs(c.bridge_labels)do if name=='controller_entry'or name=='controller_return'or name=='fail'then addCallback(function()
 if phase=='restore'or phase=='done'then return end
 if name=='fail'then finish('FAIL_ROM_GATE');return end
 if name=='controller_entry'then
  if not need(init47==13 and init4a==1 and rw(0x1135)==0x2e1d and r(0x1445)==0x1c and r(0x1464)==0x42 and rw(0x148a)==0xff and r(0x116c)==0,'NATIVE_INIT')then return end
  if not need(raw(0x101d,124)==source.inventory and raw(0x10f9,1)==source.flags and raw(0x100b,2)==source.player,'INIT_PROTECTED')then return end
  phase='body';bodyInitial={inventory=raw(0x101d,124),player=raw(0x1883,5)..raw(0xa300,16),pending=pendingImage()};if not guards()then return end;record('STAGED');capture('staged')
 else
  if not need(pumps==32 and sweeps==32 and nmi==32 and rti==32 and nmiDepth==0 and irq==0,'BODY_COUNTS')then return end
  if not guards()then return end;record('BODY_RETURN');capture('body_return');phase='tail'
 end
end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end end
for name,a in pairs(c.labels)do if name=='pump'or name=='sweep_before'or name=='sweep_saved'or name=='sweep_restored'or name=='positive'or name=='fail'then addCallback(function()
 if phase~='body'then return end;local s=state()
 if name=='fail'then finish('FAIL_ROM_CONTROLLER');return end
 if name=='pump'then pumps=pumps+1;if not need(pumps<=32,'PUMP_CAP')or not guards()then return end
 elseif name=='sweep_before'then sweep={cpu=s,scratch=scratchImage(),live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])}
 elseif name=='sweep_saved'then if not need(sweep and s['cpu.sp']==sweep.cpu['cpu.sp']-21,'SWEEP_SAVE')then return end
 elseif name=='sweep_restored'then
  local equal,key=sameCpu(sweep.cpu,s);if not need(equal,'SWEEP_CPU_'..tostring(key))or not need(scratchImage()==sweep.scratch and raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==sweep.live,'SWEEP_SCRATCH_STACK')then return end
  sweeps=sweeps+1;record('UPDATE');if pumps==8 or pumps==16 or pumps==32 then capture('update_'..pumps)end
 elseif name=='positive'then
  if not need(increments==(c.side=='candidate'and 1 or 0),'NATIVE_ONE_TILE')then return end;record('POSITIVE')
 end
end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end end
addCallback(function(a,v)
 if phase=='restore'or phase=='done'then return end
 if a>=0x7e0000 and a<=0x7fffff then a=a-0x7e0000 elseif a&0xffff<0x2000 then a=a&0x1fff end
 local s=state();writes:write(string.format('%s\t%d\t%05X\t%02X\t%02X\t%02X:%04X\n',phase,pumps,a,r(a),v,s['cpu.k'],s['cpu.pc']))
 if phase=='body'then
  if s['cpu.sp']<0x1ebd then finish('FAIL_STACK_BOUND');return end
  if a==0x1135 then
   if not need(c.side=='candidate'and r(a)==0x1d and v==0x1e and s['cpu.k']==1 and s['cpu.pc']>=0xc5bd and s['cpu.pc']<0xc62b,'X_WRITE_PROVENANCE')then return end
   increments=increments+1
  elseif a==0x1136 then finish('FAIL_UNEXPECTED_Y_WRITE');return end
 end
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
addCallback(function()if phase=='body'then if not need(nmiDepth==0 and r(0x1980)==8,'NMI_ENTRY')then return end;nmiDepth=1;nmi=nmi+1;state()end end,emu.callbackType.exec,0x008488,0x008488,emu.cpuType.snes,emu.memType.snesMemory)
addCallback(function()if phase=='body'then local s=state();if not need(nmiDepth==1 and s['cpu.needNmi']==false and s['cpu.irqSource']==0,'RTI')then return end;nmiDepth=0;rti=rti+1 end end,emu.callbackType.exec,0x0084ab,0x0084ab,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x00898f,0x00811b,0x00818a,0x008797,0x00980c,0x028000,0x01c0d6})do addCallback(function()if phase=='body'then if a==0x00898f then irq=irq+1 end;finish('FAIL_NONLOCAL_EVENT')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
addCallback(function()
 if phase~='tail'then return end
 if not need(rw(0x15e0)&0xfff==0x15 and rw(0x100b)==0x4e42 and r(0x10f9)==0x3d and rw(0x1ff10)==0,'NATIVE_EXIT')then return end
 returned=frames;record('NPC_RETURN');capture('npc_return');phase='idle'
end,emu.callbackType.exec,0x01c0da,0x01c0da,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'then return end
 local press=phase=='tail'and frames%30<2;emu.setInput({a=press,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'then return end;frames=frames+1
 if frames>700 then finish('FAIL_FRAME_CAP');return end
 if phase=='idle'and returned and frames-returned>=30 then finish('PASS_ONE_BIRD_NATIVE_EXIT')end
end,emu.eventType.endFrame)
