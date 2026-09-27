"""NON-RELEASE native-call/VM-return experiment, not dedicated AI implementation.
Test byte $7F:FF00 is artificial input, NOT an allocated production context.
1 selects fixed water 0F; 2 selects fixed drain; every other value falls back.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'analysis/work/sfc_battle_hook_design'
base=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(base).hexdigest()=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
original=bytes.fromhex('20 96 0c b1 e3 60 f4 1f')
assert base[0xe8451:0xe8459]==original
class Code:
 def __init__(self): self.b=bytearray(); self.labels={}; self.fix=[]
 def put(self,s): self.b.extend(bytes.fromhex(s))
 def mark(self,s): self.labels[s]=len(self.b)
 def branch(self,op,label): self.put(op+' 00'); self.fix.append((len(self.b)-1,label))
 def finish(self):
  for p,l in self.fix:
   d=self.labels[l]-p-1
   assert -128<=d<128
   self.b[p]=d&255
  return bytes(self.b)
c=Code()
c.put('AF 0C 13 00 C9 F5'); c.branch('D0','fallback')
c.put('AF 00 FF 7F C9 01'); c.branch('F0','water')
c.put('C9 02'); c.branch('F0','drain')
c.mark('fallback')
c.put('A9 00 85 6F A9 81 85 70 A9 20 85 71 6B')
c.mark('water')
c.put('A9 81 8F 73 13 00 A9 07 8F 74 13 00 A9 3A 85 6F A9 85 85 70 6B')
c.mark('drain')
c.put('A9 64 8F 73 13 00 A9 07 8F 76 13 00 A9 33 85 6F A9 86 85 70 6B')
stub=c.finish(); assert len(stub)<0x80
back=bytes.fromhex('A9 59 85 6F A9 84 85 70 A9 1D 85 71 6B')
out=bytearray(base+b'\xff'*len(base))
changes=[]
def put(a,b,label):
 old=bytes(out[a:a+len(b)]); out[a:a+len(b)]=b
 changes.append(dict(offset=f'{a:06X}',before=old.hex(),after=b.hex(),purpose=label))
put(0xe8451,bytes.fromhex('03 00 80 20 02 59 84 1F'),'action entry native call; same instruction boundary')
put(0x100000,stub,'20:8000 native test dispatcher')
put(0x100080,back,'20:8080 restore VM bank and cursor')
put(0x100100,original+bytes.fromhex('03 80 80 20'),'20:8100 lifted original VM instruction and native return')
put(0x7fd7,b'\x0b','2MiB header')
out[0x7fdc:0x7fe0]=bytes(4)
checksum=(sum(out)+0x1fe)&65535
put(0x7fdc,(checksum^65535).to_bytes(2,'little')+checksum.to_bytes(2,'little'),'checksum')
changes[-1]['before']=base[0x7fdc:0x7fe0].hex()
D.mkdir(parents=True,exist_ok=True)
(D/'native_call_probe.sfc').write_bytes(out)
(D/'probe_manifest.json').write_text(json.dumps(dict(purpose=__doc__,base_sha256=hashlib.sha256(base).hexdigest(),output_sha256=hashlib.sha256(out).hexdigest(),changes=changes),indent=2)+'\n')
print(json.dumps({'stub_bytes':len(stub),'rom_bytes':len(out),'sha256':hashlib.sha256(out).hexdigest()}))
