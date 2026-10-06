"""Deterministic approved PNG -> indexed asset audit. Pillow only decodes PNG.

No image generation, smoothing, dithering, palette redesign, or nonuniform
body correction. Integer pixel-center sampling is specified here, avoiding
version-dependent resizer/quantizer choices. Build itself needs no PNG/Pillow.
"""
from pathlib import Path
import argparse, hashlib, json
from PIL import Image

PNG_SHA256 = '34ae0ac96e8854646a51e87d6d37651bd479da222446be6c39d6351212c9f774'
CROP = (0, 16, 1048, 1485)
REDUCED = (87, 122)
CANVAS = (96, 128)
TOP_PAD = 6
ALPHA_MIN = 128
PALETTE_SHA256 = '31141828bf2ebf61268c43d5f567ec7c1e59d2afa4b37e9a4d3d2f7acf7ad3de'

def convert(png, palette):
    if hashlib.sha256(png.read_bytes()).hexdigest() != PNG_SHA256:
        raise ValueError('Approved PNG identity')
    if hashlib.sha256(palette).hexdigest() != PALETTE_SHA256:
        raise ValueError('Unchanged baseline palette identity')
    im = Image.open(png).convert('RGBA')
    if im.size != (1059, 1485) or im.getchannel('A').getbbox() != CROP:
        raise ValueError('Approved PNG geometry')
    colors = [tuple(((int.from_bytes(palette[2*i:2*i+2], 'little') >> s)&31)*255//31
                    for s in (0, 5, 10)) for i in range(16)]
    rows = [[0]*CANVAS[0] for _ in range(CANVAS[1])]
    cw, ch = CROP[2]-CROP[0], CROP[3]-CROP[1]
    for y in range(REDUCED[1]):
        sy = CROP[1]+((2*y+1)*ch)//(2*REDUCED[1])
        for x in range(REDUCED[0]):
            sx = CROP[0]+((2*x+1)*cw)//(2*REDUCED[0])
            rgba = im.getpixel((sx, sy))
            if rgba[3] >= ALPHA_MIN:
                rows[y+TOP_PAD][x] = min(range(1, 16), key=lambda i:
                    sum((rgba[c]-colors[i][c])**2 for c in range(3)))
    return tuple(''.join(format(i, 'x') for i in row) for row in rows)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png', required=True, type=Path)
    ap.add_argument('--palette', required=True, type=Path)
    ap.add_argument('--out', type=Path)
    args = ap.parse_args()
    rows = convert(args.png, args.palette.read_bytes())
    import sheraha_approved_sprite as sprite
    if rows != sprite.ROWS:
        raise ValueError('PNG reduction does not reproduce canonical indexed source')
    result = {'status': 'PASS_APPROVED_PNG_CONVERSION', **sprite.metadata()}
    if args.out:
        args.out.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__': main()
