-- Six official staggered departures; read-only observer and full native write provenance.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local capture=dofile(c.capture_helper)
local phase='restore';local active=false;local frames=0;local pumps=0;local base=nil;local entry=nil;local initial=nil
local selected=nil;local selected_seq=0;local owned=false;local owned_calls=0;local calls=0;local returns=0;local services=0
local sweep=nil;local sweep_saved=nil;local scratch={0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf}
local write_seq=0;local minsp=65535;local nmi=0;local irq=0;local nmi_depth=0;local nmi_seq=0;local rti_seen=0;local rti_after=0
local dma_starts=0;local nmi_ledger={};local clockkey=nil;local hkey=nil;local vkey=nil;local irq_checks=0;local io_writes=0
local inherited_calls=0;local contact_calls=0;local dispatch_calls=0;local gfx_samples=0;local cursor_samples=0
local byactor={} for a=7,12 do byactor[a]={pub=0,steps=0,hide=0,oam=0,dma=0,oam_seen={}} end
local publications=0;local increments=0;local hide_writes=0;local hide_tick=nil;local oam_writes=0;local hide_dma=0;local route_return=false
local files={};local function out(name,line)if not files[name]then files[name]=assert(io.open(c.output..'/'..name,'w'));files[name]:setvbuf('full',65536)end;files[name]:write(line..'\n')end
local function flush()for _,f in pairs(files)do f:flush()end end
local function log(x)out('abi.tsv',x)end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function actor()return selected and selected.actor or r(0x187e)end
local function cpu()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function norm(a)if a>=0x7e0000 and a<=0x7fffff then return a-0x7e0000 end;if a&0xffff<0x2000 then return a&0x1fff end;return a end
local function snap(name)flush();local d=capture.capture(c.output,name);log(string.format('SNAPSHOT\t%s\ttick=%d\twrites=%d',name,pumps,write_seq));flush();return d end
local function finish_now(tag)
 active=false
 if phase=='done'then return end;phase='done';local z=cpu();snap(tag:sub(1,4)=='FAIL'and'failure'or'final')
 log(string.format('END\t%s\ttick=%d\tpc=%02X:%04X\tsp=%04X\tminsp=%04X',tag,pumps,z['cpu.k'],z['cpu.pc'],z['cpu.sp'],minsp))
 capture.finish(c.output,string.format('{"result":%q,"pumps":%d,"frames":%d,"writes":%d,"publications":%d,"increments":%d,"hide_writes":%d,"oam_f0_writes":%d,"hide_dma":%d,"nmi":%d,"rti":%d,"after_rti":%d,"irq":%d,"min_sp":%d,"calls":%d,"returns":%d,"owned_calls":%d}\n',tag,pumps,frames,write_seq,publications,increments,hide_writes,oam_writes,hide_dma,nmi_seq,rti_seen,rti_after,irq,minsp,calls,returns,owned_calls),function()flush();for _,f in pairs(files)do f:close()end end)
end
local function finish(tag)
 if phase=='done'or phase=='failure_pending'then return end;phase='failure_pending';log('FAILURE_PENDING\t'..tag);flush()
 local token;token=emu.addMemoryCallback(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);finish_now(tag)end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end
