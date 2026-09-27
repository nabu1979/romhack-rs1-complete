from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'analysis/work/sfc_battle_origin'
base=(ROOT/'analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc').read_bytes()
assert hashlib.sha256(base).hexdigest()=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
rom=bytearray(base+b'\xff'*(0x200000-len(base))); edits=[]; used=set()
def put(a,b,why):
 b=bytes.fromhex(b) if isinstance(b,str) else b
 assert not used.intersection(range(a,a+len(b)))
 used.update(range(a,a+len(b)))
 edits.append(dict(offset=f'{a:06X}',before=rom[a:a+len(b)].hex(),after=b.hex(),purpose=why));rom[a:a+len(b)]=b
class Code:
 def __init__(self): self.b=bytearray();self.labels={};self.fix=[]
 def p(self,h): self.b.extend(bytes.fromhex(h))
 def mark(self,k):self.labels[k]=len(self.b)
 def br(self,op,k):
  self.p({'D0':'F0','F0':'D0'}[op]+' 03 82 00 00');self.fix.append((len(self.b)-2,k))
 def done(self):
  for a,k in self.fix:self.b[a:a+2]=(self.labels[k]-a-2).to_bytes(2,'little',signed=True)
  return self.b
def clear(start,n):return bytes.fromhex(f'08 C2 30 48 DA E2 20 A9 00 A2 {n-1:02X} 00 9F {start:02X} FF 7F CA 10 F9 C2 30 FA 68 28 6B')
put(0x100700,clear(0,16),'clear all context');put(0x100740,clear(4,12),'clear active context')
c=Code();c.p('08 E0 00 08');c.br('F0','added');c.p('28 DA AF 1E A6 1C 5C 1F A0 00');c.mark('added')
c.p('28 22 00 87 20 A9 01 8F 00 FF 7F 98 8F 01 FF 7F A9 00 99 9C 12 A9 80 99 9D 12 A9 22 99 9E 12 A9 02 99 9F 12 A9 80 99 A0 12 BB 5C 70 A0 00')
put(0x100000,c.done(),'exact event 0800 resolver');put(0x201a,'5C008020EA','resolver redirect');put(0x110000,'0E09','synthetic event, existing battle selector')
c=Code();c.p('08 C2 30 48 DA E2 20 A9 00 8F 02 FF 7F 8F 07 FF 7F')
for h in ['AF00FF7F C901','8A CF01FF7F','BD9E12 C922','BD9C12 C901','BD9D12 C980','BD9F12 C902','BDA012 C980','ADF015 C909','ADF115 C90E']:
 c.p(h);c.br('D0','delegate')
c.p('A909 8F03FF7F A9C7 8F02FF7F A901 8F07FF7F');c.mark('delegate')
c.p('C230 FA 68 28 22058001 08 C220 48 E220 A900 8F02FF7F 8F07FF7F C220 68 28 6B')
put(0x100200,c.done(),'arm pending at field native bridge, always delegate');put(0x2184,'22008220','field JSL bridge')
c=Code();c.p('08 C230 48 DA E220 AF07FF7F 48 22408720 68 C901');c.br('D0','consume')
for h in ['AF02FF7F C9C7','AF00FF7F C901','AD9B12 0A0A0A CF01FF7F','C220 AF01FF7F 29FF00 AA E220 BD9E12 C922','C220 BD9C12 C90180 E220','C220 BD9F12 C90280 E220','AF03FF7F CDF015','ADF115 C90E','A571 C91D','C220 A56F C9E280 E220']:
 c.p(h);c.br('D0','consume')
c.p('A9A5 8F04FF7F A901 8F05FF7F ADF015 8F06FF7F');c.mark('consume');c.p('A900 8F02FF7F C230 FA 68 28 22008002 6B')
put(0x100400,c.done(),'consume pending and call original startup');put(0xe80de,'03008420','VM native startup redirect')
put(0x100500,'22008720 22508002 6B','alternate startup clears');put(0xe80d7,'03008520','alternate VM redirect')
put(0x797,'5C008620EA','load entry invalidate');put(0x100600,bytes.fromhex('22008720')+base[0x797:0x79c]+bytes.fromhex('5C9C8700'),'load trampoline')
put(0x14001,'5C408620EA','cleanup invalidate');put(0x100640,bytes.fromhex('22008720')+base[0x14001:0x14006]+bytes.fromhex('5C06C002'),'cleanup trampoline')
put(0x7fd7,'0B','2 MiB header');rom[0x7fdc:0x7fe0]=bytes(4);cs=(sum(rom)+0x1fe)&65535
put(0x7fdc,((cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')),'checksum')
D.mkdir(parents=True,exist_ok=True)
(D/'origin_probe.sfc').write_bytes(rom)
(D/'manifest.json').write_text(json.dumps(dict(base_sha256=hashlib.sha256(base).hexdigest(),probe_sha256=hashlib.sha256(rom).hexdigest(),edits=edits),indent=2))
print('Built',len(rom),'bytes;',len(edits),'nonoverlapping edits')
