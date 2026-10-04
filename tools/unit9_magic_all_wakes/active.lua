-- All-six, 336-opportunity proof observer. Runtime reads only; no game/CPU writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(assert(c.capture_helper))
local phase='restore'; local active=false; local helper=0; local closed=0; local reg=nil
local base=nil; local entry=nil; local initial_player=nil; local initial_inventory=nil
local pumps=0; local calls=0; local returns=0; local services=0; local frames=0
local publication4a=0; local publication47=0; local publication_stores=0; local publication_cursor=0
local publication_queue=0; local timer_checks=0; local positive=false; local controller_previous=nil
local sweep=nil; local sweep_saved=nil; local owned=false; local selected=nil; local selected_seq=0; local owned_calls=0
local scratch={0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf}
local minsp=65535; local lowwrite=65535; local highwrite=0; local writes=0; local write_seq=0
local nmi=0; local irq=0; local nmi_depth=0; local nmi_seq=0; local rti_seen=0; local rti_after=0
local dma_starts=0; local nmi_ledger={}; local clockkey=nil; local hkey=nil; local vkey=nil
local irq_checks=0; local io_writes=0; local pending_writes=0; local gate_writes=0; local gfx_writes=0
local inherited_calls=0; local contact_calls=0; local dispatch_calls=0; local gfx_samples=0; local cursor_samples=0
local initialized={}; local initial_pending=nil; local initial_gfx=nil; local initial_queues={}; local initial_xy={}
local files={}; local function out(name,line)
 if not files[name] then files[name]=assert(io.open(c.output..'/'..name,'w'));files[name]:setvbuf('full',65536) end
 files[name]:write(line..'\n')
end
local function flush()for _,f in pairs(files)do f:flush()end end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function norm(a)if a>=0x7e0000 and a<=0x7fffff then return a-0x7e0000 end;if a&0xffff<0x2000 then return a&0x1fff end;return a end
local function actor()return selected and selected.actor or r(0x187e)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function cpu()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function log(s)out('abi.tsv',s)end
local function stage()return (helper+1)//2 end
local function currentR()return base+reg.R_offset-1 end
local function snap(name,existing)
 flush();local data=existing or capture.capture(c.output,name)
 if existing then capture.write(c.output,name,existing)end
 log(string.format('SNAPSHOT\tname=%s\twrites=%d\tupdate=%d\tcall=%d\tstage=%d\treused=%s',name,write_seq,pumps,helper,stage(),existing and 'true'or'false'));flush();return data
end
local function finish_now(tag,existing,at_boundary)
 if phase=='done'then return end;phase='done';local s=at_boundary or cpu();snap(tag:sub(1,4)=='FAIL'and'failure'or'final',existing)
 log(string.format('END\t%s\tpc=%02X:%04X\tsp=%04X\tobserved_minsp=%04X\twrite_min=%04X\twrite_max=%04X\twrites=%d\tnmi=%d\tirq=%d\tpumps=%d\tcalls=%d\treturns=%d\tservices=%d',tag,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],minsp,lowwrite,highwrite,writes,nmi,irq,pumps,calls,returns,services))
 local result=string.format('{"result":%q,"frames":%d,"observed_min_sp":%d,"stack_write_min":%d,"stack_write_max":%d,"stack_writes":%d,"all_writes":%d,"nmi":%d,"irq":%d,"pumps":%d,"calls":%d,"thunk_returns":%d,"services":%d,"helper_calls":%d,"helper_closed":%d}\n',tag,frames,minsp,lowwrite,highwrite,writes,write_seq,nmi,irq,pumps,calls,returns,services,helper,closed)
 capture.finish(c.output,result,function()flush();for _,f in pairs(files)do f:close()end end)
end
-- Failure may originate in a write/event callback. Only a fresh main-CPU exec
-- callback may save state/screenshot and stop. It does no per-instruction state read.
local function finish(tag)
 if phase=='done'or phase=='failure_pending'then return end
 phase='failure_pending';log('FAILURE_PENDING\t'..tag);flush()
 local token;token=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  finish_now(tag)
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function requireok(x,tag)if not x then finish('FAIL_'..tag);return false end return true end
local function sourceok()
 return requireok(reg and rw(0x129c)==reg.source and rw(0x129f)==c.script_end and r(0x129e)==0x22 and r(0x129b)==0 and raw(0x1ff10,2)=='5A20'and rw(0x15e0)&0xfff==0xf9 and r(0x10f9)==0x1d,'SOURCE')
end
local function localsok()
 if not base then return true end
 local ra=currentR()
 for i,w in ipairs(reg.frame_words)do local a=base+2*(i-1)
  if a~=base+2 and a~=ra and a~=ra+2 then
   if not requireok(rw(a)==w,'LOCAL_CLOBBER')then return false end
  elseif a==ra+2 then
   if not requireok(r(a+1)==0xc7 and (r(a)==0x81 or r(a)==1 or r(a)==2 or r(a)==0x41 or r(a)==0x42),'PHASE_CANARY')then return false end
  end
 end
 return requireok(rw(base+2)>=reg.before and rw(base+2)<=reg.last and rw(ra)<=54,'LOCAL_RANGE')
