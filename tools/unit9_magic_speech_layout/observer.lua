-- Native layout-only pair. No emu.write, register edit, UI hook, or persistent workspace.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local active=false;local frames=0;local writes=0;local pumps=0;local waiting=false
local counts={};local terminal_token;local first_dispatch=nil
local trace=assert(io.open(c.output..'/trace.tsv','w'))
local ledger=assert(io.open(c.output..'/writes.tsv','w'));ledger:write('address\tbefore\tvalue\tpc\n')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function log(tag)
 local s=emu.getState()
 trace:write(string.format('%s\tframe=%d\twrites=%d\tpc=%06X\tsp=%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tptr=%04X\tgeometry=%s\txy=%s\twindow=%s\n',tag,frames,writes,pc(s),s['cpu.sp'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],rw(0x129c),raw(0x1280,15),raw(0x1293,2),raw(0x1600,32)))
end
local function count(k)counts[k]=(counts[k]or 0)+1 end
local function finish(tag)
 active=false
 emu.removeMemoryCallback(terminal_token,emu.callbackType.exec,0x00dd14,0x00dd14,emu.cpuType.snes,emu.memType.snesMemory)
 log('TERMINAL');capture.capture(c.output,'final')
 local t={}for k,v in pairs(counts)do t[#t+1]=string.format('%q:%d',k,v)end;table.sort(t)
 local s=emu.getState()
 capture.finish(c.output,string.format('{"result":%q,"frames":%d,"writes":%d,"pumps":%d,"stop_pc":%d,"sp":%d,"counts":{%s}}\n',tag,frames,writes,pumps,pc(s),s['cpu.sp'],table.concat(t,',')),function()trace:flush();trace:close();ledger:flush();ledger:close()end)
end
emu.addEventCallback(function()
 if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()if active then frames=frames+1;assert(frames<=c.frame_cap,'finite frame cap')end end,emu.eventType.endFrame)
emu.addMemoryCallback(function(a,v)
 if not active then return end
 if a>=0x7e0000 and a<=0x7fffff then a=a-0x7e0000 elseif a&0xffff<0x2000 then a=a&0x1fff end
 assert(a>=0 and a<0x20000,'normalized WRAM address');writes=writes+1
 ledger:write(string.format('%05X\t%02X\t%02X\t%06X\n',a,r(a),v,pc(emu.getState())))
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
local function cb(a,fn)emu.addMemoryCallback(function()if active then fn()end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
cb(0x008003,function()pumps=pumps+1;assert(pumps<=c.frame_cap,'finite native pump cap')end)
cb(0x00a0a5,function()
 local ptr=rw(0x129c);assert(ptr>=c.start and ptr<=c.wait,'never fetch close or remaining tail');assert(rw(0x129f)==c.script_end,'root end unchanged')
 count('dispatch');log('DISPATCH')
 if first_dispatch==nil then first_dispatch=emu.getState();assert(first_dispatch['cpu.sp']==0x1f0d and first_dispatch['cpu.d']==0x1200 and first_dispatch['cpu.dbr']==0,'original interpreter ABI entry')end
end)
for address,name in pairs({[0x00bea3]='op10',[0x00c58b]='op30',[0x00c666]='op13',[0x00a498]='window_select',[0x009aaa]='explicit_construct',[0x0098bc]='automatic_construct',[0x0099cd]='tail_draw',[0x00a443]='glyph_dispatch',[0x00a4b9]='glyph_render',[0x00bed7]='op10_clear',[0x009c51]='explicit_ready'})do
 cb(address,function()count(name);log(name)end)
end
cb(0x00c634,function()assert(rw(0x129c)==c.wait,'native12 pointer');count('op12');waiting=true;log('op12')end)
cb(0x00dcf1,function()assert(waiting,'input wait belongs to native12');count('wait_entry');log('wait_entry')end)
for _,a in ipairs({0x00c6db,0x21e100,0x21e800})do cb(a,function()error('left authorized dialogue scope')end)end
terminal_token=emu.addMemoryCallback(function()
 if not active or not waiting then return end
 local s=emu.getState();assert(s['cpu.a']&0xff==0 and s['cpu.ps']&2==2,'zero-input native12 waiting branch')
 assert(rw(0x129c)==c.wait and rw(0x129f)==c.script_end,'hold before15')
 assert((counts.op10 or 0)==2 and(counts.glyph_render or 0)==18 and(counts.op12 or 0)==1,'complete two-line exact text')
 assert((counts.window_select or 0)==1,'one window generation')
 assert(s['cpu.sp']==0x1f05 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'native input-wait stack frame')
 if c.side=='candidate'then assert(counts.op30==1 and counts.op13==1 and counts.explicit_construct==1 and not counts.automatic_construct,'explicit native path')
 else assert(not counts.op30 and not counts.op13 and counts.automatic_construct==1 and not counts.explicit_construct,'original automatic path')end
 count('wait_zero_branch');finish('HELD_NATIVE12_FULL_TEXT')
end,emu.callbackType.exec,0x00dd14,0x00dd14,emu.cpuType.snes,emu.memType.snesMemory)
local load_token;load_token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(load_token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local s=emu.getState();assert(pc(s)==0x21e1b4 and s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and s['cpu.ps']==0xa0,'pinned all-wake cross-ROM boundary')
 assert(rw(0x129c)==c.start and rw(0x129f)==c.script_end and r(0x129b)==0 and r(0x129e)==0x22,'unfetched tail entry')
 f=assert(io.open(c.reference_ram,'rb'));local expected=f:read('*a');f:close();assert(#expected==0x20000)
 for a=0,0x1ffff do assert(r(a)==expected:byte(a+1),'restored full RAM equality')end
 local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys);f=assert(io.open(c.output..'/restored_state.tsv','w'));for _,k in ipairs(keys)do f:write(k..'\t'..tostring(s[k])..'\n')end;f:close()
 log('CROSS_ROM_UNUSED_TAIL_ENTRY');capture.capture(c.output,'entry');active=true
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
