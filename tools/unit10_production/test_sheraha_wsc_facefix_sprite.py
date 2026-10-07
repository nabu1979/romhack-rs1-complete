"""Focused original-face/B-body identity checks; private original WSC required."""
from pathlib import Path
import argparse,hashlib,unittest
from unittest.mock import patch
import sheraha_wsc_b_sprite as b
import sheraha_wsc_facefix_sprite as f
WSC=None
class FaceFixTests(unittest.TestCase):
    def test_original_12x13_face(self):
        original=b.source_indices(WSC);fixed=f.facefix_indices(WSC)
        for y in range(13):self.assertEqual(fixed[(24+y)*87+35:(24+y)*87+47],original[(20+y)*87+35:(20+y)*87+47])
    def test_narrow_window_only(self):
        old=b.b_indices(WSC);new=f.facefix_indices(WSC);diff=[i for i,(x,y) in enumerate(zip(old,new)) if x!=y]
        self.assertEqual(len(diff),86)
        self.assertTrue(all(35<=i%87<47 and 22<=i//87<40 for i in diff))
        self.assertEqual(hashlib.sha256(new).hexdigest(),f.INDICES_SHA256)
    def test_every_original_pixel_recoverable(self):
        original=b.source_indices(WSC);fixed=f.facefix_indices(WSC)
        for sy in range(111):
            for x in range(87):
                dy=22+f.PATCH_SOURCE_ROWS.index(sy) if 35<=x<47 and 19<=sy<=33 else b.SOURCE_Y_FOR_DEST.index(sy)
                self.assertEqual(fixed[dy*87+x],original[sy*87+x])
    def test_transfer_and_palette_layout_unchanged(self):
        self.assertEqual((f.WIDTH_TILES,f.HEIGHT_TILES,f.IMAGE_OFFSET,f.PALETTE_OFFSET),(11,18,0x111000,0x112b00))
        self.assertEqual(len(f.encode(WSC)),6912)
        self.assertEqual(hashlib.sha256(f.encode(WSC)).hexdigest(),f.IMAGE_SHA256)
    def test_independent_planar_decode(self):
        data=f.encode(WSC);decoded=bytearray(96*144)
        for ty in range(18):
            for tx in range(12):
                tile=data[(ty*12+tx)*32:(ty*12+tx+1)*32]
                for y in range(8):
                    for x in range(8):decoded[(ty*8+y)*96+tx*8+x]=sum(((tile[p//2*16+y*2+p%2]>>(7-x))&1)<<p for p in range(4))
        self.assertEqual(bytes(decoded),f.canvas_indices(WSC))
    def test_guards(self):
        with self.assertRaises(ValueError):f.encode(bytes([WSC[0]^1])+WSC[1:])
        with patch.object(f,'PATCH_SOURCE_ROWS',(19,)*18):
            with self.assertRaises(ValueError):f.encode(WSC)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--wsc',type=Path,required=True);a,args=p.parse_known_args();WSC=a.wsc.read_bytes();unittest.main(argv=['test_sheraha_wsc_facefix_sprite.py']+args)
