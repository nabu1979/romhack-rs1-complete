#!/usr/bin/env python3
"""Independent bounded 65C816 opcode model and fail-closed builder tests.

The model executes generated instruction bytes, not builder guard metadata.
It is native-mode, instruction-semantic coverage, not cycle/interrupt emulation.
No ROM is required for model tests. Supply --target/--sfc for static input tests:
  python tests/test_unit9_sheraha_music_fixture.py --target PREDECESSOR.sfc \
      --sfc original.sfc
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import unit9_sheraha_music_fixture as fixture


class CPU:
    """Deliberately limited interpreter: unsupported opcodes fail immediately."""
    def __init__(self, code: bytes, ram: bytearray, *, p=0x20, dp=0x1200, db=0):
        self.code, self.ram, self.pc = code, ram, 0
        self.p, self.dp, self.db = p, dp, db
        self.a = 0xA56C  # nonzero B proves preservation for M=1
        self.x = 0x83 if p & 0x10 else 0x9B83
        self.y = 0x29 if p & 0x10 else 0x4D29
        self.s, self.destination = 0x1EDA, None
        self.writes: list[tuple[int, int]] = []

    def fetch(self, n=1):
        value = int.from_bytes(self.code[self.pc:self.pc + n], "little")
        if self.pc + n > len(self.code):
            raise RuntimeError("instruction outside wrapper")
        self.pc += n
        return value

    @staticmethod
    def offset(address):
        bank, low = address >> 16, address & 0xFFFF
        if bank in (0x7E, 0x7F):
            return address - 0x7E0000
        if bank & 0x7F < 0x40 and low < 0x2000:
            return low  # WRAM mirror used by native stack
        raise RuntimeError(f"non-WRAM access {address:06X}")

    def read(self, address, n):
        return sum(self.ram[self.offset(address + i)] << (8 * i) for i in range(n))

    def write(self, address, value, n):
        for i in range(n):
            offset, byte = self.offset(address + i), (value >> (8 * i)) & 255
            self.ram[offset] = byte
            self.writes.append((offset, byte))

    def push(self, value, n):
        for i in range(n - 1, -1, -1):
            self.write(self.s, value >> (8 * i), 1)
            self.s = (self.s - 1) & 0xFFFF

    def pull(self, n):
        value = 0
        for i in range(n):
            self.s = (self.s + 1) & 0xFFFF
            value |= self.read(self.s, 1) << (8 * i)
        return value

    def nz(self, value, n):
        self.p = (self.p & ~0x82) | (2 if value == 0 else 0) | (0x80 if value & (1 << (8 * n - 1)) else 0)

    def compare(self, value, n):
        actual, mask = self.a & ((1 << (8 * n)) - 1), (1 << (8 * n)) - 1
        self.p = (self.p & ~1) | int(actual >= value)
        self.nz((actual - value) & mask, n)

    def set_a(self, value, n):
        self.a = (self.a & 0xFF00 | value & 255) if n == 1 else value & 0xFFFF
        self.nz(value & ((1 << (8 * n)) - 1), n)

    def set_p(self, value):
        self.p = value & 255
        if self.p & 0x10:
            self.x &= 255
            self.y &= 255

    def run(self):
        for _ in range(512):
            op = self.fetch()
            m, xw = (1 if self.p & 0x20 else 2), (1 if self.p & 0x10 else 2)
            if op == 0x08: self.push(self.p, 1)
            elif op == 0x28: self.set_p(self.pull(1))
            elif op == 0xC2: self.set_p(self.p & ~self.fetch())
            elif op == 0xE2: self.set_p(self.p | self.fetch())
            elif op in (0x48, 0xDA, 0x5A):
                self.push({0x48: self.a, 0xDA: self.x, 0x5A: self.y}[op], m if op == 0x48 else xw)
            elif op in (0x68, 0xFA, 0x7A):
                width = m if op == 0x68 else xw
                value = self.pull(width)
                if op == 0x68: self.set_a(value, width)
                elif op == 0xFA: self.x = value; self.nz(value, width)
                else: self.y = value; self.nz(value, width)
            elif op in (0xAF, 0xBF):
                address = self.fetch(3) + (self.x if op == 0xBF else 0)
                self.set_a(self.read(address & 0xFFFFFF, m), m)
            elif op == 0xA9: self.set_a(self.fetch(m), m)
            elif op == 0xC9: self.compare(self.fetch(m), m)
            elif op == 0xCF: self.compare(self.read(self.fetch(3), m), m)
            elif op == 0x29: self.set_a(self.a & self.fetch(m), m)
            elif op == 0xAA:
                self.x = self.a & ((1 << (8 * xw)) - 1); self.nz(self.x, xw)
            elif op in (0x0A, 0x4A, 0x3A):
                mask, value = (1 << (8 * m)) - 1, self.a & ((1 << (8 * m)) - 1)
                if op == 0x0A:
                    self.p = (self.p & ~1) | int(bool(value & (1 << (8 * m - 1))))
                    value <<= 1
                elif op == 0x4A:
                    self.p = (self.p & ~1) | (value & 1); value >>= 1
                else: value -= 1
                self.set_a(value & mask, m)
            elif op in (0xF0, 0x90, 0xB0, 0x82):
                n = 2 if op == 0x82 else 1
                displacement = self.fetch(n)
                if displacement & (1 << (8 * n - 1)): displacement -= 1 << (8 * n)
                take = op == 0x82 or (op == 0xF0 and self.p & 2) or (op == 0x90 and not self.p & 1) or (op == 0xB0 and self.p & 1)
                if take: self.pc += displacement
            elif op == 0x8F: self.write(self.fetch(3), self.a, m)
            elif op == 0x5C:
                self.destination = self.fetch(3)
                return
            else: raise RuntimeError(f"unsupported opcode{op:02X} at{self.pc - 1:04X}")
        raise RuntimeError("wrapper did not terminate")


def positive_ram(depth=1, pointer=0x165E):
    """Independent specification copied from the proven native start-call ABI."""
    ram = bytearray(0x20000)
    ram[0x1FF00:0x1FF12] = bytes.fromhex("0108C7090000000100000000000000005A04")
    ram[0x1FF41] = 0x5A
    ram[0x129B] = depth
    ram[0x1FF01] = depth * 8
    ram[0x129C + depth * 8:0x12A1 + depth * 8] = bytes.fromhex("0180220280")
    ram[0x15F0:0x15F2] = bytes.fromhex("090E")
    ram[0x126F:0x1272] = bytes.fromhex("A0D31D")
    ram[0x1700:0x1704] = bytes.fromhex("01020F4F")
    ram[0x13F6] = 2
    ram[0x1658:0x165A] = pointer.to_bytes(2, "little")
    ram[pointer - 2:pointer] = bytes.fromhex("BC80")
    # Keep the live native return area nonzero and verify it remains untouched.
    ram[0x1EDB:0x1F00] = bytes(range(37))
    return ram


class ModelTests(unittest.TestCase):
    cases = {"accepted": 0, "rejected": 0}

    def check_case(self, ram, accepted, **registers):
        before = bytes(ram)
        cpu = CPU(fixture.wrapper()[0], ram, **registers)
        initial = {key: getattr(cpu, key) for key in ("a", "x", "y", "p", "s", "dp", "db")}
        cpu.run()
        self.assertEqual(cpu.destination, 0x048004)
        self.assertEqual({key: getattr(cpu, key) for key in initial}, initial)
        self.assertEqual(ram[0x1701], 0x30 if accepted else before[0x1701])
        allowed = set(range(initial["s"] - 6, initial["s"] + 1))
        if accepted: allowed.add(0x1701)
        self.assertTrue(all(address in allowed for address, _ in cpu.writes))
        self.assertEqual(ram[0x1658:0x16B7], before[0x1658:0x16B7])
        self.assertEqual(ram[initial["s"] + 1:0x2000], before[initial["s"] + 1:0x2000])
        self.assertEqual(sum(address == 0x1701 for address, _ in cpu.writes), int(accepted))
        self.cases["accepted" if accepted else "rejected"] += 1

    def test_every_native_status_and_abi_width(self):
        # All256 P patterns include every M/X width, carry/decimal/IRQ/V state.
        for p in range(256):
            for dp, db in ((0x1200, 0), (0x3400, 0xA5)):
                with self.subTest(p=p, dp=dp, db=db):
                    self.check_case(positive_ram(), True, p=p, dp=dp, db=db)

    def test_negative_each_guard_byte_and_width(self):
        offsets = [0x1FF00, 0x1FF01, 0x1FF02, 0x1FF03, 0x1FF07, 0x1FF10, 0x1FF11,
                   0x1FF41, 0x129B, *range(0x12A4, 0x12A9), 0x15F0, 0x15F1,
                   0x126F, 0x1270, 0x1271, 0x1700, 0x1701, 0x1702, 0x13F6, 0x165C, 0x165D]
        for offset in offsets:
            for p in (0, 0x10, 0x20, 0x30):
                ram = positive_ram(); ram[offset] ^= 1
                with self.subTest(offset=f"{offset:05X}", p=p):
                    self.check_case(ram, False, p=p)

    def test_dynamic_owner_rows_and_stack_bounds(self):
        for depth in (0, 1, 2, 15, 31):
            for pointer in (0x165C, 0x165E, 0x16B2):
                self.check_case(positive_ram(depth, pointer), True)
        for pointer in (0, 0x165A, 0x165D, 0x16B3, 0x16B4, 0xFFFF):
            ram = positive_ram()
            ram[0x1658:0x165A] = pointer.to_bytes(2, "little")
            self.check_case(ram, False)
        for depth in (32, 33, 128, 255):
            ram = positive_ram(0)
            ram[0x129B] = depth; ram[0x1FF01] = (depth * 8) & 255
            self.check_case(ram, False)

    def test_earlier_same_vm_music_call_and_stale_context(self):
        ram = positive_ram(); ram[0x1701] = 0x8C; ram[0x165C:0x165E] = bytes.fromhex("8580")
        self.check_case(ram, False)
        # Ordinary song02, completed phase, already-custom30, ID7D escape stay native.
        for changes in ({0x1FF02: 0}, {0x1FF11: 5}, {0x1701: 0x30}, {0x15F0: 0x7D}):
            ram = positive_ram()
            for offset, value in changes.items(): ram[offset] = value
            self.check_case(ram, False)
        # FF04=A5 is stamped later and deliberately does not gate the start call.
        for value in (0, 0xA5, 0xFF):
            ram = positive_ram(); ram[0x1FF04] = value
            self.check_case(ram, True)


class StaticTests(unittest.TestCase):
    predecessor = original = None

    def setUp(self):
        if self.predecessor is None: self.skipTest("supply --target/--sfc for private-ROM checks")

    def test_exact_whitelist_music_and_reproducible_checksum(self):
        output, report = fixture.build(self.predecessor, self.original)
        repeat, _ = fixture.build(self.predecessor, self.original)
        self.assertEqual(output, repeat)
        allowed = set(range(0x7FDC, 0x7FE0)) | set(range(0xED39D, 0xED3A0)) | set(range(0x120004, 0x120004 + len(fixture.wrapper()[0])))
        self.assertTrue(all(i in allowed for i, (a, b) in enumerate(zip(self.predecessor, output)) if a != b))
        self.assertEqual(output[0x20000:0x4A875], self.predecessor[0x20000:0x4A875])
        self.assertEqual(output[0x118000:0x118DEE], self.predecessor[0x118000:0x118DEE])
        self.assertEqual(output[0xED39C:0xED3A0], bytes.fromhex("03048024"))
        # Native interpreter's 16-bit target load leaves its high byte in B;
        # subsequent8-bit LDA#60 changes only A low. Bank-only retargeting keeps80.
        for rom in (self.predecessor, output):
            native_a = int.from_bytes(rom[0xED39D:0xED39F], "little")
            native_a = (native_a & 0xFF00) | 0x60
            self.assertEqual(native_a, 0x8060)
        self.assertEqual(int.from_bytes(output[0x7FDE:0x7FE0], "little"), sum(output) & 0xFFFF)
        self.assertEqual(report["new_ram_bytes"], 0)

    def test_input_and_output_rejections(self):
        for old, original in ((self.predecessor[:-1], self.original), (self.predecessor, self.original[:-1])):
            with self.assertRaisesRegex(fixture.GuardError, "identity_size"): fixture.build(old, original)
        for change in (0xED39C, 0x120004, 0x118000, 0x100200):
            bad = bytearray(self.predecessor); bad[change] ^= 1
            with self.assertRaisesRegex(fixture.GuardError, "identity_sha256"): fixture.build(bytes(bad), self.original)
        output, _ = fixture.build(self.predecessor, self.original)
        for change, error in ((0x12345, "diff_whitelist"), (0x118000, "diff_whitelist"),
                              (0xED39D, "hook_target"), (0x120004, "wrapper_bytes"), (0x7FDC, "checksum")):
            bad = bytearray(output); bad[change] ^= 1
            with self.assertRaisesRegex(fixture.GuardError, error):
                fixture.verify_fixture(self.predecessor, self.original, bytes(bad))

    def test_optimized_cli_and_verify_only(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name); old = root / "old.sfc"; original = root / "original.sfc"
            old.write_bytes(self.predecessor); original.write_bytes(self.original)
            command = [sys.executable, "-O", fixture.__file__, "--target", str(old), "--sfc", str(original), "--work", str(root / "out")]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = subprocess.run(command + ["--verify-only"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "verified")
            damaged = bytearray(old.read_bytes()); damaged[0x120004] = 0
            old.write_bytes(damaged)
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("identity_sha256", result.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path)
    parser.add_argument("--sfc", type=Path)
    parser.add_argument("--report", type=Path)
    args, remaining = parser.parse_known_args()
    if bool(args.target) != bool(args.sfc): parser.error("supply both --target and --sfc")
    if args.target:
        StaticTests.predecessor, StaticTests.original = args.target.read_bytes(), args.sfc.read_bytes()
    result = unittest.main(argv=[sys.argv[0], *remaining], exit=False).result
    if args.report:
        args.report.write_text(json.dumps({
            "test_methods": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
            "skipped": len(result.skipped), "cpu_model_cases": ModelTests.cases,
            "builder_sha256": fixture.sha(Path(fixture.__file__).read_bytes()),
            "test_source_sha256": fixture.sha(Path(__file__).read_bytes()),
            "boundary": "Instruction-semantic native E=0 model; not hardware cycle/interrupt or live event proof"
        }, indent=2) + "\n")
    raise SystemExit(0 if result.wasSuccessful() else 1)
