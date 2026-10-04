-- One bounded native first-leg terminal/interpolation drain probe. No observer game/CPU writes; each boundary flushes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local clockkey=nil;local nmi_depth=0;local nmi_seq=0;local rti_seen=0;local rti_after=0;local dma_starts=0;local nmi_ledger={};local hkey=nil;local vkey=nil;local irq_checks=0;local io_writes=0;local pending_writes=0;local gate_writes=0;local gfx_writes=0;local inherited_calls=0;local contact_calls=0;local dispatch_calls=0;local gfx_samples=0;local cursor_samples=0;local phase='restore';local active=false;local entry=nil;local base=nil;local minsp=65535;local lowwrite=65535;local highwrite=0;local writes=0;local nmi=0;local irq=0;local pumps=0;local calls=0;local returns=0;local frames=0;local services=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function norm(a)if a>=0x7e0000 and a<=0x7fffff then return a-0x7e0000 end;if a&0xffff<0x2000 then return a&0x1fff end;return a end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function cpu()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function log(s)local f=assert(io.open(c.output..'/abi.tsv','a'));f:write(s..'\n');f:flush();f:close()end
local function snap(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 for ext,data in pairs({ram=table.concat(t),png=emu.takeScreenshot()})do local f=assert(io.open(c.output..'/'..n..'.'..ext,'wb'));f:write(data);f:close()end
end
local function finish(tag)
 if phase=='done'then return end;phase='done';local s=cpu();snap('final')
 log(string.format('END\t%s\tpc=%02X:%04X\tsp=%04X\tobserved_minsp=%04X\twrite_min=%04X\twrite_max=%04X\twrites=%d\tnmi=%d\tirq=%d\tpumps=%d\tcalls=%d\treturns=%d\tservices=%d',tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],minsp,lowwrite,highwrite,writes,nmi,irq,pumps,calls,returns,services))
 local f=assert(io.open(c.output..'/result.json','w'));f:write(string.format('{"result":"%s","frames":%d,"observed_min_sp":%d,"stack_write_min":%d,"stack_write_max":%d,"stack_writes":%d,"nmi":%d,"irq":%d,"pumps":%d,"calls":%d,"thunk_returns":%d,"services":%d}\n',tag,frames,minsp,lowwrite,highwrite,writes,nmi,irq,pumps,calls,returns,services));f:close();emu.stop()
end
local function requireok(x,tag)if not x then finish('FAIL_'..tag);return false end return true end
local function localsok()
 if not base then return true end
 local mutable={[3]=true,[4]=true,[5]=true,[6]=true,[7]=true,[8]=true,[23]=true,[24]=true}
 for i,w in ipairs(c.words)do for j=0,1 do local off=2*(i-1)+j+1
  if not mutable[off] and not requireok(r(base+off-1)==(w>>(8*j))&255,'LOCAL_CLOBBER')then return false end
 end end
 return true
end
local function target(tag)
 local i=10;local t={pump=pumps,x=r(0x113b),y=r(0x113c),cursor=r(0x116f),count=r(0xa4a0),q1=r(0xa4a1),q2=r(0xa4a2),m1=rw(0x14ce),m2=rw(0x150c)}
 log(string.format('TARGET\t%s\tpump=%d\txy=%02X:%02X\tcursor=%02X\tcount=%02X\tpayload=%02X,%02X\tmotion=%04X/%04X\tphase=%02X\tdiag=%d\tactual=%02X',tag,pumps,t.x,t.y,t.cursor,t.count,t.q1,t.q2,t.m1,t.m2,base and r(base+22)or 0,base and rw(base+2)or 0,base and r(base+4)or 0))
 t.terminal=t.cursor==2 and t.count==2 and t.q1==0x40 and t.q2==0 and t.x==0x73 and t.y==0x4a
 t.drained=t.terminal and t.m1==0 and t.m2==0
 return t
