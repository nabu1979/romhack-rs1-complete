-- Explicit cross-ROM compatibility seam. The legacy state is never called same-ROM lineage.
local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')))
local capture=dofile(c.capture_helper)
local active=false;local frames=0;local writes=0;local op4a=0;local op47=0
local r=function(a)return emu.read(a,emu.memType.snesWorkRam)end
local rw=function(a)return r(a)|(r(a+1)<<8)end
local ledger=assert(io.open(c.output..'/seam_writes.tsv','w'));ledger:write('address\tbefore\tvalue\tnextpc\n')
local function statefile(s)
 local keys={}for k in pairs(s)do keys[#keys+1]=k end;table.sort(keys)
 local f=assert(io.open(c.output..'/restored_state.tsv','w'))
 for _,k in ipairs(keys)do f:write(k..'\t'..tostring(s[k])..'\n')end;f:close()
end
local function finish(tag)
 capture.capture(c.output,'entry')
 capture.finish(c.output,string.format('{"result":%q,"frames":%d,"writes":%d,"native4a":%d,"native47":%d}\n',tag,frames,writes,op4a,op47),function()ledger:flush();ledger:close()end)
end
emu.addEventCallback(function()if active then frames=frames+1;assert(frames<=2,'seam frame cap')end end,emu.eventType.endFrame)
emu.addMemoryCallback(function(a,v)
 if not active then return end;if a>=0x7e0000 and a<=0x7fffff then a=a-0x7e0000 elseif a&0xffff<0x2000 then a=a&0x1fff end;writes=writes+1;local s=emu.getState();ledger:write(string.format('%05X\t%02X\t%02X\t%02X:%04X\n',a,r(a),v,s['cpu.k'],s['cpu.pc']))
end,emu.callbackType.write,0,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
for a,name in pairs({[0x00b2ba]='4a',[0x00af68]='47'})do emu.addMemoryCallback(function()
 if not active then return end
 if name=='4a'then assert(rw(0x129c)==0xc354);op4a=op4a+1 else assert(rw(0x129c)==0xc35f);op47=op47+1 end
end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
if c.mode~='baseline'then
 emu.addMemoryCallback(function()
  if not active then return end
  assert(op4a==1 and op47==1 and frames==0,'native seam only')
  assert(rw(0x129c)==0xc363 and rw(0x129f)==0xc379 and r(0x116f)==0 and r(0xa4a0)==8)
  for i=1,8 do assert(r(0xa4a0+i)==((i==6 or i==7)and 0x80 or 0))end
  finish('OWN_ROM_ROUTE_ENTRY_BEFORE_FIRST_PUMP')
 end,emu.callbackType.exec,c.gateway_labels.route_entry,c.gateway_labels.route_entry,emu.cpuType.snes,emu.memType.snesMemory)
 for _,a in ipairs({c.gateway_labels.delegate,c.labels.pump,0x008003})do emu.addMemoryCallback(function()if active then error('seam left authorized entry path')end end,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)end
end
local token;token=emu.addMemoryCallback(function()
 emu.removeMemoryCallback(token,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(c.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 local s=emu.getState();statefile(s)
 assert(s['cpu.k']==0x21 and s['cpu.pc']==0xe1b4 and s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and s['cpu.ps']==0xa0)
 assert(rw(0x129c)==0xc354 and rw(0x129f)==0xc379 and r(0x129b)==0 and r(0x129e)==0x22)
 local q=assert(io.open(c.reference_ram,'rb'));local expected=q:read('*a');q:close();assert(#expected==0x20000)
 for a=0,0x1ffff do assert(r(a)==expected:byte(a+1),'restored RAM mismatch')end
 active=true
 if c.mode=='baseline'then finish('LEGACY_BOUNDARY_TERMINAL_SMOKE_ZERO_STEPS')end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