local function requireok(v,msg)if not v then finish('FAIL_'..msg);return false end;return true end
local pending={0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832}
local function fields()local t={}for _,a in ipairs(pending)do t[#t+1]=string.format('%04X:%02X',a,r(a))end;return table.concat(t,',')end
local function scratch_image()local t={}for _,a in ipairs(scratch)do t[#t+1]=string.format('%02X',r(0x1800+a))end;return table.concat(t)end
local function regs_equal(a,b,tag)for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do if not requireok(a['cpu.'..k]==b['cpu.'..k],tag..k)then return false end end;return true end
local function cpu_fields(z)return string.format('a=%04X\tx=%04X\ty=%04X\tps=%02X\td=%04X\tdbr=%02X\tsp=%04X',z['cpu.a'],z['cpu.x'],z['cpu.y'],z['cpu.ps'],z['cpu.d'],z['cpu.dbr'],z['cpu.sp'])end
local function sourceok()return requireok(rw(0x129c)==c.sentinel and rw(0x129f)==c.script_end and r(0x129b)==0 and r(0x129e)==0x22 and raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d and rw(0x15e0)&0xfff==0xf9,'SOURCE')end
local function localsok()
 if not base then return true end
 if not requireok(rw(base)==0x5aa5 and rw(base+2)==pumps and raw(base+28,12)=='963CC3695AA5699642BD18E7','LOCAL_HEADER_TAIL')then return false end
 for a=7,12 do local off=base+4+4*(a-7)
  if not requireok(r(off+3)==0xc7 and rw(off)<=36*c.prefix_counts[a]and r(off+2)<=c.counts[a],'LOCAL_RECORD')then return false end
 end
 return true
end
local function hardware()
 if not sourceok()then return false end
 for a=7,12 do local n=c.counts[a];local q=0xa400+16*a
  if not requireok(r(0x143e+a)&0xfc==8 and r(0x145d+a)==10 and rw(0x147c+2*a)==0xff and true,'AWAKE_DEFINITION')then return false end
  if not requireok(r(q)==n and raw(q+n-2,3)=='808000','ROUTE_IMMUTABLES')then return false end
  if c.side=='control' and not requireok(rw(0x1127+2*a)==c.routes[a][1][1] and rw(0x14ba+2*a)==0 and rw(0x14f8+2*a)==0 and r(0x1165+a)<=1 and raw(q,n+1)==initial.queues[a]:sub(1,2*(n+1)),'HELD_CONTROL_HARDWARE')then return false end
 end
 return true
end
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
local cut='0303030303010100000000000000000000000000000000000000000003030303'
local function geometry(tag)
 local t={}for y=0x48,0x67 do t[#t+1]=string.format('%02X',r(0x6000+128*y+0x67))end
 local actual=table.concat(t)
 local properties={}for _,a in ipairs({0x19d700,0x19d702,0x19d706})do properties[#properties+1]=string.format('%04X',bus(a)|(bus(a+1)<<8))end
 if not requireok(table.concat(properties,',')=='E000,E000,E000','CUT_ROM_PROPERTIES')then return false end
 log(string.format('GEOMETRY_GUARDS\ttag=%s\tcut=%s\thero=%s\tE4=%s\tmask0D=%04X\tproperties=%s',tag,actual,raw(0x100b,2),raw(0x18e4,2),rw(0x180d),table.concat(properties,',')))
 return requireok(actual==cut and raw(0x100b,2)=='754A'and rw(0x18e4)==0x0f00 and rw(0x180d)==0xff,'GEOMETRY_IMMUTABLES')
end
local function terminal()
 if not hardware()or not localsok()or not geometry('FINAL')then return false end
 if not requireok(calls==pumps*8 and returns==pumps*14 and owned_calls==pumps*6 and selected_seq==pumps*10 and services==pumps*4,'COMPLETE_COUNTS')then return false end
 if not requireok(nmi_seq==pumps and rti_seen==pumps and rti_after==pumps and nmi_depth==0 and irq==0,'COMPLETE_NMI')then return false end
 if not requireok(raw(0x1883,5)..raw(0xa300,16)==initial.player and raw(0x101d,124)==initial.inventory and fields()==initial.pending,'PROTECTED_FINAL')then return false end
 for a=7,12 do local n=c.counts[a];local rec=byactor[a]
  if not requireok(r(base+6+4*(a-7))==n and rw(base+4+4*(a-7))==0,'ALL_SIX_POSITIVE')then return false end
  if c.side=='candidate'then
   if not requireok(rec.pub==#c.routes[a] and rec.steps==10 and rec.hide==2 and rec.oam>=8 and rec.dma>=1 and r(0x1400+a)==0 and rw(0x1127+2*a)==0x8080 and rw(0x14ba+2*a)==0 and rw(0x14f8+2*a)==0 and r(0x1165+a)==n,'NATIVE_ACTOR_TERMINAL_'..a)then return false end
   for _,j in ipairs({0,1,4,5,8,9,12,13})do if not requireok(r(0x1a00+16*a+j)==0xf0,'ACTUAL_OAM_HIDE')then return false end end
  else
   if not requireok(rec.pub==0 and rec.steps==0 and rec.hide==0 and r(0x1165+a)==1 and pumps==c.exposure_cap,'HELD_CONTROL_TERMINAL')then return false end
  end
  log(string.format('ACTOR_TERMINAL\tactor=%02X\tpub=%d\tsteps=%d\thide=%d\toam=%d\tdma=%d',a,rec.pub,rec.steps,rec.hide,rec.oam,rec.dma))
 end
 return true
end
local token;token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();phase='run';entry=cpu()
 if not requireok(entry['cpu.k']*65536+entry['cpu.pc']==c.gateway_labels.route_entry and entry['cpu.sp']==0x1f06 and entry['cpu.d']==0x1200 and entry['cpu.dbr']==0 and entry['cpu.ps']&0x30==0x20,'OWN_ROUTE_ENTRY')then return end
 entry.live=raw(entry['cpu.sp']+1,0x1fff-entry['cpu.sp']);initial={player=raw(0x1883,5)..raw(0xa300,16),inventory=raw(0x101d,124),pending=fields(),queues={}}
 for i=7,12 do initial.queues[i]=raw(0xa400+16*i,16)end
 active=true;if c.mode=='terminal'then finish_now('OBSERVER_TERMINAL_ZERO_STEPS_SINGLE_CAPTURE');return end;if not hardware()or not geometry('ENTRY')or not irqstate(entry,'ENTRY')then return end;snap('entry');log('ENTRY_CPU\t'..cpu_fields(entry))
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
for name,addr in pairs(c.labels)do
 local observe={locals_ready=true,pump=true,controller_begin=true,controller_done=true,sweep_before=true,sweep_saved=true,sweep_services_done=true,sweep_restored=true,positive=true,locals_done=true,fail=true}
 if observe[name]then emu.addMemoryCallback(function()
  if phase~='run'or not active then return end;local z=cpu();if not irqstate(z,name..'_'..pumps)then return end
  if name=='locals_ready'then
   base=z['cpu.sp']+1
   if not requireok(z['cpu.sp']==entry['cpu.sp']-46,'FRAME_SIZE')then return end
  elseif name=='pump'then pumps=pumps+1;if not requireok(pumps<=c.exposure_cap and z['cpu.ps']&0x30==0x20 and z['cpu.d']==0x1800 and z['cpu.dbr']==1,'PUMP_ABI_CAP')then return end
  elseif name=='sweep_before'then sweep={cpu=z,scratch=scratch_image(),live=raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])};owned=true
  elseif name=='sweep_saved'then sweep_saved=z['cpu.sp'];if not requireok(sweep_saved==sweep.cpu['cpu.sp']-21,'SCRATCH_SAVE')then return end
  elseif name=='sweep_services_done'then if not requireok(selected==nil and owned_calls==pumps*6,'SIX_SERVICES')then return end
  elseif name=='sweep_restored'then
   if not regs_equal(sweep.cpu,z,'SWEEP_')or not requireok(scratch_image()==sweep.scratch and raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])==sweep.live,'SWEEP_RESTORE')then return end;owned=false
  elseif name=='positive'then if not terminal()then return end
  elseif name=='locals_done'then if not terminal()then return end;route_return=true;base=nil
  elseif name=='fail'then finish('FAIL_EMITTED_CONTROLLER');return end
  if name~='locals_done'and name~='sweep_saved'and name~='sweep_services_done'and not localsok()then return end
  if name=='controller_begin'or name=='controller_done'or name=='sweep_before'or name=='sweep_restored'then
   if not hardware()then return end
   local actors={}for a=7,12 do actors[#actors+1]=string.format('%02X:%s:%s:%s:%s:%02X:%s',a,raw(base+4+4*(a-7),4),raw(0x1127+2*a,2),raw(0x14ba+2*a,2),raw(0x14f8+2*a,2),r(0x1165+a),raw(0xa400+16*a,c.counts[a]+1))end
   log(string.format('UPDATE\t%s\ttick=%d\tactors=%s\tscratch=%s\t%s\twrites=%d',name,pumps,table.concat(actors,','),scratch_image(),cpu_fields(z),write_seq))
   if name=='sweep_restored'and pumps==182 then snap('middle_formation')end
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
 if name:sub(1,8)=='publish_'then emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local p=c.publication_by_label[name];local a=p.actor;local rec=byactor[a];local j=p.slot
  if not requireok(c.side=='candidate'and rec.pub==j-1 and rw(0x1127+2*a)==p.xy and rw(0x14ba+2*a)==0 and rw(0x14f8+2*a)==0 and r(0x1400+a)==0 and r(0x1165+a)==j and r(base+6+4*(a-7))==j and r(0xa400+16*a+j)==0 and(j==1 or r(0xa400+16*a+j-1)==p.previous),'DRAINED_PUBLICATION')then return end
  rec.pub=rec.pub+1;publications=publications+1;log(string.format('PUBLICATION\tactor=%02X\tslot=%d\ttick=%d\txy=%s\tcommand=%02X\tcursor=%02X',a,j,pumps,raw(0x1127+2*a,2),p.command,r(0x1165+a)))
  snap(string.format('actor_%02X_boundary_%d',a,j))
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local z=cpu()
 if not requireok(route_return and z['cpu.sp']==entry['cpu.sp'] and z['cpu.d']==entry['cpu.d']and z['cpu.dbr']==entry['cpu.dbr']and raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])==entry.live,'ROUTE_RETURN_STACK')then return end
 log('RETURN_CPU\t'..cpu_fields(z));finish_now(c.side=='candidate'and'SIX_OFFICIAL_ROUTES_NATIVE_HIDE_POSITIVE_RETURN'or'EQUAL_WINDOW_HELD_CONTROL_RETURN')
end,emu.callbackType.exec,c.gateway_labels.route_return,c.gateway_labels.route_return,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x01815d,0x01ef27,0x01d836,0x01d2dc,0x01c38d})do emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local z=cpu();calls=calls+1;if not requireok(z['cpu.ps']&0x30==0x20 and z['cpu.d']==0x1800 and z['cpu.dbr']==1,'CALLEE_ABI')then return end;if a==0x01c38d then services=services+1 end
end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;cpu();returns=returns+1;selected=nil
end,emu.callbackType.exec,0x018015,0x018015,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local z=cpu();local a=z['cpu.a']&255;selected_seq=selected_seq+1
 if not requireok(selected==nil and z['cpu.d']==0x1800 and z['cpu.dbr']==1 and rw(0x180d)==0xff,'SELECTED_ABI')then return end
 if owned then owned_calls=owned_calls+1;if not requireok(a==7+(owned_calls-1)%6 and z['cpu.sp']==sweep_saved-5,'SELECTED_ORDER_STACK')then return end end
 selected={actor=a};log(string.format('SELECTED\ttick=%d\tactor=%02X\towned=%s\tsp=%04X',pumps,a,tostring(owned),z['cpu.sp']))
