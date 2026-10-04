-- One naturally reached56-shared-update firstwake probe. No observer game/CPU writes; each boundary flushes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local helper=1;local closed=0;local publication4a=0;local publication47=0;local publication_stores=0;local publication_cursor=0;local sweep=nil;local sweep_saved=nil;local owned=false;local selected=nil;local selected_seq=0;local owned_calls=0;local scratch={0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf}
local timer_checks=0;local release_writes=0;local coordinate_writes=0;local controller_previous=nil;local positive=false;local clockkey=nil;local nmi_depth=0;local nmi_seq=0;local rti_seen=0;local rti_after=0;local dma_starts=0;local nmi_ledger={};local hkey=nil;local vkey=nil;local irq_checks=0;local io_writes=0;local pending_writes=0;local gate_writes=0;local gfx_writes=0;local inherited_calls=0;local contact_calls=0;local dispatch_calls=0;local gfx_samples=0;local cursor_samples=0;local phase='restore';local active=false;local entry=nil;local base=nil;local minsp=65535;local lowwrite=65535;local highwrite=0;local writes=0;local nmi=0;local irq=0;local pumps=0;local calls=0;local returns=0;local frames=0;local services=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function norm(a)if a>=0x7e0000 and a<=0x7fffff then return a-0x7e0000 end;if a&0xffff<0x2000 then return a&0x1fff end;return a end
local function actor()return selected and selected.actor or r(0x187e)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function cpu()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function log(s)local f=assert(io.open(c.output..'/abi.tsv','a'));f:write(s..'\n');f:flush();f:close()end
local function snap(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local out={ram=table.concat(t)};if n=='entry'or n=='final'or n=='publication_before'or n=='publication_after'or n=='sweep_after_1'or n=='sweep_after_2'or n=='sweep_after_3'or n=='sweep_after_55'or n=='sweep_after_56'then out.png=emu.takeScreenshot();out.mss=emu.createSavestate()end
 for ext,data in pairs(out)do local f=assert(io.open(c.output..'/'..n..'.'..ext,'wb'));f:write(data);f:close()end
end
local function finish(tag)
 if phase=='done'then return end;phase='done';local s=cpu();snap('final')
 log(string.format('END\t%s\tpc=%02X:%04X\tsp=%04X\tobserved_minsp=%04X\twrite_min=%04X\twrite_max=%04X\twrites=%d\tnmi=%d\tirq=%d\tpumps=%d\tcalls=%d\treturns=%d\tservices=%d',tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],minsp,lowwrite,highwrite,writes,nmi,irq,pumps,calls,returns,services))
 local f=assert(io.open(c.output..'/result.json','w'));f:write(string.format('{"result":"%s","frames":%d,"observed_min_sp":%d,"stack_write_min":%d,"stack_write_max":%d,"stack_writes":%d,"nmi":%d,"irq":%d,"pumps":%d,"calls":%d,"thunk_returns":%d,"services":%d}\n',tag,frames,minsp,lowwrite,highwrite,writes,nmi,irq,pumps,calls,returns,services));f:close();emu.stop()
end
local function requireok(x,tag)if not x then finish('FAIL_'..tag);return false end return true end
local function localsok()
 if not base then return true end
 for i,w in ipairs(c.words[helper])do local off=2*(i-1);if off~=2 and off~=16 and off~=18 then if not requireok(rw(base+off)==w,'LOCAL_CLOBBER')then return false end elseif off==18 then if not requireok(r(base+off+1)==0xc7 and (r(base+off)==0x81 or r(base+off)==1 or r(base+off)==2 or r(base+off)==0x41 or r(base+off)==0x42),'PHASE_CANARY')then return false end end end
 if not requireok(rw(base+2)<=56 and rw(base+16)<=54,'LOCAL_RANGE')then return false end
 return true
end
local pending={0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832}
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
 if not requireok(rw(0xff40)==0xb580 and rw(0xff80)==0x02c0 and r(0x181d)==2,'EFFECT_POINTERS')then return end
 for i=7,12 do if not requireok(r(0x1165+i)==0 and r(0x143e+i)==0 and r(0x145d+i)==0x68 and rw(0x147c+2*i)==0x2a8 and r(0x1400+i)==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'ACTOR_ENTRY')then return end end
 snap('entry');active=true
