-- Artificial established endpoint, then ordinary input to active relocated scene.
-- One console reset and unchanged native title/file/Yes inputs; no later writes.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local phase='restore';local frame=0;local started=nil;local waits=0;local waitframe=nil
local wake=0;local resetframe=nil;local preview=nil;local completed=nil;local finish_requested=nil
local dispatcher_after_clear=0;local loads=0;local resets=0;local cleared=false;local scene_after_clear=0;local saves=0;local awards=0;local stores=0;local battles=0;local late=0;local scene_complete=0;local sramwrites=0
local files={}
local function log(n,s)if not files[n]then files[n]=assert(io.open(c.output..'/'..n,'w'));files[n]:setvbuf('full',65536)end;files[n]:write(s..'\n')end
local function flush()for _,f in pairs(files)do f:flush()end end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function dump(n,kind,count,base)local t={}for i=0,count-1 do t[#t+1]=string.char(emu.read((base or 0)+i,kind))end;local f=assert(io.open(c.output..'/'..n,'wb'));f:write(table.concat(t));f:close()end
local function mark(tag)
 local s=emu.getState();log('trace.tsv',string.format('%d\t%s\tphase=%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tscope=%s\tcontext=%s\tB8B9=%02X\tdepth=%02X\tmode=%02X\tfieldmusic=%02X\tsong=%02X\twake=%d',frame,tag,phase,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],raw(0x1ff10,2),raw(0x1ff00,16),r(0x10f9),r(0x129b),r(0x1684),r(0x1121),r(0x1705),wake))
