-- Read-only sprite source/copy instrumentation. Never returns replacement read values.
local sprite_rows={};local sprite_counts={};local source_seen={};local source_count=0;local source_min=nil;local source_max=nil
local write_seen={};local write_count=0;local write_min=nil;local write_max=nil;local copy_active=false;local copy_destination=nil;local loop_count=0
local function sprite_log(tag)
 local s=emu.getState();sprite_counts[tag]=(sprite_counts[tag]or 0)+1
 sprite_rows[#sprite_rows+1]=string.format('%d\t%s\tpc=%02X:%04X\ta=%04X\tx=%04X\ty=%04X\tp=%02X\td=%04X\tdb=%02X\tactor_resource=%02X\tactor_dest=%04X\n',frame,tag,s['cpu.k'],s['cpu.pc'],s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.ps'],s['cpu.d'],s['cpu.dbr'],r(0x10002+(s['cpu.x']&65535)),rw(0x1000e+(s['cpu.x']&65535)))
end
local function memory_dump(n,mt,len)
 if not mt then file(n..'.unsupported','Memory type unavailable');return end
 local t={}for a=0,len-1 do t[#t+1]=string.char(emu.read(a,mt))end;file(n,table.concat(t))
end
local function sprite_snap(n)
 memory_dump(n..'.sram',emu.memType.snesSaveRam,8192)
 memory_dump(n..'.vram',emu.memType.snesVideoRam,65536)
 memory_dump(n..'.cgram',emu.memType.snesCgRam,512)
 memory_dump(n..'.oam',emu.memType.snesSpriteRam,544)
 local state=emu.getState();local t={}for k,v in pairs(state)do if type(v)~='table'then t[#t+1]=tostring(k)..'='..tostring(v)..'\n'end end;table.sort(t);file(n..'.state.txt',table.concat(t))
end
local function unique(t)local n=0 for _ in pairs(t)do n=n+1 end return n end
local function sprite_flush()
 file('sprite_trace.tsv',table.concat(sprite_rows))
 local c={}for k,v in pairs(sprite_counts)do c[#c+1]=string.format('"%s":%d',k,v)end;table.sort(c)
 file('sprite_counts.json',string.format('{"hooks":{%s},"copy_loop_count":%d,"source_read_count":%d,"source_unique":%d,"source_min":%d,"source_max":%d,"copy_destination":%d,"copy_write_count":%d,"copy_write_unique":%d,"copy_write_min":%d,"copy_write_max":%d}\n',table.concat(c,','),loop_count,source_count,unique(source_seen),source_min or -1,source_max or -1,copy_destination or -1,write_count,unique(write_seen),write_min or -1,write_max or -1))
end
local mt={}for k,v in pairs(emu.memType)do mt[#mt+1]=tostring(k)..'='..tostring(v)..'\n'end;table.sort(mt);file('memory_types.txt',table.concat(mt))
-- Locate the existing/custom source-load+destination-store loop from actual loaded ROM.
local copy_loop=nil
for a=0x10a100,0x10a1f8 do
 if emu.read(a,emu.memType.snesPrgRom)==0xbf and emu.read(a+4,emu.memType.snesPrgRom)==0x99 then copy_loop=0x210000+(a&0x7fff)+0x8000;break end
end
assert(copy_loop,'Sprite copy loop was not found in $21:A100 block')
for addr,tag in pairs({[0x21a000]='DIMENSIONS_ENTRY',[0x02e3f5]='DIMENSIONS_RETURN',[0x21a100]='BITMAP_ENTRY',[0x21a200]='PALETTE_ENTRY',[0x02d43f]='BITMAP_RETURN',[copy_loop]='IMAGE_COPY_LOOP'})do
 emu.addMemoryCallback(function()
  if phase~='run'then return end
  if tag=='IMAGE_COPY_LOOP'then
   loop_count=loop_count+1;copy_active=true
   if not copy_destination then copy_destination=emu.getState()['cpu.y'];sprite_log('IMAGE_COPY_FIRST')end
   return
  end
  sprite_log(tag)
  if tag=='BITMAP_RETURN'then
   copy_active=false
   if copy_destination then local t={}for a=0,cfg.image_bytes-1 do t[#t+1]=string.char(r(0x10000+copy_destination+a))end;file('copied_image.bin',table.concat(t));sprite_snap('after_bitmap_copy');sprite_flush()end
  end
 end,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not copy_active then return end
 source_count=source_count+1;source_seen[a]=true;source_min=source_min and math.min(source_min,a)or a;source_max=source_max and math.max(source_max,a)or a
end,emu.callbackType.read,cfg.image_offset-64,cfg.image_offset+cfg.image_bytes+63,emu.cpuType.snes,emu.memType.snesPrgRom)
emu.addMemoryCallback(function(a,v)
 if phase~='run'or not copy_active then return end
 local s=emu.getState();if s['cpu.k']~=0x21 or s['cpu.pc']<0xa100 or s['cpu.pc']>=0xa200 then return end
 write_count=write_count+1;write_seen[a]=true;write_min=write_min and math.min(write_min,a)or a;write_max=write_max and math.max(write_max,a)or a
end,emu.callbackType.write,0x10000,0x1ffff,emu.cpuType.snes,emu.memType.snesWorkRam)