end
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';begin()
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local function scratch_image()local t={}for _,a in ipairs(scratch)do t[#t+1]=string.format('%02X',r(0x1800+a))end;return table.concat(t)end
local function regs_equal(a,b,tag)
 for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if not requireok(a['cpu.'..k]==b['cpu.'..k],tag..'_'..k)then return false end end
 return true
end
local function cpu_fields(z)return string.format('a=%04X\tx=%04X\ty=%04X\tps=%02X\td=%04X\tdbr=%02X\tsp=%04X\temulation=%s',z['cpu.a'],z['cpu.x'],z['cpu.y'],z['cpu.ps'],z['cpu.d'],z['cpu.dbr'],z['cpu.sp'],tostring(z['cpu.emulationMode']))end
local observed_labels={locals_ready1=true,locals_ready2=true,pump=true,pump_done=true,controller_begin=true,controller_done=true,sweep_before=true,sweep_saved=true,sweep_restored=true,positive_publication=true,positive_empty=true,locals_done=true,fail=true,busy=true}
for k,a in pairs(c.labels)do if observed_labels[k]then
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local z=cpu();if not irqstate(z,k..'_'..pumps)then return end
  if k=='locals_ready1'or k=='locals_ready2'then base=z['cpu.sp']+1;if not requireok(z['cpu.sp']==entry['cpu.sp']-53,'FRAME_SIZE')then return end;localsok();log(string.format('LOCALS\tbase=%04X\tsp=%04X',base,z['cpu.sp']))
  elseif k=='pump'then pumps=pumps+1;if not requireok(z['cpu.ps']&0x30==0x20 and z['cpu.d']==0x1800 and z['cpu.dbr']==1,'PUMP_ABI')then return end;localsok();log(string.format('PUMP\t%d\tsp=%04X\tminsp=%04X',pumps,z['cpu.sp'],minsp))
  elseif k=='pump_done'then localsok();log(string.format('PUMP_RETURN\t%d\tsp=%04X\tminsp=%04X\tnmi=%d',pumps,z['cpu.sp'],minsp,nmi))
  elseif k=='sweep_before'then
   if not localsok()then return end;sweep={cpu=z,scratch=scratch_image(),live=raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])};owned=true;log(string.format('SWEEP_BEFORE\t%d\tsp=%04X\tcursor=%02X\tscratch=%s',pumps,z['cpu.sp'],r(0x187e),sweep.scratch));log('SWEEP_CPU_BEFORE\tupdate='..pumps..'\t'..cpu_fields(z));snap('sweep_before_'..pumps)
  elseif k=='sweep_saved'then if not requireok(z['cpu.sp']==sweep.cpu['cpu.sp']-21,'SWEEP_SAVE_SIZE')then return end;sweep_saved=z['cpu.sp'];log(string.format('SWEEP_SAVED\t%d\tsp=%04X',pumps,z['cpu.sp']))
  elseif k=='sweep_restored'then
   if not requireok(owned and selected==nil,'OWNED_RETURN_PENDING')then return end
   if not regs_equal(sweep.cpu,z,'SWEEP_REG')then return end
   if not requireok(scratch_image()==sweep.scratch and raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])==sweep.live,'SWEEP_SCRATCH_LIVE')then return end
   if not localsok()then return end;owned=false;log(string.format('SWEEP_RESTORED\t%d\tsp=%04X\tcursor=%02X\tscratch=%s',pumps,z['cpu.sp'],r(0x187e),scratch_image()));log('SWEEP_CPU_AFTER\tupdate='..pumps..'\t'..cpu_fields(z));snap('sweep_after_'..pumps)
  elseif k=='controller_begin'then
   if not requireok(z['cpu.sp']==base-1 and rw(base+2)==pumps and pumps<=56,'CONTROLLER_STACK_COUNT')then return end
   controller_previous={r=rw(base+16),p=r(base+18)}
   log(string.format('TIMER_BEFORE\tupdate=%d\tR=%d\tphase=%d\tqueue=%s\tcursor=%02X\txy=%s\tmotion=%s/%s/%s',pumps,rw(base+16),r(base+18),raw(0xa4a0,3),r(0x116f),raw(0x113b,2),raw(0x140a,1),raw(0x14ce,2),raw(0x150c,2)))
  elseif k=='controller_done'then
   local wantR=pumps==1 and 0 or math.max(55-pumps,0);local wantP=pumps==1 and 0x81 or pumps<56 and (c.side=='candidate'and 1 or 0x41)or(c.side=='candidate'and 2 or 0x42)
   if not requireok(rw(base+16)==wantR and r(base+18)==wantP and raw(0xa4a0,2)==(pumps>1 and c.side=='candidate'and '0100'or '01F1')and raw(0x113b,2)=='714A'and rw(0x14ce)==0 and rw(0x150c)==0 and r(0x140a)==0,'OFFICIAL_TIMER_SEQUENCE')then return end
   timer_checks=timer_checks+1
   log(string.format('TIMER_AFTER\tupdate=%d\tR=%d\tphase=%d\tqueue=%s\tcursor=%02X\txy=%s\tmotion=%s/%s/%s',pumps,rw(base+16),r(base+18),raw(0xa4a0,3),r(0x116f),raw(0x113b,2),raw(0x140a,1),raw(0x14ce,2),raw(0x150c,2)))
  elseif k=='positive_publication'or k=='positive_empty'then
   positive=true;log(string.format('POSITIVE_FINAL\tcall=%d\tupdate=%d\tR=%d\tphase=%d\tqueue=%s\tcursor=%02X\txy=%s\tmotion=%s/%s/%s',helper,pumps,rw(base+16),r(base+18),raw(0xa4a0,3),r(0x116f),raw(0x113b,2),raw(0x140a,1),raw(0x14ce,2),raw(0x150c,2)))
  elseif k=='fail'or k=='busy'then finish('FAIL_'..k:upper());return
  elseif k=='locals_done'then
   if not localsok()then return end
   if not requireok(positive and pumps==(helper==1 and 1 or 56) and calls==pumps*8 and returns==pumps*14 and services==pumps*4 and owned_calls==pumps*6 and selected_seq==pumps*10 and timer_checks==pumps,'COUNTS')then return end
   if not requireok(raw(0x1883,5)..raw(0xa300,16)==entry.player,'PLAYER_PENDING')then return end;base=nil;closed=closed+1;log('LOCALS_CLOSED\tcall='..helper)
  end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local s=cpu();if not irqstate(s,'RETURN')then return end;for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if not requireok(s['cpu.'..k]==entry['cpu.'..k],'RETURN_'..k)then return end end
 if not requireok(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==entry.live,'LIVE_STACK')then return end
 if not requireok(rw(0x129c)==(helper==1 and c.continuation or c.continuation2) and rw(0x129f)==c.script_end and r(0x129e)==0x22 and raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d,'CONTINUATION')then return end
 log(string.format('NORMAL_RETURN\tcall=%d\tpump=%d\tpc=%02X:%04X\tsp=%04X\tcursor=%02X\tsource=%04X',helper,pumps,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],r(0x187e),rw(0x129c)))
 log('RETURN_CPU\tcall='..helper..'\t'..cpu_fields(s))
 if helper==1 then if not requireok(closed==1 and pumps==1,'FIRST_FRAME_CLOSED')then return end;snap('publication_before');return end
 if not requireok(closed==2 and publication4a==1 and publication47==5 and publication_stores==5,'EXACT_PUBLICATION')then return end
 log(string.format('SOURCE_CONDITION_COUNTS\tirq_checks=%d\tall_mirror4200_writes=%d\tpending_writes=%d\t8020_writes=%d\tgfx_header_writes=%d\tinherited21D000_calls=%d\tcontact_calls=%d\tdispatch_calls=%d\tgfx_samples=%d\tcursor_samples=%d\tpending_unchanged=%s\tgfx_unchanged=%s',irq_checks,io_writes,pending_writes,gate_writes,gfx_writes,inherited_calls,contact_calls,dispatch_calls,gfx_samples,cursor_samples,tostring(fields()==initial_pending),tostring(raw(0xff00,16)==initial_gfx)));if not requireok(nmi_seq==56 and rti_seen==56 and rti_after==56 and nmi_depth==0,'NMI_LEDGER_COMPLETE')then return end;log(string.format('NMI_LEDGER_COUNTS\tentries=%d\trti=%d\tafter_rti=%d\tdma_starts=%d\tmaster_key=%s',nmi_seq,rti_seen,rti_after,dma_starts,clockkey));finish(c.side=='candidate'and'FIRST_WAKE_E6_EMPTY_POSITIVE_RETURN'or'EQUAL56_INACTIVE_EXPOSURE_CONTROL_RETURN')
