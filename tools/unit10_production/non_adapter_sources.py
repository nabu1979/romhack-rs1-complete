"""Pure Unit10 non-adapter source emissions. No file I/O or predecessor ROM input.

These functions return owned final byte ranges, never a constructed ROM.
Sheryl resolver, entry/startup, cleanup, reward, music ownership and transient
lifetime are intentionally supplied by the separate Unit10 adapter.
"""
from dataclasses import dataclass
import hashlib
import sheraha_wsc_facefix_sprite as approved_sprite

ORIGINAL_SHA="c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
WSC_SHA="82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412"
SPC_SHA="be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff"
def sha(data): return hashlib.sha256(data).hexdigest()
def need(value,message):
    if not value: raise ValueError(message)
@dataclass(frozen=True)
class Patch:
    offset: int
    data: bytes
    owner: str
    source: str
    expected: bytes
    @property
    def end(self): return self.offset+len(self.data)

def identify(original,wsc):
    need(len(original)==0x100000 and sha(original)==ORIGINAL_SHA,"original Rev.1 identity")
    need(len(wsc)==0x400000 and sha(wsc)==WSC_SHA,"original WSC identity")

class Code:
    def __init__(self): self.b=bytearray(); self.labels={}; self.fix=[]
    def p(self,h): self.b.extend(bytes.fromhex(h))
    def mark(self,n):
        need(n not in self.labels,"duplicate label "+n)
        self.labels[n]=len(self.b)
    def br(self,op,n):
        self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90','10':'30','30':'10'}[op]+' 03 82 00 00')
        self.fix.append((len(self.b)-2,n))
    def jump(self,n): self.p('82 00 00'); self.fix.append((len(self.b)-2,n))
    def done(self):
        for a,n in self.fix:
            self.b[a:a+2]=(self.labels[n]-a-2).to_bytes(2,'little',signed=True)
        return bytes(self.b)

