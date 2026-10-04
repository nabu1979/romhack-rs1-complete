-- One full official SFC0A route; read-only observer, exact native provenance.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local capture=dofile(c.capture_helper)
local phase='restore';local active=false;local frames=0;local pumps=0;local base=nil;local entry=nil;local initial=nil
local selected=nil;local selected_seq=0;local owned=false;local owned_calls=0;local calls=0;local returns=0;local services=0
local sweep=nil;local sweep_saved=nil;local scratch={0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf}
local write_seq=0;local minsp=65535;local nmi=0;local irq=0;local nmi_depth=0;local nmi_seq=0;local rti_seen=0;local rti_after=0
local dma_starts=0;local nmi_ledger={};local clockkey=nil;local hkey=nil;local vkey=nil;local irq_checks=0;local io_writes=0
local inherited_calls=0;local contact_calls=0;local dispatch_calls=0;local gfx_samples=0;local cursor_samples=0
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
local function sourceok()return requireok(rw(0x129c)==0xc363 and rw(0x129f)==0xc379 and r(0x129b)==0 and r(0x129e)==0x22 and raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d and rw(0x15e0)&0xfff==0xf9,'SOURCE')end
local function localsok()
 if not base then return true end
 for i,w in ipairs(c.frame_words)do local a=base+2*(i-1)
  if i~=2 and i~=3 and not requireok(rw(a)==w,'LOCAL_CANARY')then return false end
 end
 return requireok(r(base+5)==0xc7 and rw(base+2)==pumps and r(base+4)<=8,'LOCAL_FIELDS')