end,emu.callbackType.exec,c.resume,c.resume,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x01815d,0x01ef27,0x01d836,0x01d2dc,0x01c38d})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local s=cpu();calls=calls+1
  if not requireok(s['cpu.ps']&0x30==0x20 and s['cpu.d']==0x1800 and s['cpu.dbr']==1,'CALLEE_ABI')then return end
  if a==0x01c38d then services=services+1;log(string.format('SERVICE\t%d\tactor=%02X',services,r(0x187e)))end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 cpu();returns=returns+1
 if selected then
  local a=selected.actor
  log(string.format('SELECTED_RETURN\t%d\ttick=%d\towner=%s\tactor=%02X\txy=%s\tmotion=%s/%s/%s\tcursor=%02X\tqueue=%s',selected_seq,pumps,owned and 'owned' or 'ordinary',a,raw(0x1127+2*a,2),raw(0x1400+a,1),raw(0x14ba+2*a,2),raw(0x14f8+2*a,2),r(0x1165+a),raw(0xa400+16*a,3)))
  if not localsok()then return end;selected=nil
 end
end,emu.callbackType.exec,0x018015,0x018015,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local z=cpu();local a=z['cpu.a']&255;selected_seq=selected_seq+1
 if not requireok(selected==nil and z['cpu.ps']&0x30==0x20 and z['cpu.d']==0x1800 and z['cpu.dbr']==1 and rw(0x180d)==0xff,'SELECTED_ENTRY')then return end
 if owned then owned_calls=owned_calls+1;if not requireok(a==7+(owned_calls-1)%6 and z['cpu.sp']==sweep_saved-5,'OWNED_ORDER_STACK')then return end end
 selected={actor=a,owner=owned};if not localsok()then return end
 log(string.format('SELECTED_ENTRY\t%d\ttick=%d\towner=%s\tactor=%02X\tsp=%04X\txy=%s\tmotion=%s/%s/%s\tcursor=%02X\tqueue=%s',selected_seq,pumps,owned and 'owned' or 'ordinary',a,z['cpu.sp'],raw(0x1127+2*a,2),raw(0x1400+a,1),raw(0x14ba+2*a,2),raw(0x14f8+2*a,2),r(0x1165+a),raw(0xa400+16*a,3)))
