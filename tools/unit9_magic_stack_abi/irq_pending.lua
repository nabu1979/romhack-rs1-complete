-- One pre-entry ABI probe. No observer game/CPU writes; each boundary flushes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local hkey=nil;local vkey=nil;local irq_checks=0;local io_writes=0;local pending_writes=0;local gate_writes=0;local gfx_writes=0;local inherited_calls=0;local contact_calls=0;local dispatch_calls=0;local gfx_samples=0;local cursor_samples=0;local phase='restore';local active=false;local entry=nil;local base=nil;local minsp=65535;local lowwrite=65535;local highwrite=0;local writes=0;local nmi=0;local irq=0;local pumps=0;local calls=0;local returns=0;local frames=0;local services=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function cpu()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function log(s)local f=assert(io.open(c.output..'/abi.tsv','a'));f:write(s..'\n');f:flush();f:close()end
local function finish(tag)
 if phase=='done'then return end;phase='done';local s=cpu()
 log(string.format('END\t%s\tpc=%02X:%04X\tsp=%04X\tobserved_minsp=%04X\twrite_min=%04X\twrite_max=%04X\twrites=%d\tnmi=%d\tirq=%d\tpumps=%d\tcalls=%d\treturns=%d\tservices=%d',tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],minsp,lowwrite,highwrite,writes,nmi,irq,pumps,calls,returns,services))
 local f=assert(io.open(c.output..'/result.json','w'));f:write(string.format('{"result":"%s","frames":%d,"observed_min_sp":%d,"stack_write_min":%d,"stack_write_max":%d,"stack_writes":%d,"nmi":%d,"irq":%d,"pumps":%d,"calls":%d,"thunk_returns":%d,"services":%d}\n',tag,frames,minsp,lowwrite,highwrite,writes,nmi,irq,pumps,calls,returns,services));f:close();emu.stop()
end
local function requireok(x,tag)if not x then finish('FAIL_'..tag);return false end return true end
local function localsok()
 if not base then return true end
 for i,w in ipairs(c.words)do if i~=2 and not requireok(rw(base+2*(i-1))==w,'LOCAL_CLOBBER')then return false end end
 return true
