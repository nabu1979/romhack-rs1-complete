-- Reuses the documented artificial positioning fixture.
-- No battle RAM/HP/AI writes, no artificial victory. Stop after F5 load.
local root='/workspace/scratch/6feb9947d653/'
local dst=root..'analysis/work/sheraha_spell_mapping/'
local out=assert(io.open(dst..'wsc_f5_reads.tsv','w'))
local frame,restored,readCount,lastRead,battle,finishing=0,false,0,0,false,false
local function log(s) out:write(frame..'\t'..s..'\n');out:flush() end
local function r(a) return emu.read(a,emu.memType.wsWorkRam) end
local function save(name) local q=assert(io.open(dst..name,'wb'));q:write(emu.createSavestate());q:close() end
local restorecb
restorecb=emu.addMemoryCallback(function()
 if restored then return end
 restored=true
 emu.removeMemoryCallback(restorecb,emu.callbackType.exec,0,0xfffff,emu.cpuType.ws,emu.memType.wsMemory)
 local q=assert(io.open(root..'restored/analysis_wsc/work/sheryl_map_ready.mst','rb'))
 local data=q:read('*a');q:close();assert(emu.loadSavestate(data))
 local before={r(0xc000),r(0xe071),r(0xe072),r(0xf0b9)}
 local state=emu.createSavestate();assert(emu.loadSavestate(state))
 for i,a in ipairs({0xc000,0xe071,0xe072,0xf0b9}) do assert(r(a)==before[i]) end
 log(string.format('RESTORE_ROUNDTRIP_OK state=%02X map=%02X%02X mode=%02X',before[1],before[3],before[2],before[4]))
 for a,v in pairs({[0xf03d]=67,[0xf03e]=0,[0xf03f]=86,[0xf040]=0,[0xf042]=0x10}) do
  log(string.format('FIXTURE_WRITE %04X %02X->%02X',a,r(a),v));emu.write(a,v,emu.memType.wsWorkRam)
 end
 local a=0xefe9+0x59;local v=(r(a)&0xcf)|0x10
 log(string.format('FIXTURE_WRITE %04X %02X->%02X',a,r(a),v));emu.write(a,v,emu.memType.wsWorkRam)
 save('wsc_fixture_ready.mst')
end,emu.callbackType.exec,0,0xfffff,emu.cpuType.ws,emu.memType.wsMemory)
emu.addEventCallback(function() emu.setInput({a=restored and not battle and frame%30<2},0,0) end,emu.eventType.inputPolled)
emu.addMemoryCallback(function() if restored then battle=true;log('BATTLE_START');save('wsc_battle_entry.mst') end end,emu.callbackType.exec,0x9001a,0x9001a,emu.cpuType.ws,emu.memType.wsMemory)
emu.addMemoryCallback(function(address,value)
 if not restored then return end
 local s=emu.getState();readCount=readCount+1;lastRead=frame
 log(string.format('F5_READ addr=%05X value=%02X CS:IP=%04X:%04X DS=%04X ES=%04X AX=%04X BX=%04X CX=%04X DX=%04X SI=%04X DI=%04X',
 address,value,s['cpu.cs'],s['cpu.ip'],s['cpu.ds'],s['cpu.es'],s['cpu.ax'],s['cpu.bx'],s['cpu.cx'],s['cpu.dx'],s['cpu.si'],s['cpu.di']))
end,emu.callbackType.read,0x1f2648,0x1f266f,emu.cpuType.ws,emu.memType.wsPrgRom)
emu.addEventCallback(function()
 frame=frame+1
 if readCount>0 and frame>lastRead+30 and not finishing then
  finishing=true
  local cb
  cb=emu.addMemoryCallback(function()
   emu.removeMemoryCallback(cb,emu.callbackType.exec,0,0xfffff,emu.cpuType.ws,emu.memType.wsMemory)
   save('wsc_f5_loaded.mst')
   local q=assert(io.open(dst..'wsc_f5_loaded_wram.bin','wb'));for a=0,65535 do q:write(string.char(r(a))) end;q:close()
   log('SUCCESS F5_READS='..readCount);out:close();emu.stop()
  end,emu.callbackType.exec,0,0xfffff,emu.cpuType.ws,emu.memType.wsMemory)
 elseif frame>=1800 then log('FAIL_TIMEOUT state='..r(0xc000));out:close();emu.stop() end
end,emu.eventType.endFrame)
