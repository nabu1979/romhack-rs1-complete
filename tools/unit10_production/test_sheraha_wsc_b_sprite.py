"""Focused tests for approved WSC-B preservation; requires identified WSC input."""
from pathlib import Path
import argparse,hashlib,unittest
from unittest.mock import patch
import sheraha_wsc_b_sprite as s
WSC=None
class WscBTests(unittest.TestCase):
    def test_approved_indices(self):
        self.assertEqual(hashlib.sha256(s.b_indices(WSC)).hexdigest(),s.APPROVED_B_INDICES_SHA256)
        self.assertEqual(hashlib.sha256(s.encode(WSC)).hexdigest(),s.IMAGE_SHA256)
    def test_all_original_pixels_recoverable(self):
        b=s.b_indices(WSC);original=s.source_indices(WSC)
        recovered=b''.join(b[s.SOURCE_Y_FOR_DEST.index(y)*87:(s.SOURCE_Y_FOR_DEST.index(y)+1)*87] for y in range(111))
        self.assertEqual(recovered,original)
        self.assertEqual(len(s.SOURCE_Y_FOR_DEST)-len(set(s.SOURCE_Y_FOR_DEST)),19)
        self.assertEqual(set(s.SOURCE_Y_FOR_DEST),set(range(111)))
        self.assertTrue(all(1<=s.SOURCE_Y_FOR_DEST.count(y)<=2 for y in range(111)))
    def test_canvas_exact_placement(self):
        c=s.canvas_indices(WSC);b=s.b_indices(WSC)
        self.assertEqual(len(c),96*144)
        self.assertEqual(c[:13*96],bytes(13*96))
        self.assertEqual(c[-96:],bytes(96))
        for y in range(130):
            self.assertEqual(c[(y+13)*96:(y+13)*96+87],b[y*87:(y+1)*87])
            self.assertEqual(c[(y+13)*96+87:(y+14)*96],bytes(9))
    def test_independent_planar_roundtrip(self):
        b=s.encode(WSC);c=bytearray(96*144)
        for ty in range(18):
            for tx in range(12):
                tile=b[(ty*12+tx)*32:(ty*12+tx+1)*32]
                for y in range(8):
                    for x in range(8):c[(ty*8+y)*96+tx*8+x]=sum(((tile[(p//2)*16+y*2+p%2]>>(7-x))&1)<<p for p in range(4))
        self.assertEqual(bytes(c),s.canvas_indices(WSC))
    def test_bounds_and_rounding(self):
        self.assertEqual(s.IMAGE_OFFSET+len(s.encode(WSC)),s.PALETTE_OFFSET)
        self.assertEqual(0x113100-(s.PALETTE_OFFSET+32),1504)
        self.assertEqual((111*7+3)//6,130)
        self.assertLess(abs((87*7/6/130)/(87/111)-1),0.004)
    def test_invalid_input_and_mapping_rejected(self):
        for wrong in [b'',bytes([WSC[0]^1])+WSC[1:]]:
            with self.assertRaises(ValueError):s.encode(wrong)
        with patch.object(s,'SOURCE_Y_FOR_DEST',(0,)*130):
            with self.assertRaises(ValueError):s.encode(WSC)
        with patch.object(s,'TOP_PAD',12):
            with self.assertRaises(ValueError):s.encode(WSC)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--wsc',type=Path,required=True);a,args=p.parse_known_args();WSC=a.wsc.read_bytes();unittest.main(argv=['test_sheraha_wsc_b_sprite.py']+args)