end,emu.callbackType.exec,0x01c397,0x01c397,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x008488,0x00898f})do emu.addMemoryCallback(function()if phase=='run'and active then cpu();if a==0x008488 then nmi=nmi+1 else irq=irq+1 end end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end;local s=cpu()
 if a<=entry['cpu.sp']then lowwrite=math.min(lowwrite,a);highwrite=math.max(highwrite,a);writes=writes+1;local f=assert(io.open(c.output..'/stack_writes.tsv','a'));f:write(string.format('%04X\t%02X\t%02X:%04X\t%04X\n',a,v,s['cpu.k'],s['cpu.pc'],s['cpu.sp']));f:close()end
 if base and a>=base and a<base+40 then
  local allowed={[base+2]=true,[base+3]=true,[base+16]=true,[base+17]=true,[base+18]=true};local pc=s['cpu.k']*65536+s['cpu.pc'];local writers={}
  for _,k in ipairs({'update_write','R_decrement_write','empty_phase_write'})do writers[c.labels[k]+2]=true end
  if not requireok(allowed[a]and writers[pc],'LOCAL_WRITER')then return end
 end
 if s['cpu.sp']<0x1e00 then finish('FAIL_OBSERVATION_RANGE')end
end,emu.callbackType.write,0x1e00,0x1fff,emu.cpuType.snes,emu.memType.snesWorkRam)
for _,a in ipairs({0x00811b,0x00818a,0x00a0de,0x008797,0x00980c,0x028000})do emu.addMemoryCallback(function()if phase=='run'and active then finish('FAIL_NONLOCAL')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()if phase=='run'then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frames=frames+1;if frames>=58 then finish('FAIL_FRAME_TIMEOUT')end end end,emu.eventType.endFrame)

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
  if phase~='run'or not active then return end;pending_writes=pending_writes+1;a=norm(a);local s=cpu();log(string.format('PENDING_WRITE\t%05X\t%02X->%02X\tpc=%02X:%04X',a,r(a),v,s['cpu.k'],s['cpu.pc']));if r(a)~=v then finish('FAIL_PENDING_CHANGE')end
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
 if phase~='run'or not active then return end;local s=cpu();gfx_samples=gfx_samples+1;log(string.format('EF27_SELECTED\tindex=%02X\tx=%04X\tdescriptor=%02X',r(0x181d),s['cpu.x'],s['cpu.a']&255));if not requireok(s['cpu.a']&255==0 or(r(0x181d)==0 and s['cpu.x']==0 and s['cpu.a']&255==0x61),'UNCOMPOSED_GFX_DESCRIPTOR')then return end