end,emu.callbackType.exec,0x01c397,0x01c397,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x00811b,0x00818a,0x00a0de,0x008797,0x00980c,0x028000,0x00898f})do emu.addMemoryCallback(function()if phase=='run'and active then if a==0x00898f then irq=irq+1 end;finish('FAIL_NONLOCAL_OR_IRQ')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()if phase=='run'then emu.setInput({},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frames=frames+1;if frames>c.exposure_cap+2 then finish('FAIL_FRAME_CAP')end end end,emu.eventType.endFrame)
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
  if addr==0x01c3fc then if not requireok(((not owned and act>=13 and act<=18 and cmd==0xf4)or(c.side=='candidate'and act>=7 and act<=12 and(cmd==2 or(cmd>=0x10 and cmd<=0x16)or(cmd>=0x30 and cmd<=0x34)or(cmd>=0x40 and cmd<=0x44)))),'UNCOMPOSED_ACTOR_DISPATCH')then return end end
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
-- Full 128 KiB write ledger; exact before/after values, owner, selected actor, native PC.
local pending_set={}for _,a in ipairs(pending)do pending_set[a]=true end
local scratch_set={}for _,a in ipairs(scratch)do scratch_set[0x1800+a]=true end
local quiet_set={}for _,a in ipairs({0x1600,0x1620,0x16bd,0x19a0,0x1686})do quiet_set[a]=true end
local cut_set={}for y=0x48,0x67 do cut_set[0x6000+128*y+0x67]=true end
local local_writers={[c.labels.update_write+2]={offset=2,bytes=2,kind='count'}}
local publish_writers={}
for _,v in ipairs(c.local_writers)do local_writers[c.labels[v.label]+2]=v end
for _,v in ipairs(c.publications)do publish_writers[c.labels[v.label]+4]=v end
local definitions={};local queues={};local coords={};local oamset={}
for a=7,12 do
 for _,x in ipairs({0x1165+a,0x143e+a,0x145d+a,0x147c+2*a,0x147d+2*a})do definitions[x]=a end
 for x=0xa400+16*a,0xa40f+16*a do queues[x]=a end
 coords[0x1127+2*a]=a;coords[0x1128+2*a]=a
 for _,j in ipairs({0,1,4,5,8,9,12,13})do oamset[0x1a00+16*a+j]=a end
end
out('all_writes.tsv','seq\taddress\tbefore\tvalue\tnextpc\ttick\towner\tactor')
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end;a=norm(a);local z=cpu();local pc=z['cpu.k']*65536+z['cpu.pc'];local old=r(a);write_seq=write_seq+1
 out('all_writes.tsv',string.format('%d\t%05X\t%02X\t%02X\t%02X:%04X\t%d\t%s\t%02X',write_seq,a,old,v,z['cpu.k'],z['cpu.pc'],pumps,owned and'owned'or'ordinary',actor()))
 if base and not requireok(z['cpu.sp']>=base-1-54,'STACK_BOUND_54')then return end
 if base and a>=base and a<base+40 then
  local spec=local_writers[pc];if not requireok(spec and a>=base+spec.offset and a<base+spec.offset+spec.bytes,'LOCAL_WRITER')then return end
 end
 if pending_set[a]and old~=v then finish('FAIL_PENDING_WRITE');return end
 if(quiet_set[a]or a==0x18020)and v~=0 then finish('FAIL_QUIET_OPTIONAL_WRITE');return end
 if a>=0xff00 and a<=0xff0e and a%2==0 and v~=(a==0xff00 and 0x61 or 0)then finish('FAIL_EFFECT_HEADER');return end
 if a>=0xff00 and a<=0xff8f and old~=v and not(a==0xff01 and pc==0x01f437)then finish('FAIL_EFFECT_CONFIG');return end
 if(cut_set[a]or a==0x100b or a==0x100c or a==0x18e4 or a==0x18e5)and old~=v then finish('FAIL_GEOMETRY_WRITE');return end
 if((a>=0x10f0 and a<=0x10ff)or(a>=0x1ff00 and a<=0x1ff41)or(a>=0x101d and a<0x101d+124)or(a>=0x15e0 and a<=0x15e1)or(a>=0x1883 and a<=0x1887)or(a>=0xa300 and a<=0xa30f)or(a>=0x129b and a<=0x12a0))and old~=v then finish('FAIL_PROTECTED_WRITE');return end
 if owned and a>=0x1800 and a<=0x18ff and not scratch_set[a]then finish('FAIL_OWNED_DP_FOOTPRINT');return end
 if definitions[a]and old~=v then
  local act=definitions[a]
  if not requireok(selected and selected.actor==act and((a==0x1165+act and(pc==0x01c3d3 or pc==0x01c4dc or pc==0x01c62a or pc==0x01c5bc or pc==0x01c455))or(a==0x143e+act and(pc>=0x01c425 and pc<0x01c62b))),'NATIVE_DEFINITION_WRITER')then return end
  if a==0x1165+act then log(string.format('CURSOR_WRITE\tactor=%02X\ttick=%d\t%02X->%02X\tpc=%06X',act,pumps,old,v,pc));if pc==0x01c455 and not requireok(old==c.counts[act]-3 and v==c.counts[act],'NATIVE02_CURSOR')then return end end
 end
 if queues[a]and old~=v then local act=queues[a];local q=0xa400+16*act
  if publish_writers[pc]then local p=publish_writers[pc];if not requireok(p.actor==act and a==q+p.slot and old==0 and v==p.command,'PUBLICATION_WRITER')then return end
  elseif not requireok(selected and selected.actor==act and(pc==0x01c603 or pc==0x01c4b5 or pc==0x01c591)and a>=q+1 and a<=q+c.counts[act]-4 and old-v==1,'NATIVE_QUEUE_DECREMENT')then return end
 end
 if coords[a]then local act=coords[a];local rec=byactor[act]
  if not requireok(c.side=='candidate'and selected and selected.actor==act,'COORDINATE_ACTOR')then return end
  if pc==0x01c43d then
   if not requireok(rec.pub==#c.routes[act] and v==0x80 and rec.steps==10 and rw(0x14ba+2*act)==0 and rw(0x14f8+2*act)==0,'NATIVE02_AFTER_ROUTE')then return end
   rec.hide=rec.hide+1;hide_writes=hide_writes+1;hide_tick=pumps;log(string.format('HIDE_WRITE\tactor=%02X\ttick=%d\taddress=%04X\t%02X->%02X',act,pumps,a,old,v))
  elseif old~=v then
   if not requireok(((a==0x1127+2*act and(pc==0x01c5ef and v-old==1 or pc==0x01c57d and v-old==-1))or(a==0x1128+2*act and pc==0x01c4a1 and v-old==1))and rec.hide==0,'NATIVE_UNIT_STEP')then return end
   rec.steps=rec.steps+1;increments=increments+1;log(string.format('NATIVE_INCREMENT\tactor=%02X\tn=%d\ttick=%d\taddress=%04X\t%02X->%02X\tpc=%06X',act,rec.steps,pumps,a,old,v,pc))
  end
 end
 if a>=0x1141 and a<=0x114c and old~=v then
  local i=(a-0x1127)//2
  if not requireok(not owned and selected and selected.actor==i and i>=13 and i<=18 and(pc==0x01cb5b or pc==0x01cb9b or pc==0x01cbe6 or pc==0x01cc22)and r(0x18ca)==0xf4 and math.abs(v-old)==1,'BACKGROUND_NATIVE_COORDINATE')then return end
 end
 if oamset[a]and v==0xf0 then local act=oamset[a];local rec=byactor[act]
  if rec.hide==2 then rec.oam=rec.oam+1;rec.oam_seen[a]=true;oam_writes=oam_writes+1;log(string.format('OAM_HIDE\tactor=%02X\ttick=%d\taddress=%04X\tpc=%06X',act,pumps,a,pc))end
 end
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
-- Actual native OAM DMA after each actor's native hide and renderer output.
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then local addr=bank*0x10000+0x420b
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active or nmi_depth~=1 then return end
  for ch=0,7 do if v&(1<<ch)~=0 then local a=0x4300+16*ch;local src=bus(a+2)|(bus(a+3)<<8)|(bus(a+4)<<16);local count=bus(a+5)|(bus(a+6)<<8)
   if bus(a+1)==4 and(src==0x001a00 or src==0x7e1a00)and count>=0xd0 then
    for act=7,12 do local rec=byactor[act]
     if rec.hide==2 and rec.oam>=8 then local good=true
      for _,j in ipairs({0,1,4,5,8,9,12,13})do local o=0x1a00+16*act+j;if r(o)~=0xf0 or not rec.oam_seen[o]then good=false end end
      if good then rec.dma=rec.dma+1;hide_dma=hide_dma+1;log(string.format('HIDE_NMI_DMA\tactor=%02X\ttick=%d\tchannel=%d\tsource=%06X\tbytes=%d',act,pumps,ch,src,count))end
     end
    end
   end
  end end
 end,emu.callbackType.write,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end end
