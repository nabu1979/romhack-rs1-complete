-- Isolated evidence observer. The sole optional intervention is one explicitly
-- configured cpu.needNmi assignment. No ROM, game RAM, PC, P or IRQ writes.
local cfg=dofile(assert(os.getenv('RS1_INTERRUPT_JOB')))
local phase='restore';local frame=0;local counts={};local current=nil;local rti=false;local serial=0;local lastpc=0;local force_done=false;local forced_hit=false;local first_pending=false
local events=assert(io.open(cfg.output..'/events.tsv','w'))
local code=assert(io.open(cfg.output..'/interrupt_code.tsv','w'))
local accesses=assert(io.open(cfg.output..'/interrupt_access.tsv','w'))
local hardware=assert(io.open(cfg.output..'/hardware.tsv','w'))
local protected={{0x101d,0x10fc},{0x126f,0x1271},{0x129b,0x12bb},{0x15f0,0x15f3},{0x1658,0x16b3},{0x1700,0x1702},{0x1ff00,0x1ff11}}
local ranges={{0x21b000,0x21b149},{0x208200,0x208270},{0x208400,0x208494},{0x208600,0x20860c},{0x208640,0x20864c},{0x208700,0x208718},{0x208740,0x208758},{0x218400,0x218422},{0x21b800,0x21b818},{0x248004,0x2480de}}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function bus(a)return emu.read(a,emu.memType.snesMemory)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function hex(s)return(s:gsub('.',function(c)return string.format('%02X',string.byte(c))end))end
local function hx(a,n)return hex(raw(a,n))end
local function file(n,s)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(s);f:close()end
local function projection()local t={}for _,v in ipairs(protected)do t[#t+1]=raw(v[1],v[2]-v[1]+1)end;return table.concat(t)end
local function isprotected(a)for _,v in ipairs(protected)do if a>=v[1]and a<=v[2]then return true end end;return false end
local function workoffset(a)if a>=0x7e0000 and a<=0x7fffff then return a-0x7e0000 end;return a end
local function inwindow(pc)for _,v in ipairs(ranges)do if pc>=v[1]and pc<=v[2]then return true end end;return false end
local function inc(k)counts[k]=(counts[k]or 0)+1 end
local function cpu(s)return string.format('pc=%02X%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tE=%s',s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],tostring(s['cpu.emulationMode']))end
local function log(tag,extra)
 local s=emu.getState();events:write(string.format('%d\t%s\t%s\tcontext=%s\tslot=%s\tvm=%s\tcommand=%s\tB8B9=%02X\tmaster=%s\thclock=%s\tscanline=%s\tnmi=%s\thirq=%s\tvirq=%s\tirqSource=%s\tneedNmi=%s\tnmiFlagCounter=%s\t%s\n',frame,tag,cpu(s),hx(0x1ff00,18),hx(0x129b,33),hx(0x126f,3),hx(0x15f0,4),r(0x10f9),tostring(s['memoryManager.masterClock']),tostring(s['memoryManager.hClock']),tostring(s['ppu.scanline']),tostring(s['internalRegisters.enableNmi']),tostring(s['internalRegisters.enableHorizontalIrq']),tostring(s['internalRegisters.enableVerticalIrq']),tostring(s['cpu.irqSource']),tostring(s['cpu.needNmi']),tostring(s['cpu.nmiFlagCounter']),extra or''));events:flush()
