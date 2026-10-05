-- Authentic native choice to shared delegate; stop before21:BC00 executes.
-- No emu.write, emu.setState, choice injection, or new setup mutations.
local c=dofile(assert(os.getenv('RS1_SHARED_BOUNDARY_JOB')))
local capture=dofile(c.capture_helper)
local frame=0;local active=false;local stopped=false;local failed=false;local in_exec=false;local capturing=false
local counts={};local snapshots={};local files={};local chain=nil;local baseline=nil;local selected=false
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function hex(v)return(v:gsub('.',function(x)return string.format('%02X',x:byte())end))end
local function cpu()return emu.getState()end
local function need(v,m)if not v then error(m,0)end end
local function count(k)counts[k]=(counts[k]or 0)+1;return counts[k]end
local function file(n)if not files[n]then files[n]=assert(io.open(c.output..'/'..n,'w'));files[n]:setvbuf('full',65536)end;return files[n]end
local function log(n,t)file(n):write(t..'\n')end
local function flush()for _,f in pairs(files)do f:flush()end end
local function mark(tag)
 local s=cpu();log('boundaries.tsv',string.format('%s\tframe=%d\tpc=%02X%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tslot=%s\tscope=%s\tpos=%s\tnpc=%02X\tchoice=%02X\tlive=%s',tag,frame,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],hex(raw(0x129b,6)),hex(raw(0x1ff10,2)),hex(raw(0x100b,2)),r(0x15f9),r(0x1614+s['cpu.y']),hex(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']))))
end
local function snap(n)need(in_exec and not snapshots[n],'single exec capture '..n);snapshots[n]=true;flush();capturing=true;capture.capture(c.output,n);capturing=false end
local function js(s)return '"'..tostring(s):gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n')..'"'end
local function result(tag,detail)local t={}for k,v in pairs(counts)do t[#t+1]=js(k)..':'..v end;table.sort(t);return string.format('{"result":%s,"detail":%s,"variant":%s,"frames":%d,"counts":{%s}}\n',js(tag),js(detail or''),js(c.variant),frame,table.concat(t,','))end
local function terminal(tag,detail)
 if stopped then return end;stopped=true;active=false;mark(tag);snap(tag=='PASS_SHERYL_SHARED_BOUNDARY'and'final'or'failure')
 capture.finish(c.output,result(tag,detail),function()for _,f in pairs(files)do f:flush();f:close()end end)
end
local function fail(why)
 if failed or stopped then return end;failed=true;flush();local f=assert(io.open(c.output..'/failure.json','w'));f:write(result('FAIL',why));f:flush();f:close()
 if in_exec then terminal('FAIL',why)else local token;token=emu.addMemoryCallback(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);in_exec=true;terminal('FAIL',why);in_exec=false end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
end
local function guarded(fn,exec)return function(...)
 if failed or stopped or capturing then return end;local old=in_exec;in_exec=exec or false;local ok,why=pcall(fn,...);if not ok then fail(tostring(why))end;in_exec=old
end end
local function cb(a,fn)emu.addMemoryCallback(guarded(function()if active then fn()end end,true),emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
local token;token=emu.addMemoryCallback(guarded(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));need(emu.loadSavestate(f:read('*a')),'authentic choice state load');f:close();f=assert(io.open(c.reference_ram,'rb'));local reference=f:read('*a');f:close();need(raw(0,0x20000)==reference,'full pinned choice WRAM')
 local s=cpu();for k,v in pairs(c.restore_cpu)do need(s['cpu.'..k]==v,'restored CPU '..k)end;need(not s['cpu.emulationMode'],'native CPU')
 need(raw(0x129b,6)==string.char(0,0x49,0xba,0x22,0x53,0xba)and raw(0x1ff10,2)==string.char(0x5a,1),'native waiting slot/scope')
 need(r(0x1634)==0 and r(0x1635)==0 and r(0x1636)==2,'native upper two-option waiting state')
 baseline={bag=raw(0x101d,128),progress=raw(0x10bc,66),equipment=raw(0x45,30),party=r(0x119d)};mark('RESTORED_CHOICE');snap('setup');active=true
end,true),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
cb(0x00b427,function()
 need(count('choice_branches')==1 and frame>=22 and frame<=25,'one ordinary A branch');local y=cpu()['cpu.y']
 need(r(0x1614+y)==0 and r(0x1615+y)==0 and r(0x1616+y)==2,'native upper choice0/count2')
 need(raw(0x129b,6)==string.char(0,0x4a,0xba,0x22,0x53,0xba)and raw(0x1ff10,2)==string.char(0x5a,1),'choice source');selected=true;mark('CHOICE_BRANCH')
end)
cb(0x21e100,function()
 need(selected and count('private_entries')==1 and not chain,'one selected shared contact')
 need(raw(0x129b,6)==string.char(0,0x4d,0xba,0x22,0x53,0xba)and raw(0x1ff10,2)==string.char(0x5a,1),'exact source04:03 at22:BA4D')
 local s=cpu();chain={cpu=s,slot=raw(0x129b,6),live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']),next=1};mark('PRIVATE_ENTRY');snap('chain_entry')
end)
local function boundary(tag,index)
 need(chain and chain.next==index,'ordered shared boundary '..tag);local s=cpu()
 for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do need(s['cpu.'..k]==chain.cpu['cpu.'..k],'preserved CPU '..tag..' '..k)end
 need(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==chain.live and raw(0x129b,6)==chain.slot and raw(0x1ff10,2)==string.char(0x5a,1),'preserved live stack/slot/scope '..tag)
 count('boundary_'..index);mark(tag);chain.next=index+1
end
cb(c.bridge_entry,function()boundary('BRIDGE_ENTRY',1)end)
for i,a in ipairs({0x21dd00,0x21d200,0x21e800,0x21bc00})do
 cb(a,function()
  boundary(({'DELEGATE_DD00','DELEGATE_D200','DELEGATE_E800','DELEGATE_BC00'})[i],i+1)
  if i==4 then
   need(counts.chain_stack_writes==28,'four unchanged seven-byte save frames')
   need(raw(0x101d,128)==baseline.bag and raw(0x10bc,66)==baseline.progress and raw(0x45,30)==baseline.equipment and r(0x119d)==baseline.party,'inventory/progression retained')
   need(rw(0x100b)==0x0562 and(rw(0x15e0)&0xfff)==0xaa and r(0x1684)==0,'native field context retained')
   terminal('PASS_SHERYL_SHARED_BOUNDARY','Stopped before21:BC00 first instruction; no accepted phase/battle/reward executed.')
  end
 end)
end
emu.addMemoryCallback(guarded(function(a,v)
 if active and chain then need(a>=chain.cpu['cpu.sp']-6 and a<=chain.cpu['cpu.sp'],'non-save-stack private write '..string.format('%05X',a));count('chain_stack_writes')end
end,false),emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
for _,a in ipairs(c.forbidden)do cb(a,function()error('forbidden downstream/battle/reward '..string.format('%06X',a),0)end)end
emu.addEventCallback(guarded(function()
 if not active then return end
 local input={a=frame>=22 and frame<24,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 log('inputs.tsv',frame..'\t'..(input.a and'a'or''));emu.setInput(input,0,0)
end,false),emu.eventType.inputPolled)
emu.addEventCallback(guarded(function()if active then frame=frame+1;need(frame<40,'fixed40-frame boundary cap')end end,false),emu.eventType.endFrame)