end
local pending={0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad}
local initial_pending=nil;local initial_gfx=nil
local function fields()local t={}for _,a in ipairs(pending)do t[#t+1]=string.format('%04X:%02X',a,r(a))end return table.concat(t,',')end
local function irqstate(s,tag)
 if not hkey then
  local ks={}for k,v in pairs(s)do
   local low=k:lower();if low:find('enablehorizontalirq',1,true)then if hkey then finish('FAIL_DUPLICATE_IRQ_KEY');return false end;hkey=k end
   if low:find('enableverticalirq',1,true)then if vkey then finish('FAIL_DUPLICATE_IRQ_KEY');return false end;vkey=k end
   if low:find('irq',1,true) or low:find('timer',1,true) or low:find('enablenmi',1,true)then ks[#ks+1]=k..'='..tostring(v)end
  end;table.sort(ks);log('HARDWARE_STATE_KEYS\t'..table.concat(ks,';'))
 end
 if not requireok(hkey~=nil and vkey~=nil,'IRQ_STATE_UNAVAILABLE')then return false end
 irq_checks=irq_checks+1
 log(string.format('IRQ_STATE\t%s\t%s=%s\t%s=%s\tirqSource=%s\t8020=%02X\tgfx=%s\tpending=%s',tag,hkey,tostring(s[hkey]),vkey,tostring(s[vkey]),tostring(s['cpu.irqSource']),r(0x18020),raw(0xff00,16),fields()))
 if not requireok(s[hkey]==false and s[vkey]==false and s['cpu.irqSource']==0,'HARDWARE_IRQ_ENABLED_OR_PENDING')then return false end
 if not requireok(r(0x18020)==0,'OPTIONAL_8020')then return false end
 for i=0,7 do if not requireok(r(0xff00+2*i)==(i==0 and 0x61 or 0),'GFX_DESCRIPTOR_DOMAIN')then return false end end
 return true
end
local function begin()
 if active then return end
 local s=cpu();if not irqstate(s,'ENTRY')then return end;initial_pending=fields();initial_gfx=raw(0xff00,16);entry=s;entry.live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']);entry.player=raw(0x1883,5)..raw(0xa300,16)
 log(string.format('ENTRY\tpc=%02X:%04X\tp=%02X\ta=%04X\tx=%04X\ty=%04X\td=%04X\tdb=%02X\tsp=%04X\tslot=%s\tscope=%s\tguards=%s/%s/%s/%s/%s',s['cpu.k'],s['cpu.pc'],s['cpu.ps'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x129b,6),raw(0x1ff10,2),raw(0x11ad,1),raw(0x1804,2),raw(0x1818,1),raw(0x1880,1),raw(0x180c,4)))
 if not requireok(s['cpu.k']==0x21 and s['cpu.pc']==0xe100 and s['cpu.emulationMode']==false and s['cpu.ps']&0x30==0x20 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'ENTRY_ABI')then return end
 if not requireok(rw(0x129c)==0xc2ac and rw(0x129f)==0xc2d3 and r(0x129e)==0x22 and r(0x129b)==0 and raw(0x1ff10,2)=='5A20'and rw(0x15e0)&0xfff==0xf9 and r(0x10f9)==0x1d,'SOURCE')then return end
 if not requireok(r(0x11ad)==0 and r(0x1805)==0 and r(0x1818)==0 and r(0x1880)==0x32 and r(0x1804)&0x80~=0 and rw(0x180c)==0xffff and rw(0x180d)==0xff and rw(0x180e)==0 and rw(0x14ba)==0 and rw(0x14f8)==0 and r(0x1400)==0,'FIELD')then return end
 active=true
end
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';begin()
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for k,a in pairs(c.labels)do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local s=cpu();if not irqstate(s,k..'_'..pumps)then return end
  if k=='locals_ready'then base=s['cpu.sp']+1;if not requireok(s['cpu.sp']==entry['cpu.sp']-53,'FRAME_SIZE')then return end;localsok();log(string.format('LOCALS\tbase=%04X\tsp=%04X',base,s['cpu.sp']))
  elseif k=='pump'then pumps=pumps+1;if not requireok(s['cpu.ps']&0x30==0x20 and s['cpu.d']==0x1800 and s['cpu.dbr']==1,'PUMP_ABI')then return end;localsok();log(string.format('PUMP\t%d\tsp=%04X\tminsp=%04X',pumps,s['cpu.sp'],minsp))
  elseif k=='pump_done'then localsok();log(string.format('PUMP_RETURN\t%d\tsp=%04X\tminsp=%04X\tnmi=%d',pumps,s['cpu.sp'],minsp,nmi))
  elseif k=='locals_done'then if not localsok()then return end;if not requireok(rw(base+2)==0 and pumps==4 and calls==32 and returns==32 and services==16,'COUNTS')then return end;if not requireok(raw(0x1883,5)..raw(0xa300,16)==entry.player,'PLAYER_PENDING')then return end;base=nil;log('LOCALS_CLOSED')end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local s=cpu();if not irqstate(s,'RETURN')then return end;for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if not requireok(s['cpu.'..k]==entry['cpu.'..k],'RETURN_'..k)then return end end
 if not requireok(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==entry.live,'LIVE_STACK')then return end
 if not requireok(rw(0x129c)==0xc2ae and rw(0x129f)==0xc2d3 and r(0x129e)==0x22 and raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d,'CONTINUATION')then return end
 log(string.format('SOURCE_CONDITION_COUNTS\tirq_checks=%d\tall_mirror4200_writes=%d\tpending_writes=%d\t8020_writes=%d\tgfx_header_writes=%d\tinherited21D000_calls=%d\tcontact_calls=%d\tdispatch_calls=%d\tgfx_samples=%d\tcursor_samples=%d\tpending_unchanged=%s\tgfx_unchanged=%s',irq_checks,io_writes,pending_writes,gate_writes,gfx_writes,inherited_calls,contact_calls,dispatch_calls,gfx_samples,cursor_samples,tostring(fields()==initial_pending),tostring(raw(0xff00,16)==initial_gfx)));finish('IRQ_DISABLED_PENDING_OBSERVED_NORMAL_RETURN')
end,emu.callbackType.exec,c.resume,c.resume,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x01815d,0x01ef27,0x01d836,0x01d2dc,0x01c38d})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local s=cpu();calls=calls+1
  if not requireok(s['cpu.ps']&0x30==0x20 and s['cpu.d']==0x1800 and s['cpu.dbr']==1,'CALLEE_ABI')then return end
  if a==0x01c38d then services=services+1;log(string.format('SERVICE\t%d\tactor=%02X',services,r(0x187e)))end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()if phase=='run'and active then cpu();returns=returns+1 end end,emu.callbackType.exec,0x018015,0x018015,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x008488,0x00898f})do emu.addMemoryCallback(function()if phase=='run'and active then cpu();if a==0x008488 then nmi=nmi+1 else irq=irq+1 end end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end;local s=cpu()
 if a<=entry['cpu.sp']then lowwrite=math.min(lowwrite,a);highwrite=math.max(highwrite,a);writes=writes+1;local f=assert(io.open(c.output..'/stack_writes.tsv','a'));f:write(string.format('%04X\t%02X\t%02X:%04X\t%04X\n',a,v,s['cpu.k'],s['cpu.pc'],s['cpu.sp']));f:close()end
 if base and a>=base and a<base+40 and not(a>=base+2 and a<base+4 and s['cpu.k']==0x21)then finish('FAIL_LOCAL_WRITE')end
 if s['cpu.sp']<0x1e00 then finish('FAIL_OBSERVATION_RANGE')end
end,emu.callbackType.write,0x1e00,0x1fff,emu.cpuType.snes,emu.memType.snesWorkRam)
for _,a in ipairs({0x00811b,0x00818a,0x00a0de,0x008797,0x00980c,0x028000})do emu.addMemoryCallback(function()if phase=='run'and active then finish('FAIL_NONLOCAL')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()if phase=='run'then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frames=frames+1;if frames>=20 then finish('FAIL_FRAME_TIMEOUT')end end end,emu.eventType.endFrame)

