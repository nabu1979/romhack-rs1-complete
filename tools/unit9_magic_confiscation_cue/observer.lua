-- One fresh accepted endpoint; read-only after the declared endpoint preparation.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local capture=dofile(c.capture_helper)
local first_failure=false
local function safe(fn)return function(...)
 if first_failure then return end
 local ok,err=pcall(fn,...)
 if not ok then first_failure=true;local f=assert(io.open(c.output..'/FAIL.json','w'));f:write(string.format('{"result":"FAIL","reason":%q}\n',tostring(err)));f:flush();f:close();io.flush();emu.stop()end
end end
local native_addMemory=emu.addMemoryCallback
emu.addMemoryCallback=function(fn,...)return native_addMemory(safe(fn),...)end
local native_addEvent=emu.addEventCallback
emu.addEventCallback=function(fn,...)return native_addEvent(safe(fn),...)end
local active=false;local phase='restore';local frame=0;local phaseframe=0;local started=nil;local waits=0;local waitframe=nil
local wake=0;local departures=0;local zero_wait=0;local release=false;local finished=false;local routebase=nil;local routecpu=nil;local routelive=nil
local counts={};local boundary={};local gate_entry=nil;local non_target_gates=0;local pending=nil;local player=nil;local inventory=nil
local text_active=false;local close_seen=false;local late=false;local tail=false;local finalroot=false;local sweep=nil
local files={};local function log(file,line)if not files[file]then files[file]=assert(io.open(c.output..'/'..file,'w'));files[file]:setvbuf('full',65536)end;files[file]:write(line..'\n')end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function cpu()return emu.getState()end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function count(k)counts[k]=(counts[k]or 0)+1 end
local function fields()local t={}for _,a in ipairs({0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832})do t[#t+1]=string.format('%04X:%02X',a,r(a))end;return table.concat(t,',')end
local function snap(tag)for _,f in pairs(files)do f:flush()end;local was=active;active=false;local data=capture.capture(c.output,tag);active=was;return data end
local function mark(tag)
 local s=cpu();boundary[#boundary+1]=tag
 log('boundaries.tsv',string.format('%s\tframe=%d\tphase=%s\twake=%d\tdeparture=%d\tpc=%06X\tsp=%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tslot=%s\tB8=%02X\tscope=%s\twindow=%s\tpending=%s',tag,frame,phase,wake,departures,pc(s),s['cpu.sp'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],raw(0x129b,6),r(0x10f9),raw(0x1ff10,2),raw(0x1600,32),fields()))
end
local function finish(tag)
 if finished then return end;finished=true;active=false;mark(tag);snap(tag:sub(1,4)=='FAIL'and'failure'or'final')
 local t={}for k,v in pairs(counts)do t[#t+1]=string.format('%q:%d',k,v)end;table.sort(t)
 capture.finish(c.output,string.format('{"result":%q,"frames":%d,"wake_updates":%d,"departure_updates":%d,"zero_input_waits":%d,"non_target_gates":%d,"counts":{%s}}\n',tag,frame,wake,departures,zero_wait,non_target_gates,table.concat(t,',')),function()for _,f in pairs(files)do f:flush();f:close()end end)
end
local function need(x,tag)if not x then error('CONNECTION_'..tag)end end
local function cb(a,fn)emu.addMemoryCallback(function()if active and not finished then fn()end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
local function protected(tag)
 need(fields()==pending,'PENDING_'..tag);need(raw(0x1883,5)..raw(0xa300,16)==player,'PLAYER_'..tag);need(raw(0x101d,124)==inventory,'INVENTORY_'..tag)
 need(rw(0x100b)==0x4a75,'HERO_'..tag)
end
local function source()
 need(rw(0x129f)==c.script_end and r(0x129b)==0 and r(0x129e)==0x22,'SOURCE');need(raw(0x1ff10,2)=='5A20'and r(0x10f9)==0x1d,'ACCEPTED_SCOPE')
end
local function actors_empty()
 for a=7,12 do
  need(r(0x1400+a)==0 and rw(0x14ba+2*a)==0 and rw(0x14f8+2*a)==0,'ACTOR_DRAINED_'..a)
  need(rw(0x1127+2*a)==0x8080 and r(0x1165+a)==c.counts[a],'ACTOR_HIDE_CURSOR_'..a)
 end
end
local cue_cpu=nil;local cue_pair=nil;local cue_cache=nil;local cue_live=nil;local cue_frame=nil;local cue_flag=nil;local cue_bgm=nil
local effect_events=0;local last_effect_frame=-1;local cue_active=false;local requests=0;local accepted=0;local restored=false;local black=false;local cg=nil;local cgtype=nil;local cgwrites=0;local dspreg=0;local music_kon=0;local effect_mask=0
for k,v in pairs(emu.memType)do if tostring(k):lower()=='snescgram'then cgtype=v end end
need(cgtype~=nil,'CGRAM_TYPE')
local function gram()local t={}for a=0,511 do t[#t+1]=string.char(emu.read(a,cgtype))end;return table.concat(t)end
local function spcshot(name)
 for _,row in ipairs({{'spcram',emu.memType.spcRam,65536},{'dsp',emu.memType.spcDspRegisters,128}})do
  local t={}for a=0,row[3]-1 do t[#t+1]=string.char(emu.read(a,row[2]))end;local f=assert(io.open(c.output..'/'..name..'.'..row[1],'wb'));f:write(table.concat(t));f:close()
 end
end
cb(c.cue_labels.cue_entry,function()
 need(phase=='approach'and rw(0x129c)==c.cue_sentinel and rw(0x129f)==c.script_end and raw(0x1ff10,2)=='5A20','CUE_OWNERSHIP')
 need(raw(0x101d,124)==string.rep('FF',124)and rw(0x1127+12)~=0x7f7f,'REMOVALS_BEFORE_CUE_HIDE_AFTER')
 cue_cpu=cpu();cue_live=raw(cue_cpu['cpu.sp']+1,0x1fff-cue_cpu['cpu.sp']);cue_pair=rw(0x1702);cue_cache=rw(0x1706);cue_bgm=r(0x1705);cue_flag=r(0x11ad);cue_frame=frame
 need(cue_cpu['ppu.screenBrightness']==15 and not cue_cpu['ppu.forcedBlank']and cue_flag&2==0,'BRIGHT_ENTRY')
 cg=gram();cue_active=true;mark('CUE_ENTRY');snap('cue_before');spcshot('cue_before')
end)
cb(c.cue_labels.driver_call,function()requests=requests+1;need(c.side=='candidate'and requests==1 and raw(0x1700,4)=='01960F2F','EXACT_SELECTED_PACKET');mark('SELECTED96_REQUEST')end)
cb(c.cue_labels.native_return,function()count('selected_native_return');need(r(0x1700)==0,'NATIVE_ACK');mark('SELECTED96_NATIVE_RETURN')end)
cb(c.cue_labels.cue_return,function()
 local s=cpu();for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do need(s['cpu.'..k]==cue_cpu['cpu.'..k],'CUE_CPU_RESTORE_'..k)end
 need(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==cue_live,'CUE_LIVE_STACK');need(rw(0x1702)==cue_pair and rw(0x1706)==cue_cache and r(0x1705)==cue_bgm and r(0x1700)==0,'CUE_PARAMETER_CACHE_RESTORE');mark('CUE_AUDIO_RESTORED')
end)
cb(c.cue_labels.fail,function()error('EMITTED_CUE_FAIL')end)
emu.addMemoryCallback(function()
 if not cue_active then return end
 accepted=accepted+1;need(c.side=='candidate'and accepted==1 and emu.read(0xa0,emu.memType.spcRam)==0x16 and emu.read(0xa1,emu.memType.spcRam)==15 and emu.read(0xa2,emu.memType.spcRam)==0x2f,'SPC_SELECTED96')
 effect_mask=emu.read(0x8f,emu.memType.spcRam);need(effect_mask~=0,'ALLOCATED_VOICE');mark('SPC96_ACCEPTED');spcshot('cue_accepted')
end,emu.callbackType.exec,0x15f6,0x15f6,emu.cpuType.spc,emu.memType.spcMemory)
emu.addMemoryCallback(function(_,v)dspreg=v&127 end,emu.callbackType.write,0xf2,0xf2,emu.cpuType.spc,emu.memType.spcMemory)
emu.addMemoryCallback(function(_,v)if cue_active and dspreg==0x4c then if v&0x0f~=0 then music_kon=music_kon+1 end end end,emu.callbackType.write,0xf3,0xf3,emu.cpuType.spc,emu.memType.spcMemory)
emu.addMemoryCallback(function()
 if not cue_active then return end;local s=cpu();local x=s['spc.x'];if x>=16 then effect_events=effect_events+1;last_effect_frame=frame;log('effect_events.tsv',string.format('%d\t%02X\t%02X\t%04X',frame,x,s['spc.a'],emu.read(7+x,emu.memType.spcRam)|(emu.read(8+x,emu.memType.spcRam)<<8)))end
end,emu.callbackType.exec,0x0a62,0x0a62,emu.cpuType.spc,emu.memType.spcMemory)
for _,address in ipairs({0x002121,0x002122,0x012121,0x012122})do emu.addMemoryCallback(function()if cue_active and not restored then cgwrites=cgwrites+1 end end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesMemory)end
cb(0x00c6a9,function()
 if not cue_active or restored or black then return end
 local s=cpu();if s['ppu.screenBrightness']==0 and frame>cue_frame+16 then need(not s['ppu.forcedBlank'],'NATIVE_BLACK');black=true;need(gram()==cg,'BLACK_CGRAM');mark('CUE_BLACK');snap('cue_black')end
end)
cb(0x00a0a5,function()
 if not cue_active or rw(0x129c)~=c.cue_restored then return end
 local s=cpu();need(black and s['ppu.screenBrightness']==15 and not s['ppu.forcedBlank'],'RESTORED_VISIBLE');need(gram()==cg and cgwrites==0 and r(0x11ad)==cue_flag,'CGRAM_AND_FLAG_RESTORED');need(frame-cue_frame<=48,'NATIVE_CUE_CAP')
 need(requests==(c.side=='candidate'and 1 or 0)and accepted==requests,'ONE_SELECTED_CUE');restored=true;mark('CUE_VISUAL_RESTORED');snap('cue_restored');spcshot('cue_restored')
end)

-- Expected original approach; choices and A are ordinary joypad inputs.
cb(0x01c0d6,function()if phase=='approach'then started=frame;mark('NPC_CALL')end end)
cb(0x00bada,function()if phase~='approach'or waitframe or not started then return end;local s=cpu();if r(0x1616+(s['cpu.y']&65535))<2 then return end;waits=waits+1;waitframe=frame;mark('CHOICE_'..waits)end)
emu.addEventCallback(function()
 if not active then return end;local inp={}
 if phase=='approach'then
  for _,p in ipairs(c.inputs)do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end
  if started then if waitframe then local t=frame-waitframe;local pick=c.choices[waits]or 1;for i=1,pick-1 do if t>=8*i and t<8*i+2 then inp.down=true end end;if t>=28 and t<30 then inp.a=true end;if t>=42 then waitframe=nil end else inp.a=frame-started>=15 and(frame-started)%30<2 end end
 elseif phase=='speech'and release then inp.a=true end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if not active then return end;frame=frame+1;need(frame<=2100,'TOTAL_FRAME_CAP')
 local cap=phase=='approach'and 1200 or phase=='wake'and 338 or phase=='speech'and 96 or phase=='departure'and 346 or 64
 need(frame-phaseframe<=cap,'PHASE_FRAME_CAP_'..phase)
end,emu.eventType.endFrame)
cb(c.bridge_labels.entry,function()
 local s=cpu();gate_entry={cpu=s,slot=raw(0x129b,6),live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])}
 if phase=='approach'and rw(0x129c)==c.transform and r(0x129e)==0x22 then
  need(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'WAKE_CALLER_ABI');source()
  phase='wake';phaseframe=frame;pending=fields();player=raw(0x1883,5)..raw(0xa300,16);inventory=raw(0x101d,124)
  need(inventory==string.rep('FF',124) and rw(0x18f0)==0x2d0,'NATIVE_LOSS_AND_ORIGINAL_PENDING');need(rw(0x1127+12)==0x7f7f,'MAGE_HIDDEN')
  mark('WAKE_ENTRY_NATIVE_LOSS_COMPLETE');snap('wake_entry')
 end
end)
cb(0x21e800,function()
 if not gate_entry then return end;local s=cpu()
 for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do need(s['cpu.'..k]==gate_entry.cpu['cpu.'..k],'NON_TARGET_GATE_REGISTER_'..k)end
 need(raw(0x129b,6)==gate_entry.slot and raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==gate_entry.live,'NON_TARGET_GATE_UNCHANGED')
 non_target_gates=non_target_gates+1;mark('NATURAL_NON_TARGET_DELEGATE');gate_entry=nil
end)
cb(c.prefix_labels.pump,function()need(phase=='wake','WAKE_PHASE');wake=wake+1;need(wake<=337,'WAKE_CAP')end)
cb(c.prefix_labels.locals_done,function()source();protected('WAKE_RETURN');mark('WAKE_LOCAL_RETURN')end)
cb(c.prefix_labels.fail,function()error('EMITTED_WAKE_FAIL')end)
cb(0x00a0a5,function()
 local ptr=rw(0x129c)
 if r(0x129e)~=0x22 or rw(0x129f)~=c.script_end then return end
 if ptr==0xc35e then need(wake==336,'FINAL_EMPTY_BEFORE_BARRIER');mark('ALL_SIX_EMPTY_336')end
 if ptr==c.speech_start then
  need(wake==337 and phase=='wake','NEXT_OPPORTUNITY_337');source();protected('SPEECH_ENTRY');phase='speech';phaseframe=frame;text_active=true;mark('SPEECH_DISPATCH_AFTER_337')
 elseif ptr==c.speech_close then need(zero_wait>=4 and release,'NORMAL_INPUT_BEFORE_CLOSE');close_seen=true;mark('NATIVE15_DISPATCH')
 elseif ptr==c.queue_start then
  need(close_seen and r(0x1600)==0 and r(0x128a)==0,'NATIVE15_CLOSED_BEFORE_QUEUES');protected('QUEUES');text_active=false;phase='departure';phaseframe=frame;mark('QUEUES_AFTER_NATIVE15')
 elseif ptr==c.late_setter then
  need(departures==344 and phase=='departure','ALL_DEPARTURES_BEFORE_SETTER');actors_empty();protected('BEFORE_SETTER');late=true;phase='return';phaseframe=frame;mark('LATE_B8_SETTER_DISPATCH')
 elseif ptr==c.final_sentinel then need(late and r(0x10f9)==0x2d,'SETTER_BEFORE_TAIL');tail=true;mark('EXISTING_FINAL_00FF')end
end)
for address,name in pairs({[0x00bea3]='op10',[0x00c58b]='op30',[0x00c666]='op13',[0x00a498]='window_select',[0x009aaa]='explicit_construct',[0x0098bc]='automatic_construct',[0x00a4b9]='glyph_render',[0x00c634]='op12',[0x00c6db]='op15'})do
 cb(address,function()if text_active then count(name);mark('SPEECH_'..name)end end)
end
cb(0x00dd14,function()
 if not text_active or rw(0x129c)~=c.speech_wait then return end;local s=cpu()
 if s['cpu.a']&0xff==0 then
  zero_wait=zero_wait+1
  if zero_wait==1 then need(counts.op10==2 and counts.glyph_render==18 and counts.window_select==1 and counts.explicit_construct==1 and not counts.automatic_construct,'FULL_TEXT');mark('HELD_NATIVE12');snap('speech')end
  if zero_wait>=4 then release=true end
 else count('native12_nonzero_input');mark('NATIVE12_A_RELEASE')end
end)
cb(c.gateway_labels.route_entry,function()
 need(phase=='departure'and wake==337 and r(0x1600)==0 and r(0x128a)==0,'ROUTE_ENTRY');source();protected('ROUTE_ENTRY');routecpu=cpu();routelive=raw(routecpu['cpu.sp']+1,0x1fff-routecpu['cpu.sp']);need(routecpu['cpu.sp']==0x1f06,'ROUTE_STACK');mark('DEPARTURE_ENTRY')
end)
cb(c.labels.locals_ready,function()routebase=cpu()['cpu.sp']+1;need(cpu()['cpu.sp']==routecpu['cpu.sp']-46,'ROUTE_LOCALS40')end)
cb(c.labels.pump,function()departures=departures+1;need(departures<=344 and r(0x1600)==0,'DEPARTURE_CAP_AND_CLOSED')end)
cb(c.labels.sweep_before,function()local s=cpu();sweep={cpu=s,live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])}end)
cb(c.labels.sweep_restored,function()
 local s=cpu();for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do need(s['cpu.'..k]==sweep.cpu['cpu.'..k],'SWEEP_REG_'..k)end
 need(raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==sweep.live,'SWEEP_CALLER_LIVE');protected('DEPARTURE');if departures==182 then mark('MIDDLE_FORMATION');snap('formation')end
end)
for _,p in ipairs(c.publications)do cb(c.labels[p.label],function()count('departure_publications');log('departures.tsv',string.format('actor=%02X\tslot=%d\tupdate=%d\txy=%s\tcommand=%02X',p.actor,p.slot,departures,raw(0x1127+2*p.actor,2),p.command))end)end
cb(c.labels.positive,function()
 need(departures==344,'DEPARTURE_POSITIVE344');actors_empty();source();protected('POSITIVE')
 for a=7,12 do local off=routebase+4+4*(a-7);need(rw(off)==0 and r(off+2)==c.counts[a]and r(off+3)==0xc7,'ALL_SIX_EMPTY_PREDICATES')end
 count('six_empty_positive');mark('SIX_EMPTY_PREDICATES');snap('all_hidden')
end)
cb(c.labels.fail,function()error('EMITTED_DEPARTURE_FAIL')end)
cb(c.gateway_labels.route_return,function()local s=cpu();need(s['cpu.sp']==routecpu['cpu.sp']and s['cpu.d']==routecpu['cpu.d']and s['cpu.dbr']==routecpu['cpu.dbr']and raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==routelive,'ROUTE_CALLER_RESTORED');mark('DEPARTURE_LOCAL_RETURN')end)
cb(c.gateway_labels.final_resume,function()local s=cpu();need(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'INTERPRETER_CALLER_RESTORED');mark('RESUME_EXISTING_LATE_TAIL')end)
for address,name in pairs({[0x00a151]='ROOT1A',[0x00a150]='ROOT_RTS',[0x009fb0]='ROOT_CALLER',[0x009348]='OUTER_RTL'})do cb(address,function()if finalroot then count(name);mark(name)end end)end
cb(0x21e400,function()if tail then need(cpu()['cpu.x']==0xff,'ROOT_TARGET00FF');finalroot=true;mark('ORIGINAL_ROOT_00FF_LOAD')end end)
cb(0x01c0da,function()
 if not finalroot then return end
 need(r(0x10f9)==0x2d and raw(0x1ff10,2)=='0000','FINAL_B8_AND_SCOPE_RELEASE');need(cpu()['cpu.sp']==0x1f14 and r(0x129b)==0 and raw(0x129c,5)=='4EE01A4FE0','ORIGINAL_ROOT_UNWOUND');need(raw(0x1f15,0x1fff-0x1f14)==routelive:sub(2*(0x1f15-(routecpu['cpu.sp']+1))+1),'CALLER_STACK_ABOVE_RETURN');need(counts.b8_writes==1 and counts.six_empty_positive==1,'LATE_SET_ONCE');actors_empty();protected('CALLER_RETURN');need(restored and rw(0x1702)==cue_pair and rw(0x1706)==cue_cache and r(0x1705)==cue_bgm and r(0x1700)==0 and music_kon>0,'FINAL_AUDIO_MUSIC_CONTRACT');spcshot('final_audio');local af=assert(io.open(c.output..'/audio_result.json','w'));af:write(string.format('{"requests":%d,"accepted":%d,"music_kon":%d,"effect_mask":%d,"effect_events":%d,"last_effect_frame":%d,"cue_frame":%d,"final_frame":%d,"parameter_pair":%d,"BGM_cache":%d,"BGM":%d,"cgram_writes":%d}\n',requests,accepted,music_kon,effect_mask,effect_events,last_effect_frame,cue_frame,frame,cue_pair,cue_cache,cue_bgm,cgwrites));af:close();count('cue_verified');mark('ORIGINAL_CALLER_RETURN');finish('ACCEPTED_SCENE_CONNECTED_RETURN')
end)
-- Targeted write provenance only; no full-component write replay.
for _,span in ipairs({{0x10f9,0x10f9},{0x18f0,0x18f7},{0x180a,0x180b},{0x1ff10,0x1ff11},{0x101d,0x1098}})do
 emu.addMemoryCallback(function(a,v)
  if not active then return end;if a>=0x7e0000 and a<=0x7fffff then a=a-0x7e0000 elseif a&0xffff<0x2000 then a=a&0x1fff end
  need(a>=0 and a<0x20000,'NORMALIZED_WRITE_ADDRESS');local before=r(a);log('targeted_writes.tsv',string.format('%05X\t%02X\t%02X\t%06X\t%s\t%d',a,before,v,pc(cpu()),phase,frame))
  if a==0x10f9 and before~=v and phase~='approach'then need(late and before==0x1d and v==0x2d,'NO_EARLY_B8_WRITE');count('b8_writes')end
 end,emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
local token;token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 f=assert(io.open(c.output..'/setup_writes.tsv','w'));f:write('address\tbefore\tafter\n');for _,p in ipairs(c.setup)do f:write(string.format('%05X\t%02X\t%02X\n',p[1],r(p[1]),p[2]));emu.write(p[1],p[2],emu.memType.snesWorkRam)end;f:close()
 phase='approach';active=true;mark('ARTIFICIAL_B8_1_EIGHT_STONE_ENDPOINT')
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