end
local pending={0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832}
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
local function scratch_image()local t={}for _,a in ipairs(scratch)do t[#t+1]=string.format('%02X',r(0x1800+a))end;return table.concat(t)end
local function cpu_fields(z)return string.format('a=%04X\tx=%04X\ty=%04X\tps=%02X\td=%04X\tdbr=%02X\tsp=%04X\temulation=%s',z['cpu.a'],z['cpu.x'],z['cpu.y'],z['cpu.ps'],z['cpu.d'],z['cpu.dbr'],z['cpu.sp'],tostring(z['cpu.emulationMode']))end
local function regs_equal(a,b,tag)
 for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if not requireok(a['cpu.'..k]==b['cpu.'..k],tag..'_'..k)then return false end end;return true
end
local cut='0303030303010100000000000000000000000000000000000000000003030303'
local function geometry(tag)
 local t={}for y=0x48,0x67 do t[#t+1]=string.format('%02X',r(0x6000+128*y+0x67))end
 local actual=table.concat(t)
 local properties={}for _,a in ipairs({0x19d700,0x19d702,0x19d706})do properties[#properties+1]=string.format('%04X',bus(a)|(bus(a+1)<<8))end
 if not requireok(table.concat(properties,',')=='E000,E000,E000','CUT_ROM_PROPERTIES')then return false end
 log(string.format('GEOMETRY_GUARDS\ttag=%s\tcut=%s\thero=%s\tE4=%s\tmask0D=%04X\tproperties=%s',tag,actual,raw(0x100b,2),raw(0x18e4,2),rw(0x180d),table.concat(properties,',')))
 return requireok(actual==cut and raw(0x100b,2)=='754A'and rw(0x18e4)==0x0f00 and rw(0x180d)==0xff,'GEOMETRY_IMMUTABLES')
end
local function hardware(tag)
 if not sourceok()then return false end
 for i=7,12 do
  local awake=reg.mask&(1<<(i-7))~=0;local cur=r(0x1165+i)
  -- The newly published actor has not had its first native held-00 service at entry.
  local wantcur=awake and(initialized[i]and 1 or 0)or 0
  if tag=='SWEEP'and awake and not requireok(initialized[i],'AWAKE_NOT_INITIALIZED')then return false end
  if not requireok(cur==wantcur and r(0x143e+i)==(awake and 8 or 0)and r(0x145d+i)==(awake and 10 or 0x68)and rw(0x147c+2*i)==(awake and 0xff or 0x2a8),'ACTOR_FIELDS_'..tag)then return false end
  local wantq=(awake and '0100'or'01F1')..initial_queues[i]:sub(5)
  if not requireok(raw(0xa400+16*i,16)==wantq and raw(0x1127+2*i,2)==initial_xy[i]and r(0x1400+i)==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'ACTOR_QUEUE_POSITION_'..tag)then return false end
 end
 return true
end
local function capture_caller()
 local nextcall=closed+1;local row=c.registrations[nextcall];local z=cpu()
 if not requireok(row and helper==closed and base==nil and rw(0x129c)==row.source and pumps==row.before,'CALL_SEQUENCE')then return end
 helper=nextcall;reg=row;positive=false;entry=z;entry.live=raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])
 if not requireok(z['cpu.k']*65536+z['cpu.pc']==c.bridge_labels.entry and z['cpu.emulationMode']==false and z['cpu.ps']&0x30==0x20 and z['cpu.d']==0x1200 and z['cpu.dbr']==0,'CALLER_ABI')then return end
 if not hardware('CALLER')then return end
 log(string.format('CALLER\tcall=%d\tstage=%d\tmode=%d\tsource=%04X\tpc=%02X:%04X\t%s\tlive=%s\twrites=%d',helper,stage(),reg.mode,reg.source,z['cpu.k'],z['cpu.pc'],cpu_fields(z),entry.live,write_seq))
 if reg.mode==1 then
  if not requireok(publication4a==stage()and publication47==stage()*5 and publication_stores==stage()*5 and publication_queue==stage()*2,'EXACT_NATIVE_FRAGMENT')then return end
  snap('publication_after_'..stage())
 end
end
local function begin()
 if active then return end
 local s=cpu();if not master(s)then return end;dma_snapshot('ENTRY',255);if not irqstate(s,'ENTRY')then return end
 initial_pending=fields();initial_gfx=raw(0xff00,16);initial_player=raw(0x1883,5)..raw(0xa300,16);initial_inventory=raw(0x101d,124)
 local expected_xy={[7]='794A',[8]='794B',[9]='794C',[10]='714A',[11]='714B',[12]='714C'}
 for i=7,12 do initial_queues[i]=raw(0xa400+16*i,16);initial_xy[i]=raw(0x1127+2*i,2);if not requireok(initial_xy[i]==expected_xy[i],'ORIGINAL_ACTOR_COORDINATES')then return end end
 if not requireok(raw(0x1141,12)=='5B61626765646248614E6049','ORIGINAL_BACKGROUND_COORDINATES')then return end
 if not requireok(r(0x11ad)==0 and r(0x1805)==0 and r(0x1818)==0 and r(0x1880)==0x32 and r(0x1804)&0x80~=0 and rw(0x180c)==0xffff and rw(0x180d)==0xff and rw(0x180e)==0 and rw(0x14ba)==0 and rw(0x14f8)==0 and r(0x1400)==0,'FIELD')then return end
 if not requireok(r(0x187e)==2 and rw(0xff40)==0xb580 and rw(0xff80)==0x02c0 and r(0x181d)==2,'NATURAL_SCHEDULER_EFFECT_PHASE')then return end
 if not geometry('ENTRY')then return end;active=true;capture_caller();if phase~='run'then return end;snap('entry')
end
local cb;cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';begin()
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 -- The guard starts exactly at this first entry. Ignore its already-captured callback.
 if helper==1 and closed==0 and base==nil and rw(0x129c)==reg.source then return end
 capture_caller()
end,emu.callbackType.exec,c.bridge_labels.entry,c.bridge_labels.entry,emu.cpuType.snes,emu.memType.snesMemory)
local observed_labels={locals_ready=true,pump=true,pump_done=true,controller_begin=true,controller_done=true,sweep_before=true,sweep_saved=true,sweep_services_done=true,sweep_restored=true,positive_publication=true,positive_empty=true,locals_done=true,fail=true,busy=true}
for k,a in pairs(c.labels)do if observed_labels[k]then
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local z=cpu();if not irqstate(z,k..'_'..pumps)then return end
  if k=='locals_ready'then
   base=z['cpu.sp']+1
   if not requireok(z['cpu.sp']==entry['cpu.sp']-53 and raw(base,40):lower()==reg.frame_hex:lower(),'FRAME_INIT_AND_SIZE')then return end
   if not localsok()then return end
   log(string.format('LOCALS\tcall=%d\tstage=%d\tbase=%04X\tsp=%04X\tframe=%s\tR_offset=%d\twrites=%d',helper,stage(),base,z['cpu.sp'],raw(base,40),reg.R_offset,write_seq))
  elseif k=='pump'then
   pumps=pumps+1
   if not requireok(pumps<=336 and pumps<=reg.last and z['cpu.ps']&0x30==0x20 and z['cpu.d']==0x1800 and z['cpu.dbr']==1,'PUMP_ABI_BOUND')then return end
   if not localsok()then return end;log(string.format('PUMP\t%d\tcall=%d\tstage=%d\tsource=%04X\tsp=%04X\tminsp=%04X',pumps,helper,stage(),reg.source,z['cpu.sp'],minsp))
  elseif k=='pump_done'then
   if not localsok()or not sourceok()then return end
   log(string.format('PUMP_RETURN\t%d\tcall=%d\tsp=%04X\tminsp=%04X\tnmi=%d',pumps,helper,z['cpu.sp'],minsp,nmi))
  elseif k=='sweep_before'then
   if not localsok()then return end
   sweep={cpu=z,scratch=scratch_image(),live=raw(z['cpu.sp']+1,0x1fff-z['cpu.sp']),writes=write_seq};owned=true
   log(string.format('SWEEP_BEFORE\t%d\tsp=%04X\tcursor=%02X\tscratch=%s\tlocals=%s\tlive=%s\twrites=%d',pumps,z['cpu.sp'],r(0x187e),sweep.scratch,raw(base,40),sweep.live,write_seq));log('SWEEP_CPU_BEFORE\tupdate='..pumps..'\t'..cpu_fields(z))
  elseif k=='sweep_saved'then
   if not requireok(sweep and z['cpu.sp']==sweep.cpu['cpu.sp']-21,'SWEEP_SAVE_SIZE')then return end
   sweep_saved=z['cpu.sp'];log(string.format('SWEEP_SAVED\t%d\tsp=%04X',pumps,z['cpu.sp']))
  elseif k=='sweep_services_done'then
   if not requireok(owned and selected==nil and owned_calls==pumps*6,'SIX_SELECTED_SERVICES')then return end
  elseif k=='sweep_restored'then
   if not requireok(owned and selected==nil,'OWNED_RETURN_PENDING')or not regs_equal(sweep.cpu,z,'SWEEP_REG')then return end
   if not requireok(scratch_image()==sweep.scratch and raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])==sweep.live,'SWEEP_SCRATCH_LIVE')then return end
   if not localsok()or not hardware('SWEEP')then return end;owned=false
   log(string.format('SWEEP_RESTORED\t%d\tsp=%04X\tcursor=%02X\tscratch=%s\tlocals=%s\tlive=%s\tlive_equal=true\twrites=%d',pumps,z['cpu.sp'],r(0x187e),scratch_image(),raw(base,40),raw(z['cpu.sp']+1,0x1fff-z['cpu.sp']),write_seq));log('SWEEP_CPU_AFTER\tupdate='..pumps..'\t'..cpu_fields(z))
   if reg.mode==1 and pumps==reg.before+1 then snap('first_service_'..stage())end
  elseif k=='controller_begin'or k=='controller_done'then
   if not requireok(z['cpu.sp']==base-1 and rw(base+2)==pumps and pumps<=reg.last,'CONTROLLER_STACK_COUNT')then return end
   local ra=currentR();local a=reg.actor
   if k=='controller_begin'then controller_previous={r=rw(ra),p=r(ra+2)}else
    local wr=reg.mode==0 and 0 or math.max(reg.last-1-pumps,0)
    local wp=reg.mode==0 and 0x81 or pumps<reg.last and(c.side=='candidate'and 1 or 0x41)or(c.side=='candidate'and 2 or 0x42)
    if not requireok(rw(ra)==wr and r(ra+2)==wp,'OFFICIAL_TIMER_SEQUENCE')or not hardware('CONTROLLER')then return end;timer_checks=timer_checks+1
   end
   log(string.format('%s\tupdate=%d\tcall=%d\tstage=%d\tsource=%04X\tactor=%02X\tR=%d\tphase=%d\tqueue=%s\tcursor=%02X\txy=%s\tmotion=%s/%s/%s\tR_address=%04X\tlocals=%s',k=='controller_begin'and'TIMER_BEFORE'or'TIMER_AFTER',pumps,helper,stage(),reg.source,a,rw(ra),r(ra+2),raw(0xa400+16*a,3),r(0x1165+a),raw(0x1127+2*a,2),raw(0x1400+a,1),raw(0x14ba+2*a,2),raw(0x14f8+2*a,2),ra,raw(base,40)))
   if k=='controller_done'and reg.mode==1 and pumps==reg.last-1 then snap('exhausted_'..stage())end
  elseif k=='positive_publication'or k=='positive_empty'then
   if not requireok(pumps==reg.last and (k=='positive_publication')==(reg.mode==0),'POSITIVE_PHASE_SOURCE')then return end
   positive=true;log(string.format('POSITIVE_FINAL\tcall=%d\tstage=%d\tupdate=%d\tR=%d\tphase=%d\tsource=%04X',helper,stage(),pumps,rw(currentR()),r(currentR()+2),reg.source))
  elseif k=='fail'or k=='busy'then finish('FAIL_'..k:upper());return
  elseif k=='locals_done'then
   if not localsok()then return end
   if not requireok(positive and pumps==reg.last and calls==pumps*8 and returns==pumps*14 and services==pumps*4 and owned_calls==pumps*6 and selected_seq==pumps*10 and timer_checks==pumps,'COUNTS')then return end
   if not requireok(raw(0x1883,5)..raw(0xa300,16)==initial_player and raw(0x101d,124)==initial_inventory,'PLAYER_INVENTORY_PROTECTION')then return end
   log(string.format('LOCALS_CLOSED\tcall=%d\tstage=%d\tframe=%s\twrites=%d',helper,stage(),raw(base,40),write_seq));base=nil;closed=closed+1
  end
 end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local s=cpu();if not irqstate(s,'RETURN')or not regs_equal(s,entry,'RETURN')then return end
 if not requireok(closed==helper and raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==entry.live,'RETURN_LIVE_FRAME')then return end
 if not requireok(rw(0x129c)==reg.continuation and rw(0x129f)==c.script_end and r(0x129e)==0x22 and r(0x129b)==0 and raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d,'CONTINUATION')then return end
 log(string.format('NORMAL_RETURN\tcall=%d\tstage=%d\tpump=%d\tpc=%02X:%04X\tsp=%04X\tcursor=%02X\tsource=%04X',helper,stage(),pumps,s['cpu.k'],s['cpu.pc'],s['cpu.sp'],r(0x187e),rw(0x129c)))
 log(string.format('RETURN_CPU\tcall=%d\tstage=%d\t%s\tlive=%s\twrites=%d',helper,stage(),cpu_fields(s),raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']),write_seq))
 if reg.mode==0 then snap('publication_before_'..stage());return end
 local final_capture=snap('stage_'..stage());if helper<12 then return end
 if not requireok(pumps==336 and closed==12 and publication4a==6 and publication47==30 and publication_stores==30 and publication_queue==12 and publication_cursor==(c.side=='candidate'and 6 or 0),'EXACT_ALL_SIX')then return end
 if not geometry('FINAL')then return end
 log(string.format('SOURCE_CONDITION_COUNTS\tirq_checks=%d\tall_mirror4200_writes=%d\tpending_writes=%d\t8020_writes=%d\tgfx_header_writes=%d\tinherited21D000_calls=%d\tcontact_calls=%d\tdispatch_calls=%d\tgfx_samples=%d\tcursor_samples=%d\tpending_unchanged=%s\tgfx_unchanged=%s',irq_checks,io_writes,pending_writes,gate_writes,gfx_writes,inherited_calls,contact_calls,dispatch_calls,gfx_samples,cursor_samples,tostring(fields()==initial_pending),tostring(raw(0xff00,16)==initial_gfx)))
 if not requireok(nmi_seq==336 and rti_seen==336 and rti_after==336 and nmi_depth==0 and rw(0x129c)==c.next_unregistered_sentinel,'NMI_AND_FINAL_STOP')then return end
 log(string.format('NMI_LEDGER_COUNTS\tentries=%d\trti=%d\tafter_rti=%d\tdma_starts=%d\tmaster_key=%s',nmi_seq,rti_seen,rti_after,dma_starts,clockkey))
 finish_now(c.side=='candidate'and'ALL_SIX_WAKE_E6_EMPTY_POSITIVE_RETURN'or'EQUAL336_INACTIVE_EXPOSURE_CONTROL_RETURN',final_capture,s)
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
 selected={actor=a,owner=owned,xy=raw(0x1127+2*a,2)};if not localsok()then return end
 log(string.format('SELECTED_ENTRY\t%d\ttick=%d\towner=%s\tactor=%02X\tsp=%04X\txy=%s\tmotion=%s/%s/%s\tcursor=%02X\tqueue=%s',selected_seq,pumps,owned and 'owned' or 'ordinary',a,z['cpu.sp'],raw(0x1127+2*a,2),raw(0x1400+a,1),raw(0x14ba+2*a,2),raw(0x14f8+2*a,2),r(0x1165+a),raw(0xa400+16*a,3)))
end,emu.callbackType.exec,0x01c397,0x01c397,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x008488,0x00898f})do emu.addMemoryCallback(function()if phase=='run'and active then cpu();if a==0x008488 then nmi=nmi+1 else irq=irq+1 end end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
for _,a in ipairs({0x00811b,0x00818a,0x00a0de,0x008797,0x00980c,0x028000})do emu.addMemoryCallback(function()if phase=='run'and active then finish('FAIL_NONLOCAL')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()if phase=='run'then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frames=frames+1;if frames>=340 then finish('FAIL_FRAME_TIMEOUT')end end end,emu.eventType.endFrame)

-- Every CPU-visible mirror of NMITIMEN4200 in banks00..3F and80..BF.
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then
 local address=bank*0x10000+0x4200
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active then return end;io_writes=io_writes+1;local s=cpu();log(string.format('NMITIMEN_WRITE\t%06X\t%02X\tpc=%02X:%04X',a,v,s['cpu.k'],s['cpu.pc']))
  if v&0x30~=0 then finish('FAIL_4200_IRQ_ENABLE')end
 end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesMemory)
