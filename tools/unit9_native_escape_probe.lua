-- Native battle-menu escape reachability. Restores one authentic source state;
-- no CPU/action/result/HP/progress/context writes after restore.
local cfg=dofile(assert(os.getenv('RS1_UNIT9_ESCAPE_JOB')))
local phase='restore';local frame=0;local records={};local vms={};local visits={}
local counts={cleanup=0,qualification=0,award=0,store=0,field=0,npc=0,reset=0}
local legacy_records={}
local npc_frame=nil;local cleanup_return=nil
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function rw(a)return r(a)|(r(a+1)<<8)end
local function raw(a,n)local t={}for i=0,n-1 do t[#t+1]=string.format('%02X',r(a+i))end;return table.concat(t)end
local function log(tag)
 local s=emu.getState();records[#records+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tsp=%04X\tvm=%02X:%04X\tscope=%s\tcontext=%s\tlegacy=%02X\tB8B9=%02X\tresult=%04X\therostate=%04X\taction=%s\tcursor=%04X\thero=%d\tenemy=%d\tmaxenemy=%d\tdepth=%02X\tmode=%02X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],s['cpu.sp'],r(0x1271),rw(0x126f),raw(0x1ff10,2),raw(0x1ff00,16),r(0x1ff41),r(0x10f9),rw(0x15f2),rw(0x1600c),raw(0x1373,2),rw(0x12cc),rw(0x1600e),rw(0x1700e),rw(0x17010),r(0x129b),r(0x1684))
end
local function snapshot(n)
 local t={}for a=0,0x1ffff do t[#t+1]=string.char(r(a))end
 local f=assert(io.open(cfg.output..'/'..n..'.ram','wb'));f:write(table.concat(t));f:close()
 f=assert(io.open(cfg.output..'/'..n..'.mss','wb'));f:write(emu.createSavestate());f:close()
 f=assert(io.open(cfg.output..'/'..n..'.png','wb'));f:write(emu.takeScreenshot());f:close()
end
local function finish()
 phase='saving';log('STOP');snapshot('final')
 local f=assert(io.open(cfg.output..'/trace.tsv','w'));f:write(table.concat(records));f:close()
 f=assert(io.open(cfg.output..'/vm.tsv','w'));local keys={}for k in pairs(vms)do keys[#keys+1]=k end;table.sort(keys)
 for _,k in ipairs(keys)do f:write(k..'\t'..vms[k]..'\n')end;f:close()
 f=assert(io.open(cfg.output..'/legacy.tsv','w'));f:write(table.concat(legacy_records));f:close()
 f=assert(io.open(cfg.output..'/result.json','w'));local parts={}for k,v in pairs(counts)do parts[#parts+1]=string.format('"%s":%d',k,v)end;table.sort(parts)
 f:write('{"frames":'..frame..','..table.concat(parts,',')..'}\n');f:close();phase='done';emu.stop()
end
local function arm_cleanup(s,call_entry)
 if cleanup_return then return end
 -- Original 02:8004 uses JSR C001, then RTL at 02:8007.
 local sp=s['cpu.sp'];if not call_entry then assert(rw(sp+1)==0x8006)end;cleanup_return=0x028007
 local return_sp=call_entry and sp or sp+2
 local c;c=emu.addMemoryCallback(function()
  if phase~='run'or emu.getState()['cpu.sp']~=return_sp then return end
  log('CLEANUP_RETURN');emu.removeMemoryCallback(c,emu.callbackType.exec,cleanup_return,cleanup_return,emu.cpuType.snes,emu.memType.snesMemory)
  if cfg.stop_cleanup_return then finish()else snapshot('cleanup_return')end
 end,emu.callbackType.exec,cleanup_return,cleanup_return,emu.cpuType.snes,emu.memType.snesMemory)
end
local cb;cb=emu.addMemoryCallback(function()
 if phase~='restore'then return end
 emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
 local f=assert(io.open(cfg.state,'rb'));assert(emu.loadSavestate(f:read('*a')));f:close()
 phase='run';log('RESTORED');snapshot('setup')
 if cfg.stop_cleanup_return then local s=emu.getState();assert(s['cpu.k']==2 and s['cpu.pc']==0x8004);arm_cleanup(s,true)end
end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
local hooks={[0x02c001]='cleanup',[0x21c100]='qualification',[0x21c200]='award',[cfg.storage]='store',[0x01c139]='field',[0x01c0da]='npc',[0x00818a]='reset'}
emu.addMemoryCallback(function()if phase=='run'then log('CLEANUP_CALL');snapshot('cleanup_call')end end,emu.callbackType.exec,0x028004,0x028004,emu.cpuType.snes,emu.memType.snesMemory)
emu.addMemoryCallback(function()if phase=='run'then log('AWARD_RETURN');snapshot('award_return')end end,emu.callbackType.exec,0x21bd04,0x21bd04,emu.cpuType.snes,emu.memType.snesMemory)
for addr,name in pairs(hooks)do emu.addMemoryCallback(function()
 if phase~='run'then return end;counts[name]=counts[name]+1;log(name:upper());snapshot(name..counts[name])
 if name=='npc'then npc_frame=frame end
 if name=='cleanup'then arm_cleanup(emu.getState())end
end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)end
emu.addMemoryCallback(function()
 if phase~='run'then return end;local k=string.format('%02X:%04X',r(0x1271),rw(0x126f));vms[k]=(vms[k]or 0)+1
 if not visits[k]then visits[k]=true;log('VM_FIRST_'..k)end
 if cfg.stop_first_ai and k=='1D:8451'then finish()end
end,emu.callbackType.exec,0x00dda2,0x00dda2,emu.cpuType.snes,emu.memType.snesMemory)
for _,kind in ipairs({emu.callbackType.read,emu.callbackType.write})do emu.addMemoryCallback(function(a,v)
 if phase~='run'then return end;local s=emu.getState()
 legacy_records[#legacy_records+1]=string.format('%d\t%s\t%05X\t%02X\t%02X:%04X\n',frame,kind==emu.callbackType.read and 'read'or'write',a,v,s['cpu.k'],s['cpu.pc'])
end,kind,0x1ff20,0x1ff41,emu.cpuType.snes,emu.memType.snesWorkRam)end
for _,span in ipairs({{0x15f2,0x15f3},{0x1ff00,0x1ff11},{0x10f9,0x10f9},{0x1600c,0x1600d},{0x1373,0x1374}})do emu.addMemoryCallback(function(a,v)
 if phase=='run'then log(string.format('WRITE_%05X_%02X',a&0x1ffff,v))end
end,emu.callbackType.write,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)end
emu.addEventCallback(function()
 if phase~='run'then return end
 local inp={a=false,b=false,x=false,y=false,up=false,down=false,left=false,right=false,start=false,select=false,l=false,r=false}
 if not npc_frame then for _,p in ipairs(cfg.inputs or {})do if frame>=p[1]and frame<p[2]then inp[p[3]]=true end end end
 emu.setInput(inp,0,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 if phase~='run'then return end;frame=frame+1
 local shot=false;for _,n in ipairs(cfg.shots or {})do if frame==n then shot=true end end
 local done=frame>=cfg.frames or cfg.stop_after_npc and npc_frame and frame-npc_frame>=30
 if shot or done then phase='pending';local c;c=emu.addMemoryCallback(function()
  emu.removeMemoryCallback(c,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)
  if done then finish()else phase='run';log('FRAME_'..frame);snapshot('frame_'..frame)end
 end,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end
end,emu.eventType.endFrame)
