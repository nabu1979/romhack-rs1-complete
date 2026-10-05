-- One sound96 native-driver audition, with two explicit request parameter writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local active=false;local frames=0;local pumps=0;local requested=0;local returned=0;local accepted=0;local kon=0;local dspreg=0;local setup_writes=0
local trace=assert(io.open(c.output..'/trace.tsv','w'));trace:write('tag\tframe\tpumps\tpc\tvalue\n')
local setup=assert(io.open(c.output..'/setup.tsv','w'));setup:write('address\tbefore\tafter\tpc\n')
local function write(n,b)local f=assert(io.open(c.output..'/'..n,'wb'));f:write(b);f:close()end
local function read(a,k)return emu.read(a,k or emu.memType.spcRam)end
local function r(a)return read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function log(tag,value)local s=emu.getState();trace:write(string.format('%s\t%d\t%d\t%06X\t%s\n',tag,frames,pumps,pc(s),tostring(value or'')))end
local function dump(n,k,size)local t={}for i=0,size-1 do t[#t+1]=string.char(read(i,k))end;write(n,table.concat(t))end
local function snapshot(name)
 dump(name..'.spcram',emu.memType.spcRam,65536);dump(name..'.dsp',emu.memType.spcDspRegisters,128)
 local t={}for k,v in pairs(emu.getState())do if k:match('^spc%.')then t[#t+1]=string.format('%q:%s',k,type(v)=='string'and string.format('%q',v)or tostring(v))end end;table.sort(t);write(name..'.registers.json','{'..table.concat(t,',')..'}\n')
end
local function safe(fn)return function(...)
 local ok,err=pcall(fn,...)
 if not ok then active=false;write('FAIL.json',string.format('{"result":"FAIL","reason":%q,"frames":%d,"pumps":%d,"observer_setup_writes":%d}\n',tostring(err),frames,pumps,setup_writes));trace:flush();setup:flush();emu.stop()end
end end
local function cb(a,fn)emu.addMemoryCallback(safe(function()if active then fn()end end),emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(safe(function()if active then frames=frames+1;assert(frames<=32,'frame cap')end end),emu.eventType.endFrame)
emu.addEventCallback(function()if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
cb(0x008003,function()pumps=pumps+1;assert(pumps<=20,'pump cap')end)
cb(0x048004,function()
 requested=requested+1;assert(requested==1 and r(0x1700)==1 and r(0x1701)==c.ident and r(0x1702)==0x11 and r(0x1703)==0xf8,'exact native0B request')
 assert(c.ident==0x96 and setup_writes==0,'single source-derived audition')
 log('FIELD_PACKET_BEFORE_SETUP','019611F8')
 for _,change in ipairs({{0x1702,0x0f},{0x1703,0x2f}})do
  local a,v=change[1],change[2];setup:write(string.format('%05X\t%02X\t%02X\t%06X\n',a,r(a),v,pc(emu.getState())));emu.write(a,v,emu.memType.snesWorkRam);setup_writes=setup_writes+1;assert(r(a)==v,'parameter write observed')
 end
 assert(r(0x1700)==1 and r(0x1701)==0x96 and r(0x1702)==0x0f and r(0x1703)==0x2f,'actual selected packet')
 setup:flush();log('NATIVE_REQUEST','01960F2F')
end)
cb(0x01c0c3,function()returned=returned+1;assert(returned==1 and requested==1,'native driver return');log('NATIVE_DRIVER_RETURN')end)
emu.addMemoryCallback(safe(function()
 if not active or requested==0 then return end
 accepted=accepted+1;assert(accepted==1 and read(0xa0)==(c.ident&0x7f),'one selected native SPC effect')
 assert(read(0xa1)==0x0f and read(0xa2)==0x2f,'SPC received selected request parameters');assert(read(0x8f)~=0,'native effect allocated voice');log('SPC_ACCEPTED',read(0x8f));snapshot('accepted')
end),emu.callbackType.exec,0x15f6,0x15f6,emu.cpuType.spc,emu.memType.spcMemory)
emu.addMemoryCallback(function(a,v)dspreg=v&127 end,emu.callbackType.write,0xf2,0xf2,emu.cpuType.spc,emu.memType.spcMemory)
emu.addMemoryCallback(function(a,v)
 if active and accepted==1 and dspreg==0x4c and v&0xf0~=0 then kon=kon+1;log('NATIVE_EFFECT_KON',v)end
end,emu.callbackType.write,0xf3,0xf3,emu.cpuType.spc,emu.memType.spcMemory)
cb(0x00a0a5,function()
 local ptr=rw(0x129c);assert(ptr>=0xc354 and ptr<=0xc358 and rw(0x129f)==0xc379,'unused tail scope')
 if ptr~=0xc358 then return end
 local s=emu.getState();assert(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'normal interpreter return')
 assert(requested==1 and returned==1 and accepted==1 and kon>0 and pumps==18 and setup_writes==2,'actual native effect acceptance and playback')
 log('NORMAL_RETURN');snapshot('final');active=false
 write('result.json',string.format('{"result":"NATIVE96_SOURCE_PACKET_CAPTURED","id":%d,"request_hex":"01960F2F","field_packet_before_setup":"019611F8","frames":%d,"pumps":%d,"requests":%d,"driver_returns":%d,"SPC_acceptances":%d,"native_upper_voice_KON_records":%d,"stop_pc":%d,"sp":%d,"observer_game_writes":2,"observer_setup_writes":2,"actual_DarkWeb_battle_executed":false,"effect_end_proven":false,"cross_ROM_unused_tail_compatibility":true,"own_ROM_prefix_claim":false}\n',c.ident,frames,pumps,requested,returned,accepted,kon,pc(s),s['cpu.sp']));trace:flush();trace:close();setup:flush();setup:close();emu.stop()
end)
local token;token=emu.addMemoryCallback(safe(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();local s=emu.getState()
 assert(pc(s)==0x21e1b4 and s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'entry seam ABI')
 assert(rw(0x129c)==0xc354 and rw(0x129f)==0xc379,'unfetched tail')
 f=assert(io.open(c.ram,'rb'));local expected=f:read('*a');f:close();assert(#expected==0x20000)
 for a=0,0x1ffff do assert(r(a)==expected:byte(a+1),'exact entry RAM')end
 assert(emu.getMemorySize(emu.memType.spcRam)==65536 and emu.getMemorySize(emu.memType.spcDspRegisters)==128,'native SPC/DSP API')
 snapshot('entry');dspreg=read(0xf2,emu.memType.spcMemory)&127;log('ENTRY');active=true
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
