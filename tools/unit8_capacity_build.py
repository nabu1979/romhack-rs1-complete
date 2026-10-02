#!/usr/bin/env python3
"""Build the bounded Unit 8 2 MiB capacity/reproducibility specimen.

This is not a release ROM or final implementation. It copies only expansion
payload envelopes from the reviewed 9/23 integration specimen, adds the
confirmed later Unit 6 helper representations and accepted Song30 sequence,
and audits the original 1 MiB for unauthorized changes.

Private copyrighted binaries remain external and are identified by SHA-256.
"""
from pathlib import Path
import argparse, hashlib, json

SFC_SHA='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
POC_SHA='b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749'
SPC_SHA='be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff'
SONG_SHA='ca6dc9015cdeb2b1a45e3d0a1aa275e0d59c3da68d17ef44bea167d128bc25fe'
DIRECT_SHA='57aa0be28e3fd89a535b79a27fa22c6893c828ef575cbd8710dcc0e74de05ac8'
CALL_SHA='d96a74f85c44002cd0e2c9c259441f1e94acb5f4f49dbb016bc11c767c5c5e80'

DIRECT=bytes.fromhex(
    '0848af10ff7fc95ad034ad9e12c922d02dad9c12c920d026ad9d12c9bad01f'
    'a9008d9c12a9bd8d9d12a9228d9e12a9018d9f12a9bd8da01268285ca5a000'
    '6828c90490045c76a1005c90a100')
CALL=bytes.fromhex(
    '08c23048e220a3032930c920f00382c100c2207bc90012f00382b600e2208b68'
    'c900f00382ab00af10ff7fc95af00382a000af11ff7fc903f003829500af9b12'
    '00c901f003828a00e01f04f003828200c00800f003827a00af9c1200c983f003'
    '826f00af9d1200c9baf003826400af9e1200c922f003825900af9f1200c984f0'
    '03824e00afa01200c9baf003824300af80ba22c91bf003823800af81ba22c904'
    'f003822d00af82ba22c91ff003822200c2306828a980999c12a9bb999d12a922'
    '999e12a981999f12a9bb99a012bb5c70a000c23068285c00b221')
ABORT=bytes.fromhex(
    '08 C2 20 48 E2 20 AF 10 FF 7F C9 5A F0 03 82 0E 00 '
    'A9 00 8F 10 FF 7F 8F 11 FF 7F 8F 41 FF 7F '
    'C2 20 68 28 64 9B 5C DE A0 00')

def sha(data):
    return hashlib.sha256(data).hexdigest()

assert len(DIRECT)==76 and sha(DIRECT)==DIRECT_SHA
assert len(CALL)==218 and sha(CALL)==CALL_SHA
assert len(ABORT)==41

# Conservative reservation envelopes from the reviewed 9/23 integration ROM.
# They intentionally include old PoC gaps/mechanisms rather than compacting
# them away and understating capacity.
ENVELOPES=[
    ('historical_bank20_superset',0x100000,0x100A0C),
    ('historical_bank21_superset',0x108000,0x10B81D),
    ('historical_bank22_superset',0x110000,0x113178),
]
EXTRA=[
    ('unit6_abort_helper',0x10BA00,ABORT),
    ('unit6_direct_jump_helper',0x10BC00,DIRECT),
    ('unit6_overlay_call_helper',0x10BE00,CALL),
]
SONG_OFF=0x118000

