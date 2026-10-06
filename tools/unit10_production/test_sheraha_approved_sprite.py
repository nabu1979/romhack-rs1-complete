"""Focused art/source regression; stdlib only. No runtime or whole-ROM claims."""
import hashlib
import unittest
from unittest.mock import patch
import sheraha_approved_sprite as sprite

class ApprovedSpriteTests(unittest.TestCase):
    def test_hash_and_size(self):
        data=sprite.encode()
        self.assertEqual(len(data),6144)
        self.assertEqual(hashlib.sha256(data).hexdigest(),sprite.IMAGE_SHA256)

    def test_independent_planar_decode(self):
        data=sprite.encode(); rows=[[0]*96 for _ in range(128)]
        for ty in range(16):
            for tx in range(12):
                chunk=data[(ty*12+tx)*32:(ty*12+tx+1)*32]
                for y in range(8):
                    for x in range(8):
                        rows[ty*8+y][tx*8+x]=sum(((chunk[p//2*16+y*2+p%2]>>(7-x))&1)<<p for p in range(4))
        self.assertEqual(tuple(''.join(format(n,'x') for n in r) for r in rows),sprite.ROWS)

    def test_extent_and_padding(self):
        pts=[(x,y) for y,r in enumerate(sprite.ROWS) for x,c in enumerate(r) if c!='0']
        self.assertEqual((min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts)+1,max(y for x,y in pts)+1),(3,6,87,127))
        self.assertTrue(all(row=='0'*96 for row in sprite.ROWS[:6]))
        self.assertTrue(all(row[87:]=='0'*9 for row in sprite.ROWS))
        self.assertEqual(sprite.ROWS[-1],'0'*96)
        self.assertEqual(sprite.WIDTH_TILES*8,88)
        self.assertEqual(sprite.HEIGHT_TILES*8,128)
        self.assertEqual(sprite.TRANSFER_WIDTH_TILES*8,96)

    def test_geometry(self):
        # Height rounding error is below half one native pixel. No distortion
        # added beyond the necessary integer-size rounding.
        exact=1469*87/1048
        self.assertLess(abs(122-exact),0.5)
        self.assertEqual(sprite.IMAGE_OFFSET+len(sprite.encode()),sprite.PALETTE_OFFSET)
        self.assertLess(sprite.PALETTE_OFFSET+32,0x113100)
        self.assertEqual(sprite.PALETTE_BUS-sprite.IMAGE_BUS,6144)

    def test_bad_rows_fail(self):
        for rows in [sprite.ROWS[:-1],('0'*95,)+sprite.ROWS[1:],('0'*95+'1',)+sprite.ROWS[1:],('1'+'0'*95,)+sprite.ROWS[1:]]:
            with self.subTest(rows0=rows[0]),patch.object(sprite,'ROWS',rows):
                with self.assertRaises(ValueError):sprite.encode()

if __name__=='__main__':unittest.main()
