-- Genuine native contact -> private drain -> one exec-only continuation capture.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local shared=dofile(c.capture_helper)
local phase='restore';local frame=0;local phaseFrame=0;local depth=0;local stopping=false
local baseline=nil;local contact=nil;local M=nil;local entered=false;local acquired=false;local aborted=false
local pumps=0;local renders=0;local cursorWrites=0;local restores=0;local motionWrites=0
local nmi=0;local rti=0;local nmiDepth=0;local minsp=65535;local minwrite=65535
local rtiAfter=0;local nmiLedger={};local pendingRti=nil;local completeRti=nil;local dmaStarts=0
local renderBefore=nil;local renderWrites=nil;local rendering=false;local neutralReason=nil;local npcReturned=false
local trace=assert(io.open(c.output..'/trace.jsonl','w'))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local x={}for i=0,n-1 do x[#x+1]=string.char(r(a+i))end;return table.concat(x)end
local function hex(s)return(s:gsub('.',function(v)return string.format('%02X',v:byte())end))end
local function cpu()local s=emu.getState();minsp=math.min(minsp,s['cpu.sp']);return s end
local function json(v)
 local t=type(v);if t=='nil'then return'null'elseif t=='string'then return string.format('%q',v)elseif t=='boolean'or t=='number'then return tostring(v)end
 local x={}for k,a in pairs(v)do x[#x+1]=string.format('%q',tostring(k))..':'..json(a)end;table.sort(x);return'{'..table.concat(x,',')..'}'
end
local function snapshot()
 local s=cpu();local v={};for _,k in ipairs({'k','pc','sp','a','x','y','ps','d','dbr','emulationMode'})do v[k]=s['cpu.'..k]end
 return {frame=frame,phase=phase,cpu=v,slot=hex(raw(0x129b,6)),scope=hex(raw(0x1ff10,2)),pending=hex(raw(0x180a,2)..raw(0x18f6,2)),B8B9=r(0x10f9),map=rw(0x15e0),hero=rw(0x100b),boat=rw(0x112b)}
end
local function mark(tag,extra)local t=snapshot();t.tag=tag;t.extra=extra;trace:write(json(t)..'\n');trace:flush()end
local function output(name,data)local f=assert(io.open(c.output..'/'..name,'wb'));f:write(data);f:close()end
local finish
local function add(fn,kind,a,z,mem)
 return emu.addMemoryCallback(function(...)
  if stopping then return end
  local ex=kind==emu.callbackType.exec;if ex then depth=depth+1 end
  local ok,why=pcall(fn,...);if not ok then finish('FAIL_OBSERVER',tostring(why))end
  if ex then depth=depth-1 end
 end,kind,a,z,emu.cpuType.snes,mem or emu.memType.snesMemory)
end
local function need(v,why)if not v then error(why,0)end end
local function cb(a,fn)add(function()if phase~='restore'and phase~='done'then if completeRti then completeRti(cpu())end;fn()end end,emu.callbackType.exec,a,a)end
finish=function(tag,why)
 if stopping then return end;stopping=true;local ended=phase;phase='stopping'
 local function terminal()
  need(depth>0,'capture only inside SNES exec');mark(tag,why)
  local s=cpu();local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);local x={}for _,k in ipairs(keys)do x[#x+1]=k..'\t'..tostring(s[k])..'\n'end;output('final.state.tsv',table.concat(x))
  local actor={}for i=6,28 do actor[tostring(i)]={cursor=r(0x1165+i),status=r(0x1400+i),xy=rw(0x1127+2*i),vertical=rw(0x14ba+2*i),horizontal=rw(0x14f8+2*i)}end
  local result={result=tag,detail=why,terminal_phase=ended,frames=frame,budget=M,pumps=pumps,renders=renders,cursor_writes=cursorWrites,cursor_restores=restores,native_motion_writes=motionWrites,nmi=nmi,rti=rti,actual_post_rti=rtiAfter,nmi_ledger=nmiLedger,nmi_dma_starts=dmaStarts,min_observed_sp=minsp,lowest_stack_write=minwrite,scope=rw(0x1ff10),slot=hex(raw(0x129b,6)),helper_return_a=s['cpu.a']&255,actors=actor,ROM_sha256=c.rom_sha256,input_state_sha256=c.state_sha256,input_ram_sha256=c.ram_sha256,state_loads=1,setup_game_writes=0,body_executed=false,continuation_ready=tag=='PASS_DRAIN_HELPER_RETURN_SCOPE_UNSET'}
  shared.capture(c.output,'final')
  shared.finish(c.output,json(result)..'\n',function()trace:close()end);phase='done'
 end
 if depth>0 then terminal()else
  local token;token=emu.addMemoryCallback(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);depth=depth+1;terminal();depth=depth-1 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end
end
local function motion(i)return{r(0x14ba+2*i),r(0x14bb+2*i),r(0x14f8+2*i),r(0x14f9+2*i)}end
local function sum(t)return t[1]+t[2]+t[3]+t[4]end
local function actorFixed(i)return raw(0x1127+2*i,2)..raw(0x1400+i,1)..raw(0x143e+i,1)..raw(0x145d+i,1)..raw(0x147c+2*i,2)..raw(0xa400+16*i,16)end
local function protected()
 return raw(0x100b,2)..raw(0x10fb,2)..raw(0x11a0,1)..raw(0x1015,4)..raw(0x1099,4)..raw(0x11b2,2)..raw(0x101d,124)..raw(0x10bc,49)..raw(0x10f2,1)..raw(0x10f5,1)..raw(0x10f9,1)..raw(0x1125,2)..raw(0x119d,1)..raw(0x45,30)..raw(0x1ff00,16)..raw(0x1ff20,34)..raw(0x15e0,2)
end
local function guards()
 local s=cpu();need(type(s['cpu.emulationMode'])=='boolean'and s['cpu.emulationMode']==false and s['cpu.ps']&0x18==0,'native X16/decimal-clear')
 for _,k in ipairs({'internalRegisters.enableHorizontalIrq','internalRegisters.enableVerticalIrq'})do need(type(s[k])=='boolean'and s[k]==false,'explicit disabled IRQ state '..k)end
 need(type(s['cpu.irqSource'])=='number'and s['cpu.irqSource']==0,'IRQ excluded from bounded call proof')
 for _,a in ipairs({0x1600,0x1620,0x16bd,0x19a0,0x1686,0x18020})do need(r(a)==0,'quiet byte '..string.format('%X',a))end
 need(r(0x1980)==8 and r(0x1880)&0x80==0 and rw(0x180d)==255 and rw(0x180e)==0,'native field/NMI/DP constants')
 need(rw(0x1805)==0 and rw(0x180a)==4 and rw(0x18f6)==0x41,'native pending request remains valid')
 need(protected()==baseline.protected and raw(0x129b,6)==baseline.slot and rw(0x1ff10)==0,'scope/slot/player/boat/progression/inventory protected')
 for i=0,30 do
  need(actorFixed(i)==baseline.fixed[i],'actor fixed fields '..i)
  if i<6 or i>28 then need(r(0x1165+i)==baseline.cursor[i]and sum(motion(i))==0,'vehicle/reserved actor preserved '..i)
  else need(r(0x1165+i)&0xbf==baseline.cursor[i]&0xbf,'cursor lower bits '..i)end
 end
end
cb(0x01c0d6,function()if entered then error('unexpected repeated NPC call',0)end end)
cb(0x21e473,function()
 need(not baseline,'one resolver entry');local s=cpu();need(s['cpu.sp']==0x1f02 and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and s['cpu.ps']&0x30==0x20,'actual resolver ABI')
 baseline={protected=protected(),slot=raw(0x129b,6),live=raw(0x1f03,0x1fff-0x1f02),fixed={},cursor={},motion={}}
 M=0;for i=0,30 do baseline.fixed[i]=actorFixed(i);baseline.cursor[i]=r(0x1165+i);baseline.motion[i]=motion(i);if i>=6 and i<=28 then M=math.max(M,sum(baseline.motion[i]))end end
 phase='resolver';phaseFrame=frame;guards();need(M<=1020,'four-byte finite budget');mark('RESOLVER_BEFORE_SCOPE',{budget=M,cursors=baseline.cursor,motion=baseline.motion})
end)
cb(c.L.entry,function()entered=true;phase='helper';phaseFrame=frame;guards();mark('DRAIN_HELPER_ENTRY')end)
cb(c.L.acquire,function()acquired=true;guards();mark('DRAIN_ACQUIRE')end)
cb(c.L.pump,function()
 guards();local s=cpu();need(s['cpu.sp']==0x1ef7 and s['cpu.d']==0x1800 and s['cpu.dbr']==1 and s['cpu.ps']&0x30==0x20,'native pump ABI/locals5')
 pumps=pumps+1;need(pumps<=M,'actual budget');mark('DRAIN_PUMP')
end)
cb(c.L.render_call,function()
 guards();rendering=true;renderBefore={};renderWrites={};for i=0,30 do renderBefore[i]=sum(motion(i));renderWrites[i]=0 end
end)
cb(c.L.render_return,function()
 renders=renders+1;need(rendering and renders==pumps,'one native render per pump');rendering=false;guards()
 for i=6,28 do local before=renderBefore[i];need(sum(motion(i))==math.max(0,before-1)and renderWrites[i]==(before>0 and 1 or 0),'one original hidden DEC '..i)end
end)
cb(c.L.abort,function()aborted=true;mark('DRAIN_ABORT_RESTORE')end)
cb(c.C.helper_return,function()
 guards();local s=cpu();need(s['cpu.sp']==0x1f02 and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and s['cpu.ps']&0x30==0x20,'helper caller ABI restored')
 need(raw(0x1f03,0x1fff-0x1f02)==baseline.live,'live caller stack restored')
 need(nmi==rti and nmi==rtiAfter and nmiDepth==0 and pendingRti==nil,'NMI completed through actual postRTI before helper return')
 need(minsp>=0x1ec1 and minwrite>=0x1ec1,'observed stack remains within conditional source bound')
 if s['cpu.a']&255==1 then
  need(acquired and not aborted and cursorWrites==23 and restores==0,'single successful ownership')
  for i=6,28 do need(r(0x1165+i)==baseline.cursor[i]|0x40 and sum(motion(i))==0,'drained ownership '..i)end
  mark('DRAIN_POSITIVE_BEFORE_SCOPE');finish('PASS_DRAIN_HELPER_RETURN_SCOPE_UNSET','Same-ROM continuation at helper return; scope/slot unchanged, body not executed')
 else
  need(s['cpu.a']&255==0,'boolean helper result')
  for i=6,28 do need(r(0x1165+i)==baseline.cursor[i],'abort restores original cursor '..i)end
  neutralReason=aborted and'finite drain aborted after ownership; bitmap restored'or'helper admission rejected before ownership';phase='neutral';phaseFrame=frame;mark('DRAIN_ZERO_BEFORE_NEUTRAL',neutralReason)
 end
end)
cb(0x21e52a,function()if not neutralReason then neutralReason='caller admission rejected before helper';phase='neutral';phaseFrame=frame end;mark('NEUTRAL_NOOP_ENTRY',neutralReason)end)
cb(0x01c0da,function()if phase=='neutral'then npcReturned=true;mark('NEUTRAL_NPC_RETURN')end end)
cb(0x0180ce,function()
 if phase~='neutral'or not npcReturned then return end
 need(protected()==baseline.protected and rw(0x1ff10)==0 and rw(0x180a)==0 and rw(0x18f6)==0,'neutral exit restores native field')
 for i=6,28 do need(r(0x1165+i)==baseline.cursor[i],'neutral field original cursor')end
 finish('FAIL_DRAIN_REJECTED_FIELD_RETURN',neutralReason..'; returned to field without grant or0072 warp')
end)
for _,a in ipairs({0x21da94,0x21dfa7,0x00898f,0x00811b,0x00818a,0x028000})do cb(a,function()if phase=='helper'or a==0x21da94 then error('unexpected guard/nonlocal path '..string.format('%06X',a),0)end end)end
cb(0x01bb1f,function()if phase=='helper'or phase=='neutral'then error('unexpected native map destination/0072 warp',0)end end)
local function master(s)need(type(s['memoryManager.masterClock'])=='number','master clock exists');return s['memoryManager.masterClock']end
local function noPending(s)need(type(s['cpu.needNmi'])=='boolean'and s['cpu.needNmi']==false and type(s['cpu.irqSource'])=='number'and s['cpu.irqSource']==0,'explicit no pending interrupt after NMI')end
completeRti=function(s)
 if not pendingRti or s['cpu.k']*65536+s['cpu.pc']~=pendingRti.target then return end
 noPending(s);need(nmiDepth==1 and pendingRti.seq==nmi,'noninterleaved actual RTI return')
 local row=nmiLedger[nmi];row.return_at=master(s);row.duration=row.return_at-row.entry;need(row.duration>0,'positive NMI duration')
 emu.removeMemoryCallback(pendingRti.token,emu.callbackType.exec,pendingRti.target,pendingRti.target,emu.cpuType.snes,emu.memType.snesMemory)
 pendingRti=nil;nmiDepth=0;rtiAfter=rtiAfter+1;mark('NMI_ACTUAL_RETURN',row)
end
cb(0x008488,function()
 if phase~='helper'then return end
 need(nmiDepth==0 and pendingRti==nil and r(0x1980)==8,'non-nested native field NMI')
 local now=master(cpu());local previous=nmiLedger[nmi];nmi=nmi+1;nmiDepth=1
 local row={entry=now,dma_count=0,hdma={}}
 if previous then need(previous.return_at~=nil and now>previous.return_at,'next NMI follows completed previous return');row.entry_interval=now-previous.entry;need(row.entry_interval>previous.duration,'observed NMI duration below next-entry interval')end
 nmiLedger[nmi]=row;mark('NMI_ENTRY',row)
end)
cb(0x0084ab,function()
 if phase~='helper'then return end
 need(nmiDepth==1,'NMI RTI pairing');local s=cpu();noPending(s);local row=nmiLedger[nmi]
 need(row.dma_count==1 and #row.hdma==2 and row.hdma[1]==0 and row.hdma[2]==3,'same field OAM DMA/HDMA branch as reviewed source')
 rti=rti+1;local sp=s['cpu.sp'];local target=r(sp+2)|(r(sp+3)<<8)|(r(sp+4)<<16)
 pendingRti={target=target,seq=nmi};pendingRti.token=emu.addMemoryCallback(function()if not stopping then local ok,why=pcall(function()completeRti(cpu())end);if not ok then finish('FAIL_NMI_POST_RTI',tostring(why))end end end,emu.callbackType.exec,target,target,emu.cpuType.snes,emu.memType.snesMemory)
end)
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then
 for _,low in ipairs({0x4200,0x420b,0x420c})do local addr=bank*0x10000+low
  add(function(_,v)
   if phase~='helper'then return end
   if low==0x4200 then error('unexpected NMITIMEN write during bounded helper',0)end
   if low==0x420c and nmiDepth==1 then local list=nmiLedger[nmi].hdma;list[#list+1]=v end
   if low~=0x420b or v==0 then return end
   need(nmiDepth==1 and v==0x40,'only field NMI channel6 DMA')
   local function bus(a)return emu.read(a,emu.memType.snesMemory)end
   need(bus(0x4361)==4 and bus(0x4364)==0 and(bus(0x4362)|(bus(0x4363)<<8))==0x1a00 and(bus(0x4365)|(bus(0x4366)<<8))==0x220,'OAM DMA is00:1A00,544 bytes')
   nmiLedger[nmi].dma_count=nmiLedger[nmi].dma_count+1;dmaStarts=dmaStarts+1;mark('NMI_OAM_DMA_544')
  end,emu.callbackType.write,addr,addr)
 end
end end
add(function(a,v)
 if phase~='helper'then return end;a=a&0x1ffff;local s=cpu();local pc=s['cpu.k']*65536+s['cpu.pc']
 if a>=0x1e00 and a<=0x1fff then minwrite=math.min(minwrite,a);need(a>=0x1ea8,'stack floor');return end
 if a>=0x116b and a<=0x1181 then
  local i=a-0x1165
  if aborted then need(pc==c.cursor_restore_next and v==baseline.cursor[i],'only bitmap cursor restore');restores=restores+1
  else need(acquired and pc==c.cursor_acquire_next and v==baseline.cursor[i]|0x40,'only bit40 acquisition');cursorWrites=cursorWrites+1 end
 elseif a>=0x14ba and a<=0x1535 then
  local horizontal=a>=0x14f8;local i=(a-(horizontal and 0x14f8 or 0x14ba))//2
  need(i>=6 and i<=28 and rendering and c.native_motion_next[tostring(pc)]and r(a)>0 and v==r(a)-1,'only owned original motion DEC')
  motionWrites=motionWrites+1;renderWrites[i]=renderWrites[i]+1
 else
  for _,p in ipairs(c.protected_ranges)do if a>=p[1]and a<=p[2]then need(v==r(a),'protected write '..string.format('%05X',a));break end end
 end
end,emu.callbackType.write,0,0x1ffff,emu.memType.snesWorkRam)
add(function()if phase~='restore'and phase~='done'then error('inventory write before recovery body',0)end end,emu.callbackType.write,0x101d,0x1098,emu.memType.snesWorkRam)
add(function()if phase~='restore'and phase~='done'then error('B8/B9 write before recovery body',0)end end,emu.callbackType.write,0x10f9,0x10f9,emu.memType.snesWorkRam)
emu.addEventCallback(function()if phase~='restore'and phase~='done'and not stopping then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase=='restore'or phase=='done'or stopping then return end;frame=frame+1
 local cap=phase=='helper'and(M+2)or 128;if frame-phaseFrame>cap then finish('FAIL_DRAIN_PHASE_CAP',phase..' finite frame cap')end
end,emu.eventType.endFrame)
local loader;loader=add(function()
 emu.removeMemoryCallback(loader,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));local ok=emu.loadSavestate(f:read('*a'));f:close();need(ok,'state restore')
 local g=assert(io.open(c.reference_ram,'rb'));local expected=g:read('*a');g:close();need(raw(0,0x20000)==expected,'exact actual contact RAM')
 local s=cpu();for k,v in pairs(c.restore_cpu)do need(s['cpu.'..k]==v,'actual contact CPU '..k)end
 need(s['cpu.k']==1 and s['cpu.pc']==0xc0d6 and s['cpu.x']==0x72 and s['cpu.sp']==0x1f14 and s['cpu.d']==0x1800 and s['cpu.dbr']==1 and s['cpu.ps']&0x30==0x20,'genuine native0072 contact boundary')
 need(rw(0x15e0)&0xfff==0xf4 and r(0x10f9)==0x20 and rw(0x1ff10)==0 and raw(0x101d,124)==string.rep('\255',124),'accepted empty-bag contact')
 phase='contact';contact=snapshot();mark('RESTORED_NATIVE_CONTACT',contact)
end,emu.callbackType.exec,0,0xffffff)