end end
log('NMITIMEN_MIRRORS\tcount=128\tbanks=00..3F,80..BF')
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

emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local z=cpu();local t={}for _,a in ipairs({0x1600,0x1620,0x16bd,0x19a0,0x1686})do t[#t+1]=raw(a,1);if not requireok(r(a)==0,'QUIET_008003')then return end end
 log('QUIET_008003\t'..pumps..'\t'..table.concat(t,','));if not requireok(not owned,'SNAPSHOT_ACROSS_008003')then return end
end,emu.callbackType.exec,0x008003,0x008003,emu.cpuType.snes,emu.memType.snesMemory)
for _,addr in ipairs({0x01c3e7,0x01c3fc})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local z=cpu();local act=r(0x18ce);local cmd=r(0x18ca)
  log(string.format('ACTUAL_COMMAND\t%06X\tpump=%d\tactor=%02X\tcommand=%02X\tcursor=%02X\tx=%04X',addr,pumps,act,cmd,r(0x1165+act),z['cpu.x']))
  if addr==0x01c3fc then if not requireok((not owned and act>=13 and act<=18 and cmd==0xf4),'UNCOMPOSED_ACTOR_DISPATCH')then return end end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
-- Geometry source-class boundaries: native F4 only, zero coordinate high bytes,
-- actual native map lookup DB, and the original property-table selector.
for _,addr in ipairs({0x01c81d,0x01caf7,0x019661,0x01980d,0x01a20e,0x01a21e,0x019531})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local z=cpu();local a=actor()
  log(string.format('BACKGROUND_LOOKUP\tpc=%06X\tactor=%02X\td=%04X\tdb=%02X\tmask0D=%04X\thigh=%s/%s/%s/%s\tattemptX=%04X\tattemptY=%04X\tx=%04X\ty=%04X\tcommand=%02X\tE4=%04X\tptr=%04X\tlookupX=%04X\tbase81=%04X\tupdate=%d',addr,a,z['cpu.d'],z['cpu.dbr'],rw(0x180d),raw(0x1891,1),raw(0x1893,1),raw(0x18ab,1),raw(0x18ad,1),rw(0x18aa),rw(0x18ac),z['cpu.x'],z['cpu.y'],r(0x18ca),rw(0x18e4),rw(0x18a0),rw(0x18ae),rw(0x1881),pumps))
  if not requireok(not owned and selected and a>=13 and a<=18 and r(0x18ca)==0xf4 and z['cpu.d']==0x1800 and rw(0x180d)==0xff and r(0x1891)==0 and r(0x1893)==0 and r(0x18ab)==0 and r(0x18ad)==0 and rw(0x18e4)==0x0f00,'NATIVE_F4_LOOKUP_SOURCE')then return end
  if addr==0x01a20e or addr==0x01a21e then
   if not requireok(z['cpu.dbr']==0x7e and rw(0x18ae)<=0x67 and z['cpu.y']>=0x48 and z['cpu.y']<=0x67,'LOOKUP_GEOMETRY_DB')then return end
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 for i=13,18 do
  local x=r(0x1127+2*i);local y=r(0x1128+2*i);local dx=r(0x100b)-x
  log(string.format('BACKGROUND_GEOMETRY\tpump=%d\tactor=%02X\tx=%02X\ty=%02X\tdx=%d\tright=%02X',pumps,i,x,y,dx,r(0x14f9+2*i)))
  if not requireok(x<=0x66 and y>=0x48 and y<=0x67 and dx>=15,'CUT_BACKGROUND_GEOMETRY')then return end
 end