end
local function statefile(name)
 local s=emu.getState();local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);local t={}for _,k in ipairs(keys)do t[#t+1]=k..'\t'..tostring(s[k])..'\n'end;file(name..'.state.tsv',table.concat(t))
end
local function snap(name)file(name..'.mss',emu.createSavestate());file(name..'.ram',raw(0,0x20000));statefile(name)end
local function finish(tag)
 if phase=='done'then return end
 log(tag);phase='done';snap('final');local parts={}for k,v in pairs(counts)do parts[#parts+1]=string.format('%q:%d',k,v)end;table.sort(parts)
 file('result.json',string.format('{"status":%q,"frames":%d,"forced":%s,"forced_hit":%s,"interrupt_open":%s,"counts":{%s}}\n',tag,frame,tostring(force_done),tostring(forced_hit),tostring(current~=nil),table.concat(parts,',')))
 events:close();code:close();accesses:close();hardware:close();emu.stop()
end
local function need(ok,why)if not ok then finish('FAIL_'..why);return false end;return true end
local function hardwareok(s)
 if not need(s['cpu.emulationMode']==false,'NATIVE_MODE')then return false end
 if not need(type(s['memoryManager.masterClock'])=='number'and type(s['cpu.irqSource'])=='number'and type(s['cpu.needNmi'])=='boolean','STATE_KEYS')then return false end
 if not need(s['internalRegisters.enableHorizontalIrq']==false and s['internalRegisters.enableVerticalIrq']==false and s['cpu.irqSource']==0,'WINDOW_IRQ_OWNERSHIP')then return false end
 return true
end
local function dma(tag,mask)
 local s=emu.getState()
 for i=0,7 do if mask&(1<<i)~=0 then
  local a=0x4300+i*16;local t={}for j=0,15 do t[#t+1]=string.format('%02X',bus(a+j))end
  hardware:write(string.format('%d\tDMA\t%s\tirq=%d\tchannel=%d\tregs=%s\tmaster=%s\t%s\n',frame,tag,current and current.id or 0,i,table.concat(t),tostring(s['memoryManager.masterClock']),cpu(s)))
 end end;hardware:flush()
end
local interrupt_cb
local function after_interrupt(pc,op)
 if phase~='run'or not current then return end
 lastpc=pc
 if rti then
  local s=emu.getState();local z=current;log('IRQ_RETURN','id='..z.id..'\tkind='..z.kind)
  if not need(pc==z.target and s['cpu.ps']==z.p and s['cpu.sp']==z.sp,'RTI_METADATA')then return end
  for _,k in ipairs({'a','x','y','d','dbr','emulationMode'})do if not need(s['cpu.'..k]==z.cpu['cpu.'..k],'RTI_CPU_'..k)then return end end
  if not need(raw(z.sp+1,0x1fff-z.sp)==z.live,'RTI_LIVE_STACK')then return end
  if not need(projection()==z.protected,'RTI_PROTECTED_STATE')then return end
  if not need(s['cpu.needNmi']==false and s['cpu.irqSource']==0,'RETURN_PENDING_INTERRUPT')then return end
  inc('matched_returns');if z.forced then inc('forced_returns')end
  current=nil;rti=false;emu.removeMemoryCallback(interrupt_cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);return
 end
 code:write(string.format('%d\t%06X\t%02X%02X%02X%02X\n',current.id,pc,bus(pc),bus(pc+1),bus(pc+2),bus(pc+3)))
 if inwindow(pc)or pc==0x00980c or pc==0x00a0a5 or pc==0x00a01a or pc==0x00a154 or pc==0x00a172 or pc==0x21c200 or pc==0x008797 or pc==0x028000 then finish('FAIL_INTERRUPT_REENTRY');return end
 if op==0x40 then rti=true;log('RTI','id='..current.id..'\tkind='..current.kind)end
end
for _,v in ipairs({{0xffea,'NMI'},{0xffee,'IRQ'}})do
 emu.addMemoryCallback(function()
  if phase~='run'or(cfg.prepare and not first_pending)then return end
  if not need(current==nil,'NESTED_INTERRUPT')then return end
  local s=emu.getState();if not need(s['cpu.emulationMode']==false,'VECTOR_E')then return end
  local sp=s['cpu.sp'];local target=r(sp+2)|(r(sp+3)<<8)|(r(sp+4)<<16)
  if not need(sp+4<=0x1fff and sp>=0x1e00,'VECTOR_STACK_RANGE')then return end
  serial=serial+1;local forced=false
  if force_done and not forced_hit and cfg.kind=='SIMULATED_PENDING_NMI_NOT_NATURAL'then
   if not need(v[2]=='NMI'and target==cfg.expected_stacked_return_pc,'FORCED_TARGET')then return end
   forced_hit=true;forced=true;inc('forced_hits')
  end
  current={id=serial,kind=v[2],target=target,p=r(sp+1),sp=sp+4,cpu=s,live=raw(sp+5,0x1fff-sp-4),protected=projection(),forced=forced}
  inc(v[2]);if inwindow(target)then inc(v[2]..'_window_hits')end
  log('VECTOR',string.format('id=%d\tkind=%s\treturn_pc=%06X\treturn_p=%02X\treturn_sp=%04X\twindow=%s\tforced=%s',serial,v[2],target,current.p,current.sp,tostring(inwindow(target)),tostring(forced)))
  dma('VECTOR',255)
  interrupt_cb=emu.addMemoryCallback(after_interrupt,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end,emu.callbackType.read,v[1],v[1],emu.cpuType.snes,emu.memType.snesMemory)
end
for _,kind in ipairs({'read','write'})do
 emu.addMemoryCallback(function(a,v)
  if phase~='run'or not current then return end
  local bus_address=a;a=workoffset(a)
  inc('interrupt_'..kind);if a>=0x1a00 and a<=0x1c1f and kind=='read'then inc('oam_source_reads')end
  accesses:write(string.format('%d\t%s\t%05X\t%02X\t%06X\tbus=%06X\n',current.id,kind,a,v,lastpc,bus_address))
  if isprotected(a)then finish('FAIL_INTERRUPT_PROTECTED_'..kind:upper())end
 end,emu.callbackType[kind],0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
end
for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then
 for _,low in ipairs({0x4200,0x420b,0x420c})do local addr=bank*0x10000+low
  emu.addMemoryCallback(function(a,v)
   if phase~='run'then return end
   local s=emu.getState();hardware:write(string.format('%d\tWRITE\t%06X\t%02X\tirq=%d\tmaster=%s\t%s\n',frame,a,v,current and current.id or 0,tostring(s['memoryManager.masterClock']),cpu(s)));hardware:flush()
   if not cfg.prepare and low==0x420b and v~=0 then dma('MDMA_START',v)end
   if not cfg.prepare and low==0x420c and v~=0 then dma('HDMA_ENABLE',v)end
  end,emu.callbackType.write,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
 end
end end
local visits={}
local function window(pc,op)
 if phase~='run'or cfg.prepare then return end
 if current and rti then after_interrupt(pc,op);if phase~='run'then return end end
 if current then finish('FAIL_INTERRUPT_WINDOW_REENTRY');return end
 local s=emu.getState();if not hardwareok(s)then return end;inc('window_instructions')
 log('WINDOW',string.format('hook_pc=%06X\top=%02X',pc,op))
 if cfg.force_before_pc==pc and(not cfg.required_x or s['cpu.x']==cfg.required_x)then
  visits[pc]=(visits[pc]or 0)+1
  if visits[pc]==(cfg.required_occurrence or 1)then
   if not need(not force_done,'SECOND_INTERVENTION')then return end
   if not need(s['internalRegisters.enableNmi']==true and s['cpu.needNmi']==false and s['cpu.nmiFlagCounter']==0,'PENDING_OR_DISABLED_NMI')then return end
   log('INTERVENTION_BEFORE','kind='..cfg.kind);statefile('intervention_before');local before_ram=raw(0,0x20000);file('intervention_before.ram',before_ram);force_done=true
   emu.setState({['cpu.needNmi']=cfg.kind=='SIMULATED_PENDING_NMI_NOT_NATURAL'})
   local after=emu.getState();for k,v in pairs(s)do if k~='cpu.needNmi'and not need(after[k]==v,'INTERVENTION_EXTRA_STATE_'..k)then return end end
   if not need(after['cpu.needNmi']==(cfg.kind=='SIMULATED_PENDING_NMI_NOT_NATURAL'),'INTERVENTION_FLAG')then return end
   local after_ram=raw(0,0x20000);file('intervention_after.ram',after_ram);if not need(after_ram==before_ram,'INTERVENTION_GAME_RAM')then return end
   statefile('intervention_after');log('INTERVENTION_AFTER','field=cpu.needNmi')
  end
 end
end
for _,v in ipairs(ranges)do emu.addMemoryCallback(window,emu.callbackType.exec,v[1],v[2],emu.cpuType.snes,emu.memType.snesMemory)end
local hooks={0x21b09b,0x21b0f5,0x20825b,0x248004,0x208400,0x028000,0x02c001,0x208640,0x208600,0x21b0f9,0x21c200,0x01c0da,0x00879c,0x02c006}
for _,pc in ipairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end;if current and rti then after_interrupt(pc,bus(pc));if phase~='run'then return end end;log('BOUNDARY',string.format('hook_pc=%06X',pc));inc(string.format('PC_%06X',pc))
 if pc==cfg.stop_before_pc then
  if not need(current==nil,'STOP_DURING_INTERRUPT')then return end
  if cfg.kind=='SIMULATED_PENDING_NMI_NOT_NATURAL'and not need(force_done and forced_hit and counts.forced_returns==1,'MISSING_FORCED_HIT')then return end
  if cfg.kind=='NOOP_PENDING_FLAG_FALSE_TO_FALSE'and not need(force_done,'MISSING_NOOP')then return end
  finish(cfg.prepare and'PREPARED_CAPTURE'or'NATURAL_OR_SIMULATED_LOCAL_RETURN')
 end
end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local restore_cb;restore_cb=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(restore_cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 if cfg.state then local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()end
 phase='run';log('RESTORED_OR_BOOT');snap('restored')
 if cfg.ram then local f=assert(io.open(cfg.ram,'rb'));local expected=f:read('*a');f:close();if not need(raw(0,0x20000)==expected,'RESTORE_RAM')then return end end
 if cfg.expected_cpu then local s=emu.getState();for k,v in pairs(cfg.expected_cpu)do if not need(s['cpu.'..k]==v,'RESTORE_CPU_'..k)then return end end end
 local entry=emu.getState();local entry_pc=entry['cpu.k']*65536+entry['cpu.pc'];local entry_op=bus(entry_pc)
 local entry_live=raw(entry['cpu.sp']+1,0x1fff-entry['cpu.sp']);local entry_protected=projection()
 local first_target=nil;local first_sp=nil;local first_cycles=nil;local first_frame=nil;local post_a=entry['cpu.a'];local post_p=entry['cpu.ps']
 if cfg.state then
  if entry_op==0x08 then first_target=entry_pc+1;first_sp=entry['cpu.sp']-1;first_cycles=3;first_frame=string.char(entry['cpu.ps'])
  elseif entry_op==0x22 then first_target=bus(entry_pc+1)|(bus(entry_pc+2)<<8)|(bus(entry_pc+3)<<16);first_sp=entry['cpu.sp']-3;first_cycles=8;local ret=(entry_pc+3)&65535;first_frame=string.char(ret&255,ret>>8,entry['cpu.k'])
  elseif entry_pc==0x00893b and entry_op==0xad and entry['cpu.ps']&0x20~=0 and entry['cpu.dbr']==0 and bus(entry_pc+1)==6 and bus(entry_pc+2)==0x12 then
   local value=r(0x1206);first_target=0x00893e;first_sp=entry['cpu.sp'];first_cycles=4;first_frame='';post_a=(entry['cpu.a']&0xff00)|value;post_p=entry['cpu.ps']&0x7d;if value==0 then post_p=post_p|2 end;if value&0x80~=0 then post_p=post_p|0x80 end
  else finish('FAIL_UNSUPPORTED_RESTORE_ENTRY_OPCODE');return end
  log('RESTORE_ENTRY_MODEL',string.format('entry_pc=%06X\top=%02X\tfirst_target=%06X\tpost_sp=%04X\tcycles=%d\tframe=%s',entry_pc,entry_op,first_target,first_sp,first_cycles,hex(first_frame)))
 end
 first_pending=true
 local first;first=emu.addMemoryCallback(function(pc,op)
  emu.removeMemoryCallback(first,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  if phase~='run'then return end;log('FIRST_EXEC',string.format('hook_pc=%06X\top=%02X',pc,op))
  first_pending=false
  if cfg.state then
   local s=emu.getState()
   if entry_op==0xad and pc==0x008488 then
    if not need(current and current.kind=='NMI'and current.target==first_target and current.p==post_p and current.sp==first_sp,'FIRST_EXEC_NATIVE_NMI_FRAME')then return end
    if not need(s['cpu.a']==post_a and s['cpu.ps']==(post_p|4)and s['cpu.sp']==first_sp-4,'FIRST_EXEC_NATIVE_NMI_CPU')then return end
    for _,k in ipairs({'x','y','d','dbr','emulationMode'})do if not need(s['cpu.'..k]==entry['cpu.'..k],'FIRST_EXEC_NMI_'..k)then return end end
    if not need(raw(entry['cpu.sp']+1,0x1fff-entry['cpu.sp'])==entry_live and projection()==entry_protected,'FIRST_EXEC_NMI_LIVE_PROTECTED')then return end
    if not need(s['cpu.cycleCount']-entry['cpu.cycleCount']==first_cycles+8,'FIRST_EXEC_NMI_CYCLES')then return end
    log('RESTORE_FIRST_POSTCONDITION_OK','native_NMI_after_LDA=true\tmaster_delta='..tostring(s['memoryManager.masterClock']-entry['memoryManager.masterClock']));inc('restore_entry_verified');return
   end
   if not need(pc==first_target and s['cpu.k']*65536+s['cpu.pc']==first_target,'FIRST_EXEC_PC')then return end
   if not need(s['cpu.sp']==first_sp and raw(first_sp+1,#first_frame)==first_frame,'FIRST_EXEC_STACK_FRAME')then return end
   if not need(s['cpu.a']==post_a and s['cpu.ps']==post_p,'FIRST_EXEC_A_P')then return end
   for _,k in ipairs({'x','y','d','dbr','emulationMode'})do if not need(s['cpu.'..k]==entry['cpu.'..k],'FIRST_EXEC_CPU_'..k)then return end end
   if not need(raw(entry['cpu.sp']+1,0x1fff-entry['cpu.sp'])==entry_live and projection()==entry_protected,'FIRST_EXEC_LIVE_PROTECTED')then return end
   if not need(s['cpu.cycleCount']-entry['cpu.cycleCount']==first_cycles,'FIRST_EXEC_CYCLES')then return end
   local delta=s['memoryManager.masterClock']-entry['memoryManager.masterClock']
   if cfg.fixture=='prefix'and not need(delta==22,'FIRST_EXEC_PREFIX_MASTER_CLOCK')then return end
   log('RESTORE_FIRST_POSTCONDITION_OK','master_delta='..tostring(delta));inc('restore_entry_verified')
  end
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
 if phase~='run'then return end
 local input={};local absolute=(cfg.absolute_frame or 0)+frame
 if cfg.input_mode=='victory'then local t=absolute-846;input.right=t>=240 and t<242 or t>=300 and t<302;input.a=t>=360 and t%45<2
 elseif cfg.input_mode=='post'then input.a=(absolute-846)%45<2
 elseif cfg.input_mode=='boot'then input.a=frame>=60 and frame<482 and frame%60<2 end
 emu.setInput(input,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()if phase=='run'then frame=frame+1;if frame>=cfg.frame_cap then finish('FAIL_FIXED_FRAME_CAP')end end end,emu.eventType.endFrame)
