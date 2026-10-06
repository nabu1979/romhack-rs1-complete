-- Bounded read-only first-hit logger. Access counters in read callbacks are POST-read.
local M={}
function M.start(c)
 local D={};local loaded=false;local frame=0;local seq=0;local sample_busy=false;local captured=false;local finished=false
 local samples={0x10000,0x10010,0x10200,0x10b48,0x11b48,0x1a800,0x1a00,0x1f06,0x1ff00}
 local seen={};local exec_seen={};local dma_seen={};local hdma_seen={};local dma_n=0;local hdma_n=0
 local f={};for _,n in ipairs({'counters.tsv','first_reads.tsv','diagnostic_events.tsv'})do f[n]=assert(io.open(c.output..'/'..n,'w'));f[n]:setvbuf('line')end
 f['counters.tsv']:write('boundary\tsequence\tadditional_frame\ttail_frame\tmaster_clock\tphysical_offset\treadCount\twriteCount\tlastReadClock\tlastWriteClock\tvalue\n')
 f['first_reads.tsv']:write('sequence\tadditional_frame\ttail_frame\tcallback_address\tphysical_offset\tcallback_value\tobserved_cpu_pc\tA\tX\tY\tD\tDB\tP\tSP\tmaster_clock\tmetadata_timing\n')
 f['diagnostic_events.tsv']:write('sequence\tadditional_frame\tevent\tpc\tmaster_clock\tdetail\n')
 local function s()return emu.getState()end
 local function pc(v)return v['cpu.k']*65536+v['cpu.pc']end
 local function clock(v)return v['memoryManager.masterClock']or -1 end
 local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
 local function bus(a)return emu.read(a,emu.memType.snesMemory)end
 local function event(tag,detail)
  if finished then return end;seq=seq+1;local v=s();local line=string.format('%d\t%d\t%s\t%06X\t%d\t%s\n',seq,frame,tag,pc(v),clock(v),detail or'');f['diagnostic_events.tsv']:write(line);f['diagnostic_events.tsv']:flush()
  io.stdout:write('RETURN_READ_DIAG\t'..line);io.stdout:flush()
 end
 local function state_file(name)
  local v=s();local keys={};for k in pairs(v)do keys[#keys+1]=k end;table.sort(keys)
  local h=assert(io.open(c.output..'/'..name..'.state.tsv','w'));for _,k in ipairs(keys)do h:write(k..'\t'..tostring(v[k])..'\n')end;h:close()
 end
 local function channel(ch)
  local b=0x4300+16*ch;local reg={};for i=0,10 do reg[i]=bus(b+i)end
  local source=reg[2]|(reg[3]<<8)|(reg[4]<<16);local count=reg[5]|(reg[6]<<8)
  local detail=string.format('ch=%d mode=%02X dest=%04X source=%06X count_or_indirect=%04X indirect_bank=%02X table=%04X lines=%02X',ch,reg[0],0x2100+reg[1],source,count,reg[7],reg[8]|(reg[9]<<8),reg[10])
  return detail,string.format('%d:%02X:%02X:%06X:%04X',ch,reg[0],reg[1],source,count),string.format('%d:%02X:%02X:%06X:%02X',ch,reg[0],reg[1],source,reg[7])
 end
 local function channels(tag)for _,ch in ipairs({0,1,6,7})do local detail=channel(ch);event(tag,detail)end end
 local function counters(boundary)
  sample_busy=true;local values={};for _,a in ipairs(samples)do values[a]={}end
  for _,kind in ipairs({'readCount','writeCount','lastReadClock','lastWriteClock'})do
   local all=emu.getAccessCounters(emu.memType.snesWorkRam,emu.counterType[kind])
   assert(all[0]~=nil and all[0x1ffff]~=nil and all[0x20000]==nil,'WRAM access-counter geometry differs from pinned reference')
   for _,a in ipairs(samples)do values[a][kind]=all[a]end
   all=nil
  end
  local v=s();seq=seq+1
  for _,a in ipairs(samples)do local x=values[a];f['counters.tsv']:write(string.format('%s\t%d\t%d\t%d\t%d\t%05X\t%d\t%d\t%d\t%d\t%02X\n',boundary,seq,frame,c.preceding_tail_frames+frame,clock(v),a,x.readCount,x.writeCount,x.lastReadClock,x.lastWriteClock,r(a)))end
  f['counters.tsv']:flush();sample_busy=false
 end
 function D.before_load()event('BEFORE_STATE_LOAD');state_file('before_load');counters('BEFORE_LOAD');channels('BEFORE_LOAD_DMA_REGISTERS')end
 function D.after_load()loaded=true;event('AFTER_STATE_LOAD');state_file('after_load');counters('AFTER_LOAD');channels('AFTER_LOAD_DMA_REGISTERS')end
 for _,a in ipairs(samples)do
  local target=a;local token
  token=emu.addMemoryCallback(function(address,value)
   if not loaded or finished or sample_busy or seen[target]then return end
   seen[target]=true;emu.removeMemoryCallback(token,emu.callbackType.read,target,target,emu.cpuType.snes,emu.memType.snesWorkRam)
   local v=s();seq=seq+1
   f['first_reads.tsv']:write(string.format('%d\t%d\t%d\t%06X\t%05X\t%02X\t%06X\t%04X\t%04X\t%04X\t%04X\t%02X\t%02X\t%04X\t%d\tPOST_SNESDEBUGGER_PROCESSREAD\n',seq,frame,c.preceding_tail_frames+frame,address,target,value,pc(v),v['cpu.a'],v['cpu.x'],v['cpu.y'],v['cpu.d'],v['cpu.dbr'],v['cpu.ps'],v['cpu.sp'],clock(v)))
   f['first_reads.tsv']:flush();event('FIRST_OBSERVED_PHYSICAL_READ',string.format('offset=%05X value=%02X; callbackPC is observed state, not assumed instruction start',target,value));counters(string.format('POST_FIRST_READ_%05X',target))
  end,emu.callbackType.read,target,target,emu.cpuType.snes,emu.memType.snesWorkRam)
 end
 for _,address in ipairs({0x00a334,0x00a37a,0x00a3c0,0x00984c,0x008b1f,0x00855b,0x008611,0x01d178,0x01d180})do
  local site=address;local token
  token=emu.addMemoryCallback(function()
   if not loaded or finished or exec_seen[site]then return end;exec_seen[site]=true
   emu.removeMemoryCallback(token,emu.callbackType.exec,site,site,emu.cpuType.snes,emu.memType.snesMemory)
   local v=s();event('FIRST_STATIC_EXEC_SITE',string.format('site=%06X X=%04X D=%04X DB=%02X P=%02X',site,v['cpu.x'],v['cpu.d'],v['cpu.dbr'],v['cpu.ps']))
   if site==0x00a334 or site==0x00a37a or site==0x00a3c0 then local detail=channel(7);event('VRAM_DMA7_CONFIGURATION',detail)end
  end,emu.callbackType.exec,site,site,emu.cpuType.snes,emu.memType.snesMemory)
 end
 local capture_token;capture_token=emu.addMemoryCallback(function()
  if not loaded or finished or captured then return end;captured=true
  emu.removeMemoryCallback(capture_token,emu.callbackType.exec,0x01d169,0x01d169,emu.cpuType.snes,emu.memType.snesMemory)
  event('D169_CAPTURE_BEGIN');state_file('before_upload');counters('BEFORE_UPLOAD_D169');channels('BEFORE_UPLOAD_DMA_REGISTERS')
  local v=s();local h=assert(io.open(c.output..'/before_upload.live_stack.bin','wb'));local b={};for a=v['cpu.sp']+1,0x1fff do b[#b+1]=string.char(r(a))end;h:write(table.concat(b));h:close()
  local shared=dofile(c.capture_helper);shared.capture(c.output,'before_upload');event('D169_CAPTURE_END')
 end,emu.callbackType.exec,0x01d169,0x01d169,emu.cpuType.snes,emu.memType.snesMemory)
 for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then
  for _,register in ipairs({0x420b,0x420c})do
   local addr=bank*65536+register;local low=register
   emu.addMemoryCallback(function(_,value)
    if not loaded or finished then return end
    if low==0x420b and value&0xc0~=0 and dma_n<16 then
     for _,ch in ipairs({6,7})do if value&(1<<ch)~=0 then local detail,key=channel(ch)
      if not dma_seen[key]and dma_n<16 then dma_seen[key]=true;dma_n=dma_n+1;event('FIRST_DMA_ENABLE_CONFIG',string.format('register=%06X mask=%02X ',addr,value)..detail)end
     end end
    elseif low==0x420c and value&3~=0 and hdma_n<8 then
     for _,ch in ipairs({0,1})do if value&(1<<ch)~=0 then local detail,_,key=channel(ch)
      if not hdma_seen[key]and hdma_n<8 then hdma_seen[key]=true;hdma_n=hdma_n+1;event('FIRST_HDMA_ENABLE_CONFIG',string.format('register=%06X mask=%02X ',addr,value)..detail)end
     end end
    end
   end,emu.callbackType.write,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
  end
 end end
 emu.addEventCallback(function()if loaded and not finished then frame=frame+1 end end,emu.eventType.endFrame)
 function D.finish(tag)
  if finished then return end;event('TERMINAL',tag)
  for _,a in ipairs(samples)do if not seen[a]then event('NO_FIRST_READ_OBSERVED',string.format('offset=%05X',a))end end
  event('SUMMARY',string.format('capture_D169=%s first_DMA_configs=%d first_HDMA_configs=%d',tostring(captured),dma_n,hdma_n));finished=true
  for _,h in pairs(f)do h:flush();h:close()end
 end
 return D
end
return M