end,emu.callbackType.exec,0x01ef43,0x01ef43,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local s=cpu();cursor_samples=cursor_samples+1;log(string.format('C38D_NORMALIZED_CURSOR\tactor=%02X\tx=%04X\tcursor=%02X',r(0x187e),s['cpu.x'],s['cpu.a']&255))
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

for _,a in ipairs({0x01f425,0x01f428,0x01f9de,0x01c3a3,0x01c3b5,0x01c3e7,0x01c3ff,0x01c3f9,0x01c3fc,0x01c3e7,0x01c54d,0x01c5bd,0x01cac1,0x01cadc,0x01c797,0x01c7c7,0x01c81d,0x01caf7,0x019661,0x01da41,0x01dc3c,0x01db38,0x01df40})do
 emu.addMemoryCallback(function()if phase~='run'or not active then return end;local s=cpu();log(string.format('ACTIVE_PATH\t%06X\tactor=%02X\tx=%04X\ty=%04X\ta=%04X\tsp=%04X',a,actor(),s['cpu.x'],s['cpu.y'],s['cpu.a'],s['cpu.sp']))end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
for _,span in ipairs({{0x1100,0x1185},{0x1400,0x1535},{0x10f0,0x10ff},{0x1ff00,0x1ff41}})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;local s=cpu();a=norm(a);local f=assert(io.open(c.output..'/actor_writes.tsv','a'));f:write(string.format('%05X\t%02X\t%02X\t%02X:%04X\tactor=%02X\tx=%04X\n',a,r(a),v,s['cpu.k'],s['cpu.pc'],actor(),s['cpu.x']));f:close()
  if (a>=0x10f0 and a<=0x10ff or a>=0x1ff00 and a<=0x1ff41)and r(a)~=v then finish('FAIL_PROTECTION_WRITE')end
 end,emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end

-- Fresh active source-bound preconditions, observed at actual native entry points.
for _,addr in ipairs({0x01815d,0x01ef27,0x01d836,0x01d2dc,0x01c38d,0x01caf7,0x019661,0x019531})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local s=cpu();log(string.format('ACTIVE_CONDITIONS\t%06X\tactor=%02X\t7C=%04X\t8B=%04X\thigh=%s/%s/%s/%s\tactorXY=%s\tattemptXY=%s/%s\theroXY=%s',addr,actor(),rw(0x187c),rw(0x188b),raw(0x1891,1),raw(0x1893,1),raw(0x18ab,1),raw(0x18ad,1),raw(0x1127+2*actor(),2),raw(0x18aa,2),raw(0x18ac,2),raw(0x100b,2)))
  if not requireok(rw(0x187c)==0x13 and rw(0x188b)==0x4c and r(0x1891)==0 and r(0x1893)==0 and r(0x18ab)==0 and r(0x18ad)==0,'ACTIVE_SOURCE_BOUND_INPUTS')then return end
  if addr==0x019661 or addr==0x019531 then
   if not requireok(not owned and actor()>=0x0d and actor()<=0x12 and(rw(0x18aa)~=r(0x100b)or rw(0x18ac)~=r(0x100c)),'UNEXPECTED_COLLISION_ORIGIN')then return end
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end

-- Continuous source-guard reads/writes, only in this bounded active window.
for _,address in ipairs({0x1600,0x1620,0x16bd,0x19a0,0x1686})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;local z=cpu();log(string.format('QUIET_WRITE\t%05X\t%02X\tpc=%02X:%04X',norm(a),v,z['cpu.k'],z['cpu.pc']));if v~=0 then finish('FAIL_QUIET_GUARD_WRITE')end
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local z=cpu();local t={}for _,a in ipairs({0x1600,0x1620,0x16bd,0x19a0,0x1686})do t[#t+1]=raw(a,1);if not requireok(r(a)==0,'QUIET_008003')then return end end
 log('QUIET_008003\t'..pumps..'\t'..table.concat(t,','));if not requireok(not owned,'SNAPSHOT_ACROSS_008003')then return end
end,emu.callbackType.exec,0x008003,0x008003,emu.cpuType.snes,emu.memType.snesMemory)
-- Restrict the DP scratch native writes introduced by the owned sweep.
local scratch_set={}for _,a in ipairs(scratch)do scratch_set[0x1800+a]=true end
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active or not owned then return end;a=norm(a);local z=cpu()
 log(string.format('OWNED_DP_WRITE\t%04X\t%02X->%02X\tpc=%02X:%04X',a,r(a),v,z['cpu.k'],z['cpu.pc']))
 if not scratch_set[a]then finish('FAIL_OWNED_DP_FOOTPRINT')end
end,emu.callbackType.write,0x1800,0x18ff,emu.cpuType.snes,emu.memType.snesWorkRam)
-- A bounded write ledger attributes residual ordinary scratch, native OAM and queues.
for _,span in ipairs({{0x1800,0x18ff},{0x1a00,0x1c1f},{0xa470,0xa4cf}})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;a=norm(a);local z=cpu()
  local f=assert(io.open(c.output..'/native_writes.tsv','a'));f:write(string.format('%05X\t%02X\t%02X\t%02X:%04X\ttick=%d\towner=%s\tactor=%02X\n',a,r(a),v,z['cpu.k'],z['cpu.pc'],pumps,owned and 'owned' or 'ordinary',actor()));f:close()
 end,emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end

