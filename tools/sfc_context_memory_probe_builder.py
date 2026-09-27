"""Non-release WRAM-clear hook probe. FF00 is a scoped candidate, not proven free globally."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'analysis/work/sfc_context_memory'
b=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(b).hexdigest()=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
D.mkdir(parents=True,exist_ok=True)
(D/'baseline_memory.sfc').write_bytes(b)
out=bytearray(b+b'\xff'*len(b));edits=[]
def put(a,data,label):
 edits.append({'offset':a,'before':out[a:a+len(data)].hex(),'after':data.hex(),'purpose':label});out[a:a+len(data)]=data
clear=bytes.fromhex('08 C2 30 48 DA E2 20 A9 00 A2 0F 00 9F 00 FF 7F CA 10 F9 C2 30 FA 68 28')
assert b[0x797:0x79c].hex()=='c220290300'
assert b[0x14001:0x14006].hex()=='0b08c22048'
put(0x797,bytes.fromhex('5C 00 80 20 EA'),'save-load entry')
put(0x14001,bytes.fromhex('5C 80 80 20 EA'),'battle cleanup entry')
put(0x100000,clear+b[0x797:0x79c]+bytes.fromhex('5C 9C 87 00'),'clear before native load; replay displaced instructions')
put(0x100080,clear+b[0x14001:0x14006]+bytes.fromhex('5C 06 C0 02'),'clear before native cleanup; replay displaced instructions')
put(0x7fd7,b'\x0b','2MiB size')
out[0x7fdc:0x7fe0]=bytes(4);c=(sum(out)+0x1fe)&65535
put(0x7fdc,(c^65535).to_bytes(2,'little')+c.to_bytes(2,'little'),'checksum');edits[-1]['before']=b[0x7fdc:0x7fe0].hex()
(D/'context_clear_probe.sfc').write_bytes(out)
(D/'probe_manifest.json').write_text(json.dumps({'base_sha256':hashlib.sha256(b).hexdigest(),'probe_sha256':hashlib.sha256(out).hexdigest(),'candidate':'7F:FF00-FF0F','global_free_proof':False,'edits':edits},indent=2)+'\n')