end
local pending={0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832};local quiet={0x1600,0x1620,0x16bd,0x19a0,0x1686}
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
 for _,a in ipairs(quiet)do if not requireok(r(a)==0,'QUIET_GUARD_'..string.format('%04X',a))then return false end end
 if not requireok(r(0x1467)==10 and (r(0x1448)==8 or r(0x1448)==11) and rw(0x1490)==255,'TARGET_KIND_SETTINGS_DOMAIN')then return false end
 if not requireok(rw(0xff40)==0xb580 and rw(0xff80)==0x2c0,'EFFECT61_BASE')then return false end
 for i=0,7 do if not requireok(r(0xff00+2*i)==(i==0 and 0x61 or 0),'GFX_DESCRIPTOR_DOMAIN')then return false end end
 return true
end
local function master(s)
 if not clockkey then
  local ks={}for k,v in pairs(s)do local low=k:lower();if low:find('clock',1,true) or low:find('cycle',1,true) or low:find('scanline',1,true) or low:find('frame',1,true)then ks[#ks+1]=k..'='..tostring(v)end
   if low:find('masterclock',1,true) and low:find('memory',1,true)then if clockkey then finish('FAIL_AMBIGUOUS_MASTER_CLOCK');return nil end;clockkey=k end
  end;table.sort(ks);log('CLOCK_KEYS\t'..table.concat(ks,';'))
 end
 if not requireok(clockkey~=nil and type(s[clockkey])=='number','MASTER_CLOCK_UNAVAILABLE')then return nil end
 return s[clockkey]
end
local function bus(a)return emu.read(a,emu.memType.snesMemory)end
local function dma_snapshot(tag,mask)
 local s=cpu();local t=master(s);if not t then return end
 log(string.format('DMA_SNAPSHOT\t%s\tmask=%02X\tmaster=%.0f\tpc=%02X:%04X\tnmi_depth=%d',tag,mask,t,s['cpu.k'],s['cpu.pc'],nmi_depth))
 for i=0,7 do if mask&(1<<i)~=0 then local a=0x4300+i*16;local n=bus(a+5)|(bus(a+6)<<8)
  log(string.format('DMA_CHANNEL\t%s\tchannel=%d\tcontrol=%02X\tbaddr=%02X\tsource=%02X:%04X\tcount_raw=%04X\tbytes=%d',tag,i,bus(a),bus(a+1),bus(a+4),bus(a+2)|(bus(a+3)<<8),n,n==0 and 65536 or n))
 end end
end
local function begin()
 if active then return end
 local s=cpu();if not master(s)then return end;dma_snapshot('ENTRY',255);if not irqstate(s,'ENTRY')then return end;initial_pending=fields();initial_gfx=raw(0xff00,16);entry=s;entry.live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']);entry.player=raw(0x1883,5)..raw(0xa300,16)
 log(string.format('ENTRY\tpc=%02X:%04X\tp=%02X\ta=%04X\tx=%04X\ty=%04X\td=%04X\tdb=%02X\tsp=%04X\tslot=%s\tscope=%s\tguards=%s/%s/%s/%s/%s',s['cpu.k'],s['cpu.pc'],s['cpu.ps'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x129b,6),raw(0x1ff10,2),raw(0x11ad,1),raw(0x1804,2),raw(0x1818,1),raw(0x1880,1),raw(0x180c,4)))
 if not requireok(s['cpu.k']==0x21 and s['cpu.pc']==0xe100 and s['cpu.emulationMode']==false and s['cpu.ps']&0x30==0x20 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'ENTRY_ABI')then return end
 if not requireok(rw(0x129c)==c.sentinel and rw(0x129f)==c.script_end and r(0x129e)==0x22 and r(0x129b)==0 and raw(0x1ff10,2)=='5A20'and rw(0x15e0)&0xfff==0xf9 and r(0x10f9)==0x1d,'SOURCE')then return end
 if not requireok(r(0x11ad)==0 and r(0x1805)==0 and r(0x1818)==0 and r(0x1880)==0x32 and r(0x1804)&0x80~=0 and rw(0x180c)==0xffff and rw(0x180d)==0xff and rw(0x180e)==0 and rw(0x14ba)==0 and rw(0x14f8)==0 and r(0x1400)==0,'FIELD')then return end
 if not requireok(r(0x187e)==2,'NATURAL_SCHEDULER_PHASE')then return end
 for i=7,12 do if not requireok(r(0x1165+i)==0 and r(0x143e+i)==8 and r(0x145d+i)==10 and rw(0x147c+2*i)==255 and r(0x1400+i)==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'ACTOR_ENTRY')then return end end
 if not requireok(r(0x181d)==2 and rw(0xff40)==0xb580 and rw(0xff80)==0x2c0,'EFFECT_ENTRY')then return end
 snap('entry');active=true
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
  elseif k=='predicate_fail'then finish('FAIL_NATIVE_PREDICATE');return
  elseif k=='pump'then pumps=pumps+1;if not requireok(pumps<=c.max_pumps,'MAX_PUMPS')then return end;if not requireok(s['cpu.ps']&0x30==0x20 and s['cpu.d']==0x1800 and s['cpu.dbr']==1,'PUMP_ABI')then return end;localsok();log(string.format('PUMP\t%d\tsp=%04X\tminsp=%04X',pumps,s['cpu.sp'],minsp))
  elseif k=='pump_done'then localsok();local z=target('PUMP_DONE');if c.side=='candidate'and z.terminal and not z.drained and not entry.terminal_seen then entry.terminal_seen=pumps;snap('terminal_motion');end;log(string.format('PUMP_RETURN\t%d\tsp=%04X\tminsp=%04X\tnmi=%d',pumps,s['cpu.sp'],minsp,nmi))
  elseif k=='locals_done'then if not localsok()then return end;if not requireok(rw(base+2)==pumps and pumps<=c.max_pumps and calls==8*pumps and returns==8*pumps and services==4*pumps,'COUNTS')then return end;local z=target('CLOSE');if c.side=='candidate'then if not requireok(z.drained and entry.terminal_seen and entry.terminal_seen<pumps and r(base+22)==2 and r(base+23)==2 and r(base+6)==0 and r(base+7)==8,'POSITIVE_DRAIN_PREDICATE')then return end else if not requireok(pumps==c.exposure and z.x==0x71 and z.cursor==1 and z.q1==0 and z.m1==0 and z.m2==0,'CONTROL_EXPOSURE')then return end end;if not requireok(raw(0x1883,5)..raw(0xa300,16)==entry.player,'PLAYER_PENDING')then return end;base=nil;log('LOCALS_CLOSED')end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local s=cpu();if not irqstate(s,'RETURN')then return end;for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if not requireok(s['cpu.'..k]==entry['cpu.'..k],'RETURN_'..k)then return end end
 if not requireok(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==entry.live,'LIVE_STACK')then return end
 if not requireok(rw(0x129c)==c.continuation and rw(0x129f)==c.script_end and r(0x129e)==0x22 and raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d,'CONTINUATION')then return end
 log(string.format('SOURCE_CONDITION_COUNTS\tirq_checks=%d\tall_mirror4200_writes=%d\tpending_writes=%d\t8020_writes=%d\tgfx_header_writes=%d\tinherited21D000_calls=%d\tcontact_calls=%d\tdispatch_calls=%d\tgfx_samples=%d\tcursor_samples=%d\tpending_unchanged=%s\tgfx_unchanged=%s',irq_checks,io_writes,pending_writes,gate_writes,gfx_writes,inherited_calls,contact_calls,dispatch_calls,gfx_samples,cursor_samples,tostring(fields()==initial_pending),tostring(raw(0xff00,16)==initial_gfx)));if not requireok(nmi_seq==pumps and rti_seen==pumps and rti_after==pumps and nmi_depth==0,'NMI_LEDGER_COMPLETE')then return end;log(string.format('NMI_LEDGER_COUNTS\tentries=%d\trti=%d\tafter_rti=%d\tdma_starts=%d\tmaster_key=%s',nmi_seq,rti_seen,rti_after,dma_starts,clockkey));finish(c.side=='candidate'and'MOTION_DRAIN_POSITIVE_PREDICATE_RETURN'or'EQUAL_EXPOSURE_STANDING_CONTROL_RETURN')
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
 local off=base and a-base+1 or 0;local mutable=(off>=3 and off<=8 or off==23 or off==24);if base and a>=base and a<base+40 and not(mutable and s['cpu.k']==0x21 and s['cpu.pc']>=0xea00 and s['cpu.pc']<0xef00)then finish('FAIL_LOCAL_WRITE')end
 if s['cpu.sp']<0x1e00 then finish('FAIL_OBSERVATION_RANGE')end
end,emu.callbackType.write,0x1e00,0x1fff,emu.cpuType.snes,emu.memType.snesWorkRam)
for _,a in ipairs({0x00811b,0x00818a,0x00a0de,0x008797,0x00980c,0x028000})do emu.addMemoryCallback(function()if phase=='run'and active then finish('FAIL_NONLOCAL')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()if phase=='run'then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frames=frames+1;if frames>=40 then finish('FAIL_FRAME_TIMEOUT')end end end,emu.eventType.endFrame)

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
  if phase~='run'or not active then return end;pending_writes=pending_writes+1;a=norm(a);local s=cpu();log(string.format('PENDING_WRITE\t%05X\t%02X->%02X\tpc=%02X:%04X',a,r(a),v,s['cpu.k'],s['cpu.pc']));finish('FAIL_PENDING_WRITE')
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end;gate_writes=gate_writes+1;a=norm(a);log(string.format('OPTIONAL_8020_WRITE\t%02X->%02X',r(a),v));if v~=0 then finish('FAIL_OPTIONAL_8020_CHANGED')end
end,emu.callbackType.write,0x18020,0x18020,emu.cpuType.snes,emu.memType.snesWorkRam)
for i=0,7 do local address=0xff00+2*i
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;gfx_writes=gfx_writes+1;a=norm(a);log(string.format('GFX_HEADER_WRITE\t%05X\t%02X->%02X',a,r(a),v));if v~=(i==0 and 0x61 or 0)then finish('FAIL_GFX_DESCRIPTOR_CHANGED')end
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();log(string.format('EF27_ENTRY_INDEX\t%02X',r(0x181d)))
end,emu.callbackType.exec,0x01ef27,0x01ef27,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();gfx_samples=gfx_samples+1;log(string.format('EF27_SELECTED\tindex=%02X\tx=%04X\tdescriptor=%02X',r(0x181d),s['cpu.x'],s['cpu.a']&255));if not requireok(s['cpu.a']&255==0 or (r(0x181d)==0 and s['cpu.x']==0 and s['cpu.a']&255==0x61),'UNCOMPOSED_GFX_DESCRIPTOR')then return end
end,emu.callbackType.exec,0x01ef43,0x01ef43,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();cursor_samples=cursor_samples+1;log(string.format('C38D_NORMALIZED_CURSOR\tservice=%d\tpump=%d\tactor=%02X\tx=%04X\tcursor=%02X',services,pumps,r(0x187e),s['cpu.x'],s['cpu.a']&255));if not requireok(s['cpu.x']==r(0x187e)and r(0x187e)<31,'NORMALIZED_ACTOR')then return end
end,emu.callbackType.exec,0x01c3a3,0x01c3a3,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x21d000,0x019531,0x019569,0x019596,0x01c1ad,0x01b6dd,0x0180fe,0x018121,0x018144,0x01beac,0x01bef2})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local s=cpu();log(string.format('TRANSITIVE_BOUNDARY\t%06X\tactor=%02X\tx=%04X\tfields=%s',a,r(0x187e),s['cpu.x'],fields()))
  if a==0x21d000 then inherited_calls=inherited_calls+1 elseif a==0x019531 or a==0x019569 or a==0x019596 or a==0x01c1ad or a==0x01b6dd then contact_calls=contact_calls+1;if a==0x019569 or a==0x019596 or a==0x01c1ad or a==0x01b6dd then finish('FAIL_UNEXPECTED_CONTACT')end else dispatch_calls=dispatch_calls+1;finish('FAIL_EXCLUDED_DISPATCH')end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end

emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();local t=master(s);if not t then return end
 if not requireok(nmi_depth==0,'NMI_OVERLAP')then return end;if not requireok(r(0x1980)==8,'NMI_FIELD_MODE')then return end;log(string.format('NMI_MODE\t1980=%02X\t1204=%02X\t1205=%02X',r(0x1980),r(0x1204),r(0x1205)));nmi_depth=1;nmi_seq=nmi_seq+1;nmi_ledger[nmi_seq]={entry=t}
 log(string.format('NMI_ENTRY\tseq=%d\tmaster=%.0f\tcpu_cycles=%.0f\tsp=%04X',nmi_seq,t,s['cpu.cycleCount'],s['cpu.sp']))
end,emu.callbackType.exec,0x008488,0x008488,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();local t=master(s);if not t then return end
 if not requireok(nmi_depth==1,'RTI_WITHOUT_NMI')then return end;rti_seen=rti_seen+1;local seq=nmi_seq;log(string.format('NMI_PENDING_AT_RTI\tseq=%d\tneedNmi=%s\tirqSource=%s',seq,tostring(s['cpu.needNmi']),tostring(s['cpu.irqSource'])));if not requireok(s['cpu.needNmi']==false and s['cpu.irqSource']==0,'PENDING_INTERRUPT_AT_RTI')then return end;local sp=s['cpu.sp'];local target=r(sp+2)|(r(sp+3)<<8)|(r(sp+4)<<16)
 log(string.format('NMI_RTI\tseq=%d\tmaster=%.0f\telapsed=%.0f\tsp=%04X\ttarget=%06X',seq,t,t-nmi_ledger[seq].entry,sp,target))
 local token;token=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(token,emu.callbackType.exec,target,target,emu.cpuType.snes,emu.memType.snesMemory)
  if phase~='run'or not active then return end;local z=cpu();local now=master(z);if not now then return end
  if not requireok(nmi_depth==1 and nmi_seq==seq,'NMI_RTI_INTERLEAVED')then return end;log(string.format('NMI_PENDING_AFTER_RTI\tseq=%d\tneedNmi=%s\tirqSource=%s',seq,tostring(z['cpu.needNmi']),tostring(z['cpu.irqSource'])));if not requireok(z['cpu.needNmi']==false and z['cpu.irqSource']==0,'PENDING_INTERRUPT_AFTER_RTI')then return end;nmi_depth=0;rti_after=rti_after+1
  log(string.format('NMI_AFTER_RTI\tseq=%d\tmaster=%.0f\tduration=%.0f\tsp=%04X\tpc=%02X:%04X',seq,now,now-nmi_ledger[seq].entry,z['cpu.sp'],z['cpu.k'],z['cpu.pc']))
 end,emu.callbackType.exec,target,target,emu.cpuType.snes,emu.memType.snesMemory)