-- Every CPU-visible mirror of NMITIMEN4200 in banks00..3F and80..BF.
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then
 local address=bank*0x10000+0x4200
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;io_writes=io_writes+1;local s=cpu();log(string.format('NMITIMEN_WRITE\t%06X\t%02X\tpc=%02X:%04X',a,v,s['cpu.k'],s['cpu.pc']))
  if v&0x30~=0 then finish('FAIL_4200_IRQ_ENABLE')end
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesMemory)
end end
for _,address in ipairs(pending)do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;pending_writes=pending_writes+1;local s=cpu();log(string.format('PENDING_WRITE\t%05X\t%02X->%02X\tpc=%02X:%04X',a,r(a),v,s['cpu.k'],s['cpu.pc']))
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end;gate_writes=gate_writes+1;log(string.format('OPTIONAL_8020_WRITE\t%02X->%02X',r(a),v));if v~=0 then finish('FAIL_OPTIONAL_8020_CHANGED')end
end,emu.callbackType.write,0x18020,0x18020,emu.cpuType.snes,emu.memType.snesWorkRam)
for i=0,7 do local address=0xff00+2*i
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;gfx_writes=gfx_writes+1;log(string.format('GFX_HEADER_WRITE\t%05X\t%02X->%02X',a,r(a),v));if v~=(i==0 and 0x61 or 0)then finish('FAIL_GFX_DESCRIPTOR_CHANGED')end
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();log(string.format('EF27_ENTRY_INDEX\t%02X',r(0x181d)))
end,emu.callbackType.exec,0x01ef27,0x01ef27,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();gfx_samples=gfx_samples+1;log(string.format('EF27_SELECTED\tindex=%02X\tx=%04X\tdescriptor=%02X',r(0x181d),s['cpu.x'],s['cpu.a']&255));if s['cpu.a']&255~=0 then finish('FAIL_ACTIVE_GFX_IN_SHORT_WINDOW')end
end,emu.callbackType.exec,0x01ef43,0x01ef43,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();cursor_samples=cursor_samples+1;log(string.format('C38D_NORMALIZED_CURSOR\tactor=%02X\tx=%04X\tcursor=%02X',r(0x187e),s['cpu.x'],s['cpu.a']&255));if s['cpu.a']&0x40==0 then finish('FAIL_ACTIVE_CURSOR_IN_SHORT_WINDOW')end
end,emu.callbackType.exec,0x01c3a3,0x01c3a3,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x21d000,0x019531,0x019569,0x019596,0x01c1ad,0x01b6dd,0x0180fe,0x018121,0x018144,0x01beac,0x01bef2})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local s=cpu();log(string.format('TRANSITIVE_BOUNDARY\t%06X\tfields=%s',a,fields()))
  if a==0x21d000 then inherited_calls=inherited_calls+1 elseif a==0x019531 or a==0x019569 or a==0x019596 or a==0x01c1ad or a==0x01b6dd then contact_calls=contact_calls+1 else dispatch_calls=dispatch_calls+1;finish('FAIL_EXCLUDED_DISPATCH')end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
