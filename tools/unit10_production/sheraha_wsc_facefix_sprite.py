"""Original-size WSC face inside the accepted vertically corrected B body.

Only a 12x18 face/edge window changes. The 12x13 face rectangle is copied
verbatim at original pixel dimensions. Adjacent original hair/neck rows absorb
three repeated rows; every pixel outside the window remains exact B.
"""
import hashlib
import sheraha_wsc_b_sprite as b
WIDTH_TILES, HEIGHT_TILES = b.WIDTH_TILES, b.HEIGHT_TILES
TRANSFER_WIDTH_TILES = b.TRANSFER_WIDTH_TILES
CANVAS_WIDTH, CANVAS_HEIGHT = b.CANVAS_WIDTH, b.CANVAS_HEIGHT
IMAGE_OFFSET, PALETTE_OFFSET = b.IMAGE_OFFSET, b.PALETTE_OFFSET
IMAGE_BUS, PALETTE_BUS = b.IMAGE_BUS, b.PALETTE_BUS
TOP_PAD = b.TOP_PAD
FACE_SOURCE = (35,20,47,33)
FACE_TARGET = (35,24,47,37)
PATCH = (35,22,47,40)
PATCH_SOURCE_ROWS = (19,19)+tuple(range(20,33))+(33,33,33)
INDICES_SHA256 = 'f010bb43d157ab1bd2ec3be02f74524bb86d5a6ae0997970863403a44cc1425c'

def facefix_indices(wsc):
    original=b.source_indices(wsc);indices=bytearray(b.b_indices(wsc))
    for row,source_y in enumerate(PATCH_SOURCE_ROWS):
        indices[(22+row)*87+35:(22+row)*87+47]=original[source_y*87+35:source_y*87+47]
    if hashlib.sha256(indices).hexdigest()!=INDICES_SHA256:raise ValueError('FaceFix indexed identity')
    return bytes(indices)

def canvas_indices(wsc):
    indices=facefix_indices(wsc)
    return bytes(TOP_PAD*96)+b''.join(indices[y*87:(y+1)*87]+bytes(9) for y in range(130))+bytes(96)

def encode(wsc):
    indices=canvas_indices(wsc);data=bytearray()
    for ty in range(18):
        for tx in range(12):
            tile=bytearray(32)
            for y in range(8):
                for x in range(8):
                    v=indices[(ty*8+y)*96+tx*8+x]
                    for p in range(4):tile[(p//2)*16+y*2+p%2]|=((v>>p)&1)<<(7-x)
            data.extend(tile)
    if len(data)!=0x1b00:raise ValueError('FaceFix transfer size')
    if hashlib.sha256(data).hexdigest()!=IMAGE_SHA256:raise ValueError('FaceFix image identity')
    return bytes(data)

def metadata():
    d=b.metadata()
    d['body_default_source_y_for_dest']=d.pop('source_y_for_dest')
    d.update(variant='B_ORIGINAL_SIZE_WSC_FACE',b_body_sha256=b.APPROVED_B_INDICES_SHA256,
             face_source=list(FACE_SOURCE),face_target=list(FACE_TARGET),
             patch=list(PATCH),patch_source_rows=list(PATCH_SOURCE_ROWS),
             face_original_unscaled=True,changed_indexed_pixels=86,
             all_outside_patch_exact_b=True,facefix_indices_sha256=INDICES_SHA256,
             image_sha256=IMAGE_SHA256)
    return d

IMAGE_SHA256 = '3efee760de2751ea4f7b6d4f9a1928e59c6d7b8b2e0b72ace1bfb2171ebe71f1'
