"""Non-release Sheraha selector: WSC rules, private RNG, original SFC continuations."""
from pathlib import Path
import runpy,json,hashlib
ROOT=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent
runpy.run_path(str(ROOT/'analysis/work/sfc_battle_dispatch/build_probe.py'))
b=bytearray((ROOT/'analysis/work/sfc_battle_dispatch/dispatch_probe.sfc').read_bytes())
w=(ROOT/'analysis/input_wsc_restored/Romancing Saga (J) [!].wsc').read_bytes()
assert hashlib.sha256(w).hexdigest()=='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
changes=[]
def put(a,h,label):
 h=bytes.fromhex(h)if isinstance(h,str)else h
 changes.append(dict(offset=f'{a:06X}',before=b[a:a+len(h)].hex(),after=h.hex(),purpose=label));b[a:a+len(h)]=h
class Code:
 def __init__(self):self.b=bytearray();self.labels={};self.fix=[]
 def p(self,h):self.b.extend(bytes.fromhex(h))
 def mark(self,n):self.labels[n]=len(self.b)
 def br(self,op,n):
  self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90','10':'30','30':'10'}[op]+' 03 82 00 00');self.fix.append((len(self.b)-2,n))
 def jump(self,n):self.p('82 00 00');self.fix.append((len(self.b)-2,n))
 def done(self):
  for a,n in self.fix:self.b[a:a+2]=(self.labels[n]-a-2).to_bytes(2,'little',signed=True)
  return bytes(self.b)
c=Code();c.p('08 C230 48 E220')
for h in ['AF04FF7F C9A5','AF05FF7F C901','AF06FF7F C909','AF03FF7F C909','AF02FF7F C900','AF07FF7F C900','AF0C1300 C9F5']:
 c.p(h);c.br('D0','fallback')
c.p('22008021 C220 68 28 6B');c.mark('fallback');c.p('A900856F A98A8570 A9208571 C22068286B')
assert len(c.b)<0x180;put(0x100800,c.done(),'replace test action with WSC selector')
needle=bytes.fromhex('A9A58F04FF7F');a=b.index(needle,0x100400,0x100500)
put(a,'22008421 EAEA','initialize private stream at accepted battle request')
put(0x108400,'08 C22048 E220 AF101200 8F08FF7F AF111200 290F 8F09FF7F C2206828 A9A5 8F04FF7F 6B','seed copy; provisional policy')
c=Code();c.p('08 C230 48 DA 5A E220')
c.p('AFB11300 C90F');c.br('90','rank_ok');c.p('A90F');c.mark('rank_ok')
c.p('C220 29FF00 0A0A0A 8F0EFF7F AF241300 29FF00 0A 18 6F0EFF7F 18 694000 C9FF00');c.br('90','p_ok');c.p('A9FF00');c.mark('p_ok')
c.p('E220 8F0DFF7F AF0EFF7F 18 6980 8F0EFF7F A909 22008321 8F0AFF7F A00A00')
c.mark('seek');c.p('AF0AFF7F C22029FF00AA E220 BF281300');c.br('D0','school_found')
c.p('AF0AFF7F 1A C90A');c.br('90','school_store');c.p('A900');c.mark('school_store');c.p('8F0AFF7F 88');c.br('D0','seek');c.jump('drain')
c.mark('school_found');c.p('A9FF 22008321 CF0EFF7F');c.br('90','scan_init');c.br('F0','scan_init');c.jump('drain')
c.mark('scan_init');c.p('BF3C1300 8F0BFF7F A907 8F0CFF7F C220 AF0AFF7F 29FF00 0A0A0A 18 690700 AA E220')
c.mark('scan');c.p('AF0BFF7F 2980');c.br('F0','next')
c.p('BF008621 8F0FFF7F DA C220 AF0AFF7F 29FF00 AA E220 BF281300 CF0FFF7F FA');c.br('90','next')
c.p('A9FF 22008321 CF0DFF7F');c.br('B0','next')
c.p('AF0AFF7F 0980 8F731300 AF0CFF7F 8F741300 A93A856F A9858570');c.jump('done')
c.mark('next');c.p('AF0BFF7F 0A 8F0BFF7F CA AF0CFF7F 3A 8F0CFF7F');c.br('10','scan')
c.mark('drain');c.p('A9FF 22008321 A9648F731300 A9008F741300 A9078F761300 A933856F A9868570')
c.mark('done');c.p('C230 7A FA 68 28 6B')
assert len(c.b)<0x300;put(0x108000,c.done(),'WSC normal Sheraha selection; input SFC actor work RAM')
c=Code();c.p('8F0FFF7F AF08FF7F 0A 18 6F08FF7F 18 6F09FF7F 8F08FF7F AF09FF7F 1A 290F 8F09FF7F AF08FF7F')
c.mark('mod');c.p('CF0FFF7F');c.br('90','ret');c.p('38 EF0FFF7F');c.jump('mod');c.mark('ret');c.p('6B')
put(0x108300,c.done(),'private WSC R(n); only n=9 or255 used')
(D/'symbols.lua').write_text('return {rng_return='+str(0x218300+c.labels['ret'])+'}\n')
put(0x108600,bytes(w[0x1d5110+i*12]&63 for i in range(80)),'WSC spell costs extracted from original ROM')
b[0x7fdc:0x7fe0]=bytes(4);s=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(s^65535).to_bytes(2,'little')+s.to_bytes(2,'little')
(D/'wsc_ai_probe.sfc').write_bytes(b)
(D/'manifest.json').write_text(json.dumps(dict(purpose=__doc__,sha256=hashlib.sha256(b).hexdigest(),changes=changes,private_state='7F:FF08/09',private_scratch='7F:FF0A..0F'),indent=2))
print('WSC selector probe built')
