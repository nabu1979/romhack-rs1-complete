"""Scoped ROM-backed action definition after native actor initialization.
Not a complete WSC enemy conversion: unspecified stats/armor/graphics remain fixture-native.
"""
from pathlib import Path
import runpy,json,hashlib
ROOT=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent
runpy.run_path(str(ROOT/'analysis/work/sfc_wsc_ai/build_probe.py'))
b=bytearray((ROOT/'analysis/work/sfc_wsc_ai/wsc_ai_probe.sfc').read_bytes())
base=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
w=(ROOT/'analysis/input_wsc_restored/Romancing Saga (J) [!].wsc').read_bytes()
assert hashlib.sha256(w).hexdigest()=='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
record=w[0x1f2648:0x1f2670];assert len(record)==40
pairs=bytearray(record[30:40]);assert pairs[6]==0x28;pairs[6]=0xa8
payload=record[1:3]+record[9:10]+record[14:16]+pairs
assert payload.hex()=='409c506409a8b1a855a841a800a848'
changes=[]
def put(a,x,label):
 x=bytes.fromhex(x)if isinstance(x,str)else x
 changes.append(dict(offset=f'{a:06X}',before=b[a:a+len(x)].hex(),after=x.hex(),purpose=label));b[a:a+len(x)]=x
class Code:
 def __init__(self):self.b=bytearray();self.labels={};self.fix=[]
 def p(self,h):self.b.extend(bytes.fromhex(h))
 def mark(self,n):self.labels[n]=len(self.b)
 def br(self,op,n):
  self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+' 03 82 00 00');self.fix.append((len(self.b)-2,n))
 def jump(self,n):self.p('82 00 00');self.fix.append((len(self.b)-2,n))
 def done(self):
  for a,n in self.fix:self.b[a:a+2]=(self.labels[n]-a-2).to_bytes(2,'little',signed=True)
  return self.b
c=Code();c.p('A605 08 C230 48 DA 5A 8B E220')
for h in ['AF04FF7F C9A5','AF05FF7F C901','AF06FF7F C909','AF03FF7F C909','AF02FF7F C900','AF07FF7F C900','BF0A007F C9F5']:
 c.p(h);c.br('D0','return')
c.p('E00070');c.br('90','return');c.p('E00080');c.br('B0','return')
c.p('C220 8A 29FF00');c.br('D0','return')
c.p('AF008122 9F0E007F 9F10007F')
c.p('A90000')
for off in range(0x26,0x44,2):c.p(f'9F {off:02X} 00 7F')
c.p('A9FFFF')
for off in range(0x53,0x63,2):c.p(f'9F {off:02X} 00 7F')
c.p('AF038122 9F53007F E220 A901 9F65007F AF028122 9F1A007F 9F22007F')
for pair in range(5):
 addr=0x8105+pair*2
 c.p(f'AF {addr&255:02X} {addr>>8:02X} 22 89 80');c.br('D0',f'odd{pair}')
 def emit(side):
  off=pair*2+side
  c.p(f'297F 9F {0x26+off:02X} 00 7F 9F {0x30+off:02X} 00 7F AF {(addr+1)&255:02X} {(addr+1)>>8:02X} 22 9F {0x3a+off:02X} 00 7F')
 emit(0);c.jump(f'next{pair}');c.mark(f'odd{pair}');emit(1);c.mark(f'next{pair}')
c.mark('return');c.p('AB C230 7A FA 68 28 8307 5CB8F309')
assert len(c.b)<0x600 and base[0x4f3b4:0x4f3b8].hex()=='a6058307'
assert all(z==255 for z in b[0x109000:0x109000+len(c.b)])
assert all(z==255 for z in b[0x110100:0x110100+len(payload)])
put(0x4f3b4,'5C009021','native actor initialization tail')
put(0x109000,c.done(),'21:9000 scoped definition reader')
put(0x110100,payload,'22:8100 ROM data; HP, stat, action, five SFC-format spell pairs')
b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
(D/'loader_probe.sfc').write_bytes(b)
(D/'manifest.json').write_text(json.dumps(dict(purpose=__doc__,output_sha256=hashlib.sha256(b).hexdigest(),payload=payload.hex(),WSC_source_record=record.hex(),code_bytes=len(c.b),changes=changes),indent=2))
print('Scoped loader',len(c.b),'bytes')
