-- Only the declared setup byte may be written by this observer. All play uses inputs.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local capture=dofile(c.capture_helper)
local phase='restore';local frame=0;local phaseframe=0;local ready=nil;local started=nil;local returned=nil
local failed=nil;local stopped=false;local in_exec=false;local capturing=false;local active=false
local waitframe=nil;local waits=0;local losswaitframe=nil;local wake=0;local departures=0;local zero_wait=0;local release=false
local late=false;local tail=false;local finalroot=false;local close_seen=false;local text_active=false
local baseline=nil;local scene=nil;local gate_entry=nil;local cue=nil;local route=nil;local sweep=nil;local routebase=nil
local route_points=c.route_points;local route_keys=c.route_keys;local route_index=1;local route_start=nil;local route_last=0x4a75;local route_pause=nil;local face_start=nil;local refreshed=false
local counts={};local snapshots={};local lastinput=nil;local move=1;local moveframe=nil
local files={};local function file(n)if not files[n]then files[n]=assert(io.open(c.output..'/'..n,'w'));files[n]:setvbuf('full',65536)end;return files[n]end
local function flush()for _,f in pairs(files)do f:flush()end end
local function log(n,t)file(n):write(t..'\n')end
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.char(r(a+i))end;return table.concat(t)end
local function hex(v)return(v:gsub('.',function(x)return string.format('%02X',x:byte())end))end
local function cpu()return emu.getState()end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function count(k)counts[k]=(counts[k]or 0)+1;return counts[k]end
local function need(v,m)if not v then error(m,0)end end
local function jsonstr(s)return '"'..tostring(s):gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n'):gsub('\r','\\r'):gsub('\t','\\t')..'"'end
local function result(tag,detail)
 local t={}for k,v in pairs(counts)do t[#t+1]=jsonstr(k)..':'..v end;table.sort(t)
 return string.format('{"result":%s,"detail":%s,"case":%s,"frames":%d,"ready_frame":%d,"returned_frame":%d,"waits":%d,"wake_updates":%d,"departure_updates":%d,"zero_input_waits":%d,"counts":{%s}}\n',jsonstr(tag),jsonstr(detail or''),jsonstr(c.case),frame,ready or-1,returned or-1,waits,wake,departures,zero_wait,table.concat(t,','))
end
local function mark(tag)
 local s=cpu();log('boundaries.tsv',string.format('%s\tframe=%d\tphase=%s\twake=%d\tdeparture=%d\tpc=%06X\tsp=%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tslot=%s\tB8B9=%02X\tscope=%s\tposition=%s\tselected=%02X\tdirection=%02X\tcamera=%04X\twindow=%s\taudio=%s',tag,frame,phase,wake,departures,pc(s),s['cpu.sp'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],hex(raw(0x129b,6)),r(0x10f9),hex(raw(0x1ff10,2)),hex(raw(0x100b,2)),r(0x15f9),r(0x15fa),rw(0x1805),hex(raw(0x1600,32)),hex(raw(0x1700,8))))
end
local function snap(name)
 need(in_exec,'capture must be exec callback');need(not snapshots[name],'duplicate snapshot '..name);snapshots[name]=true;flush();capturing=true;local data=capture.capture(c.output,name);capturing=false;return data
end
local function terminal(tag,detail)
 if stopped then return end;stopped=true;active=false;mark(tag);snap(tag=='PASS_PREPARED_ENTRY_CASE'and'final'or'failure')
 capture.finish(c.output,result(tag,detail),function()for _,f in pairs(files)do f:flush();f:close()end end)
end
local function fail(why)
 if failed or stopped then return end;failed=tostring(why);phase='failed';flush()
 local f=assert(io.open(c.output..'/failure.json','w'));f:write(result('FAIL',failed));f:flush();f:close()
 if in_exec then terminal('FAIL',failed)else
  local token;token=emu.addMemoryCallback(function()
   emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);in_exec=true;terminal('FAIL',failed);in_exec=false
  end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 end
end
local function guarded(fn,exec)return function(...)
 if failed or stopped or capturing then return end
 local old=in_exec;in_exec=exec or false;local ok,why=pcall(fn,...);if not ok then fail(why)end;in_exec=old
end end
local function cb(a,fn)emu.addMemoryCallback(guarded(function()if active then fn()end end,true),emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
local function samecpu(before,after,label)
 for _,k in ipairs({'a','x','y','ps','d','dbr','sp','emulationMode'})do need(before['cpu.'..k]==after['cpu.'..k],label..' CPU '..k)end
 need(raw(after['cpu.sp']+1,0x1fff-after['cpu.sp'])==before.live,label..' live caller stack')
end
local function savedcpu()local s=cpu();s.live=raw(s['cpu.sp']+1,0x1fff-s['cpu.sp']);return s end
local function progress(expected)
 need(r(0x10f9)==expected,'B8/B9');need(raw(0x10bc,49)==baseline.flags and r(0x10f2)==baseline.aa and r(0x10f5)==baseline.index and rw(0x1125)==baseline.counter,'protected native progression')
 need(r(0x119d)==baseline.party and raw(0x45,30)==baseline.equipment,'party/equipment')
 need(raw(0x1ff00,16)..raw(0x1ff20,34)==baseline.history and raw(0x1015,4)..raw(0x1099,4)==baseline.vehicles,'historical context and vehicles')
end
local function stable()progress(baseline.b8);need(raw(0x101d,124)==baseline.bag,'untouched inventory')end
local function pending()return raw(0x18f0,8)..raw(0x180a,2)..raw(0x15f9,2)..raw(0x15fd,1)..raw(0x11ad,1)..raw(0x1832,1)end
local function protected(label)
 progress(late and baseline.finalb8 or baseline.b8)
 need(r(0x15fa)==c.direction and r(0x15f9)==6 and rw(0x1805)==0,'contact/camera static '..label);need(pending()==scene.pending and raw(0x1883,5)..raw(0xa300,16)==scene.player,'protected pending/player '..label)
 need(raw(0x1127,12)==scene.actors05,'actors00..05 '..label)
 need(raw(0x101d,124)==string.rep('\255',124),'empty inventory '..label);need(rw(0x100b)==c.position,'hero position '..label)
end
local function source()need(rw(0x129f)==c.script_end and r(0x129b)==0 and r(0x129e)==0x22 and raw(0x1ff10,2)==string.char(0x5a,0x20),'accepted script source');need(r(0x10f9)==baseline.b8,'accepted B9 retained')end
local function actors_empty()
 for a=7,12 do need(r(0x1400+a)==0 and rw(0x14ba+2*a)==0 and rw(0x14f8+2*a)==0 and rw(0x1127+2*a)==0x8080 and r(0x1165+a)==c.counts[a],'drained actor '..a)end
end
local function route_guard()
 need((rw(0x15e0)&0xfff)==0xf9 and r(0x1684)==0 and (r(0x1880)&0x80)==0,'route map/battle guard')
 if frame-ready<144 then return end
 if not refreshed then need(rw(0x100b)==0x4a75 and rw(0x1805)==0,'refresh exact field');refreshed=true;mark('CACHE_REFRESHED');snap('field_ready')end
 local pos=rw(0x100b);local target=route_points[route_index]
 need(pos==route_last or (target and pos==target),'unexpected route position')
 if route_index<=#route_points then
  need(rw(0x180a)==0 and rw(0x18f6)==0,'unexpected contact before last waypoint')
  if route_start then
   need(frame-route_start<=64,'waypoint cap; no alternate route')
   if pos==target and rw(0x1805)==0 and frame-route_start>=2 then
    count('route_waypoints');mark('ROUTE_WAYPOINT_'..route_index);log('waypoints.tsv',string.format('%d\t%d\t%04X\t%04X',route_index,frame,pos,rw(0x1805)));route_last=target;route_index=route_index+1;route_start=nil;route_pause=frame
   end
  elseif not route_pause or frame-route_pause>=4 then route_start=frame;mark('ROUTE_STEP_'..route_index)end
 else
  need(pos==c.position and rw(0x1805)==0,'final drained waypoint')
  if not face_start and (not route_pause or frame-route_pause>=8) then face_start=frame;mark('CONTACT_INPUT_READY')end
  if face_start then need(frame-face_start<=128,'contact cap; no exploration')end
 end
end
local function finish()
 need(returned and frame-returned>=60 and (counts.field_idle or 0)>0,'post-return field60')
 need(counts.npc_calls==1 and counts.npc_returns==1 and counts.gate_entries==1,'one NPC and one offer gate')
 need(r(0x129b)==0 and r(0x1684)==0 and raw(0x1ff10,2)==string.rep('\0',2) and raw(0x180a,2)==string.rep('\0',2) and raw(0x18f6,2)==string.rep('\0',2),'quiescent field after return')
 need((rw(0x15e0)&0xfff)==0xf9,'same map')
 if c.case=='side_fallback'then
  stable();need(waits==1 and counts.fallback03FA==1 and not counts.proposals and not counts.common15 and not counts.cue_entries and rw(0x100b)==0x4974,'side native fallback')
 else
  progress(baseline.finalb8);need(raw(0x101d,124)==string.rep('\255',124) and rw(0x100b)==c.position,'accepted final field');actors_empty()
  need(waits==2 and counts.proposals==1 and not counts.fallback03FA and counts.common15==8,'accepted native choices and eight removals')
  need(counts.cue_entries==1 and counts.cue_driver==1 and counts.cue_returns==1 and counts.pulse_dark==1 and counts.pulse_restored==1,'one96 cue and pulse')
  need(wake==337 and departures==344 and counts.b8_writes==1 and counts.six_empty_positive==1,'complete accepted controller and late setter')
 end
 terminal('PASS_PREPARED_ENTRY_CASE')
end
log('waypoints.tsv','index\tframe\tposition\tcamera1805');log('route_inputs.tsv','index\tframe\tkey\tposition');log('setup_writes.tsv','address\tbefore\tafter');log('writes.tsv','frame\taddress\tbefore\tvalue\treported_next_pc\tphase')
local token;token=emu.addMemoryCallback(guarded(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));need(emu.loadSavestate(f:read('*a')),'load state');f:close()
 f=assert(io.open(c.reference_ram,'rb'));local reference=f:read('*a');f:close();need(raw(0,0x20000)==reference,'full restored WRAM')
 local s=cpu();for k,v in pairs(c.restore_cpu)do need(s['cpu.'..k]==v,'restored CPU '..k)end;need(not s['cpu.emulationMode'],'native CPU');mark('RESTORED')
 for _,w in ipairs(c.setup)do need(r(w[1])==w[2],'declared setup old');log('setup_writes.tsv',string.format('%05X\t%02X\t%02X',w[1],w[2],w[3]));emu.write(w[1],w[3],emu.memType.snesWorkRam);count('setup_writes')end
 baseline={history=raw(0x1ff00,16)..raw(0x1ff20,34),vehicles=raw(0x1015,4)..raw(0x1099,4),bag=raw(0x101d,124),party=r(0x119d),equipment=raw(0x45,30),flags=raw(0x10bc,49),aa=r(0x10f2),index=r(0x10f5),counter=rw(0x1125),b8=r(0x10f9),finalb8=0x20|(r(0x10f9)&15)}
 mark('SETUP');snap('setup');phase='unwind';active=true
end,true),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
cb(0x0180ce,function()
 if phase=='unwind'then local s=cpu();for k,v in pairs(c.idle_cpu)do need(s['cpu.'..k]==v,'native unwind CPU '..k)end;stable();ready=frame;phase='approach';phaseframe=frame;mark('NATIVE_FIELD_READY')
 elseif returned then count('field_idle') elseif phase=='approach' and not started then route_guard()end
end)
cb(0x01c0d6,function()
 need(phase=='approach' and count('npc_calls')==1,'single native NPC call');need(cpu()['cpu.x']==0x2d0 and r(0x15f9)==6,'Mage actor06 event02D0')
 need(refreshed and route_index>#route_points and rw(0x100b)==c.position and r(0x15fa)==c.direction and rw(0x1805)==0,'exact drained refreshed NPC entry');stable();started=frame;mark('NPC_CALL');snap('npc_call')
end)
cb(0x00bada,function()
 if phase~='approach' or waitframe or not started then return end;local s=cpu();if r(0x1616+(s['cpu.y']&65535))<2 then return end
 waits=waits+1;need(waits<=(c.case=='side_fallback'and 1 or 2),'unexpected choice');waitframe=frame;mark('CHOICE_'..waits);snap('choice_'..waits)
end)
cb(c.gate_labels.entry,function()need(started and count('gate_entries')==1,'one proposal gate');need(rw(0x129c)==0xcf5d and r(0x129e)==0x1b and rw(0x129f)==0xcfd2,'original choice2 source');mark('MAGIC_GATE')end)
cb(0x21e400,function()
 local x=cpu()['cpu.x']&65535
 if started then need(x~=0x3f9,'wrong original choice');if x==0x3fa then need(c.case=='side_fallback','unexpected fallback acceptance');count('fallback03FA');mark('RESOLVE_03FA')end end
 if tail then need(x==0xff,'final root target00FF');finalroot=true;mark('ORIGINAL_ROOT_00FF_LOAD')end
end)
cb(0x00dd7c,function()
 if cpu()['cpu.a']&255~=0x15 then return end
 need(c.case~='side_fallback' and phase=='approach','only accepted item removal');local n=count('common15');need(n<=8 and r(0x129e)==0x22 and rw(0x129c)==0xc24e+7*(n-1),'original stone removal source/order')
 need(r(0x101b+2*n)==c.stones[n] and r(0x101c+2*n)==1,'original stone still present before removal');mark('REMOVE_STONE_'..n)
end)
cb(c.cue_labels.cue_entry,function()
 need(c.case~='side_fallback' and phase=='approach' and counts.common15==8 and count('cue_entries')==1,'single cue after eight removals');source();need(raw(0x101d,124)==string.rep('\255',124),'all eight removals complete')
 cue={cpu=savedcpu(),pair=rw(0x1702),bgm=r(0x1705),cache=rw(0x1706)};need(r(0x1700)==0,'idle audio at cue');phase='cue';phaseframe=frame;mark('CUE_ENTRY_NATIVE_LOSS_COMPLETE');snap('cue_entry')
end)
cb(c.cue_labels.driver_call,function()need(phase=='cue' and count('cue_driver')==1 and hex(raw(0x1700,4))=='01960F2F','single96 packet');mark('NATIVE96_DRIVER_CALL')end)
cb(c.cue_labels.native_return,function()need(phase=='cue' and r(0x1700)==0,'native cue request consumed');mark('NATIVE96_DRIVER_RETURN')end)
cb(c.cue_labels.cue_return,function()
 need(phase=='cue','cue return phase');samecpu(cue.cpu,cpu(),'cue');need(rw(0x1702)==cue.pair and r(0x1705)==cue.bgm and rw(0x1706)==cue.cache,'audio parameters/BGM/cache restored');count('cue_returns');mark('CUE_ABI_RESTORED')
end)
cb(c.bridge_labels.entry,function()
 gate_entry={cpu=savedcpu(),slot=raw(0x129b,6)}
 if phase=='cue' and rw(0x129c)==c.transform and r(0x129e)==0x22 then
  need(counts.cue_returns==1 and counts.pulse_dark==1 and counts.pulse_restored==1,'cue/pulse before wake');source();local s=cpu();need(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'wake caller ABI')
  phase='wake';phaseframe=frame;scene={actors05=raw(0x1127,12),pending=pending(),player=raw(0x1883,5)..raw(0xa300,16)};need(rw(0x18f0)==0x2d0 and rw(0x1133)==0x7f7f,'original pending and mage hide');protected('wake entry');mark('WAKE_ENTRY');snap('wake_entry')
 end
end)
cb(0x21e800,function()if not gate_entry then return end;samecpu(gate_entry.cpu,cpu(),'non-target delegate');need(raw(0x129b,6)==gate_entry.slot,'non-target source unchanged');count('non_target_gates');gate_entry=nil end)
cb(c.bridge_labels.layout_entry,function()
 need(text_active and rw(0x129c)==0xc361 and count('layout_handler')==1,'exact-source layout entry');source();protected('layout entry');mark('LAYOUT_ENTRY')
end)
cb(c.bridge_labels.layout_resume,function()
 need(gate_entry and rw(0x129c)==0xc363 and count('layout_resumed')==1,'layout continuation once');samecpu(gate_entry.cpu,cpu(),'layout caller');need(r(0x1293)==(c.layout_operand>>4) and r(0x1294)==(c.layout_operand&15),'native layout fields');mark('LAYOUT_ABI_RESTORED')
end)
cb(c.prefix_labels.pump,function()need(phase=='wake','wake phase');wake=wake+1;need(wake<=337,'wake cap')end)
cb(c.prefix_labels.locals_done,function()source();protected('wake local return');mark('WAKE_LOCAL_RETURN')end)
cb(c.prefix_labels.sweep_before,function()sweep=savedcpu()end)
cb(c.prefix_labels.sweep_restored,function()samecpu(sweep,cpu(),'wake sweep');protected('wake sweep')end)
cb(0x00a0a5,function()
 local ptr=rw(0x129c);if r(0x129e)~=0x22 then return end
 if ptr==0xc000 then need(c.case~='side_fallback' and count('proposals')==1,'proposal once from admitted position');mark('PROPOSAL_ENTRY')end
 if rw(0x129f)~=c.script_end then return end
 if ptr==c.cue_dark then need(phase=='cue' and count('pulse_dark')==1,'one dark pulse dispatch');mark('PULSE_DARK_DISPATCH')
 elseif ptr==c.cue_restored then need(phase=='cue' and count('pulse_restored')==1,'one pulse restored boundary');mark('PULSE_RESTORED');snap('pulse_restored')
 elseif ptr==c.last_wake_source and wake==336 then mark('ALL_SIX_EMPTY_336')
 elseif ptr==c.speech_start then need(wake==337 and phase=='wake','speech after337');source();protected('speech entry');phase='speech';phaseframe=frame;text_active=true;mark('SPEECH_DISPATCH_AFTER_337')
 elseif ptr==c.speech_close then need(zero_wait>=4 and release,'normal speech input');close_seen=true;mark('NATIVE15_DISPATCH')
 elseif ptr==c.queue_start then need(close_seen and r(0x1600)==0 and r(0x128a)==c.direction,'native15 closed before departure');protected('queues');text_active=false;phase='departure';phaseframe=frame;mark('QUEUES_AFTER_NATIVE15')
 elseif ptr==c.late_setter then need(departures==344 and phase=='departure','departure344 before setter');actors_empty();protected('before setter');late=true;phase='return';phaseframe=frame;mark('LATE_B8_SETTER_DISPATCH')
 elseif ptr==c.final_sentinel then need(late and r(0x10f9)==baseline.finalb8,'late setter before tail');tail=true;mark('EXISTING_FINAL_00FF')end
end)
for address,name in pairs({[0x00bea3]='op10',[0x00c58b]='op30',[0x00c666]='op13',[0x00a498]='window_select',[0x009aaa]='explicit_construct',[0x0098bc]='automatic_construct',[0x00a4b9]='glyph_render',[0x00c634]='op12',[0x00c6db]='op15'})do cb(address,function()if text_active then count(name);mark('SPEECH_'..name)end end)end
cb(0x00dd14,function()
 if phase=='cue' and r(0x129e)==0x22 and rw(0x129c)==0xc2b4 and rw(0x129f)==0xc3d7 then
  if cpu()['cpu.a']&255==0 then
   if count('loss_zero_input_waits')==1 then losswaitframe=frame;mark('LOSS_NATIVE12_WAIT')end
  else need(losswaitframe~=nil and count('loss_native12_release')==1,'one ordinary loss-text release');mark('LOSS_NATIVE12_A_RELEASE')end
  return
 end
 if not text_active or rw(0x129c)~=c.speech_wait then return end
 if cpu()['cpu.a']&255==0 then zero_wait=zero_wait+1;if zero_wait==1 then need(counts.layout_handler==1 and counts.layout_resumed==1 and not counts.op30 and counts.op10==2 and counts.glyph_render==18 and counts.window_select==1 and counts.explicit_construct==1 and not counts.automatic_construct,'complete native text');mark('HELD_NATIVE12');snap('speech')end;if zero_wait>=4 then release=true end
 else count('native12_nonzero_input');mark('NATIVE12_A_RELEASE')end
end)
cb(c.gateway_labels.route_entry,function()need(phase=='departure' and wake==337 and r(0x1600)==0 and r(0x128a)==c.direction,'departure entry');source();protected('route entry');route=savedcpu();need(route['cpu.sp']==0x1f06,'route stack');mark('DEPARTURE_ENTRY')end)
cb(c.labels.locals_ready,function()need(route and cpu()['cpu.sp']==route['cpu.sp']-46,'departure locals40');routebase=cpu()['cpu.sp']+1 end)
cb(c.labels.pump,function()departures=departures+1;need(departures<=344 and phase=='departure' and r(0x1600)==0,'departure cap and closed speech')end)
cb(c.labels.sweep_before,function()sweep=savedcpu()end)
cb(c.labels.sweep_restored,function()samecpu(sweep,cpu(),'departure sweep');protected('departure');if departures==182 then mark('MIDDLE_FORMATION');snap('formation')end end)
for _,p in ipairs(c.publications)do cb(c.labels[p.label],function()count('departure_publications');log('departures.tsv',string.format('actor=%02X\tslot=%d\tupdate=%d\txy=%s\tcommand=%02X',p.actor,p.slot,departures,hex(raw(0x1127+2*p.actor,2)),p.command))end)end
cb(c.labels.positive,function()
 need(departures==344,'departure positive344');actors_empty();source();protected('positive');for a=7,12 do local off=routebase+4+4*(a-7);need(rw(off)==0 and r(off+2)==c.counts[a] and r(off+3)==0xc7,'empty local predicate '..a)end
 count('six_empty_positive');mark('SIX_EMPTY_PREDICATES');snap('all_hidden')
end)
cb(c.gateway_labels.route_return,function()local s=cpu();need(route and s['cpu.sp']==route['cpu.sp'] and s['cpu.d']==route['cpu.d'] and s['cpu.dbr']==route['cpu.dbr'] and raw(s['cpu.sp']+1,0x1fff-s['cpu.sp'])==route.live,'route caller stack and mode restored');mark('DEPARTURE_LOCAL_RETURN')end)
cb(c.gateway_labels.final_resume,function()local s=cpu();need(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'interpreter caller restored');mark('RESUME_EXISTING_LATE_TAIL')end)
for address,name in pairs({[0x00a151]='ROOT1A',[0x00a150]='ROOT_RTS',[0x009fb0]='ROOT_CALLER',[0x009348]='OUTER_RTL'})do cb(address,function()if finalroot then count(name);mark(name)end end)end
cb(0x01c0da,function()
 need(started and count('npc_returns')==1,'one NPC return');returned=frame;waitframe=nil
 if c.case=='side_fallback'then stable();need(counts.fallback03FA==1,'native fallback resolved')
 else
  need(finalroot and r(0x10f9)==baseline.finalb8 and raw(0x1ff10,2)==string.rep('\0',2),'final B8 and scope');need(cpu()['cpu.sp']==0x1f14 and r(0x129b)==0 and hex(raw(0x129c,5))=='4EE01A4FE0','original root unwound')
  need(raw(0x1f15,0x2000-0x1f15)==route.live:sub(0x1f15-(route['cpu.sp']+1)+1),'NPC caller live stack');actors_empty();protected('caller return')
 end
 phase='field';phaseframe=frame;mark('ORIGINAL_CALLER_RETURN');snap('npc_return')
end)
cb(0x00893b,function()if returned and frame-returned>=60 then finish()end end)
for _,labels in ipairs({c.cue_labels,c.prefix_labels,c.labels})do cb(labels.fail,function()error('emitted ROM fail guard',0)end)end
for _,span in ipairs({{0x10f9,0x10f9},{0x10bc,0x10ec},{0x10f2,0x10f2},{0x10f5,0x10f5},{0x1125,0x1126},{0x45,0x62},{0x101d,0x1098},{0x18f0,0x18f7},{0x180a,0x180b},{0x1ff10,0x1ff11},{0x100b,0x100c},{0x15f9,0x15fa},{0x1805,0x1806}})do
 emu.addMemoryCallback(guarded(function(a,v)
  if not active then return end
  if a>=0x7e0000 and a<=0x7fffff then a=a-0x7e0000 elseif a&0xffff<0x2000 then a=a&0x1fff end
  need(a>=0 and a<0x20000,'normalized write address');local before=r(a);log('writes.tsv',string.format('%d\t%05X\t%02X\t%02X\t%06X\t%s',frame,a,before,v,pc(cpu()),phase))
  if started and not returned and ((a>=0x100b and a<=0x100c) or (a>=0x15f9 and a<=0x15fa) or (a>=0x1805 and a<=0x1806)) then need(before==v,'contact position/direction/camera lifetime')end
  if a==0x10f9 then need((v&15)==(baseline.b8&15),'B9 write changed');if before~=v then need(c.case~='side_fallback' and late and before==baseline.b8 and v==baseline.finalb8 and pc(cpu())==0x00c7de,'only late original B8 setter');need(count('b8_writes')==1,'one changed B8 write')end
  elseif (a>=0x10bc and a<=0x10ec) or a==0x10f2 or a==0x10f5 or (a>=0x1125 and a<=0x1126) or (a>=0x45 and a<=0x62) then need(before==v,'protected state write')
  elseif a>=0x101d and a<=0x1098 then need(c.case~='side_fallback' and phase=='approach' and counts.common15 and counts.common15<=8,'only native eight-removal inventory writes')
  elseif scene and not returned and ((a>=0x18f0 and a<=0x18f7) or a==0x180a or a==0x180b) then need(before==v,'protected pending write during scene')end
 end,false),emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)
end
emu.addEventCallback(guarded(function()
 if not active then return end;local inp={a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false}
 if phase=='approach' and not returned then
  if not started then
   local t=frame-ready;inp.y=t>=30 and t<32;inp.b=t>=100 and t<102
   if refreshed then
    if route_index<=#route_points then if route_start then local dt=frame-route_start;inp[route_keys[route_index]]=dt>=0 and dt<2 end
    elseif face_start then local dt=frame-face_start;inp[c.face]=dt>=0 and dt<2;inp.a=dt>=24 and dt<26 end
   end
  elseif waitframe then
   local dt=frame-waitframe;inp.down=waits==1 and dt>=8 and dt<10;inp.a=dt>=28 and dt<30;if dt>=42 then waitframe=nil end
  else inp.a=frame-started>=15 and (frame-started)%30<2 end
 elseif phase=='cue' and losswaitframe and r(0x129e)==0x22 and rw(0x129c)==0xc2b4 and rw(0x129f)==0xc3d7 then
  local dt=frame-losswaitframe;inp.a=dt>=0 and dt<2
 elseif phase=='speech' and release then inp.a=true end
 local pressed={}for _,k in ipairs({'y','b','left','up','right','down','a'})do if inp[k]then pressed[#pressed+1]=k end end;local tag=table.concat(pressed,'+');if tag==''then tag='none'end
 if tag~=lastinput then lastinput=tag;mark('INPUT_'..tag);if not started and route_start and tag~='none' then need(tag==route_keys[route_index],'exact route input');log('route_inputs.tsv',string.format('%d\t%d\t%s\t%04X',route_index,frame,tag,rw(0x100b)))end end;emu.setInput(inp,0,0)
end,false),emu.eventType.inputPolled)
emu.addEventCallback(guarded(function()
 if not active then return end;frame=frame+1;need(frame<c.frame_cap,'overall frame cap')
 local cap=phase=='approach' and 1200 or phase=='cue' and 100 or phase=='wake' and 338 or phase=='speech' and 96 or phase=='departure' and 346 or phase=='field' and 64 or 64
 need(frame-phaseframe<=cap,'phase frame cap '..phase)
end,false),emu.eventType.endFrame)