def asset_data(original,wsc):
    identify(original,wsc)
    record=wsc[0x1f2648:0x1f2670]
    pairs=bytearray(record[30:40]); need(pairs[6]==0x28,"SFC school mapping"); pairs[6]=0xa8
    fields=[record[3],0,0,0,0,0]
    ids=list(record[16:26:2]); need(ids==[0xbe,0xce,0xd1,0xd3,0xc1],"armor ids")
    need(record[17:26:2]==bytes(5),"armor high bytes")
    for item in ids:
        wa=0x1d4e90+(item-0x80)*5; sa=0xedf00+(item-0x80)*5
        row=wsc[wa:wa+5]
        need(row==original[sa:sa+5] and ((row[0]>>4)&3)==1,"armor correspondence")
        fields[0]=(fields[0]+row[3])&255; fields[1]=(fields[1]+row[4])&255
        fields[2]|=row[1]; fields[3]|=row[2]
    definition=record[1:3]+record[9:10]+record[14:16]+pairs+b'\xf5'+record[5:13]+bytes(fields)
    need(sha(definition)=="89a955768d272a8ebea5a66960effb7a74f37f67a6334429ec5cb62ccedeee78","definition output")
    tiles=wsc[0x121c0c:0x122f4c]; palette=wsc[0x13d27e:0x13d29e]
    need(wsc[0x121c0a:0x121c0c]==bytes([11,14]),"WSC image dimensions")
    image=bytearray(); pal=bytearray()
    for i in range(16):
        c=int.from_bytes(palette[2*i:2*i+2],'little')
        rgb=[(c>>8)&15,(c>>4)&15,c&15]; p=[(v<<1)|(v>>3) for v in rgb]
        pal.extend((p[0]|(p[1]<<5)|(p[2]<<10)).to_bytes(2,'little'))
    for ty in range(14):
        for tx in range(12):
            tile=bytearray(32)
            for y in range(8):
                for x in range(8):
                    v=(tiles[(ty*11+tx)*32+y*4+x//2]>>(0 if x%2 else 4))&15 if tx<11 else 0
                    for p in range(4): tile[(p//2)*16+y*2+p%2]|=((v>>p)&1)<<(7-x)
            image.extend(tile)
    costs=bytes(wsc[0x1d5110+i*12]&63 for i in range(80))
    for name,data,digest in [('image',image,'32df3826d2beb63dd6886bb129c1f59c38a4ce8ba4f7d6b1bc5b94ee4aaf7cdc'),('palette',pal,'31141828bf2ebf61268c43d5f567ec7c1e59d2afa4b37e9a4d3d2f7acf7ad3de'),('costs',costs,'7825e218dacc408b6c674dd88b887eb17b9f717481ca0e8e04677ca6849622da')]:
        need(sha(data)==digest,name+' output')
    need(original[0xe6210:0xe6218]==wsc[0x1d3298:0x1d32a0],"existing name retained")
    return definition,bytes(image),bytes(pal),costs

def battle_patches(original,wsc):
    definition,image,palette,costs=asset_data(original,wsc)
    # Latest explicit artwork adoption. Definition, AI, stats and palette stay
    # WSC-derived. Only the image and its existing scoped transfer change.
    image=approved_sprite.encode(wsc)
    base=original; patches=[]
    source="display checkpoint: sfc_wsc_ai/build_probe.py"
    def put(a,data,owner,expected=None):
        data=bytes.fromhex(data) if isinstance(data,str) else bytes(data)
        pre=bytes([255])*len(data) if a>=0x100000 else original[a:a+len(data)]
        if expected is not None: need(pre==bytes.fromhex(expected),owner+' preimage')
        patches.append(Patch(a,data,owner,source,pre))
    c=Code();c.p('08 C230 48 E220')
    for h in ['AF04FF7F C9A5','AF05FF7F C901','AF06FF7F C909','AF03FF7F C909','AF02FF7F C900','AF07FF7F C900','AF0C1300 C9F5']:
     c.p(h);c.br('D0','fallback')
    c.p('22008021 C220 68 28 6B');c.mark('fallback');c.p('A900856F A98A8570 A9208571 C22068286B')
    assert len(c.b)<0x180;put(0x100800,c.done(),'replace test action with WSC selector')
    put(0x108400,'08 C22048 E220 AF101200 8F08FF7F AF111200 290F 8F09FF7F C2206828 A9A5 8F04FF7F 6B','private RNG seed')
    c=Code();c.p('08 C230 48 DA 5A E220')
    # p=min(255,2*stat+64+8*min(rank,15)), q=128+8*min(rank,15).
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
    # R(n): nonzero n, M=8. Keeps X/Y. State FF08/09, bound scratch FF0F.
    c=Code();c.p('8F0FFF7F AF08FF7F 0A 18 6F08FF7F 18 6F09FF7F 8F08FF7F AF09FF7F 1A 290F 8F09FF7F AF08FF7F')
    c.mark('mod');c.p('CF0FFF7F');c.br('90','ret');c.p('38 EF0FFF7F');c.jump('mod');c.mark('ret');c.p('6B')
    put(0x108300,c.done(),'private WSC R(n); only n=9 or255 used')
    put(0x108600,costs,'official WSC spell costs')
    source='display checkpoint: sfc_battle_dispatch/build_probe.py'
    put(0x100980,'08 C220 48 E220 A959 856F A984 8570 A91D 8571 C220 68 28 6B','native action continuation')
    put(0x100a00,base[0xe8451:0xe8459]+bytes.fromhex('03 80 89 20'),'native action thunk with original VM bytes')
    put(0xe8451,'03008820 0259841F','scoped action VM entry')
    source='display checkpoint: consolidated definition, base_stats, armor_mapping, sheraha_display loaders'
    c=Code();c.p('08 C230 48 DA 5A 8B E220')
    for h in ['AF04FF7F C9A5','AF05FF7F C901','AF06FF7F C909','AF03FF7F C909','AF02FF7F C900','AF07FF7F C900','BF0A007F C9F5']:
     c.p(h);c.br('D0','return')
    c.p('E00070');c.br('90','return');c.p('E00080');c.br('B0','return')
    c.p('C220 8A 29FF00');c.br('D0','return')
    c.p('AF008122 9F0E007F 9F10007F')
    # Blank 30 bytes current/max mana + learned masks and 16 action bytes.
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
    # Final loader is emitted once: base stats, armor and existing name.
    c.p('C220')
    for i in range(0,8,2): c.p(f'AF {0x10+i:02X} 81 22 9F {0x16+i:02X} 00 7F 9F {0x1e+i:02X} 00 7F')
    for i in range(0,6,2): c.p(f'AF {0x18+i:02X} 81 22 9F {0x66+i:02X} 00 7F')
    for i in range(0,8,2): c.p(f'AF {0x10+i:02X} E2 1C 9F {i:02X} 00 7F')
    c.p('A9 FF FF 9F 08 00 7F')
    c.mark('return'); c.p('ABC2307AFA6828 3B18690600 5CBDF309')
    need(len(c.b)<0x800,'loader capacity')
    put(0x109000,c.done(),'scoped complete actor definition loader')
    put(0x4f3b8,'5C009021EA','post-allocation-join actor hook','3b18690600')
    put(0x110100,definition,'official Sheraha ROM definition')
    c=Code(); c.p('08 C220 48 E220')
    for h in ['AF04FF7F C9A5','AF05FF7F C901','AF06FF7F C909','AF03FF7F C909','AF02FF7F C900','AF07FF7F C900']:
     c.p(h); c.br('D0','original')
    # Original A low byte is orientation. Native B8C0 expects enemy ID in B.
    c.p('C220 68 E220 EB AF0F8122 EB 28 5CC0B802')
    c.mark('original'); c.p('C220 68 28 0B08C220 5C92B802')
    put(0x109800,c.done(),'scoped native spawn')
    put(0x1388e,'5C009821','spawn hook','0b08c220')
    source='sheraha_wsc_facefix_sprite.py; existing scoped display loader'
    def context(q):
     q.p('E220')
     for a,v in [(4,0xa5),(5,1),(6,9),(3,9)]:
      q.p(f'AF {a:02X} FF 7F C9 {v:02X}');q.br('D0','native')
    def resource(q):
     q.p('BF02007F C9F5');q.br('D0','native')
    # At E353, return native dimensions Y=(height<<8)|width and origin X=0.
    q=Code();q.p('08 C230 48');context(q);resource(q)
    q.p(f'C230 68 A20000 A0{approved_sprite.WIDTH_TILES:02X}{approved_sprite.HEIGHT_TILES:02X} 28 5CF5E302')
    q.mark('native');q.p('C230 68 28 0B08C22048 5C58E302')
    put(0x10a000,q.done(),'21:A000 scoped dimensions')
    put(0x16353,'5C00A021EA','dimensions entry','0B08C22048')
    # At D392, fill the buffer that the native allocator/DMA/cleanup already owns.
    q=Code();q.p('08 C230 48 DA 5A');context(q);resource(q)
    q.p('C230 BF0E007F AA A00000')
    # LDA long,Y does not exist: source uses X, destination uses Y with DB=7F.
    q.p('9B 8B E220 A97F 48 AB C220 A20000')
    q.mark('pixels');q.p('BF'+approved_sprite.IMAGE_BUS.to_bytes(3,'little').hex()+' 990000 E8 E8 C8 C8 E0'+len(image).to_bytes(2,'little').hex());q.br('90','pixels')
    q.p('AB 7A FA 68 28 5C3FD402')
    q.mark('native');q.p('C230 7A FA 68 28 0B08C22048 5C97D302')
    put(0x10a100,q.done(),'21:A100 scoped bitmap copy')
    put(0x15392,'5C00A121EA','bitmap builder entry','0B08C22048')
    # The original palette routine has already made its stack copy arguments.
    # Replace only its source pointer/bank for palette F5 in the active addition.
    q=Code();q.p('08 C230 48');context(q);q.p('E0A09E');q.br('D0','native')
    q.p('C230 68 A2'+(approved_sprite.PALETTE_BUS&65535).to_bytes(2,'little').hex()+f' 28 E220 A9{approved_sprite.PALETTE_BUS>>16:02X} 5C70D602')
    q.mark('native');q.p('C230 68 28 E220 A915 5C70D602')
    put(0x10a200,q.done(),'21:A200 scoped palette source')
    put(0x1566c,'5C00A221','palette source hook','E220A915')
    put(approved_sprite.IMAGE_OFFSET,image,'WSC original-face B Sheraha image, 12 by 18 transfer tiles')
    put(approved_sprite.PALETTE_OFFSET,palette,'converted WSC Sheraha palette, unchanged colors')
    return patches

def stone_patches(original,wsc):
    identify(original,wsc); result=[]
    changed={0xe0,0xe2,0xe3,0xe4,0xe5,0xe6,0xe7,0xe8}
    official=('1d44800000','1880800000','1c10800000','1820800100','1d01800100','1d02800000','1a00900100','1800fe0000','1800800000','1c00900100')
    for i,h in enumerate(official,0xe0):
        a=0xedc80+i*5; w=0x1d5070+(i-0xe0)*5; data=bytes.fromhex(h)
        need(wsc[w:w+5]==data,'official stone '+hex(i))
        need(original[a+1:a+5]==data[1:],'stone fields retained '+hex(i))
        need(original[a]==(data[0]^0x10 if i in changed else data[0]),'original stone control')
        if i in changed: result.append(Patch(a,data[:1],f'official stone {i:02X} control bit',f'WSC:{w:06X}; unit9 diamond_definition/emerald_e8/remaining_stones',original[a:a+1]))
    return result

def song30_patches(original,spc):
    need(len(original)==0x100000 and sha(original)==ORIGINAL_SHA,'original identity')
    need(len(spc)==66048 and sha(spc)==SPC_SHA,'accepted SPC identity')
    sequence=spc[0x2100:0x2eec]
    need(len(sequence)==3564 and sha(sequence)=='ca6dc9015cdeb2b1a45e3d0a1aa275e0d59c3da68d17ef44bea167d128bc25fe','accepted sequence unchanged')
    need(original[0x24890:0x24893]==bytes(3),'unused pointer slot')
    need(original[0x24f80:0x24fa0]==bytes(32),'unused sample assignment')
    payload=len(sequence).to_bytes(2,'little')+sequence
    source='unit9_song30_transfer_fixture.py: accepted SPC RAM 2000..2DEC, original native transfer'
    return [Patch(0x24890,bytes.fromhex('000021'),'Song30 stored native pointer',source,bytes(3)),
            Patch(0x24f80,bytes.fromhex('01000800'),'Song30 original sample IDs',source,bytes(4)),
            Patch(0x118000,payload,'Song30 length and accepted sequence',source,b'\xff'*len(payload))]

def validate_patches(patches):
    ordered=sorted(patches,key=lambda p:p.offset)
    for p in ordered:
        need(0<=p.offset<p.end<=0x200000 and len(p.expected)==len(p.data),'patch bounds '+p.owner)
    for a,b in zip(ordered,ordered[1:]): need(a.end<=b.offset,'patch overlap '+a.owner+' / '+b.owner)
    return ordered

def magic_patches(original,wsc):
    """All final Magic ranges, emitted from named source bodies and WSC scripts."""
    identify(original,wsc)
    import magic_connection_sources as connection
    import magic_prefix_sources as prefix
    import magic_departure_sources as departure
    import magic_return_sources as returning
    import magic_speaker_sources as speaker
    from magic_gate_sources import gate
    from magic_cue_sources import emit_cue
    root,accept,choice=connection.scripts(wsc)
    return_dialogue=connection.return_script(wsc)
    need(len(accept)==198 and len(return_dialogue)==66,'official generated dialogue lengths')
    hide=bytes.fromhex('4a0603027f7f1b0174')
    need(wsc[0xa25c1:0xa25c7]==hide[:6],'official mage hide')
    need(original[0xe25bb:0xe25c4]==hide,'native actor hide and sync')
    need(original[0xd7a58:0xd7a5f]==bytes.fromhex('4a2002e2000f01'),'native0174 sync')
    loss=accept.index(bytes.fromhex('130b98b79e'))
    need(loss==0x80 and accept[loss-7:loss]==bytes.fromhex('4019e900ff1e15'),'hide immediately after eighth removal')
    hidden_accept=accept[:loss]+hide+accept[loss:]
    need(sha(hidden_accept)=='d6177b3c7cf7f5ad8284c6fa1ff5da76a7b405545b7852abd2d857d063b147b9','WSC-derived acceptance source')
    cue=bytes.fromhex('00ff0ff114010ff01401')
    need(wsc[0xa259f:0xa25c1].hex()=='461201ef1e0b46142014014614101401461420140146141014014614201408461410','official post-removal flash')
    cue_accept=hidden_accept[:loss]+cue+hidden_accept[loss:]
    prefix_blocks,pm=prefix.emit_prefix()
    departure_blocks,dm=departure.emit_departure(pm)
    speech=hidden_accept[0xb0:0xc4]
    need(len(speech)==20,'native speech20')
    speech=speech[:1]+bytes.fromhex('00ff130c')+speech[1:]+bytes.fromhex('1215')
    late=hidden_accept[0xc6:0xcf]
    need(late==bytes.fromhex('29b8021115101500ff'),'late B8 setter')
    final_scene=bytes.fromhex('00ff')+speech+dm['fragments']+bytes.fromhex('00ff')+late
    final_accept=cue_accept[:0xb6]+pm['wake_insert'][:-2]+final_scene
    need(len(final_accept)==0x1d7,'final acceptance script extent')
    return_blocks,rm=returning.emit_return_nine(original,wsc,return_dialogue)
    speaker_blocks,sm=speaker.emit_speaker(wsc,return_dialogue)
    patches=[]
    def add(a,data,owner,source):
        data=bytes(data)
        expected=b'\xff'*len(data) if a>=0x100000 else original[a:a+len(data)]
        patches.append(Patch(a,data,owner,source,expected))
    for name,(address,data) in (prefix_blocks|departure_blocks).items():
        add(0x118000+(address&0x7fff),data,'Magic acceptance '+name,'unit9_magic_four_directions/'+('prefix_fixture.py' if name in prefix_blocks else 'fixture.py'))
    for name,(offset,data) in return_blocks.items(): add(offset,data,'Magic return '+name,'unit9_magic_return_nine/fixture.py')
    for name,(offset,data) in speaker_blocks.items(): add(offset,data,'Magic return '+name,'unit9_magic_return_speaker/tail_fixture.py')
    gate_data,gate_labels=gate(False,True)
    cue_data,cue_labels=emit_cue()
    add(0x10e000,gate_data,'Magic four-contact proposal gate','unit9_magic_four_directions/gate_source.py')
    add(0x11e300,cue_data,'Magic96 cue helper','unit9_magic_confiscation_cue/build.py')
    add(0x10e100,bytes.fromhex('5ca0fd23'),'Magic final private gateway','final bank23 wake bridge entry')
    add(0x10e400,connection.return_resolver(return_dialogue),'Magic guarded return resolver, early grant disabled','unit9_magic_connection_fixture.py:return_resolver; nine completion owns grant')
    boat,boat_labels=connection.boat_code()
    add(0x10e700,boat,'Magic native boat entry','unit9_magic_boat_fixture.py:code')
    add(0x10e800,connection.jump(root,final_accept,choice,return_end=rm['script_end']),'Magic source dispatch and final cleanup','unit9_magic_connection_fixture.py:jump with final acceptance and return lengths')
    add(0x114000,root,'Magic proposal dialogue','unit9_magic_connection_fixture.py:scripts(WSC)')
    add(0x114200,final_accept,'Magic final six-wake and departure script','WSC scripts; native hide/sync; final cue/wake/departure source')
    add(0x114400,bytes.fromhex('00ff'),'Magic initial return sentinel','registered nine-return entry C400')
    add(0x1145fe,bytes.fromhex('00ff'),'Magic full-bag silent return sentinel','unit9_magic_connection_fixture.py:return_resolver')
    need(original[0xcfc94:0xcfc96]==bytes(2) and wsc[0x50494:0x50496]==bytes.fromhex('b506'),'official standing descriptor')
    need(sha(original[0x6ea00:0x6ec00])=='037b6e919a54841d27fe0685e033a5844459c72aae651f168a3f74e0d48bd85d','standing graphics retained')
    add(0xcfc94,wsc[0x50494:0x50496],'Magic official standing descriptor','WSC:050494; existing SFC graphics unchanged')
    need(original[0x98cb:0x98d0]==bytes.fromhex('8a1a290f00'),'native boat hook preimage')
    add(0x98cb,bytes.fromhex('5c00e721ea'),'Magic boat hook','unit9_magic_boat_fixture.py')
    add(0x201a,bytes.fromhex('5c00e421ea'),'Magic event resolver hook','Unit6 original resolver chaining to Sheryl B200')
    add(0x2172,bytes.fromhex('5c00e121'),'Magic jump dispatch hook','Unit6 original jump chaining to Sheryl BC00')
    return validate_patches(patches),dict(prefix=pm,departure=dm,return_nine=rm,speaker=sm,gate_labels=gate_labels,cue_labels=cue_labels,boat_labels=boat_labels)
