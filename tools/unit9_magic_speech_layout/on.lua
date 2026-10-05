-- One same-ROM, same-native12 continuation to blink-on. Never replay text or close it.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local capture=dofile(c.capture_helper)
local active=false;local frames=0;local pumps=0;local nmi=0;local rti=0;local after=0;local depth=0;local writes=0;local draws=0;local first_on_frame=nil
local trace=assert(io.open(c.output..'/trace.tsv','w'));local ledger=assert(io.open(c.output..'/writes.tsv','w'));ledger:write('address\tbefore\tvalue\tpc\n')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function log(tag)local s=emu.getState();trace:write(string.format('%s\tframe=%d\tpumps=%d\tnmi=%d\trti=%d\tafter=%d\tdepth=%d\twrites=%d\tpc=%06X\tsp=%04X\tphase=%02X\thdma=%d\n',tag,frames,pumps,nmi,rti,after,depth,writes,pc(s),s['cpu.sp'],r(0x160b),s['dmaController.hdmaChannels']))end
local function cb(a,f)emu.addMemoryCallback(function()if active then f()end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(function()if active then frames=frames+1;assert(frames<=5,'5frame cap')end end,emu.eventType.endFrame)
emu.addEventCallback(function()if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
emu.addMemoryCallback(function(a,v)
 if not active then return end
 if a>=0x7e0000 and a<=0x7fffff then a=a-0x7e0000 elseif a&0xffff<0x2000 then a=a&0x1fff end
 assert(a>=0 and a<0x20000);writes=writes+1;ledger:write(string.format('%05X\t%02X\t%02X\t%06X\n',a,r(a),v,pc(emu.getState())))
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
cb(0x008003,function()pumps=pumps+1;assert(pumps<=5,'5pump cap')end)
for _,a in ipairs({0x00a0a5,0x00a443,0x00a4b9,0x00a498,0x009aaa,0x0098bc,0x00c634,0x00c666,0x00c6db,0x21e100,0x21e800})do cb(a,function()error('forbidden body replay, generation, close or story dispatch')end)end
cb(0x0099cd,function()draws=draws+1;if not first_on_frame then first_on_frame=frames end;assert(r(0x160b)&0x10==0x10,'only native blink-on tail draw');log('TAIL_REDRAW')end)
cb(0x008488,function()assert(depth==0);depth=1;nmi=nmi+1;log('NMI_ENTRY')end)
cb(0x0084ab,function()
 assert(depth==1);rti=rti+1;local s=emu.getState();assert(s['cpu.needNmi']==false and s['cpu.irqSource']==0,'clean native RTI');local sp=s['cpu.sp'];local target=r(sp+2)|(r(sp+3)<<8)|(r(sp+4)<<16);log('NMI_RTI')
 local token;token=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(token,emu.callbackType.exec,target,target,emu.cpuType.snes,emu.memType.snesMemory)
  if not active then return end;local z=emu.getState();assert(depth==1 and z['cpu.needNmi']==false and z['cpu.irqSource']==0,'native RTI actually returned');depth=0;after=after+1;log('NMI_AFTER_RTI')
 end,emu.callbackType.exec,target,target,emu.cpuType.snes,emu.memType.snesMemory)
end)
local terminal_token;terminal_token=emu.addMemoryCallback(function()
 if not active then return end
 local s=emu.getState();assert(s['cpu.a']&255==0 and s['cpu.ps']&2==2 and s['cpu.sp']==0x1f05 and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'same native12 wait ABI')
 assert(rw(0x129c)==c.wait and rw(0x129f)==0xc379,'same held text pointer/end');log('ZERO_INPUT_WAIT')
 if r(0x160b)~=0xb1 then return end
 assert(pumps==4 and frames==4 and nmi==4 and rti==4 and after==4 and depth==0 and draws==2,'four delivered blink updates')
 assert(first_on_frame and frames>first_on_frame,'a full frame after first tail redraw')
 local p='dmaController.channel[0].';assert(s['dmaController.hdmaChannels']&1==1 and s[p..'srcBank']==0x7f and s[p..'srcAddress']==0 and s[p..'hdmaBank']==0x7f and s[p..'hdmaIndirectAddressing']==true and s[p..'destAddress']==0x26 and s[p..'transferMode']==1,'native window HDMA channel0')
 active=false;emu.removeMemoryCallback(terminal_token,emu.callbackType.exec,0x00dd14,0x00dd14,emu.cpuType.snes,emu.memType.snesMemory);log('VISIBLE_ON_TERMINAL');capture.capture(c.output,'final')
 capture.finish(c.output,string.format('{"result":"NATIVE12_BLINK_ON_DELIVERED","frames":%d,"pumps":%d,"nmi":%d,"rti":%d,"after_rti":%d,"tail_redraws":%d,"first_redraw_frame":%d,"writes":%d,"phase":%d,"glyphs":0,"window_generations":0,"input_progress":0,"stop_pc":%d,"sp":%d}\n',frames,pumps,nmi,rti,after,draws,first_on_frame,writes,r(0x160b),pc(s),s['cpu.sp']),function()trace:flush();trace:close();ledger:flush();ledger:close()end)
end,emu.callbackType.exec,0x00dd14,0x00dd14,emu.cpuType.snes,emu.memType.snesMemory)
local load_token;load_token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(load_token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();local s=emu.getState();assert(pc(s)==0xdd14 and s['cpu.sp']==0x1f05 and r(0x160b)==0xad,'same native12 off-phase parent boundary')
 f=assert(io.open(c.reference_ram,'rb'));local expected=f:read('*a');f:close();assert(#expected==0x20000);for a=0,0x1ffff do assert(r(a)==expected:byte(a+1),'exact saved parent RAM')end
 log('EXACT_PARENT_OFF_STATE');active=true
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
