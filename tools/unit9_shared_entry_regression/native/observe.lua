-- Bounded native shared-entry regression. No emu.write or CPU state injection.
local c=dofile(assert(os.getenv('RS1_SHARED_JOB')))
local capture=dofile(c.capture_helper)
local phase='restore';local frame=0;local active=false;local failed=false;local stopped=false;local in_exec=false;local capturing=false
local ready=nil;local talk=nil;local started=nil;local waited=nil;local returned=nil;local chain=nil;local baseline=nil
local counts={};local snapshots={};local files={};local requested=nil;local lastinput=nil
local rejection_guard=nil
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function hex(s)return(s:gsub('.',function(x)return string.format('%02X',x:byte())end))end
local function cpu()return emu.getState()end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function need(v,m)if not v then error(m,0)end end
local function count(k)counts[k]=(counts[k]or 0)+1;return counts[k]end
local function file(n)if not files[n]then files[n]=assert(io.open(c.output..'/'..n,'w'));files[n]:setvbuf('full',65536)end;return files[n]end
local function log(n,t)file(n):write(t..'\n')end
local function flush()for _,f in pairs(files)do f:flush()end end
local function jsonstr(s)return '"'..tostring(s):gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n'):gsub('\r','\\r'):gsub('\t','\\t')..'"'end
local function mark(tag)
 local s=cpu();local i=r(0x15f9)
 log('boundaries.tsv',string.format('%s\tframe=%d\tchain=%d\tpc=%06X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tslot=%s\tscope=%s\tB8B9=%02X\tpos=%s\tmap=%s\tnpc=%02X\tkind=%02X\tevent=%04X\tchoice=%02X\tlive=%s',tag,frame,counts.chains or 0,pc(s),s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],hex(raw(0x129b,6)),hex(raw(0x1ff10,2)),r(0x10f9),hex(raw(0x100b,2)),hex(raw(0x15e0,2)),i,r(0x145d+i),rw(0x147c+2*i),r(0x1614+s['cpu.y']),hex(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']))))
end
local function snap(name)
 need(in_exec,'capture requires exec callback');need(not snapshots[name],'duplicate capture '..name);snapshots[name]=true;flush();capturing=true;local data=capture.capture(c.output,name);capturing=false;return data
end
local function result(tag,detail)
 local t={}for k,v in pairs(counts)do t[#t+1]=jsonstr(k)..':'..v end;table.sort(t)
 return string.format('{"result":%s,"detail":%s,"case":%s,"variant":%s,"frames":%d,"ready_frame":%d,"talk_frame":%d,"wait_frame":%d,"return_frame":%d,"counts":{%s}}\n',jsonstr(tag),jsonstr(detail or''),jsonstr(c.case),jsonstr(c.variant),frame,ready or-1,talk or-1,waited or-1,returned or-1,table.concat(t,','))
end
local function terminal(tag,detail)
 if stopped then return end;stopped=true;active=false;mark(tag);snap(tag=='PASS_BOUNDED_SHARED_ENTRY'and'final'or'failure')
 capture.finish(c.output,result(tag,detail),function()for _,f in pairs(files)do f:flush();f:close()end end)
end
local function fail(why)
 if failed or stopped then return end;failed=true;phase='failed';flush();local f=assert(io.open(c.output..'/failure.json','w'));f:write(result('FAIL',why));f:flush();f:close()
 if in_exec then terminal('FAIL',why)else
  local token;token=emu.addMemoryCallback(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);in_exec=true;terminal('FAIL',why);in_exec=false end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end
end
local function guarded(fn,exec)return function(...)
 if failed or stopped or capturing then return end;local old=in_exec;in_exec=exec or false;local ok,why=pcall(fn,...);if not ok then fail(tostring(why))end;in_exec=old
end end
local function later(fn)local token;token=emu.addMemoryCallback(guarded(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,true),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function cb(addr,fn)emu.addMemoryCallback(guarded(function()if active then fn()end end,true),emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
local function stable()
 need(raw(0x101d,128)==baseline.bag and raw(0x45,30)==baseline.equipment,'inventory/equipment unchanged')
 need(raw(0x10bc,66)==baseline.progress and rw(0x1125)==baseline.counter and r(0x119d)==1,'native progression unchanged')
 need((rw(0x15e0)&0xfff)==0xaa and rw(0x100b)==0x0562,'native mapAA position unchanged')
 need(r(0x1684)==0,'no battle mode')
end
local function samechain(tag,expected)
 need(chain and chain.next==expected,'ordered private delegation '..tag)
 local s=cpu();for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do need(s['cpu.'..k]==chain.cpu['cpu.'..k],'delegate CPU '..tag..' '..k)end
 need(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==chain.live,'delegate live stack '..tag)
 need(raw(0x129b,6)==chain.slot and raw(0x1ff10,2)==chain.scope,'delegate owner/scope '..tag)
 mark(tag);chain.next=expected+1
end
later(function()
 local f=assert(io.open(c.state,'rb'));need(emu.loadSavestate(f:read('*a')),'load pinned state');f:close();f=assert(io.open(c.reference_ram,'rb'));local reference=f:read('*a');f:close()
 need(raw(0,0x20000)==reference,'full restored WRAM');local s=cpu();for k,v in pairs(c.restore_cpu)do need(s['cpu.'..k]==v,'restore CPU '..k)end;need(not s['cpu.emulationMode'],'native CPU')
 baseline={bag=raw(0x101d,128),equipment=raw(0x45,30),progress=raw(0x10bc,66),counter=rw(0x1125)}
 need(raw(0x1ff00,18)==string.rep('\0',18),'quiescent inherited scope');mark('RESTORED');snap('setup');phase='unwind';active=true
end)
cb(0x0180ce,function()
 if phase=='unwind'then
  local s=cpu();for k,v in pairs(c.idle_cpu)do need(s['cpu.'..k]==v,'native unwind CPU '..k)end
  stable();ready=frame;phase='field';mark('NATIVE_FIELD_READY')
 elseif returned then count('post_return_idle')end
end)
cb(0x01c0d6,function()
 need(ready and not started and count('npc_calls')==1,'one native NPC call');stable();started=frame;phase='dialogue'
 if c.case=='native_nearest'then need(r(0x15f9)==11 and r(0x1468)==0x45 and rw(0x1492)==0x206 and cpu()['cpu.x']==0x206,'nearest actor0B/kind45/event0206')
 else need(r(0x15f9)==24 and r(0x1475)==0x48 and rw(0x14ac)==0xff and cpu()['cpu.x']==0xff,'Sheryl actor18/kind48/event00FF');need(raw(0x1157,2)==string.char(0x62,7),'Sheryl aligned')end
 mark('NPC_CALL');snap('npc_call')
end)
cb(0x00980c,function()count('native_dialogue');mark('NATIVE_DIALOGUE');if not snapshots.native_dialogue then snap('native_dialogue')end end)
cb(0x21c500,function()count('sheryl_wrapper');mark('SHERYL_WRAPPER')end)
cb(0x21e100,function()
 need(not chain,'no nested private bridge');local s=cpu();need(s['cpu.sp']>=0x1e00 and s['cpu.sp']<0x2000,'known native stack range')
 count('chains');chain={cpu=s,live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']),slot=raw(0x129b,6),scope=raw(0x1ff10,2),next=1,writes=0};mark('PRIVATE_ENTRY')
 if not snapshots.chain_entry then snap('chain_entry')end
end)
cb(c.bridge_entry,function()samechain('BRIDGE_ENTRY',1);count('bridge_entries')end)
for i,a in ipairs({0x21dd00,0x21d200,0x21e800,0x21bc00})do
 cb(a,function()
  samechain(({'DELEGATE_DD00','DELEGATE_D200','DELEGATE_E800','DELEGATE_BC00'})[i],i+1);count('delegate_'..string.format('%04X',a&65535))
  if i==4 then need(chain.writes>0,'observed stack saves');count('verified_chains');if not snapshots.chain_exit then snap('chain_exit')end;chain=nil end
 end)
end
emu.addMemoryCallback(guarded(function(a,v)
 if not active then return end
 if chain then need(a>=chain.cpu['cpu.sp']-6 and a<=chain.cpu['cpu.sp'],'private chain non-save-stack write '..string.format('%05X',a));chain.writes=chain.writes+1;count('chain_stack_writes')end
 if rejection_guard then need(a>=rejection_guard.cpu['cpu.sp']-6 and a<=rejection_guard.cpu['cpu.sp'],'rejection guard non-save-stack write '..string.format('%05X',a));count('guard_stack_writes')end
end,false),emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
cb(0x00a0a5,function()
 if r(0x129e)==0x22 and rw(0x129c)>=0xba00 and rw(0x129c)<0xbb00 and not snapshots.sheryl_root then count('sheryl_roots');mark('SHERYL_ROOT');snap('sheryl_root')end
end)
cb(0x00bada,function()
 if c.case=='sheryl_decline'and not waited and raw(0x1ff10,2)==string.char(0x5a,1)and r(0x1616+cpu()['cpu.y'])==2 then
  need(started and snapshots.sheryl_root,'native Sheryl choice lineage');waited=frame;count('choice_waits');mark('CHOICE_WAIT');snap('choice_wait')
 end
end)
cb(0x00b427,function()
 need(count('choice_branches')==1,'one native choice branch');local y=cpu()['cpu.y']
 need(r(0x1615+y)==0 and r(0x1616+y)==2,'uncancelled two-option choice')
 if c.case=='native_nearest'then
  need(r(0x1614+y)==0 and raw(0x129b,6)==string.char(0,0xb2,0x9e,0x1b,0x1e,0x9f)and raw(0x1ff10,2)==string.char(0,0),'exact upper native return choice')
 else need(waited and r(0x1614+y)==1,'native Sheryl decline choice01')end
 mark('CHOICE_BRANCH')
end)
cb(0x21c200,function()
 need(c.case=='sheryl_decline'and waited and counts.choice_branches==1 and count('rejection_guard_calls')==1,'one Sheryl decline postcheck')
 need(raw(0x1ff10,2)==string.char(0x5a,1),'declined phase01 must deny award');local s=cpu()
 rejection_guard={cpu=s,live=raw(s['cpu.sp']+4,0x1ffc-s['cpu.sp'])};mark('REJECTION_GUARD_ENTRY')
end)
cb(0x21bd04,function()
 need(rejection_guard and count('rejection_guard_returns')==1,'one rejection guard return');local s=cpu();local old=rejection_guard.cpu
 need((s['cpu.a']&255)==0 and s['cpu.sp']==old['cpu.sp']+3,'rejection A0/RTL')
 for _,k in ipairs({'x','y','d','dbr','emulationMode'})do need(s['cpu.'..k]==old['cpu.'..k],'rejection guard CPU '..k)end
 need((s['cpu.ps']&0x7d)==(old['cpu.ps']&0x7d),'rejection guard P except NZ')
 need(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==rejection_guard.live and raw(0x1ff10,2)==string.char(0x5a,1),'rejection live stack/scope')
 mark('REJECTION_GUARD_RETURN');rejection_guard=nil
end)
cb(0x01c0da,function()
 need(started and count('npc_returns')==1,'one native NPC return');need(not chain,'chain completed before NPC return');stable();returned=frame;phase='returned';mark('NPC_RETURN');snap('npc_return')
end)
for _,a in ipairs(c.forbidden)do cb(a,function()error('forbidden magic/battle/reward entry '..string.format('%06X',a),0)end)end
local function finish()
 stable();need(started and returned and frame-returned>=60 and(counts.post_return_idle or 0)>0,'60 returned field frames')
 need(counts.npc_calls==1 and counts.npc_returns==1 and(counts.chains or 0)>0 and counts.chains==counts.verified_chains,'complete shared chain')
 need(raw(0x1ff00,18)==string.rep('\0',18)and r(0x129b)==0 and rw(0x180a)==0 and rw(0x18f6)==0,'quiescent returned field')
 if c.case=='native_nearest'then need(counts.native_dialogue==1 and not counts.sheryl_roots and counts.choice_branches==1 and not counts.rejection_guard_calls,'native nearest outcome')
 else need(counts.sheryl_wrapper==1 and counts.sheryl_roots==1 and counts.choice_waits==1 and counts.choice_branches==1 and counts.rejection_guard_calls==1 and counts.rejection_guard_returns==1 and not rejection_guard,'Sheryl decline outcome')end
 terminal('PASS_BOUNDED_SHARED_ENTRY')
end
emu.addEventCallback(guarded(function()
 if not active or not ready then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not returned then
  if c.case=='native_nearest'then inp.right=frame>=30 and frame<32
  elseif not talk and not started and frame>=70 and rw(0x1157)==0x0762 then talk=frame;mark('FRONT_A')end
  if c.case=='sheryl_decline'and talk and frame-talk<2 then inp.a=true end
  if started then
   if waited then local t=frame-waited;inp.down=t>=8 and t<10;inp.a=t>=22 and t<24
   else inp.a=frame-started>=15 and(frame-started)%30<2 end
  end
 end
 local keys={}for _,k in ipairs({'up','down','left','right','a'})do if inp[k]then keys[#keys+1]=k end end;local key=table.concat(keys,'+')
 if key~=lastinput then log('inputs.tsv',frame..'\t'..key);lastinput=key end;emu.setInput(inp,0,0)
end,false),emu.eventType.inputPolled)
emu.addEventCallback(guarded(function()
 if not active then return end;frame=frame+1
 if returned and frame-returned>=60 then need(not requested,'one terminal request');requested=true;later(finish)
 elseif frame>=c.frame_cap then error('frame cap reached without outcome',0)end
end,false),emu.eventType.endFrame)
