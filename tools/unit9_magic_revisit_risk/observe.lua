-- Two bounded prepared-field interactions. No ROM/CPU/event-result writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local phase='restore';local frames=0;local ready=nil;local started=nil;local returned=nil
local waitframe=nil;local waits=0;local npc_calls=0;local npc_returns=0;local gates=0
local root_entries=0;local original_fallback=0;local common15=0;local mutations=0
local idle_hits=0;local lastinput=nil;local baseline=nil;local setup_writes=0
local trace=assert(io.open(c.output..'/trace.tsv','w'))
local journal=assert(io.open(c.output..'/writes.tsv','w'))
local setup=assert(io.open(c.output..'/setup_writes.tsv','w'))
trace:write('frame\ttag\tpc\ta\tx\ty\tp\td\tdb\tsp\tslot\tB8B9\tAAAB\tflag3E3F\tindex10F5\tcounter1125\trequest_mode\trequest_flags\tscope\n')
journal:write('frame\taddress\tvalue\treported_next_pc\n');setup:write('address\tbefore\tafter\n')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function hex(s)return(s:gsub('.',function(x)return string.format('%02X',x:byte())end))end
local function cpu()return emu.getState()end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function slot()local b=0x129c+r(0x129b)*8;return string.format('%02X:%04X-%04X',r(b+2),rw(b),rw(b+3))end
local function log(tag)
 local s=cpu();trace:write(string.format('%d\t%s\t%06X\t%04X\t%04X\t%04X\t%02X\t%04X\t%02X\t%04X\t%s\t%02X\t%02X\t%02X\t%d\t%d\t%s\t%s\t%s\n',frames,tag,pc(s),s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],slot(),r(0x10f9),r(0x10f2),r(0x10bc),r(0x10f5),rw(0x1125),hex(raw(0x180a,2)),hex(raw(0x18f6,2)),hex(raw(0x1ff10,2))))
end
local function flushclose()trace:flush();journal:flush();setup:flush();trace:close();journal:close();setup:close()end
local function result(tag,why)
 return string.format('{"result":%q,"detail":%q,"case":%q,"frames":%d,"ready_frame":%d,"returned_frame":%d,"waits":%d,"npc_calls":%d,"npc_returns":%d,"gate_entries":%d,"proposal_entries":%d,"fallback03FA":%d,"common15":%d,"item_writes":%d,"post_return_idle_hits":%d,"setup_writes":%d}\n',tag,why or'',c.case,frames,ready or-1,returned or-1,waits,npc_calls,npc_returns,gates,root_entries,original_fallback,common15,mutations,idle_hits,setup_writes)
end
local function fail(why)
 if phase=='failed'or phase=='done'then return end
 phase='failed';local f=assert(io.open(c.output..'/failure.json','w'));f:write(result('FAIL',tostring(why)));f:flush();f:close()
 trace:flush();journal:flush();setup:flush();capture.finish(c.output,result('FAIL',tostring(why)),flushclose)
end
local function guarded(fn)return function(...)
 if phase=='failed'or phase=='done'then return end
 local ok,why=pcall(fn,...);if not ok then fail(why)end
end end
local function add(fn,kind,a,z)return emu.addMemoryCallback(guarded(fn),kind,a,z,emu.cpuType.snes,emu.memType.snesMemory)end
local function addw(fn,a,z)return emu.addMemoryCallback(guarded(fn),emu.callbackType.write,a,z,emu.cpuType.snes,emu.memType.snesWorkRam)end
local function stable()
 assert(raw(0x101d,124)==baseline.bag,'bag changed')
 assert(r(0x119d)==baseline.party,'party count changed')
 for i=0,baseline.party-1 do assert(raw(0x45+0x80*i,30)==baseline.equipment[i+1],'equipment changed')end
 for _,a in ipairs({0x10f9,0x10f2,0x10f5,0x10bc})do assert(r(a)==baseline[a],string.format('progress byte %04X changed',a))end
 assert(rw(0x1125)==baseline.counter,'counter changed');assert(raw(0x10bd,48)==baseline.flags,'flags40..9F changed')
end
local function finish()
 assert(returned and frames-returned>=60,'post-return60 frames')
 stable();assert(npc_calls==1 and npc_returns==1,'single interaction')
 assert(common15==0 and mutations==0,'no transaction');assert(idle_hits>0,'native field loop after return')
 assert(r(0x129b)==0 and r(0x1684)==0 and raw(0x1ff10,2)==string.rep('\0',2),'scope/depth/mode clear')
 assert(raw(0x180a,2)==string.rep('\0',2)and raw(0x18f6,2)==string.rep('\0',2),'request flags clear')
 assert((rw(0x15e0)&0xfff)==0xf9 and rw(0x100b)==0x4a75,'same field position')
 assert(gates==1,'one offer gate')
 if c.case=='repeat_decline'then assert(waits==2 and root_entries==1 and original_fallback==0,'reoffer and second refusal')
 else assert(waits==1 and root_entries==0 and original_fallback==1,'completed original03FA fallback')end
 log('PASS');phase='done';capture.capture(c.output,'final');capture.finish(c.output,result('PASS_PREPARED_REVISIT_INTERACTION'),flushclose)