end,emu.callbackType.exec,0x01d836,0x01d836,emu.cpuType.snes,emu.memType.snesMemory)
for _,addr in ipairs({0x01d87c,0x01da41})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local z=cpu();local a=z['cpu.x']//2
  log(string.format('VISIBILITY_BOUNDARY\tpc=%06X\tx=%04X\tactor=%02X\tupdate=%d',addr,z['cpu.x'],a,pumps))
  if a>=13 and a<=18 then finish('FAIL_BACKGROUND_VISIBLE_BOUNDARY')end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
local function in_publication()
 return reg and reg.mode==0 and base==nil and closed==helper and pumps==reg.last
end
for addr,name in pairs({[0x00b2ba]='4A',[0x00af68]='47'})do
 emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  if not requireok(in_publication(),'NATIVE_PUBLICATION_BOUNDARY')then return end
  local ordinal=publication47-(stage()-1)*5
  local expected=reg.continuation+(name=='4A'and 0 or 4+4*ordinal)
  if not requireok(rw(0x129c)==expected,'NATIVE_PUBLICATION_SOURCE_ORDER')then return end
  if name=='4A'then publication4a=publication4a+1 else publication47=publication47+1 end
  log(string.format('NATIVE_PUBLICATION\top=%s\tstage=%d\tactor=%02X\tsource=%04X\tpc=%06X\tpump=%d\tcursor=%02X',name,stage(),reg.actor,rw(0x129c),addr,pumps,r(0x187e)))
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
-- One complete actual writer ledger covers all 128 KiB, including same-value writes.
-- No global instruction-state observer is installed.
local pending_set={}for _,a in ipairs(pending)do pending_set[a]=true end
local quiet_set={}for _,a in ipairs({0x1600,0x1620,0x16bd,0x19a0,0x1686})do quiet_set[a]=true end
local scratch_set={}for _,a in ipairs(scratch)do scratch_set[0x1800+a]=true end
local cut_set={}for y=0x48,0x67 do cut_set[0x6000+128*y+0x67]=true end
local local_writers={[c.labels.update_write+2]='count',[c.labels.R_decrement_write+4]='R',[c.labels.empty_phase_write+4]='phase'}
local definitions={};local queues={};local coords={};local motion={}
for i=7,12 do
 for _,a in ipairs({0x1165+i,0x143e+i,0x145d+i,0x147c+2*i,0x147d+2*i})do definitions[a]=i end
 for a=0xa400+16*i,0xa40f+16*i do queues[a]=i end
 coords[0x1127+2*i]=i;coords[0x1128+2*i]=i
 for _,a in ipairs({0x1400+i,0x14ba+2*i,0x14bb+2*i,0x14f8+2*i,0x14f9+2*i})do motion[a]=i end