end
local function snap(tag)
 flush();capture.capture(c.output,tag)
 dump(tag..'.sram',emu.memType.snesMemory,8192,0x700000)
 local t={}for k,v in pairs(emu.getState())do if k:match('^cpu%.')then t[#t+1]=k..'='..tostring(v)..'\n'end end;table.sort(t)
 local f=assert(io.open(c.output..'/'..tag..'.state','w'));f:write(table.concat(t));f:close()
end
local function later(fn)local token;token=emu.addMemoryCallback(function()emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);fn()end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
local first_failure=nil
local function need(x,s)
 if x then return end
 if not first_failure then
  first_failure=s;log('failures.tsv',tostring(frame)..'\t'..s);flush()
  phase='finish';finish_requested=true;emu.stop()
 end
 error('RESET_LOAD_'..first_failure)
end
local function finish(reason)
 phase='finish';mark(reason);snap('final');dump('final.spcram',emu.memType.spcRam,65536);dump('final.dsp',emu.memType.spcDspRegisters,128)
 capture.finish(c.output,string.format('{"result":%q,"frames":%d,"reset_frame":%d,"wake_updates":%d,"loads":%d,"resets":%d,"post_load_frames":%d,"scene_after_clear":%d,"dispatcher_after_clear":%d,"late_setter":%d,"scene_complete":%d,"saves":%d,"awards":%d,"stores":%d,"battles":%d,"sram_writes":%d}\n',reason,frame,resetframe or -1,wake,loads,resets,completed and frame-completed or -1,scene_after_clear,dispatcher_after_clear,late,scene_complete,saves,awards,stores,battles,sramwrites),function()for _,f in pairs(files)do f:flush();f:close()end end)
end
local function cb(addr,fn)emu.addMemoryCallback(function()if phase~='restore'and phase~='finish'then fn()end end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
cb(0x01c0d6,function()if phase=='approach'then started=frame;mark('NPC_CALL')end end)
cb(0x00bada,function()if phase~='approach'or waitframe or not started then return end;local s=emu.getState();if r(0x1616+(s['cpu.y']&65535))<2 then return end;waits=waits+1;waitframe=frame;mark('CHOICE_'..waits)end)
cb(c.bridge_labels.entry,function()
 if phase=='approach'and rw(0x129c)==c.transform and r(0x129e)==0x22 then
  need(raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d,'ACTIVE_SCOPE')
  need(raw(0x101d,124)==string.rep('FF',124),'NATIVE_CONFISCATION_COMPLETE')
  phase='wake';mark('WAKE_ENTRY')
 end
end)
cb(c.prefix_labels.pump,function()if not resetframe then wake=wake+1 end end)
cb(c.prefix_labels.sweep_restored,function()
 if resetframe or wake~=2 then return end
 local s=emu.getState();need(s['cpu.k']==0x23 and s['cpu.dbr']==1 and s['cpu.d']==0x1800 and s['cpu.sp']==0x1ed8,'LIVE_BANK23_FRAME')
 need(raw(s['cpu.sp']+1,4)=='A55A0200','LIVE_FRAME_COUNT')
 need(rw(s['cpu.sp']+1+4+4*(10-7))==53,'LIVE_ACTOR10_WAIT53')
 need(r(0x143e+10)==8 and r(0x145d+10)==10 and rw(0x147c+20)==255 and rw(0xa400+160)==1,'ACTOR10_NATIVE_STANDING')
 need(raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d,'BEFORE_LATE_B8')
 mark('ACTIVE_ACTOR10_BANK23_RESET');snap('active');phase='reset';resetframe=frame;flush();emu.reset()
end)
cb(c.prefix_labels.fail,function()need(false,'CONTROLLER_FAIL')end)
cb(0x00a0a5,function()if r(0x129e)==0x22 and rw(0x129f)==c.script_end then if rw(0x129c)==c.late_setter then late=late+1 end;if rw(0x129c)==c.final_sentinel then scene_complete=scene_complete+1 end end end)
emu.addMemoryCallback(function()
 if not cleared or phase=='finish'then return end
 local s=emu.getState();local pc=s['cpu.k']*65536+s['cpu.pc']
 log('post_reset_bank23.tsv',string.format('%d\t%06X\t%s\t%04X',frame,pc,raw(0x1ff10,2),s['cpu.sp']))
 local owned=pc>=0x23d200 and pc<0x23ddf4 or pc>=0x23e980 and pc<0x23e9aa or pc>=0x23ea00 and pc<0x23f440 or pc>=0x23fc00 and pc<0x23fd49
 owned=owned or pc==c.bridge_labels.registered or pc==c.bridge_labels.returned or pc==c.bridge_labels.resume_jump or pc>=c.gateway_labels.route_entry and pc<c.gateway_labels.delegate
 if owned then scene_after_clear=scene_after_clear+1;need(false,'STALE_OWNED_CONTROLLER')end
 need(raw(0x1ff10,2)=='0000','POSTRESET_DISPATCH_SCOPE')
 if pc==c.bridge_labels.entry then dispatcher_after_clear=dispatcher_after_clear+1;mark('FRESH_NON_TARGET_GATE')end
end,emu.callbackType.exec,0x23d200,0x23fd49,emu.cpuType.snes,emu.memType.snesMemory)
for addr,name in pairs({[0x00818a]='RESET_CLEAR_ENTRY',[0x0081ca]='RESET_CLEAR_EXIT',[0x008797]='LOAD_ENTRY',[0x008652]='SAVE_ENTRY',[0x208604]='PATCH_LOAD_CLEARED',[0x00879c]='ORIGINAL_LOAD_BODY',[0x21c200]='AWARD_ENTRY',[0x21be56]='STORE_ENTRY',[0x028000]='BATTLE_ENTRY'})do
 cb(addr,function()
  if not resetframe then return end;mark(name)
  if name=='RESET_CLEAR_ENTRY'then resets=resets+1 end
  if name=='RESET_CLEAR_EXIT'then need(raw(0x1ff00,66)==string.rep('00',66),'RESET_CLEARED');cleared=true;snap('reset_exit_'..resets)end
  if name=='SAVE_ENTRY'then saves=saves+1 end;if name=='AWARD_ENTRY'then awards=awards+1 end;if name=='STORE_ENTRY'then stores=stores+1 end;if name=='BATTLE_ENTRY'then battles=battles+1 end
  if name=='LOAD_ENTRY'then
   loads=loads+1;need(loads<=4,'FOUR_LOADS_MAX');local i=loads;mark('LOAD_'..i..'_ENTRY');snap('load_'..i..'_entry')
   local sp=emu.getState()['cpu.sp'];local ret=(rw(sp+1)+1)&65535
   local token;token=emu.addMemoryCallback(function()
    if emu.getState()['cpu.sp']~=sp+2 then return end
    emu.removeMemoryCallback(token,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
    mark('LOAD_'..i..'_RETURN');snap('load_'..i..'_return');flush()
    if i==3 then preview=frame elseif i==4 then completed=frame;phase='loaded'end
   end,emu.callbackType.exec,ret,ret,emu.cpuType.snes,emu.memType.snesMemory)
  end
 end)
end
emu.addMemoryCallback(function(a,v)if phase~='restore'and phase~='finish'then sramwrites=sramwrites+1;log('sram_writes.tsv',string.format('%d\t%06X\t%02X',frame,a,v))end end,emu.callbackType.write,0x700000,0x701fff,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function(a,v)
 if phase=='restore'or phase=='finish'then return end
 local s=emu.getState();log('context_writes.tsv',string.format('%d\t%05X\t%02X\t%02X:%04X',frame,a,v,s['cpu.k'],s['cpu.pc']))
 if cleared then need(v==0,'CONTEXT_REVIVAL')end
end,emu.callbackType.write,0x1ff00,0x1ff41,emu.cpuType.snes,emu.memType.snesWorkRam)
emu.addEventCallback(function()
 if phase=='restore'or phase=='finish'then return end;local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if phase=='approach'then
  for _,p in ipairs(c.inputs)do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
  if started then if waitframe then local t=frame-waitframe;local pick=c.choices[waits]or 1;for i=1,pick-1 do if t>=8*i and t<8*i+2 then inp.down=true end end;if t>=28 and t<30 then inp.a=true end;if t>=42 then waitframe=nil end else inp.a=frame-started>=15 and(frame-started)%30<2 end end
 elseif resetframe and not completed then
  if preview then local t=frame-preview;inp.a=t>=80 and t<82 or t>=140 and t<142
  else local t=frame-resetframe+10;inp.a=t>=60 and t<482 and t%60<2 end
 end
 if inp.a and resetframe then mark('INPUT_A')end;emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase=='restore'or phase=='finish'or finish_requested then return end;frame=frame+1
 local reason=nil
 if completed and frame-completed>=180 then reason='ACTIVE_MAGIC_RESET_NATIVE_LOAD_FIELD_RETURN'
 elseif frame>=1950 or not resetframe and frame>=1200 or resetframe and frame-resetframe>=750 then reason='FAIL_TIMEOUT'end
 if reason then finish_requested=true;later(function()finish(reason)end)end
end,emu.eventType.endFrame)
later(function()
 local f=assert(io.open(c.state,'rb'));need(emu.loadSavestate(f:read('*a')),'INITIAL_STATE');f:close()
 snap('restored')
 f=assert(io.open(c.sram,'rb'));local expected=f:read('*a');f:close();need(#expected==8192,'SRAM_LENGTH')
 for i=0,8191 do need(emu.read(0x700000+i,emu.memType.snesMemory)==expected:byte(i+1),'EXISTING_SRAM_IDENTITY')end
 local valid=0
 for slot=0,2 do local base=0x700000+slot*0xa00;local sum=0
  for i=0,0x9fa,2 do sum=(sum+emu.read(base+i,emu.memType.snesMemory)+(emu.read(base+i+1,emu.memType.snesMemory)<<8))&65535 end
  local saved=emu.read(base+0x9fc,emu.memType.snesMemory)|(emu.read(base+0x9fd,emu.memType.snesMemory)<<8)
  if saved==sum and emu.read(base+0x9fe,emu.memType.snesMemory)==0xcd and emu.read(base+0x9ff,emu.memType.snesMemory)==0xcd then need(slot==0,'ONLY_SLOT1');valid=valid+1 end
 end;need(valid==1,'ONE_VALID_SLOT')
 for _,p in ipairs(c.setup)do log('setup_writes.tsv',string.format('%05X\t%02X\t%02X',p[1],r(p[1]),p[2]));emu.write(p[1],p[2],emu.memType.snesWorkRam)end
 phase='approach';mark('ARTIFICIAL_130_WRITE_ENDPOINT');snap('setup')
end)
