#!/usr/bin/env python3
"""Verify one read-only wake display observation. No emulator launch or ROM edits."""
from pathlib import Path
import argparse, hashlib, json

def sha(b): return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def main():
    p=argparse.ArgumentParser()
    for name in ('run','accepted','rom','original','wsc','charset','observer'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--verify-only',action='store_true');a=p.parse_args();run=a.run
    rom=a.rom.read_bytes();original=a.original.read_bytes();wsc=a.wsc.read_bytes()
    require(sha(rom)=='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0','ROM identity')
    require(sha(original)=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b','original identity')
    require(sha(wsc)=='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412','WSC identity')
    require(sha(a.charset.read_bytes())=='6ae3691931474f84fc94a196660d85c94e50aa2611831e46d17bf0a4cf96e85a','existing charset identity')
    identity=json.loads((run/'identity.json').read_text())
    for key in ('rom','state','core','runner','observer','job'):
        info=identity[key];b=Path(info['path']).read_bytes();require(len(b)==info['bytes'] and sha(b)==info['sha256'],key+' identity')
    require(identity['exit_code']==0 and identity['diagnostic_count']==0,'process result')
    require('emu.write'not in a.observer.read_text() and 'setState'not in a.observer.read_text(),'observer read-only')
    restored=(run/'restored.ram').read_bytes();require(restored==(a.accepted/'wake.ram').read_bytes(),'exact restored RAM')
    geom=bytes.fromhex('200001004C00880058000000000000')
    windows={}
    for frame in (30,90,180):
        r=(run/f'display_{frame}.ram').read_bytes()
        require(len(r)==0x20000,'complete RAM')
        require(r[0x1280:0x128f]==geom,'display geometry')
        require(r[0x1293:0x1295]==bytes.fromhex('0204'),'stored30 operands')
        require(r[0x15fa]==r[0x128a]==0 and r[0x128e]==0,'direction and automatic flag')
        require(r[0x100b:0x100d]==bytes.fromhex('754a') and r[0x1133:0x1135]==bytes.fromhex('7f7f'),'hero/mage coordinates')
        require(r[0x10f9]==0x1d,'held text before B8 advance')
        windows[str(frame)]=r[0x1600:0x1620].hex()
    require(restored[0x1280:0x128f]==bytes.fromhex('FFFF0B004800FF00FF000000000000'),'incoming boundary geometry')
    tr=(run/'trace.tsv').read_text()
    require('geometry1280=FFFF0C004800FF00FF000000000001'in tr,'explicit setup before10')
    require('\tWINDOW_START\t'in tr and '\tEXPLICIT\t'not in tr,'actual automatic path')
    require('\tposition1293=0204\t'in tr,'30 executed')
    result=json.loads((run/'result.json').read_text());require(result==dict(result='HELD_WAKE_DISPLAY',frames=180,dir=0,localdir=0,stage=1,op13=0,op30=1,explicit=0),'held boundary result')
    require('LuaException'not in(run/'runner.log').read_text(),'no Lua error')
    # Exact narrow source seams, unchanged in this fixture.
    expected={0x3ea3:'FAA58CD0052044C78006A900851A851B2034A3648CA00000801A',0x3ed7:'648E4CD2A0',0x4666:'FA2044C72034A3A901858E206BA18582A58CDA206D98FA4CD2A0',0x2498:'A58EF00520AA9A800320BC98',0x18de:'A58A0A18658C0A0A0A851F6420A61FBD4A9E8582',0x1e4a:'01104C0402190800',0x1f0a:'88582000',0x194f:'A58A8901F016C901D009BD0A9F186DD516800CBD0A9F38EDD5168003BD0A9F8586990D16BD0B9F8588990E16BD0C9F85806481990C16'}
    source={}
    for off,h in expected.items():
        b=bytes.fromhex(h);require(original[off:off+len(b)]==b and rom[off:off+len(b)]==b,f'source{off:06X}');source[f'00:{off+0x8000:04X}']=h
    wake=bytes.fromhex('108CF6B7FFAF91A19910949CFF8B8D9F8F8DB28F')
    require(rom[0x1142b0:0x1142c4]==wake,'exact wake text')
    require(wsc[0xa2651:0xa2667]==bytes.fromhex('108CF6B7FEAF91A19910949CFE8B8D9F3FD2B28F1215'),'official wake text')
    # Six actors are replaced before the line; this is context, not explicit speaker-ID assignment.
    require(wsc[0xa264e:0xa2651]==bytes.fromhex('1B041F'),'official display child')
    from PIL import Image
    im=Image.open(run/'display_180.png');color=(214,214,247)
    require(im.size==(256,239),'PNG dimensions')
    spans=[]
    for y in range(95,107):
        xs=[x for x in range(im.width)if im.getpixel((x,y))==color]
        require(xs,'tail pixels');spans.append([y,min(xs),max(xs)])
    require(spans[-1]==[106,136,140],'native tail tip pixels')
    glyph=[''.join('0'if im.getpixel((x,y))==color else'1'for x in range(40,48))for y in range(30,38)]
    require(glyph==['00000000']*4+['01111100']+['00000000']*3,'actual F6 long-bar glyph')
    paths=sorted([p for p in run.iterdir()if p.is_file() and p.suffix in ('.ram','.mss','.png','.tsv','.lua','.log')] + [a.observer,a.charset,Path(__file__)])
    report=dict(scope='One current-ROM direction0 held wake display; no ROM patch or additional direction fixture',rom_sha256=sha(rom),inputs={k:{q:v for q,v in identity[k].items()if q!='path'}for k in ('rom','state','core','runner','observer','job')},source_seams=source,restore_ram_exact=True,frames=180,exit_code=0,diagnostics=0,main_cpu_restore_and_snapshots=True,observer_writes=0,dialogue_input='none',actual_route='13/0C explicit setup is cleared by subsequent10 at00:BED7;00:A498 selects automatic00:98BC',geometry1280_128E=geom.hex(),window1600_161F=windows,tail_source=dict(direction=0,window_select=0,table='00:9E4A',template=1,anchor_table='00:9F0A',anchor_x=136,anchor_y=88,shape=32,actor_id_read=False),display_size=list(im.size),tail_pixel_spans=spans,text_bytes=wake.hex(),text='うーん よくねた\nさて いえにかえるか',charset_discrepancy={'code':'F6','existing_charset_label':'‥','actual_glyph':'ー','glyph_pixels_40_30_8_8':glyph,'shared_charset_modified':False},charset_sha256=sha(a.charset.read_bytes()),hero_world='75:4A',mage_world='7F:7F',speaker_target='Unresolved. Original automatic geometry depends on direction/window selector, not an actor-ID lookup. Official0407 replaces six actors07..0C with0D..12 before041F/wake and starts their exit choreography afterward; first-person text does not establish protagonist as speaker.',limits=['Only direction0 was observed.','No claim of complete WSC equivalence, correct speaker targeting, or all choreography.','Hero/speaker screen-coordinate source fields were not established; world coordinates and rendered bubble pixels are separate evidence.','OP13 callback count0 is not a handler-entry proof; observed RAM transition and original source establish its setup and clearing.','Source/runtime provenance and asynchronous stop/access-metadata caveats remain.'],artifacts=[dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for p in paths])
    out=run/'evidence.json'
    if a.verify_only:require(json.loads(out.read_text())==report,'saved aggregate equality')
    else:out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PASS one direction0 wake observation; source, RAM, pixels and artifact hashes verified')
if __name__=='__main__':main()