for _,addr in ipairs({0x01c3e7,0x01c3fc})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local z=cpu();local act=r(0x18ce);local cmd=r(0x18ca)
  log(string.format('ACTUAL_COMMAND\t%06X\tpump=%d\tactor=%02X\tcommand=%02X\tcursor=%02X\tx=%04X',addr,pumps,act,cmd,r(0x1165+act),z['cpu.x']))
  if addr==0x01c3fc then if not requireok((not owned and act>=13 and act<=18 and cmd==0xf4),'UNCOMPOSED_ACTOR_DISPATCH')then return end end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
for _,span in ipairs({{0xa400,0xa5ef},{0xb580,0xb5bf},{0xb780,0xb7bf},{0xfe00,0xfe03},{0xff00,0xff8f},{0x129b,0x12a0}})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;a=norm(a);local z=cpu();log(string.format('SOURCE_WRITE\t%05X\t%02X->%02X\tpc=%02X:%04X\tpump=%d',a,r(a),v,z['cpu.k'],z['cpu.pc'],pumps))
  if a>=0x129b and a<=0x12a0 then if not requireok((a==0x129c or a==0x129d)and not base and ((z['cpu.k']==0x21 and (pumps==1 or pumps==56))or(z['cpu.k']==0 and pumps==1)),'CALLER_VM_WRITE')then return end end
  if a>=0xff00 and a<=0xff8f and not(a==0xff01 and z['cpu.k']==1 and z['cpu.pc']==0xf437)then if r(a)~=v then finish('FAIL_EFFECT_CONFIG_WRITE')end end
 end,emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end

