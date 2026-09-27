from pathlib import Path
import json,re,hashlib,importlib.util
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
o=(D/'original.tsv').read_text();p=(D/'patched.tsv').read_text()
assert 'ERROR'not in o+p and 'SUCCESS 8 CASES'in o and 'SUCCESS 8 CASES'in p
def line(s,n):return re.search(rf'^RESULT {n} (.*)$',s,re.M).group(1)
for n in range(1,9):
 assert line(o,n).split(' actor=')[0]==line(p,n).split(' actor=')[0]
 if n>1:
  assert (D/f'original_{n}_actor.bin').read_bytes()==(D/f'patched_{n}_actor.bin').read_bytes()
a=(D/'original_1_actor.bin').read_bytes();b=(D/'patched_1_actor.bin').read_bytes()
assert len(a)==len(b)==256
allowed={*range(0xe,0x12),0x1a,0x22,*range(0x26,0x44),*range(0x53,0x63),0x65}
assert {i for i in range(256)if a[i]!=b[i]}<=allowed
assert int.from_bytes(b[0xe:0x10],'little')==int.from_bytes(b[0x10:0x12],'little')==40000
assert b[0x1a]==b[0x22]==80
assert b[0x26:0x30]==b[0x30:0x3a]==bytes.fromhex('00280028002800280028')
assert b[0x3a:0x44]==bytes.fromhex('00b10055004100000048')
assert b[0x53:0x63]==bytes.fromhex('6409'+'ff'*14)and b[0x65]==1
s=(D/'combined.tsv').read_text();assert 'ERROR'not in s and 'SUCCESS COMBINED'in s
assert s.count('FIXTURE ID ')==1 and s.count('NATIVE DEFINITION LOADER')==1
reads={int(a,16):int(v,16)for a,v in re.findall(r'ROM READ ([0-9A-F]+) ([0-9A-F]+)',s)}
m=json.loads((D/'manifest.json').read_text());payload=bytes.fromhex(m['payload'])
assert bytes(reads[i]for i in range(0x228100,0x22810f))==payload
ram=(D/'combined_ram.bin').read_bytes()
assert ram[0x1328:0x1332]==b[0x26:0x30]and ram[0x133c:0x1346]==b[0x3a:0x44]
assert ram[0x1355:0x1365]==b[0x53:0x63]and ram[0x1367]==1
spec=importlib.util.spec_from_file_location('wsc_model',ROOT/'analysis/work/sheraha_action/model.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
z=mod.choose(0x23,0x0c,list(b[0x26:0x30]),ram[0x13b1],ram[0x1324])
assert list(ram[0x1373:0x1375])==z['action']and list(ram[0x1ff08:0x1ff0a])==z['rng_end']
rom=(D/'loader_probe.sfc').read_bytes();base=(ROOT/'analysis/work/sfc_wsc_ai/wsc_ai_probe.sfc').read_bytes()
assert hashlib.sha256(rom).hexdigest()==m['output_sha256']
allowedrom={*range(0x4f3b4,0x4f3b8),*range(0x109000,0x109000+m['code_bytes']),*range(0x110100,0x11010f),*range(0x7fdc,0x7fe0)}
assert {i for i in range(len(base))if base[i]!=rom[i]}<=allowedrom
assert rom[0xf0000:0x100000]==base[0xf0000:0x100000]
result=dict(status='PASS within scoped action-data definition',valid_loader_cases=1,unchanged_fallback_cases=7,register_context_matches=8,ROM_definition_bytes_observed=15,combined_event_to_selection=True,combined_frames=270,action=z['action'],private_rng_end=z['rng_end'],native_loads_in_combined_run=1,original_enemy_data_unchanged=True,fixture_enemy_id_override=True,complete_WSC_enemy_conversion=False)
(D/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