end
local expectedxy={[7]=0x4a79,[8]=0x4b79,[9]=0x4c79,[11]=0x4b71,[12]=0x4c71}
local function hardware()
 if not sourceok()then return false end
 for i=7,12 do
  if not requireok(r(0x143e+i)&0xfc==8 and r(0x145d+i)==10 and rw(0x147c+2*i)==0xff and r(0x1400+i)==0,'AWAKE_DEFINITION')then return false end
  if i~=10 and not requireok(rw(0x1127+2*i)==expectedxy[i] and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0 and r(0x1165+i)==1 and raw(0xa400+16*i,16)==initial.queues[i],'OTHER_FIVE_STATIONARY')then return false end
 end
 return requireok(r(0xa4a0)==8 and raw(0xa4a6,3)=='808000','ROUTE_IMMUTABLES')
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
 if not requireok(r(base+4)==8 and calls==pumps*8 and returns==pumps*14 and owned_calls==pumps*6 and selected_seq==pumps*10 and services==pumps*4,'COMPLETE_COUNTS')then return false end
 if not requireok(nmi_seq==pumps and rti_seen==pumps and rti_after==pumps and nmi_depth==0 and irq==0,'COMPLETE_NMI')then return false end
 if not requireok(raw(0x1883,5)..raw(0xa300,16)==initial.player and raw(0x101d,124)==initial.inventory and fields()==initial.pending,'PROTECTED_FINAL')then return false end
 if c.side=='candidate'then
  if not requireok(publications==5 and increments==10 and hide_writes==2 and rw(0x113b)==0x8080 and rw(0x14ce)==0 and rw(0x150c)==0 and r(0x116f)==8 and raw(0xa4a0,9)=='084010401002808000'and oam_writes>=8 and hide_dma>=1,'NATIVE_ROUTE_TERMINAL')then return false end
  for _,a in ipairs({0x1aa0,0x1aa1,0x1aa4,0x1aa5,0x1aa8,0x1aa9,0x1aac,0x1aad})do if not requireok(r(a)==0xf0,'ACTUAL_OAM_HIDE')then return false end end
 else
  if not requireok(publications==0 and increments==0 and hide_writes==0 and rw(0x113b)==0x4a71 and rw(0x14ce)==0 and rw(0x150c)==0 and r(0x116f)==1 and raw(0xa4a0,9)=='080000000000808000'and pumps==c.exposure_cap,'HELD_CONTROL_TERMINAL')then return false end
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
   log(string.format('UPDATE\t%s\ttick=%d\tphase=%d\txy=%s\tmotion=%s/%s\tcursor=%02X\tqueue=%s\tscratch=%s\t%s\twrites=%d',name,pumps,r(base+4),raw(0x113b,2),raw(0x14ce,2),raw(0x150c,2),r(0x116f),raw(0xa4a0,9),scratch_image(),cpu_fields(z),write_seq))
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
 if name:sub(1,8)=='publish_'then emu.addMemoryCallback(function()
  if phase~='run'or not active then return end
  local n=tonumber(name:sub(9));local xy={0x4a71,0x4a73,0x4c73,0x4c75,0x5075};local prev={0,0x40,0x10,0x40,0x10};local cmd={0x42,0x12,0x42,0x14,2}
  if not requireok(c.side=='candidate'and publications==n-1 and rw(0x113b)==xy[n]and rw(0x14ce)==0 and rw(0x150c)==0 and r(0x116f)==n and r(base+4)==n and r(0xa4a0+n)==0 and(n==1 or r(0xa49f+n)==prev[n]),'DRAINED_PUBLICATION')then return end
  publications=publications+1;log(string.format('PUBLICATION\t%d\ttick=%d\txy=%s\tcommand=%02X\tcursor=%02X',n,pumps,raw(0x113b,2),cmd[n],r(0x116f)));snap(n==1 and'route_start'or'corner_'..(n-1))
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
end
emu.addMemoryCallback(function()
 if phase~='run'or not active then return end;local z=cpu()
 if not requireok(route_return and z['cpu.sp']==entry['cpu.sp'] and z['cpu.d']==entry['cpu.d']and z['cpu.dbr']==entry['cpu.dbr']and raw(z['cpu.sp']+1,0x1fff-z['cpu.sp'])==entry.live,'ROUTE_RETURN_STACK')then return end
 log('RETURN_CPU\t'..cpu_fields(z));finish_now(c.side=='candidate'and'ONE_OFFICIAL_ROUTE_NATIVE_HIDE_POSITIVE_RETURN'or'EQUAL_WINDOW_HELD_CONTROL_RETURN')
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
  if addr==0x01c3fc then if not requireok(((not owned and act>=13 and act<=18 and cmd==0xf4)or(c.side=='candidate'and act==10 and(cmd==0x42 or cmd==0x41 or cmd==0x40 or cmd==0x12 or cmd==0x11 or cmd==0x10 or cmd==0x14 or cmd==0x13 or cmd==2))),'UNCOMPOSED_ACTOR_DISPATCH')then return end end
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
local local_writers={[c.labels.update_write+2]='count'}
local publish_writers={}
for k,a in pairs(c.labels)do if k:find('phase_write',1,true)then local_writers[a+2]='phase'end;if k:sub(1,8)=='publish_'then publish_writers[a+4]=tonumber(k:sub(9))end end
local othercoords={};local definitions={};local queues={};local othermotion={}
for i=7,12 do
 for _,a in ipairs({0x1165+i,0x143e+i,0x145d+i,0x147c+2*i,0x147d+2*i})do definitions[a]=i end
 for a=0xa400+16*i,0xa40f+16*i do queues[a]=i end
 if i~=10 then othercoords[0x1127+2*i]=i;othercoords[0x1128+2*i]=i;for _,a in ipairs({0x1400+i,0x14ba+2*i,0x14bb+2*i,0x14f8+2*i,0x14f9+2*i})do othermotion[a]=i end end
end
local oamset={}for _,a in ipairs({0x1aa0,0x1aa1,0x1aa4,0x1aa5,0x1aa8,0x1aa9,0x1aac,0x1aad})do oamset[a]=true end
out('all_writes.tsv','seq\taddress\tbefore\tvalue\tnextpc\ttick\towner\tactor')
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not active then return end;a=norm(a);local z=cpu();local pc=z['cpu.k']*65536+z['cpu.pc'];local old=r(a);write_seq=write_seq+1
 out('all_writes.tsv',string.format('%d\t%05X\t%02X\t%02X\t%02X:%04X\t%d\t%s\t%02X',write_seq,a,old,v,z['cpu.k'],z['cpu.pc'],pumps,owned and'owned'or'ordinary',actor()))
 if base and not requireok(z['cpu.sp']>=base-1-54,'STACK_BOUND_54')then return end
 if base and a>=base and a<base+40 then
  local kind=local_writers[pc];if not requireok((kind=='count'and(a==base+2 or a==base+3))or(kind=='phase'and a==base+4),'LOCAL_WRITER')then return end
 end
 if pending_set[a]and old~=v then finish('FAIL_PENDING_WRITE');return end
 if(quiet_set[a]or a==0x18020)and v~=0 then finish('FAIL_QUIET_OPTIONAL_WRITE');return end
 if a>=0xff00 and a<=0xff0e and a%2==0 and v~=(a==0xff00 and 0x61 or 0)then finish('FAIL_EFFECT_HEADER');return end
 if a>=0xff00 and a<=0xff8f and old~=v and not(a==0xff01 and pc==0x01f437)then finish('FAIL_EFFECT_CONFIG');return end
 if(cut_set[a]or a==0x100b or a==0x100c or a==0x18e4 or a==0x18e5)and old~=v then finish('FAIL_GEOMETRY_WRITE');return end
 if((a>=0x10f0 and a<=0x10ff)or(a>=0x1ff00 and a<=0x1ff41)or(a>=0x101d and a<0x101d+124)or(a>=0x15e0 and a<=0x15e1)or(a>=0x1883 and a<=0x1887)or(a>=0xa300 and a<=0xa30f)or(a>=0x129b and a<=0x12a0))and old~=v then finish('FAIL_PROTECTED_WRITE');return end
 if owned and a>=0x1800 and a<=0x18ff and not scratch_set[a]then finish('FAIL_OWNED_DP_FOOTPRINT');return end
 if(othercoords[a]or othermotion[a])and old~=v then finish('FAIL_OTHER_FIVE_MOTION');return end
 if definitions[a]and old~=v then
  if not requireok(definitions[a]==10 and selected and selected.actor==10 and((a==0x116f and(pc==0x01c3d3 or pc==0x01c4dc or pc==0x01c62a or pc==0x01c455))or(a==0x1448 and(pc>=0x01c425 and pc<0x01c62b))),'NATIVE_DEFINITION_WRITER')then return end
  if a==0x116f then log(string.format('CURSOR_WRITE\ttick=%d\t%02X->%02X\tpc=%06X',pumps,old,v,pc));if pc==0x01c455 and not requireok(old==5 and v==8,'NATIVE02_CURSOR_5_TO_8')then return end end
 end
 if queues[a]and old~=v then
  if not requireok(queues[a]==10,'OTHER_QUEUE_WRITE')then return end
  if publish_writers[pc]then local n=publish_writers[pc];local cmds={0x42,0x12,0x42,0x14,2};if not requireok(a==0xa4a0+n and old==0 and v==cmds[n],'PUBLICATION_WRITER')then return end
  elseif not requireok(selected and selected.actor==10 and((pc==0x01c603 and a>=0xa4a1 and a<=0xa4a4)or(pc==0x01c4b5 and a>=0xa4a1 and a<=0xa4a4))and old-v==1,'NATIVE_QUEUE_DECREMENT')then return end
 end
 if a==0x113b or a==0x113c then
  if not requireok(c.side=='candidate'and selected and selected.actor==10,'COORDINATE_ACTOR')then return end
  if pc==0x01c43d then
   if not requireok(publications==5 and v==0x80 and increments==10 and rw(0x14ce)==0 and rw(0x150c)==0,'NATIVE02_AFTER_ROUTE')then return end
   hide_writes=hide_writes+1;hide_tick=pumps;log(string.format('HIDE_WRITE\ttick=%d\taddress=%04X\t%02X->%02X',pumps,a,old,v))
  elseif old~=v then
   if not requireok(((a==0x113b and pc==0x01c5ef)or(a==0x113c and pc==0x01c4a1))and v-old==1 and hide_writes==0,'NATIVE_UNIT_INCREMENT')then return end
   increments=increments+1;log(string.format('NATIVE_INCREMENT\tn=%d\ttick=%d\taddress=%04X\t%02X->%02X\tpc=%06X',increments,pumps,a,old,v,pc))
  end
 end
 if a>=0x1141 and a<=0x114c and old~=v then
  local i=(a-0x1127)//2
  if not requireok(not owned and selected and selected.actor==i and i>=13 and i<=18 and(pc==0x01cb5b or pc==0x01cb9b or pc==0x01cbe6 or pc==0x01cc22)and r(0x18ca)==0xf4 and math.abs(v-old)==1,'BACKGROUND_NATIVE_COORDINATE')then return end
 end
 if oamset[a]and v==0xf0 then
  if hide_writes==2 then oam_writes=oam_writes+1;log(string.format('OAM_HIDE\ttick=%d\taddress=%04X\tpc=%06X',pumps,a,pc))end
 end
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
-- Observe the native OAM DMA itself, after native02 and renderer-produced F0 bytes.
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then local addr=bank*0x10000+0x420b
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not active or hide_writes~=2 or oam_writes<8 or nmi_depth~=1 then return end
  for ch=0,7 do if v&(1<<ch)~=0 then local a=0x4300+16*ch;local src=bus(a+2)|(bus(a+3)<<8)|(bus(a+4)<<16);local count=bus(a+5)|(bus(a+6)<<8)
   if bus(a+1)==4 and(src==0x001a00 or src==0x7e1a00)and count>=0xb0 then
    local good=true;for o in pairs(oamset)do if r(o)~=0xf0 then good=false end end
    if good then hide_dma=hide_dma+1;log(string.format('HIDE_NMI_DMA\ttick=%d\tchannel=%d\tsource=%06X\tbytes=%d',pumps,ch,src,count))end
   end
  end end
 end,emu.callbackType.write,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end end