end
local restore_token
restore_token=add(function()
 emu.removeMemoryCallback(restore_token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')),'load failed');f:close()
 f=assert(io.open(c.reference_ram,'rb'));local expected=f:read('*a');f:close();assert(raw(0,0x20000)==expected,'full restored WRAM')
 local s=cpu();for k,v in pairs(c.restore_cpu)do assert(s['cpu.'..k]==v,'restore CPU '..k)end
 assert(not s['cpu.emulationMode'],'native CPU');log('RESTORED')
 for _,w in ipairs(c.setup)do assert(r(w[1])==w[2],'setup before');setup:write(string.format('%05X\t%02X\t%02X\n',w[1],w[2],w[3]));emu.write(w[1],w[3],emu.memType.snesWorkRam);setup_writes=setup_writes+1 end
 setup:flush();baseline={bag=raw(0x101d,124),party=r(0x119d),equipment={},counter=rw(0x1125),flags=raw(0x10bd,48)}
 for _,a in ipairs({0x10f9,0x10f2,0x10f5,0x10bc})do baseline[a]=r(a)end
 for i=0,baseline.party-1 do baseline.equipment[i+1]=raw(0x45+0x80*i,30)end
 assert(r(0x10f9)==(c.case=='repeat_decline'and 0x1d or 0x3d),'setup stage')
 assert(r(0x10f2)==0x2d and r(0x10bc)==0 and r(0x10f5)==2 and rw(0x1125)==50,'catch-up false baseline')
 log('SETUP');capture.capture(c.output,'setup');phase='unwind'
end,emu.callbackType.exec,0,0xffffff)
add(function()
 if phase=='unwind'then
  local s=cpu();for k,v in pairs(c.idle_cpu)do assert(s['cpu.'..k]==v,'native unwind CPU '..k)end
  stable();ready=frames;phase='run';log('NATIVE_FIELD_READY')
 elseif phase=='run'and returned then idle_hits=idle_hits+1 end
end,emu.callbackType.exec,0x0180ce,0x0180ce)
add(function()if phase~='run'then return end;npc_calls=npc_calls+1;assert(npc_calls==1,'second NPC interaction');assert(cpu()['cpu.x']==0x2d0,'expected Mage02D0');started=frames;log('NPC_CALL')end,emu.callbackType.exec,0x01c0d6,0x01c0d6)
add(function()if phase~='run'then return end;npc_returns=npc_returns+1;returned=frames;waitframe=nil;stable();log('NPC_RETURN')end,emu.callbackType.exec,0x01c0da,0x01c0da)
add(function()
 if phase~='run'or waitframe or returned then return end
 local y=cpu()['cpu.y']&65535;local n=r(0x1616+y);if n<2 then return end
 waits=waits+1;assert(waits<=(c.case=='repeat_decline'and 2 or 1),'unexpected extra choice');waitframe=frames;log('CHOICE_'..waits);capture.capture(c.output,'choice_'..waits)
end,emu.callbackType.exec,0x00bada,0x00bada)
add(function()if phase=='run'then log('CHOICE_BRANCH')end end,emu.callbackType.exec,0x00b427,0x00b427)
add(function()if phase~='run'then return end;gates=gates+1;assert(rw(0x129c)==0xcf5d and r(0x129e)==0x1b,'choice2 targets03FA');log('MAGIC_GATE')end,emu.callbackType.exec,0x21e000,0x21e000)
add(function()
 if phase~='run'then return end
 local x=cpu()['cpu.x']&65535;log(string.format('RESOLVE_%04X',x));assert(x~=0x3f9,'wrong original branch')
 if x==0x3fa then original_fallback=original_fallback+1 end
end,emu.callbackType.exec,0x21e400,0x21e400)
add(function()
 if phase~='run'then return end
 local a=cpu()['cpu.a']&255;log(string.format('COMMON_%02X',a));if a==0x15 then common15=common15+1;error('unexpected common15 item removal')end
end,emu.callbackType.exec,0x00dd7c,0x00dd7c)
add(function()
 if phase~='run'then return end
 if r(0x129e)==0x22 then local p=rw(0x129c);if p==0xc000 then root_entries=root_entries+1;log('PROPOSAL_ENTRY')end;assert(p<0xc200 or p>=0xc3d7,'unexpected acceptance script')end
end,emu.callbackType.exec,0x00a0a5,0x00a0a5)
add(function()if phase=='run'and returned and frames-returned>=60 then finish()end end,emu.callbackType.exec,0x00893b,0x00893b)
local function changed(a,v)
 if phase~='run'and phase~='unwind'then return end
 journal:write(string.format('%d\t%05X\t%02X\t%06X\n',frames,a,v,pc(cpu())))
end
addw(function(a,v)changed(a,v);if phase=='run'or phase=='unwind'then mutations=mutations+1;error('inventory write')end end,0x101d,0x1098)
for i=0,c.party_count-1 do addw(function(a,v)changed(a,v);if phase=='run'or phase=='unwind'then mutations=mutations+1;error('equipment write')end end,0x45+0x80*i,0x62+0x80*i)end
for _,range in ipairs({{0x10bc,0x10ec},{0x10f2,0x10f2},{0x10f5,0x10f5},{0x10f9,0x10f9},{0x1125,0x1126}})do addw(changed,range[1],range[2])end
emu.addEventCallback(guarded(function()
 if phase=='restore'then return end
 local input={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if phase=='run'and not returned then
  if not started then local t=frames-ready;input.a=t>=8 and t<10
  elseif waitframe then local t=frames-waitframe;input.down=t>=8 and t<10;input.a=t>=28 and t<30;if t>=42 then waitframe=nil end
  else input.a=frames-started>=15 and (frames-started)%30<2 end
 end
 local tag=input.down and'down'or(input.a and'a'or'none');if tag~=lastinput then lastinput=tag;log('INPUT_'..tag)end
 emu.setInput(input,0,0)
end),emu.eventType.inputPolled)
emu.addEventCallback(guarded(function()
 if phase=='restore'then return end;frames=frames+1
 if frames>=c.frame_cap then
  local token;token=add(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fail('frame cap1200')end,emu.callbackType.exec,0,0xffffff)
 end
end),emu.eventType.endFrame)
