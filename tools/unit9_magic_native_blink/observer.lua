-- Bounded native fade primitive at the already verified unused-tail seam.
-- No observer writes, register forcing, sound requests or common-code edits.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local active=false;local frames=0;local pumps=0;local nmi=0;local middle=false
local counts={fade_out=0,fade_in=0,wait=0,brightness_writes=0,cgram_writes=0}
local initial_cgram;local flag;local cgtype
for k,v in pairs(emu.memType)do if tostring(k):lower()=='snescgram'then assert(cgtype==nil);cgtype=v end end
assert(cgtype~=nil,'CGRAM memory type required')
local trace=assert(io.open(c.output..'/trace.tsv','w'))
trace:write('tag\tframe\tpumps\tnmi\tpc\tsp\tbrightness\tblank\tptr\tflag11AD\n')
local levels=assert(io.open(c.output..'/brightness.tsv','w'))
levels:write('frame\tpumps\tpc\tvalue\n')
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function pc(s)return s['cpu.k']*65536+s['cpu.pc']end
local function cgram()local t={}for a=0,511 do t[#t+1]=string.char(emu.read(a,cgtype))end;return table.concat(t)end
local function write(name,data)local f=assert(io.open(c.output..'/'..name,'wb'));f:write(data);f:close()end
local function log(tag)
 local s=emu.getState();trace:write(string.format('%s\t%d\t%d\t%d\t%06X\t%04X\t%d\t%s\t%04X\t%02X\n',tag,frames,pumps,nmi,pc(s),s['cpu.sp'],s['ppu.screenBrightness'],tostring(s['ppu.forcedBlank']),rw(0x129c),r(0x11ad)))
end
local function snapshot(name)
 local cg=cgram();assert(cg==initial_cgram,'CGRAM changed');write(name..'.cgram',cg)
 capture.capture(c.output,name)
end
local function safe(fn)return function(...)
 local ok,err=pcall(fn,...)
 if not ok then active=false;log('FAIL');write('FAIL.json',string.format('{"result":"FAIL","reason":%q,"frames":%d,"pumps":%d}\n',tostring(err),frames,pumps));trace:flush();levels:flush();emu.stop()end
end end
local function cb(a,fn)emu.addMemoryCallback(safe(function()if active then fn()end end),emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addEventCallback(safe(function()if active then frames=frames+1;assert(frames<=64,'frame cap')end end),emu.eventType.endFrame)
emu.addEventCallback(function()if active then emu.setInput({a=false,b=false,x=false,y=false,l=false,r=false,up=false,down=false,left=false,right=false,start=false,select=false},0,0)end end,emu.eventType.inputPolled)
cb(0x008003,function()pumps=pumps+1;assert(pumps<=44,'pump cap')end)
cb(0x008488,function()nmi=nmi+1 end)
cb(0x01b716,function()counts.fade_out=counts.fade_out+1;assert(c.side=='candidate');log('FADE_OUT')end)
cb(0x01b6ff,function()counts.fade_in=counts.fade_in+1;assert(c.side=='candidate');log('FADE_IN')end)
cb(0x00c695,function()counts.wait=counts.wait+1;log('NATIVE_WAIT')end)
cb(0x00c6a9,function()
 if pumps~=19 or middle then return end
 middle=true;local s=emu.getState()
 assert(s['ppu.screenBrightness']==(c.side=='candidate'and 0 or 15)and s['ppu.forcedBlank']==false,'actual midpoint brightness')
 assert(nmi>=19 and frames>=18,'actual midpoint display opportunity');log('MIDPOINT');snapshot('midpoint')
end)
for _,a in ipairs({0x002121,0x002122,0x012121,0x012122})do
 emu.addMemoryCallback(function()if active then counts.cgram_writes=counts.cgram_writes+1 end end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
for _,address in ipairs({0x002100,0x012100})do emu.addMemoryCallback(function(a,v)
 if not active then return end
 counts.brightness_writes=counts.brightness_writes+1;levels:write(string.format('%d\t%d\t%06X\t%02X\n',frames,pumps,pc(emu.getState()),v))
end,emu.callbackType.write,address,address,emu.cpuType.snes,emu.memType.snesMemory)end
cb(0x048004,function()error('unexpected audio request')end)
cb(0x00a0a5,function()
 local ptr=rw(0x129c);assert(ptr>=0xc354 and ptr<=c.terminal,'tail scope');assert(rw(0x129f)==0xc379,'unchanged event end')
 if ptr~=c.terminal then log('DISPATCH');return end
 local s=emu.getState();assert(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0,'normal interpreter return ABI')
 assert(s['ppu.screenBrightness']==15 and s['ppu.forcedBlank']==false,'brightness restored')
 assert(r(0x11ad)==flag and r(0x16c0)==0,'guarded flags unchanged')
 assert(pumps==c.expected_pumps and nmi==pumps and middle,'bounded native exposure')
 assert(counts.wait==2,'two native waits')
 assert(counts.fade_out==(c.side=='candidate'and 1 or 0)and counts.fade_in==counts.fade_out,'selected fades')
 assert(counts.cgram_writes==0,'no CGRAM mutation')
 log('NORMAL_INTERPRETER_RETURN');active=false;snapshot('final')
 capture.finish(c.output,string.format('{"result":"NATIVE_BLINK_PRIMITIVE_RETURN","side":%q,"frames":%d,"pumps":%d,"nmi":%d,"fade_out":%d,"fade_in":%d,"native_waits":%d,"brightness_writes":%d,"cgram_writes":%d,"stop_pc":%d,"sp":%d,"brightness":15,"forced_blank":false,"flag11AD":%d,"postreturn_native_wait_pumps":4,"cross_ROM_unused_tail_compatibility":true,"own_ROM_prefix_claim":false}\n',c.side,frames,pumps,nmi,counts.fade_out,counts.fade_in,counts.wait,counts.brightness_writes,counts.cgram_writes,pc(s),s['cpu.sp'],flag),function()trace:flush();trace:close();levels:flush();levels:close()end)
end)
local load_token;load_token=emu.addMemoryCallback(safe(function()
 emu.removeMemoryCallback(load_token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close();local s=emu.getState()
 assert(pc(s)==0x21e1b4 and s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and s['cpu.ps']==0xa0,'pinned seam ABI')
 assert(rw(0x129c)==0xc354 and rw(0x129f)==0xc379 and r(0x129b)==0 and r(0x129e)==0x22,'unfetched tail')
 assert(s['ppu.screenBrightness']==15 and s['ppu.forcedBlank']==false,'entry brightness guard')
 flag=r(0x11ad);assert(flag&2==0 and r(0x16c0)==0,'entry flags guard')
 f=assert(io.open(c.reference_ram,'rb'));local expected=f:read('*a');f:close();assert(#expected==0x20000)
 for a=0,0x1ffff do assert(r(a)==expected:byte(a+1),'exact entry RAM')end
 assert(emu.getMemorySize(cgtype)==512,'CGRAM size');initial_cgram=cgram();log('ENTRY');snapshot('entry');active=true
end),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
