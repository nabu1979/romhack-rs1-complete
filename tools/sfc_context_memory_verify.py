from pathlib import Path
import hashlib,json,re,importlib.util
D=Path('analysis/work/sfc_context_memory');R=Path('.')
rom=(R/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(rom).hexdigest()=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
results={}
for mode in ['original','patched']:
 text=(D/f'{mode}.tsv').read_text();assert 'SUCCESS 5 ROUTINES' in text and 'ERROR' not in text
 rows={}
 for line in text.splitlines():
  if line.startswith('RESULT '):
   row=dict(re.findall(r'(\w+)=([^ ]+)',line));rows[row['phase']]=row
 assert len(rows)==5
 results[mode]=rows
 for phase,first in [('save',0xa0),('load',0xb0),('invalid',0xc0),('reset',0xd0),('cleanup',0xe0)]:
  expected=bytes(16)if phase=='reset'or(mode=='patched'and phase in ['load','invalid','cleanup'])else bytes(range(first,first+16))
  assert rows[phase]['context']==expected.hex().upper()
  assert rows[phase]['neighbors']==('00:00'if phase=='reset'else'69:96')
for phase in results['original']:
 for key in ['cpu','A','P','SP','D','DB']:assert results['original'][phase][key]==results['patched'][phase][key]
assert (D/'original_save.srm').read_bytes()==(D/'patched_save.srm').read_bytes()
s=(D/'original_save.srm').read_bytes();assert len(s)==8192
assert sum(int.from_bytes(s[i:i+2],'little')for i in range(0,0x9fc,2))&65535==int.from_bytes(s[0x9fc:0x9fe],'little')
assert s[0x9fe:0xa00]==bytes.fromhex('cdcd')
watch=(D/'watch.tsv').read_text();assert 'SUCCESS' in watch and 'positive_control=45' in watch
assert (D/'access_mask.bin').read_bytes()==bytes(4096)
report={'status':'PASS scoped checks','native_routines_each':5,'clear_paths_verified':['reset initializer','successful load hook','checksum-rejected load hook','battle cleanup hook'],'native_return_registers_equal':True,'save_images_equal':True,'watched_window':'7F:F000-FFFF','watched_accesses':0,'positive_control_accesses':45,'candidate':'7F:FF00-FF0F','globally_unused_proven':False,'battle_origin_setting_connected':False,'limitations':['artificial CPU entries; IRQ/NMI disabled for native probes','no full game reset/menu load/victory traversal','one encounter setup window; not all battle effects or DMA pathways','initial timeout excluded']}
(D/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
