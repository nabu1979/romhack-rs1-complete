"""User-selected B: exact WSC pixels, vertical row repetition for SFC 4:3.

All original 87x111 visible-region indices are retained. The approved 87x130
row map duplicates 19 rows; no resampling in X, redraw, quantization, new colors,
or generated-art input. Source is the already-required original WSC ROM.
"""
import hashlib

WSC_SHA256 = '82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
SOURCE_INDICES_SHA256 = '69b2c64e33fe9a7a3319c956b73b1d52a5e8496aa76afc169b6390de33503b12'
APPROVED_B_INDICES_SHA256 = 'b26422a1c95460ba1bed0cc6d88130e30509389aa843c02b567ee6ee57fd23c9'
APPROVED_B_PNG_SHA256 = '262031407b2c141cbed86d79721ae49a99d828905cd8d3ebe9f2a358bfd0804a'
IMAGE_SHA256 = 'ae67e0802e859205310bfe89c362f1929514fa44d9c855ecae1863033e7fdc71'
SOURCE_WIDTH, SOURCE_HEIGHT = 87, 111
B_WIDTH, B_HEIGHT = 87, 130
WIDTH_TILES, HEIGHT_TILES = 11, 18
TRANSFER_WIDTH_TILES = 12
CANVAS_WIDTH, CANVAS_HEIGHT = 96, 144
TOP_PAD = 13
IMAGE_OFFSET, PALETTE_OFFSET = 0x111000, 0x112b00
IMAGE_BUS, PALETTE_BUS = 0x229000, 0x22ab00
SOURCE_Y_FOR_DEST = tuple(((2*y+1)*SOURCE_HEIGHT)//(2*B_HEIGHT) for y in range(B_HEIGHT))

def _need(ok, message):
    if not ok: raise ValueError(message)

def source_indices(wsc):
    _need(hashlib.sha256(wsc).hexdigest()==WSC_SHA256,'Original WSC identity')
    _need(wsc[0x121c0a:0x121c0c]==bytes([11,14]),'WSC tile dimensions')
    tiles=wsc[0x121c0c:0x122f4c]
    rows=[]
    for y in range(112):
        row=[]
        for x in range(88):
            packed=tiles[((y//8)*11+x//8)*32+(y%8)*4+(x%8)//2]
            row.append((packed>>(0 if x%2 else 4))&15)
        rows.append(bytes(row))
    _need(all(row[-1]==0 for row in rows) and not any(rows[-1]),'Trimmed edges must be transparent')
    source=b''.join(row[:87] for row in rows[:111])
    _need(hashlib.sha256(source).hexdigest()==SOURCE_INDICES_SHA256,'Original visible index identity')
    return source

def b_indices(wsc):
    source=source_indices(wsc)
    _need(set(SOURCE_Y_FOR_DEST)==set(range(111)),'Every source row retained')
    out=b''.join(source[y*87:(y+1)*87] for y in SOURCE_Y_FOR_DEST)
    _need(len(out)==11310 and hashlib.sha256(out).hexdigest()==APPROVED_B_INDICES_SHA256,'Exact approved B indices')
    return out

def canvas_indices(wsc):
    b=b_indices(wsc);rows=[bytes(CANVAS_WIDTH) for _ in range(TOP_PAD)]
    rows += [b[y*87:(y+1)*87]+bytes(9) for y in range(130)]
    rows += [bytes(CANVAS_WIDTH) for _ in range(CANVAS_HEIGHT-len(rows))]
    _need(len(rows)==144,'Canvas height')
    return b''.join(rows)

def encode(wsc):
    indices=canvas_indices(wsc);data=bytearray()
    for ty in range(HEIGHT_TILES):
        for tx in range(TRANSFER_WIDTH_TILES):
            tile=bytearray(32)
            for y in range(8):
                for x in range(8):
                    v=indices[(ty*8+y)*CANVAS_WIDTH+tx*8+x]
                    for p in range(4):tile[(p//2)*16+y*2+p%2]|=((v>>p)&1)<<(7-x)
            data.extend(tile)
    _need(len(data)==0x1b00,'Transfer length')
    _need(hashlib.sha256(data).hexdigest()==IMAGE_SHA256,'Approved B SNES image identity')
    return bytes(data)

def metadata():
    return dict(variant='B_WSC_4TO3_VERTICAL',approved_b_png_sha256=APPROVED_B_PNG_SHA256,
                original_visible_indices_sha256=SOURCE_INDICES_SHA256,
                approved_b_indices_sha256=APPROVED_B_INDICES_SHA256,
                source_size=[87,111],b_size=[87,130],source_y_for_dest=list(SOURCE_Y_FOR_DEST),
                all_source_pixels_preserved=True,duplicated_rows=19,
                canvas=[96,144],padding_top=TOP_PAD,padding_bottom=1,
                image_offset=IMAGE_OFFSET,palette_offset=PALETTE_OFFSET,image_bytes=6912,image_sha256=IMAGE_SHA256,
                palette='unchanged WSC-derived SNES BGR555',generated_art_used=False,
                display_pixel_ratio='7/6',integer_height_rounding='129.5 -> 130')
