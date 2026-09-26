from pathlib import Path
import hashlib, json, re
ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'analysis/work/sfc_native_boundary'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
lines = (WORK / 'trace.tsv').read_text().splitlines()
def record(tag):
    selected = [s for s in lines if s.startswith(tag+'\t')]
    assert len(selected)==1, (tag,len(selected))
    return dict(re.findall(r'(\w+)=([^ ]+)',selected[0].split('\t')[1]))
begin, entry, returned, restored, end = [record(t) for t in ('NATIVE_BEGIN','JSL_ENTRY','MATCHED_NATIVE_RETURN','REGISTERS_RESTORED','EVENT_CONTINUATION')]
assert begin['command']=='0008' and begin['mode']=='00'
assert begin['PC']=='00:A17F' and entry['PC']=='00:A184'
assert returned['PC']=='00:A188' and restored['PC']=='00:A18D' and end['PC']=='00:A0D2'
for field in ('D','X','Y','P','SP','DB','mode','context'):
    assert begin[field]==restored[field], field
assert entry['SP']==returned['SP']
assert int(begin['SP'],16)-int(entry['SP'],16)==8
assert begin['A']=='8000' and restored['A']=='8802'
assert int(returned['frame'])-int(begin['frame'])==83
assert any('PC=01:BEB7 D=1800 ' in s for s in lines)
rom=ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc'
assert sha(rom)=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
b=rom.read_bytes()
assert b[0x217f:0x2190].hex()=='da5a0b8b082205800128ab2b7afa4cd2a0'
assert b[0xbeac:0xbecd].hex()=='8b4bab0bc220a90018482ba50c852eadf015eb290f000aaae220fc8cbe2bab6ba9'
before=(WORK/'entry_ram.bin').read_bytes();after=(WORK/'return_ram.bin').read_bytes()
assert len(before)==len(after)==512
assert before[0x9b:0xbc]==after[0x9b:0xbc]
diff=[{'address':f'{0x1200+i:04X}','before':f'{a:02X}','after':f'{z:02X}'} for i,(a,z) in enumerate(zip(before,after)) if a!=z]
result={'status':'passed','method':'original ROM, saved-state resume and A-button input only; no ROM or CPU/RAM injection',
 'scope':'one native command 0800; before/after equality, not every intermediate write or all native commands',
 'start':begin,'jsl':entry,'return':returned,'restored':restored,'continuation':end,
 'frame_span':83,'registers_not_preserved':['A'], 'observed_context_bytes_equal':33,'ram_sample_start':'1200','ram_sample_size':512,'ram_sample_differences':diff,
 'source_state_sha256':sha(ROOT/'restored/analysis/work/sfc_call_v10/last.mss'),
 'rom_sha256':sha(rom),'files':{p.name:sha(p) for p in WORK.iterdir() if p.is_file() and p.name!='result.json'}}
(WORK/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':'passed','frame_span':83,'ram_sample_difference_count':len(diff),'differences':diff},ensure_ascii=False))