end,emu.callbackType.exec,0x0084ab,0x0084ab,emu.cpuType.snes,emu.memType.snesMemory)
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then
 for _,low in ipairs({0x420b,0x420c})do local addr=bank*0x10000+low
  emu.addMemoryCallback(function(a,v)
   if phase~='run'or not active then return end;local s=cpu();local t=master(s);if not t then return end
   log(string.format('DMA_CONTROL_WRITE\taddress=%06X\tvalue=%02X\tmaster=%.0f\tpc=%02X:%04X\tnmi_depth=%d',a,v,t,s['cpu.k'],s['cpu.pc'],nmi_depth))
   if low==0x420b and v~=0 then dma_starts=dma_starts+1;dma_snapshot('START_'..dma_starts,v)end
  end,emu.callbackType.write,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
 end
 local first=bank*0x10000+0x4300;local last=first+0x7f
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;local s=cpu();local t=master(s);if not t then return end
  log(string.format('DMA_REGISTER_WRITE\taddress=%06X\tvalue=%02X\tmaster=%.0f\tpc=%02X:%04X',a,v,t,s['cpu.k'],s['cpu.pc']))
 end,emu.callbackType.write,first,last,emu.cpuType.snes,emu.memType.snesMemory)
end end

for _,a in ipairs({0x01f425,0x01f428,0x01f9de,0x01c3f9,0x01c3fc,0x01c3e7,0x01c54d,0x01c5bd,0x01cac1,0x01cadc,0x01c797,0x01c7c7,0x01c81d,0x01caf7,0x019661,0x01da41,0x01dc3c,0x01db38,0x01df40})do
 emu.addMemoryCallback(function()if phase~='run'or not active then return end;local s=cpu();log(string.format('ACTIVE_PATH\t%06X\tactor=%02X\tx=%04X\ty=%04X\ta=%04X\tsp=%04X',a,r(0x187e),s['cpu.x'],s['cpu.y'],s['cpu.a'],s['cpu.sp']))end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
for _,span in ipairs({{0x1100,0x1185},{0x1400,0x1535},{0x10f0,0x10ff},{0x1ff00,0x1ff41}})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;local s=cpu();a=norm(a);local f=assert(io.open(c.output..'/actor_writes.tsv','a'));f:write(string.format('%05X\t%02X\t%02X\t%02X:%04X\tactor=%02X\tx=%04X\n',a,r(a),v,s['cpu.k'],s['cpu.pc'],r(0x187e),s['cpu.x']));f:close()
  if (a>=0x10f0 and a<=0x10ff or a>=0x1ff00 and a<=0x1ff41)and r(a)~=v then finish('FAIL_PROTECTION_WRITE')end
 end,emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end

-- Fresh active source-bound preconditions, observed at actual native entry points.
for _,addr in ipairs({0x01815d,0x01ef27,0x01d836,0x01d2dc,0x01c38d,0x01caf7,0x019661,0x019531})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local s=cpu();log(string.format('ACTIVE_CONDITIONS\t%06X\tactor=%02X\t7C=%04X\t8B=%04X\thigh=%s/%s/%s/%s\tactorXY=%s\tattemptXY=%s/%s\theroXY=%s',addr,r(0x187e),rw(0x187c),rw(0x188b),raw(0x1891,1),raw(0x1893,1),raw(0x18ab,1),raw(0x18ad,1),raw(0x1127+2*r(0x187e),2),raw(0x18aa,2),raw(0x18ac,2),raw(0x100b,2)))
  if not requireok(rw(0x187c)==0x13 and rw(0x188b)==0x4c and r(0x1891)==0 and r(0x1893)==0 and r(0x18ab)==0 and r(0x18ad)==0,'ACTIVE_SOURCE_BOUND_INPUTS')then return end
  if addr==0x019661 or addr==0x019531 then
   if not requireok(r(0x187e)>=0x0d and r(0x187e)<=0x12 and (rw(0x18aa)~=r(0x100b)or rw(0x18ac)~=r(0x100c)),'UNEXPECTED_COLLISION_ORIGIN')then return end
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end

for _,span in ipairs({{0xa400,0xa5ef},{0xb580,0xb5bf},{0xb780,0xb7bf},{0xfe00,0xfe03},{0xff00,0xff8f},{0x129b,0x12a0},{0x1600,0x1600},{0x1620,0x1620},{0x16bd,0x16bd},{0x19a0,0x19a0},{0x1686,0x1686}})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;a=norm(a);local z=cpu();log(string.format('SOURCE_WRITE\t%05X\t%02X->%02X\tpc=%02X:%04X\tpump=%d',a,r(a),v,z['cpu.k'],z['cpu.pc'],pumps))
  if a>=0x129b and a<=0x12a0 then if not requireok((a==0x129c or a==0x129d)and z['cpu.k']==0x21 and pumps<=c.max_pumps and not base,'CALLER_VM_WRITE')then return end end
  for _,q in ipairs(quiet)do if a==q and v~=0 then finish('FAIL_QUIET_WRITE')end end
  if a>=0xff00 and a<=0xff8f and not(a==0xff01 and z['cpu.k']==1 and z['cpu.pc']==0xf437)then if r(a)~=v then finish('FAIL_EFFECT_CONFIG_WRITE')end end
 end,emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addMemoryCallback(function()if phase=='run'and active then local z=cpu();if not irqstate(z,'008003_'..pumps)then return end;log('QUIET_SERVICE\t'..pumps..'\tall_zero=true')end end,emu.callbackType.exec,0x008003,0x008003,emu.cpuType.snes,emu.memType.snesMemory)

for _,addr in ipairs({0x01c3e7,0x01c3fc})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local z=cpu();local actor=r(0x18ce);local cmd=r(0x18ca)
  log(string.format('ACTUAL_COMMAND\t%06X\tpump=%d\tactor=%02X\tcommand=%02X\tcursor=%02X\tx=%04X',addr,pumps,actor,cmd,r(0x1165+actor),z['cpu.x']))
  if addr==0x01c3fc then
   if not requireok((c.side=='candidate'and actor==10 and cmd>=0x40 and cmd<=0x42)or(actor>=13 and actor<=18 and cmd==0xf4),'UNCOMPOSED_ACTOR_DISPATCH')then return end
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
