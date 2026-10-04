-- Natural approach/choice and native music observer. No music/SPC/port/PC writes.
-- Only declared initial equipment/combat fixture or guard mutations are allowed.
local cfg=dofile(assert(os.getenv('RS1_SHERAHA_MUSIC_JOB')))
local phase='restore';local frame=0;local rows={};local setups={};local index=0;local active=nil
local dispatched=false;local guarded=false;local wait=nil;local started=nil;local talk=nil;local ended=nil;local battle=nil;local reset=nil;local inwrapper=false
local counts={battle=0,wrapper=0,npc=0,award=0,store=0,cleanup=0,reset=0};local wrwrites={}
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function file(n,b)local f=assert(io.open(cfg.output..'/'..n,'wb'));f:write(b);f:close()end
local function dump(n,kind,size)local t={}for i=0,size-1 do t[#t+1]=string.char(emu.read(i,kind))end;file(n,table.concat(t))end
local function cs(s)local t={}for _,k in ipairs({'k','pc','a','x','y','ps','d','dbr','sp','cycleCount'})do t[#t+1]=k..'='..tostring(s['cpu.'..k])end;return table.concat(t,'\t')end
local function log(tag,extra)
 local sl=0x129c+r(0x129b)*8;local vp=rw(0x1658)
 rows[#rows+1]=string.format('%d\t%d\t%s\t%s\trequest=%s\tvm=%s\tvstack=%04X\tvtop=%04X\towner=%s\tscope=%s\tcontext=%s\tlegacy=%02X\tcommand=%s\tlocalmusic=%02X\tfieldmusic=%02X\tB8B9=%02X\tpos=%s\tresult=%04X\thero=%d\tenemy=%d\tmaxenemy=%d\tmode=%02X\tdepth=%02X\t%s\n',index,frame,tag,cs(emu.getState()),raw(0x1700,16),raw(0x126f,3),vp,rw((vp-2)&65535),raw(sl,5),raw(0x1ff10,2),raw(0x1ff00,16),r(0x1ff41),raw(0x15f0,2),r(0x13f6),r(0x1121),r(0x10f9),raw(0x100b,2),rw(0x15f2),rw(0x1600e),rw(0x1700e),rw(0x17010),r(0x1684),r(0x129b),extra or'')
end
local function snap(n)
 file(n..'.mss',emu.createSavestate());dump(n..'.ram',emu.memType.snesWorkRam,0x20000);dump(n..'.spcram',emu.memType.spcRam,0x10000);dump(n..'.dsp',emu.memType.spcDspRegisters,128)
 local t={}for k,v in pairs(emu.getState())do if k:match('^cpu%.')or k:match('^spc%.')then t[#t+1]=k..'='..tostring(v)..'\n'end end;table.sort(t);file(n..'.state',table.concat(t))
end
local function later(fn)local cb;cb=emu.addMemoryCallback(function()emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local function flush()file('trace.tsv',table.concat(rows));file('setup.tsv',table.concat(setups));file('wrapper_writes.tsv',table.concat(wrwrites))end
local function finish(reason,existing)
 phase='saving';log('FINAL',reason);if existing then for _,ext in ipairs({'.mss','.ram','.spcram','.dsp','.state'})do local f=assert(io.open(cfg.output..'/'..existing..ext,'rb'));file('final'..ext,f:read('*a'));f:close()end else snap('final')end;file('final.png',emu.takeScreenshot());flush()
 local t={}for k,v in pairs(counts)do t[#t+1]=string.format('"%s":%d',k,v)end;table.sort(t)
 file('result.json',string.format('{"result":"%s","frames":%d,"requests":%d,"active":%s,%s}\n',reason,frame,index,active and'true'or'false',table.concat(t,',')));phase='done';emu.stop()
end
local function w(a,v,label)setups[#setups+1]=string.format('%d\t%s\t%05X\t%02X\t%02X\n',frame,label,a,r(a),v&255);emu.write(a,v&255,emu.memType.snesWorkRam)end
local function ww(a,v,label)w(a,v,label);w(a+1,v>>8,label)end
later(function()
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 snap('restored')
 if cfg.equipment then for i,v in ipairs(cfg.equipment)do w(0x44+i,v,'initial_equipment')end end
 if cfg.combat_setup then
  assert(rw(0x17010)==40000 and r(0x1ff11)==5,'Initialized scoped battle required')
  ww(0x1600e,cfg.mode=='defeat'and 1 or 999,'combat_fixture');ww(0x16010,999,'combat_fixture')
  for k=0,7 do local v=k==3 and 4 or 99;w(0x16016+k,v,'combat_fixture');w(0x1601e+k,v,'combat_fixture')end
  w(0x16054,15,'combat_fixture');ww(0x1700e,cfg.mode=='victory'and 50 or 40000,'combat_fixture');w(0x1ff08,83,'combat_rng');w(0x1ff09,9,'combat_rng')
 end
 if cfg.mutations then for _,v in ipairs(cfg.mutations)do w(v[1],v[2],'isolated_guard')end end
 phase='run';log('RESTORED');snap('setup');flush()
end)
if cfg.wrapper then emu.addMemoryCallback(function()if phase=='run'then inwrapper=true;counts.wrapper=counts.wrapper+1;log('WRAPPER_ENTRY');snap('wrapper'..counts.wrapper..'_entry')end end,emu.callbackType.exec,cfg.wrapper,cfg.wrapper,emu.cpuType.snes,emu.memType.snesMemory)end
if cfg.wrapper then emu.addMemoryCallback(function(a,v)if inwrapper then wrwrites[#wrwrites+1]=string.format('%d\t%05X\t%02X\t%s\n',counts.wrapper,a,v,cs(emu.getState()))end end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam) end
-- Authentic VM native-call boundary, before the ROM target is decoded.
emu.addMemoryCallback(function()if phase=='run'and not dispatched and r(0x1271)==0x1d and rw(0x126f)>=0xd39c and rw(0x126f)<=0xd3a0 and rw((rw(0x1658)-2)&65535)==0x80bc then dispatched=true;log('NATIVE_DISPATCH');snap('native_dispatch')end end,emu.callbackType.exec,0x00dfd4,0x00dfd4,emu.cpuType.snes,emu.memType.snesMemory)
-- Isolated negative tests mutate guards after native stub target was obtained from ROM.
emu.addMemoryCallback(function()if phase=='run'and cfg.guard_at_stub and not guarded then guarded=true;for _,v in ipairs(cfg.guard_at_stub)do w(v[1],v[2],'isolated_guard_after_dispatch')end;log('GUARD_MUTATION');snap('guard_mutation')end end,emu.callbackType.exec,0x0016b2,0x0016b2,emu.cpuType.snes,emu.memType.snesMemory)
for addr,name in pairs({[0x0481ce]='SEQUENCE',[0x048256]='SAMPLES',[0x0484c6]='METADATA',[0x048538]='TERMINATE'})do emu.addMemoryCallback(function()if active then active.markers[#active.markers+1]=string.format('%s\t%d\t%d\n',name,#active.writes/2,#active.reads/2);log(name)end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
for addr,name in pairs({[0x13ce]='MUSIC',[0x1863]='DISPATCH',[0x18a1]='COPY2',[0x1883]='COPY3',[0x18d8]='MOVE'})do emu.addMemoryCallback(function()if active then active.spc[name]=(active.spc[name]or 0)+1 end end,emu.callbackType.exec,addr,addr,emu.cpuType.spc,emu.memType.spcMemory)end
emu.addMemoryCallback(function(a,v)if active then active.writes[#active.writes+1]=string.char(a&3);active.writes[#active.writes+1]=string.char(v&255)end end,emu.callbackType.write,0x042140,0x042143,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function(a,v)if active then active.readcount=active.readcount+1;local p=a&3;if active.lastread[p]~=v then active.lastread[p]=v;active.reads[#active.reads+1]=string.char(p);active.reads[#active.reads+1]=string.char(v&255)end end end,emu.callbackType.read,0x042140,0x042143,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()
 if phase~='run'then return end
 inwrapper=false;assert(not active,'Nested native service');index=index+1;local sp=emu.getState()['cpu.sp'];local ret=((rw(sp+1)+1)&65535)|(r(sp+3)<<16)
 log('BEFORE','return='..string.format('%06X',ret));snap(string.format('request%02d_before',index));flush()
 if cfg.stop_native then finish('NATIVE_SERVICE_ENTRY',string.format('request%02d_before',index));return end
 active={writes={},reads={},markers={},readcount=0,lastread={},spc={}}
 local cb;cb=emu.addMemoryCallback(function()
  if not active or emu.getState()['cpu.sp']~=sp+3 then return end
  emu.removeMemoryCallback(cb,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
  log('RETURN');snap(string.format('request%02d_return',index));local p=string.format('request%02d',index)
  file(p..'_writes.bin',table.concat(active.writes));file(p..'_reads.bin',table.concat(active.reads));file(p..'_markers.tsv',table.concat(active.markers));local t={'read_callbacks='..active.readcount..'\n'};for k,v in pairs(active.spc)do t[#t+1]=k..'='..v..'\n'end;table.sort(t);file(p..'_counts.txt',table.concat(t));active=nil;flush()
 end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
end,emu.callbackType.exec,0x048004,0x048004,emu.cpuType.snes,emu.memType.snesMemory)
local hooks={[0x21c500]='SHERYL',[0x01c0da]='NPC_RETURN',[0x028000]='BATTLE_ENTRY',[0x21c200]='AWARD_ENTRY',[0x21be56]='STORE_ENTRY',[0x02c001]='CLEANUP',[0x00818a]='ORIGINAL_INIT',[0x21bd04]='AWARD_RETURN',[0x01c139]='FIELD_RESTORE'}
for addr,name in pairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end;log(name)
 if name=='SHERYL'then started=frame end
 if name=='NPC_RETURN'then counts.npc=counts.npc+1;ended=frame end
 if name=='BATTLE_ENTRY'then counts.battle=counts.battle+1;battle=frame;snap('battle_entry')end
 if name=='AWARD_ENTRY'then counts.award=counts.award+1 end
 if name=='STORE_ENTRY'then counts.store=counts.store+1 end
 if name=='CLEANUP'then counts.cleanup=counts.cleanup+1;snap('cleanup')end
 if name=='ORIGINAL_INIT'then counts.reset=counts.reset+1;reset=frame end
 if name=='AWARD_RETURN'then snap('award_return')end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()if phase=='run'and not wait and started and r(0x1ff10)==0x5a and r(0x1ff11)==1 and r(0x1616+(emu.getState()['cpu.y']&65535))==2 then wait=frame;log('CHOICE_WAIT');snap('choice_wait')end end,emu.callbackType.exec,0x00bada,0x00bada,emu.cpuType.snes,emu.memType.snesMemory)
for _,a in ipairs({0x1373,0x1600d,0x15f2,0x1700e})do emu.addMemoryCallback(function(_,v)if phase=='run'then log(string.format('ENGINE_%05X_%02X',a,v))end end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesWorkRam)end
local function sheryl()for i=0,math.min(r(0x187c),31)-1 do if r(0x145d+i)==0x48 and rw(0x147c+i*2)==255 then return 0x1127+i*2 end end end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if not ended and not reset then
  if cfg.mode=='approach'then
   local a=sheryl();if not talk and not started and a and frame>=70 and r(a)==r(0x100b)and r(a+1)==r(0x100c)+2 then talk=frame;log('FRONT_A')end
   if talk and frame-talk<2 then inp.a=true end
   if started and not battle then
    if wait then local t=frame-wait;inp.down=cfg.dialogue=='decline'and t>=8 and t<10;inp.a=cfg.dialogue~='idle'and t>=22 and t<24
    else inp.a=frame-started>=15 and(frame-started)%30<2 end
   end
  elseif cfg.mode=='victory'or cfg.mode=='defeat'then inp.right=(frame>=60 and frame<62)or(frame>=120 and frame<122);inp.a=frame>=180 and frame%45<2
  elseif cfg.mode=='escape'then inp.right=frame>=30 and frame<32;inp.down=frame>=90 and frame<92;inp.a=frame>=150 and(frame-150)%45<2
  end
  for _,p in ipairs(cfg.inputs or{})do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
 end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 local reason=nil
 if ended and frame-ended>=60 then reason='FIELD_RETURN'
 elseif reset and frame-reset>=180 then reason='DEFEAT_INIT_TITLE'
 elseif cfg.mode=='approach'and battle and frame-battle>=180 then reason='PREPARED_BATTLE'
 elseif cfg.mode=='approach'and cfg.dialogue=='idle'and wait and frame-wait>=90 then reason='CHOICE_IDLE'
 elseif frame>=(cfg.frames or 1800)then reason='FRAME_BOUNDARY'end
 if reason then phase='pending';later(function()finish(reason)end)end
end,emu.eventType.endFrame)