-- Exactlyone real nativeVM publication betweenindependent helperframes.
emu.addMemoryCallback(function()
 if phase~='run'or not active or rw(0x129c)~=c.sentinel2 then return end
 local s=cpu();if not requireok(base==nil and closed==1 and pumps==1 and publication4a==1 and publication47==5 and publication_stores==5 and r(0x187e)==6,'SECOND_REAL_ENTRY')then return end
 helper=2;positive=false;entry=s;entry.live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']);entry.player=raw(0x1883,5)..raw(0xa300,16)
 log(string.format('SECOND_CALLER\tpc=%02X:%04X\tp=%02X\ta=%04X\tx=%04X\ty=%04X\td=%04X\tdb=%02X\tsp=%04X\tcursor=%02X\tsource=%04X',s['cpu.k'],s['cpu.pc'],s['cpu.ps'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x187e),rw(0x129c)))
 log('SECOND_CALLER_CPU\t'..cpu_fields(s));snap('publication_after')
end,emu.callbackType.exec,0x21e100,0x21e100,emu.cpuType.snes,emu.memType.snesMemory)
for addr,name in pairs({[0x00b2ba]='4A',[0x00af68]='47'})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  if not requireok(base==nil and closed==1 and pumps==1 and helper==1,'NATIVE_PUBLICATION_BOUNDARY')then return end
  if name=='4A'then publication4a=publication4a+1 else publication47=publication47+1 end
  log(string.format('NATIVE_PUBLICATION\top=%s\tsource=%04X\tpc=%06X\tpump=%d\tcursor=%02X',name,rw(0x129c),addr,pumps,r(0x187e)))
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
for _,address in ipairs({0x116f,0x1490,0x1491,0x1467,0x1448})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end
  a=norm(a);local z=cpu()
  if z['cpu.k']==0 then
   publication_stores=publication_stores+1
   if not requireok(base==nil and pumps==1 and closed==1 and z['cpu.pc']==0xaf78,'NATIVE47_WRITER')then return end
   log(string.format('PUBLICATION_STORE\taddress=%05X\tbefore=%02X\tvalue=%02X\tnextpc=%02X:%04X\tsource=%04X',a,r(a),v,z['cpu.k'],z['cpu.pc'],rw(0x129c)))
  elseif a==0x116f then
   if not requireok(c.side=='candidate'and pumps==2 and v==1 and z['cpu.k']==1 and z['cpu.pc']==0xc3d3,'NATIVE_CURSOR_INITIALIZATION')then return end;publication_cursor=publication_cursor+1
  elseif r(a)~=v then finish('FAIL_OWNED_DEFINITION_CHANGED')end
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesWorkRam)
end
-- Allfiveotherowneddefinitions/cursors/queues are immutable,includinginactiveearlyreturn.
for i=7,12 do if i~=10 then
 for _,address in ipairs({0x1165+i,0x143e+i,0x145d+i,0x147c+2*i,0x147d+2*i,0xa400+16*i,0xa401+16*i})do
  emu.addMemoryCallback(function(a,v)if phase=='run'and active and r(norm(a))~=v then finish('FAIL_OTHER_SLEEPER_CHANGED')end end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesWorkRam)
 end
end end
-- Finitegeometry gate at everyrenderer: originalbackground remains westandoffscreen.
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 for i=13,18 do
  local x=r(0x1127+2*i);local dx=r(0x100b)-x
  log(string.format('BACKGROUND_GEOMETRY\tpump=%d\tactor=%02X\tx=%02X\tdx=%d\tright=%02X',pumps,i,x,dx,r(0x14f9+2*i)))
  if not requireok(dx>=12,'FINITE_BACKGROUND_GEOMETRY')then return end
 end
end,emu.callbackType.exec,0x01d836,0x01d836,emu.cpuType.snes,emu.memType.snesMemory)
