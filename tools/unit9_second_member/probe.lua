-- Only controller input after restore, except separately declared item fixture.
local cfg=dofile(assert(os.getenv('RS1_SECOND_MEMBER_JOB')))
local phase='restore';local frame=0;local rows={};local writes={};local setups={};local started=cfg.resume_choice and 0 or nil
local wait=cfg.resume_choice and 0 or nil;local ended=nil;local talk=nil;local lastparty=nil;local roots={};local count={npc=0,returns=0,choices=0,battles=0,awards=0,stores=0,classifiers=0}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function file(n,b)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(b);f:close()end
local function cs(s)local t={}for _,k in ipairs({'k','pc','a','x','y','ps','d','dbr','sp','cycleCount'})do t[#t+1]=k..'='..tostring(s['cpu.'..k])end;return table.concat(t,'\t')end
local function log(tag,extra)local sl=0x129c+r(0x129b)*8;rows[#rows+1]=string.format('%d\t%s\t%s\tparty=%d\tpos=%s\tmap=%s\tB8B9=%02X\tslot=%s\tscope=%s\tcontext=%s\tlegacy=%02X\tdepth=%02X\tmode=%02X\t%s\n',frame,tag,cs(emu.getState()),r(0x119d),raw(0x100b,2),raw(0x15e0,2),r(0x10f9),raw(sl,5),raw(0x1ff10,2),raw(0x1ff00,16),r(0x1ff41),r(0x129b),r(0x1684),extra or'')end
local function snap(n)
 file(n..'.mss',emu.createSavestate());local t={}for i=0,0x1ffff do t[#t+1]=string.char(r(i))end;file(n..'.ram',table.concat(t));file(n..'.png',emu.takeScreenshot());file(n..'.state',cs(emu.getState()))
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function flush()file('trace.tsv',table.concat(rows));file('native_party_writes.tsv',table.concat(writes));file('setup.tsv',table.concat(setups))end
local function finish(why)phase='saving';log('FINAL',why);snap('final');flush();local t={}for k,v in pairs(count)do t[#t+1]='"'..k..'":'..v end;table.sort(t);file('result.json','{"result":"'..why..'","frames":'..frame..',"party":'..r(0x119d)..','..table.concat(t,',')..'}\n');phase='done';emu.stop()end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 if cfg.party then assert(r(0x119d)==cfg.party,'wrong genuine party count')end
 for _,v in ipairs(cfg.fixture or{})do assert((v[1]>=0x45 and v[1]<0x63)or(v[1]>=0xc5 and v[1]<0xe3)or(v[1]>=0x101d and v[1]<0x109d)or v[1]==0x10f9,'fixture scope');setups[#setups+1]=string.format('%05X\t%02X\t%02X\n',v[1],r(v[1]),v[2]);emu.write(v[1],v[2],emu.memType.snesWorkRam)end
 phase='run';lastparty=r(0x119d);log('SETUP');snap('setup');flush()
end)
emu.addMemoryCallback(function(a,v)if phase=='run'then writes[#writes+1]=string.format('%d\t%05X\t%02X\t%s\n',frame,a,v,cs(emu.getState()))end end,emu.callbackType.write,0x119d,0x119d,emu.cpuType.snes,emu.memType.snesWorkRam)
emu.addMemoryCallback(function(a,v)if phase=='run'and cfg.observe_join then writes[#writes+1]=string.format('%d\t%05X\t%02X\t%s\n',frame,a,v,cs(emu.getState()))end end,emu.callbackType.write,0x80,0xff,emu.cpuType.snes,emu.memType.snesWorkRam)
for addr,name in pairs({[0x01c0d6]='NPC_CALL',[0x00980c]='NATIVE_DIALOGUE',[0x01c0da]='NPC_RETURN',[0x028000]='BATTLE_ENTRY',[0x21c200]='AWARD_ENTRY',[0x21be56]='STORE_ENTRY',[0x00a01a]='RESOLVER'})do emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='NPC_CALL'then started=frame;count.npc=count.npc+1;snap('npc_call')end
 if name=='NATIVE_DIALOGUE'then snap('native_dialogue')end
 if name=='NPC_RETURN'then count.returns=count.returns+1;ended=frame;snap('npc_return')end
 if name=='BATTLE_ENTRY'then count.battles=count.battles+1;ended=frame;log('UNEXPECTED_BATTLE')end
 if name=='AWARD_ENTRY'then count.awards=count.awards+1 end
 if name=='STORE_ENTRY'then count.stores=count.stores+1 end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
if cfg.classifier then emu.addMemoryCallback(function()if phase=='run'then count.classifiers=count.classifiers+1;log('CLASSIFIER_ENTRY');snap('classifier_entry')end end,emu.callbackType.exec,cfg.classifier,cfg.classifier,emu.cpuType.snes,emu.memType.snesMemory)end
if cfg.classifier_return then emu.addMemoryCallback(function()if phase=='run'then log('CLASSIFIER_RETURN');snap('classifier_return')end end,emu.callbackType.exec,cfg.classifier_return,cfg.classifier_return,emu.cpuType.snes,emu.memType.snesMemory)end
if cfg.scan_found then emu.addMemoryCallback(function()if phase=='run'then local s=emu.getState();log('SCAN_FOUND','stone='..string.format('%02X',r(s['cpu.d']+0x2a))..' scan_x='..string.format('%04X',s['cpu.x']))end end,emu.callbackType.exec,cfg.scan_found,cfg.scan_found,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()
 if phase~='run'or wait or not started then return end;local s=emu.getState();local n=r(0x1616+(s['cpu.y']&65535));if n~=2 then return end
 wait=frame;count.choices=count.choices+1;log('CHOICE_WAIT');snap('choice_wait');flush()
end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
local function sheryl()for i=0,math.min(r(0x187c),31)-1 do if r(0x145d+i)==0x48 and rw(0x147c+i*2)==255 then return 0x1127+i*2 end end end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not ended then
  if cfg.front_a and not started then local a=sheryl();if not talk and a and frame>=70 and r(a)==r(0x100b)and r(a+1)+2==r(0x100c)then talk=frame;log('FRONT_A','sheryl='..raw(a,2))end;if talk and frame-talk<2 then inp.a=true end end
  for _,p in ipairs(cfg.inputs or{})do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
  if cfg.dialogue and started then
   if wait then local t=frame-wait;if cfg.choose_lower then inp.down=t>=8 and t<10;inp.a=(t>=22 and t<24)or(cfg.advance_after_choice and t>=45 and t%30<2)end
   else inp.a=frame-started>=15 and(frame-started)%30<2 end
  end
 end
 for k,v in pairs(inp)do if v then log('INPUT_'..k)end end;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 if lastparty~=r(0x119d)then lastparty=r(0x119d);log('PARTY_CHANGED')end
 local reason=nil;if ended and frame-ended>=60 then reason='FIELD_RETURN'elseif cfg.stop_choice and wait and frame-wait>=30 then reason='CHOICE_WAIT'elseif frame>=cfg.frames then reason='FRAME_BOUNDARY'end
 if reason then phase='pending';later(function()finish(reason)end)end
end,emu.eventType.endFrame)