def snes_checksum(buf):
    buf[0x7FDC:0x7FE0]=b'\0\0\0\0'
    cs=(sum(buf)+510)&0xffff
    comp=cs^0xffff
    buf[0x7FDC:0x7FE0]=comp.to_bytes(2,'little')+cs.to_bytes(2,'little')
    return comp,cs

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--sfc',type=Path,required=True)
    ap.add_argument('--connection-poc',type=Path,required=True)
    ap.add_argument('--song30-spc',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--report',type=Path,required=True)
    args=ap.parse_args()

    sfc=args.sfc.read_bytes()
    poc=args.connection_poc.read_bytes()
    spc=args.song30_spc.read_bytes()
    assert len(spc)==66048 and sha(spc)==SPC_SHA
    song=spc[0x2100:0x2100+3564]

    assert len(sfc)==0x100000 and sha(sfc)==SFC_SHA
    assert len(poc)==0x200000 and sha(poc)==POC_SHA
    assert len(song)==3564 and sha(song)==SONG_SHA

    out=bytearray(sfc+b'\xff'*0x100000)
    intervals=[]

    for name,start,end in ENVELOPES:
        out[start:end]=poc[start:end]
        intervals.append(dict(name=name,start=start,end_exclusive=end,bytes=end-start,
            source='9/23 integrated PoC expansion envelope'))

    for name,start,data in EXTRA:
        assert out[start:start+len(data)]==b'\xff'*len(data)
        out[start:start+len(data)]=data
        intervals.append(dict(name=name,start=start,end_exclusive=start+len(data),
            bytes=len(data),sha256=sha(data),source='confirmed Unit 6 helper'))

    assert out[SONG_OFF:SONG_OFF+len(song)]==b'\xff'*len(song)
    out[SONG_OFF:SONG_OFF+len(song)]=song
    intervals.append(dict(name='song30_sequence',start=SONG_OFF,
        end_exclusive=SONG_OFF+len(song),bytes=len(song),sha256=sha(song),
        source='accepted Unit 5 sequence'))

    # Mechanical 1 MiB -> 2 MiB LoROM header change.
    out[0x7FD7]=0x0B
    comp,cs=snes_checksum(out)

    # No original bytes may change except ROM-size/checksum fields.
    allowed={0x7FD7,0x7FDC,0x7FDD,0x7FDE,0x7FDF}
    changed=[i for i,(before,after) in enumerate(zip(sfc,out[:0x100000]))
             if before!=after]
    assert set(changed).issubset(allowed),changed

    # No undeclared expansion payload.
    mask=bytearray(0x100000)
    for item in intervals:
        for i in range(item['start']-0x100000,item['end_exclusive']-0x100000):
            mask[i]=1
    outside=[0x100000+i for i,(used,value)
             in enumerate(zip(mask,out[0x100000:])) if not used and value!=0xff]
    assert not outside,outside[:20]

    reserved=sum(item['bytes'] for item in intervals)
    report={
        'status':'PASS Unit 8 capacity specimen build',
        'inputs':{
            'sfc':sha(sfc),'connection_poc':sha(poc),
            'song30_spc':sha(spc),'song30_sequence':sha(song)},
        'output':{
            'bytes':len(out),'sha256':sha(out),
            'header_rom_size_byte':f'{out[0x7FD7]:02X}',
            'checksum':f'{cs:04X}','complement':f'{comp:04X}'},
        'intervals':intervals,
        'capacity':{
            'expansion_bytes':0x100000,'reserved_bytes':reserved,
            'free_bytes':0x100000-reserved,
            'reserved_percent':reserved/0x100000*100},
        'known_exact_subpayloads':{
            'sheraha_definition_stats_armor_spawn':{
                'cpu':'22:8100..811D','bytes':30},
            'sheraha_planar_4bpp_12x14_tiles':{
                'cpu':'22:9000..A4FF','bytes':5376},
            'sheraha_palette_16_colors':{
                'cpu':'22:A500..A51F','bytes':32},
            'sheraha_name_new_bytes':0,
            'song30_sequence':{'cpu':'23:8000..8DEB','bytes':3564},
            'unit7_storage_rom_bytes':0},
        'protection':{
            'original_changed_offsets':[f'{i:06X}' for i in changed],
            'allowed_only':True,'mechanical_header_checksum_only':True,
            'expansion_outside_intervals_ff':True},
        'boundary':{
            'historical_envelopes_are_conservative_superset':True,
            'contains_obsolete_poc_mechanisms':True,
            'not_final_hook_layout':True,
            'not_full_unit9_event_integration':True,
            'purpose':'capacity/reproducibility specimen only'}
    }

    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(out)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'sha256':report['output']['sha256'],
        'reserved':reserved,'free':0x100000-reserved,'changed':len(changed)}))

if __name__=='__main__':
    main()