end
out('all_writes.tsv','seq\taddress\tbefore\tvalue\tnextpc\ttick\tcall\towner\tactor')
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end
 a=norm(a);local z=cpu();local pc=z['cpu.k']*65536+z['cpu.pc'];local old=r(a);local owner=owned and'owned'or'ordinary';write_seq=write_seq+1
 out('all_writes.tsv',string.format('%d\t%05X\t%02X\t%02X\t%02X:%04X\t%d\t%d\t%s\t%02X',write_seq,a,old,v,z['cpu.k'],z['cpu.pc'],pumps,helper,owner,actor()))
 if a>=0x1e00 and a<=0x1fff and a<=entry['cpu.sp']then
  lowwrite=math.min(lowwrite,a);highwrite=math.max(highwrite,a);writes=writes+1
  out('stack_writes.tsv',string.format('%04X\t%02X\t%02X:%04X\t%04X',a,v,z['cpu.k'],z['cpu.pc'],z['cpu.sp']))
 end
 if z['cpu.sp']<0x1e00 then finish('FAIL_OBSERVATION_RANGE');return end
 if local_writers[pc]then
  local kind=local_writers[pc];local ra=base and currentR()or -100
  if not requireok(base and ((kind=='count'and(a==base+2 or a==base+3))or(kind=='R'and(a==ra or a==ra+1))or(kind=='phase'and a==ra+2)),'PRIVATE_DYNAMIC_WRITE_ROUTING')then return end
  log(string.format('LOCAL_WRITE\tcall=%d\tupdate=%d\tkind=%s\taddress=%04X\tvalue=%02X\tx=%04X\tpc=%06X',helper,pumps,kind,a,v,z['cpu.x'],pc))
 elseif base and a>=base and a<base+40 then finish('FAIL_LOCAL_WRITER');return end
 if (a>=0x1100 and a<=0x1185)or(a>=0x1400 and a<=0x1535)or(a>=0x10f0 and a<=0x10ff)or(a>=0x1ff00 and a<=0x1ff41)then
  out('actor_writes.tsv',string.format('%05X\t%02X\t%02X\t%02X:%04X\tactor=%02X\tx=%04X',a,old,v,z['cpu.k'],z['cpu.pc'],actor(),z['cpu.x']))
 end
 if (a>=0x1800 and a<=0x18ff)or(a>=0x1a00 and a<=0x1c1f)or(a>=0xa470 and a<=0xa4cf)then
  out('native_writes.tsv',string.format('%05X\t%02X\t%02X\t%02X:%04X\ttick=%d\towner=%s\tactor=%02X',a,old,v,z['cpu.k'],z['cpu.pc'],pumps,owner,actor()))
 end
 if pending_set[a]then pending_writes=pending_writes+1;log(string.format('PENDING_WRITE\t%05X\t%02X->%02X\tpc=%02X:%04X',a,old,v,z['cpu.k'],z['cpu.pc']));if old~=v then finish('FAIL_PENDING_CHANGE');return end end
 if a==0x18020 then gate_writes=gate_writes+1;if v~=0 then finish('FAIL_OPTIONAL_8020_CHANGED');return end end
 if quiet_set[a]then log(string.format('QUIET_WRITE\t%05X\t%02X\tpc=%02X:%04X',a,v,z['cpu.k'],z['cpu.pc']));if v~=0 then finish('FAIL_QUIET_GUARD_WRITE');return end end
 if a>=0xff00 and a<=0xff0e and a%2==0 then gfx_writes=gfx_writes+1;if v~=(a==0xff00 and 0x61 or 0)then finish('FAIL_GFX_DESCRIPTOR_CHANGED');return end end
 if (cut_set[a]or a==0x100b or a==0x100c or a==0x18e4 or a==0x18e5)and old~=v then finish('FAIL_TRANSIENT_GEOMETRY_CHANGE');return end
 if ((a>=0x10f0 and a<=0x10ff)or(a>=0x1ff00 and a<=0x1ff41)or(a>=0x101d and a<0x101d+124)or(a>=0x15e0 and a<=0x15e1)or(a>=0x1883 and a<=0x1887)or(a>=0xa300 and a<=0xa30f))and old~=v then finish('FAIL_PROTECTION_WRITE');return end
 if owned and a>=0x1800 and a<=0x18ff then
  log(string.format('OWNED_DP_WRITE\t%04X\t%02X->%02X\tpc=%02X:%04X',a,old,v,z['cpu.k'],z['cpu.pc']));if not scratch_set[a]then finish('FAIL_OWNED_DP_FOOTPRINT');return end
 end
 if coords[a]or motion[a]then if old~=v then finish('FAIL_OWNED_POSITION_MOTION_CHANGED');return end end
 if a>=0x1141 and a<=0x114c and old~=v then
  local i=(a-0x1127)//2
  if not requireok(not owned and selected and selected.actor==i and i>=13 and i<=18 and (pc==0x01cb5b or pc==0x01cb9b or pc==0x01cbe6 or pc==0x01cc22) and r(0x18ca)==0xf4 and math.abs(v-old)==1,'BACKGROUND_NATIVE_UNIT_COORDINATE')then return end
 end
 if definitions[a]then
  local i=definitions[a]
  if pc==0x00af78 then
   local n=publication_stores-(stage()-1)*5+1;local addresses={0x1165+i,0x147c+2*i,0x147d+2*i,0x145d+i,0x143e+i};local vals={0,c.side=='candidate'and 0xff or 0xa8,c.side=='candidate'and 0 or 2,c.side=='candidate'and 10 or 0x68,c.side=='candidate'and 8 or 0}
   if not requireok(in_publication()and i==reg.actor and n>=1 and n<=5 and a==addresses[n]and v==vals[n],'NATIVE47_WRITER_ORDER')then return end
   publication_stores=publication_stores+1;log(string.format('PUBLICATION_STORE\tstage=%d\taddress=%05X\tbefore=%02X\tvalue=%02X\tnextpc=%02X:%04X\tsource=%04X',stage(),a,old,v,z['cpu.k'],z['cpu.pc'],rw(0x129c)))
  elseif a==0x1165+i and pc==0x01c3d3 then
   if not requireok(c.side=='candidate'and reg.mode==1 and i==reg.actor and pumps==reg.before+1 and v==1 and old==0 and owned and selected and selected.actor==i,'NATIVE_CURSOR_INITIALIZATION')then return end
   publication_cursor=publication_cursor+1;initialized[i]=true;log(string.format('CURSOR_INITIALIZATION\tstage=%d\tactor=%02X\tupdate=%d\tpc=%06X',stage(),i,pumps,pc))
  elseif old~=v then finish('FAIL_OWNED_DEFINITION_CHANGED');return end
 end
 if queues[a]then
  local i=queues[a];local q=0xa400+16*i
  if pc==0x00b2e2 or pc==0x00b2ee then
   if not requireok(in_publication()and i==reg.actor and ((a==q and pc==0x00b2e2 and v==1)or(a==q+1 and pc==0x00b2ee and v==(c.side=='candidate'and 0 or 0xf1))),'NATIVE4A_WRITER')then return end
   publication_queue=publication_queue+1
  elseif old~=v then finish('FAIL_OWNED_FULL_QUEUE_CHANGED');return end
 end
 if (a>=0xa400 and a<=0xa5ef)or(a>=0xb580 and a<=0xb5bf)or(a>=0xb780 and a<=0xb7bf)or(a>=0xfe00 and a<=0xfe03)or(a>=0xff00 and a<=0xff8f)or(a>=0x129b and a<=0x12a0)then
  log(string.format('SOURCE_WRITE\t%05X\t%02X->%02X\tpc=%02X:%04X\tpump=%d',a,old,v,z['cpu.k'],z['cpu.pc'],pumps))
 end
 if a>=0x129b and a<=0x12a0 then
  local bridge=pc==c.bridge_labels.return_lookup_found+7
  if not requireok((a==0x129c or a==0x129d)and not base and closed==helper and(bridge or(pc==0x00a3d9 and reg.mode==0)),'CALLER_VM_WRITE')then return end
  if bridge and not requireok(v==((reg.continuation>>(8*(a-0x129c)))&255),'CONTINUATION_BYTE_ROUTE')then return end
 end
 if a>=0xff00 and a<=0xff8f and not(a==0xff01 and pc==0x01f437)and old~=v then finish('FAIL_EFFECT_CONFIG_WRITE');return end
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
-- Every exact source row supplies its own immutable frame; observe actual table
-- index and ROM-tail parameter before any helper push rather than infer routing.
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local z=cpu()
 log(string.format('BRIDGE_ROW\tcall=%d\tstage=%d\tsource=%04X\tx=%04X\tps=%02X\tsp=%04X',helper,stage(),rw(0x129c),z['cpu.x'],z['cpu.ps'],z['cpu.sp']))
 if not requireok(sourceok()and z['cpu.x']==(helper-1)*16 and z['cpu.ps']&0x30==0 and z['cpu.sp']==entry['cpu.sp']-7,'BRIDGE_ROW_ROUTING')then return end
end,emu.callbackType.exec,c.bridge_labels.registered,c.bridge_labels.registered,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end
 local z=cpu()
 log(string.format('HELPER_ENTRY\tcall=%d\tstage=%d\tsource=%04X\tx=%04X\tframe_tail=%04X\tps=%02X\tsp=%04X',helper,stage(),rw(0x129c),z['cpu.x'],reg.frame_tail,z['cpu.ps'],z['cpu.sp']))
 if not requireok(sourceok()and z['cpu.x']==reg.frame_tail and z['cpu.ps']&0x30==0 and z['cpu.sp']==entry['cpu.sp']-10,'HELPER_TEMPLATE_ROUTING')then return end
end,emu.callbackType.exec,c.labels.entry,c.labels.entry,emu.cpuType.snes,emu.memType.snesMemory)
