#!/usr/bin/env python3
"""Independent, bounded native-E=0 opcode tests; no ROM or emulator is used.

The small CPU is adapted from the independent Unit9 music test model. Only
opcodes reached by the rejection, NPC, and music paths below are supported.
It executes emitted bytes, never emitter guard metadata. This is not a live
route, accepted bridge/native callee, hardware, interrupt, or timing proof.

Run: python -B test_unit10_sheryl_opcodes.py --report-root ./runs
Every run preserves source/byte inputs, a readable log, and per-case outputs.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TOOLS = HERE
sys.path.insert(0,str(HERE.parent))
SOURCE_INPUTS = {
    name: ((TOOLS / name)if(TOOLS / name).exists()else(TOOLS.parent / name)).read_bytes()
    for name in ("unit10_sheryl_adapter.py", "unit10_sheryl_music.py",
                 "unit9_sheraha_music_fixture.py")
}
sys.path.insert(0, str(TOOLS))
import unit10_sheryl_adapter as adapter
import unit10_sheryl_music as music


def sha(data):
    return hashlib.sha256(data).hexdigest()


OUTER, OUTER_LABELS = adapter.outer()
BRIDGE, BRIDGE_LABELS = adapter.bridge(OUTER_LABELS["private_return"])
NPC, NPC_LABELS = adapter.npc(BRIDGE_LABELS["native_return"], OUTER_LABELS["private_return"])
MUSIC, MUSIC_LABELS = music.wrapper()
CASE_OUTPUTS = []
REGISTER_NAMES = ("a", "x", "y", "p", "s", "dp", "db")
STATUS_SAMPLES = (0x00, 0x10, 0x20, 0x30, 0xCF, 0xDF, 0xEF, 0xFF)


class CPU:
    """Deliberately limited 65C816 instruction model; every unknown op fails."""
    def __init__(self, code, ram, *, p=0x20, dp=0x1200, db=0, e=0):
        if e != 0:
            raise ValueError("only native E=0 is modeled")
        self.code, self.ram, self.pc = code, ram, 0
        self.p, self.dp, self.db = p, dp, db
        self.a = 0xA56C
        self.x = 0x83 if p & 0x10 else 0x9B83
        self.y = 0x29 if p & 0x10 else 0x4D29
        self.s, self.destination = 0x1EDA, None
        self.writes, self.trace = [], []

    def fetch(self, n=1):
        if not 0 <= self.pc <= len(self.code) - n:
            raise RuntimeError("instruction outside emitted routine")
        value = int.from_bytes(self.code[self.pc:self.pc + n], "little")
        self.pc += n
        return value

    @staticmethod
    def offset(address):
        bank, low = address >> 16, address & 0xFFFF
        if bank in (0x7E, 0x7F):
            return address - 0x7E0000
        if (bank & 0x7F) < 0x40 and low < 0x2000:
            return low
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
        self.p = ((self.p & ~0x82) | (2 if value == 0 else 0)
                  | (0x80 if value & (1 << (8 * n - 1)) else 0))

    def compare(self, value, n):
        mask = (1 << (8 * n)) - 1
        actual = self.a & mask
        self.p = (self.p & ~1) | int(actual >= value)
        self.nz((actual - value) & mask, n)

    def set_a(self, value, n):
        self.a = ((self.a & 0xFF00) | (value & 255)) if n == 1 else value & 0xFFFF
        self.nz(value & ((1 << (8 * n)) - 1), n)

    def set_p(self, value):
        self.p = value & 255
        if self.p & 0x10:
            self.x &= 255
            self.y &= 255

    def registers(self):
        return {key: getattr(self, key) for key in REGISTER_NAMES}

    def run(self):
        for _ in range(512):
            start = self.pc
            op = self.fetch()
            self.trace.append((start, op))
            m, xw = (1 if self.p & 0x20 else 2), (1 if self.p & 0x10 else 2)
            if op == 0x08:
                self.push(self.p, 1)
            elif op == 0x28:
                self.set_p(self.pull(1))
            elif op == 0xC2:
                self.set_p(self.p & ~self.fetch())
            elif op == 0xE2:
                self.set_p(self.p | self.fetch())
            elif op in (0x48, 0xDA, 0x5A):
                self.push({0x48: self.a, 0xDA: self.x, 0x5A: self.y}[op], m if op == 0x48 else xw)
            elif op in (0x68, 0xFA, 0x7A):
                width = m if op == 0x68 else xw
                value = self.pull(width)
                if op == 0x68:
                    self.set_a(value, width)
                elif op == 0xFA:
                    self.x = value
                    self.nz(value, width)
                else:
                    self.y = value
                    self.nz(value, width)
            elif op in (0xAF, 0xBF):
                address = self.fetch(3) + (self.x if op == 0xBF else 0)
                self.set_a(self.read(address & 0xFFFFFF, m), m)
            elif op == 0xA3:
                # Stack-relative address is bank zero and does not use DP/DB.
                self.set_a(self.read((self.s + self.fetch()) & 0xFFFF, m), m)
            elif op == 0xAD:
                self.set_a(self.read((self.db << 16) | self.fetch(2), m), m)
            elif op == 0xA9:
                self.set_a(self.fetch(m), m)
            elif op == 0xC9:
                self.compare(self.fetch(m), m)
            elif op == 0x0F:
                self.set_a(self.a | self.read(self.fetch(3), m), m)
            elif op == 0x89:
                # Immediate BIT changes only Z, including in 8-bit mode.
                value = self.a & self.fetch(m)
                self.p = (self.p & ~2) | (0 if value else 2)
            elif op == 0xAA:
                self.x = self.a & ((1 << (8 * xw)) - 1)
                self.nz(self.x, xw)
            elif op in (0x0A, 0x4A, 0x3A):
                mask = (1 << (8 * m)) - 1
                value = self.a & mask
                if op == 0x0A:
                    self.p = (self.p & ~1) | int(bool(value & (1 << (8 * m - 1))))
                    value <<= 1
                elif op == 0x4A:
                    self.p = (self.p & ~1) | (value & 1)
                    value >>= 1
                else:
                    value -= 1
                self.set_a(value & mask, m)
            elif op in (0xF0, 0xD0, 0x90, 0xB0, 0x82):
                n = 2 if op == 0x82 else 1
                displacement = self.fetch(n)
                if displacement & (1 << (8 * n - 1)):
                    displacement -= 1 << (8 * n)
                take = (op == 0x82 or (op == 0xF0 and self.p & 2)
                        or (op == 0xD0 and not self.p & 2)
                        or (op == 0x90 and not self.p & 1)
                        or (op == 0xB0 and self.p & 1))
                if take:
                    self.pc += displacement
            elif op == 0x8F:
                self.write(self.fetch(3), self.a, m)
            elif op == 0x5C:
                self.destination = self.fetch(3)
                return
            else:
                raise RuntimeError(f"unsupported opcode {op:02X} at {start:04X}")
        raise RuntimeError("emitted routine did not terminate")


def base_ram():
    ram = bytearray(0x20000)
    # Preserve observable caller frames, including bytes above the test frame.
    ram[0x1EDB:0x2000] = bytes((i * 37 + 11) & 255 for i in range(0x125))
    return ram


def bridge_ram():
    ram = base_ram()
    ram[0x1EDB:0x1EDE] = bytes.fromhex("F8 B0 21")
    return ram


def npc_ram():
    ram = base_ram()
    # Before helper prologue: 1=JSR BEC8, 3=DP1200, 5=DB00,
    # 6=bridge JSL20:825E, 9=outer JSL21:B0F8. Values are independently fixed.
    ram[0x1EDB:0x1EE6] = bytes.fromhex("C8 BE 00 12 00 5E 82 20 F8 B0 21")
    ram[0x15F2] = 0x81
    return ram


def music_ram(pointer=0x165E):
    ram = base_ram()
    for offset, value in ((0x1FF00, 1), (0x1FF02, 0xC7),
                          (0x1FF03, 9), (0x1FF07, 1)):
        ram[offset] = value
    ram[0x15F0:0x15F2] = bytes.fromhex("09 0E")
    ram[0x126F:0x1272] = bytes.fromhex("A0 D3 1D")
    ram[0x1700:0x1704] = bytes.fromhex("01 02 0F 4F")
    ram[0x13F6] = 2
    ram[0x1658:0x165A] = pointer.to_bytes(2, "little")
    ram[pointer - 2:pointer] = bytes.fromhex("BC 80")
    return ram


class OpcodeTests(unittest.TestCase):
    def check_case(self, name, code, ram, destination, *, scratch,
                   accepted_music=False, native_npc=False, **registers):
        before = bytes(ram)
        cpu = CPU(code, ram, **registers)
        initial = cpu.registers()
        expected = initial.copy()
        if native_npc:
            # The displaced native LDA $15F2 / BIT #$01 must run on rejection.
            # Its A and N/Z effects are intentional; V and other P bits survive.
            value = before[0x15F2]
            expected["a"] = (initial["a"] & 0xFF00) | value
            expected["p"] = (initial["p"] & ~0x82) | (value & 0x80) | (2 if not value & 1 else 0)
        error = None
        try:
            cpu.run()
            self.assertEqual(cpu.destination, destination)
            self.assertEqual(cpu.registers(), expected)
            allowed = set(range(initial["s"] - scratch + 1, initial["s"] + 1))
            if accepted_music:
                allowed.add(0x1701)
            self.assertTrue(all(offset in allowed for offset, _ in cpu.writes), cpu.writes)
            changed = {i for i, (old, new) in enumerate(zip(before, ram)) if old != new}
            self.assertTrue(changed <= allowed, sorted(changed - allowed))
            self.assertEqual(ram[initial["s"] + 1:0x2000], before[initial["s"] + 1:0x2000])
            self.assertEqual(ram[0x1658:0x16B7], before[0x1658:0x16B7])
            self.assertEqual(ram[0x1701], 0x30 if accepted_music else before[0x1701])
            self.assertEqual(sum(offset == 0x1701 for offset, _ in cpu.writes), int(accepted_music))
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            CASE_OUTPUTS.append({
                "case": name, "input_registers": initial, "expected_registers": expected,
                "output_registers": cpu.registers(), "expected_destination": f"{destination:06X}",
                "output_destination": None if cpu.destination is None else f"{cpu.destination:06X}",
                "input_ram_sha256": sha(before), "output_ram_sha256": sha(ram),
                "input_caller_frame": before[initial["s"] + 1:initial["s"] + 16].hex(),
                "output_caller_frame": ram[initial["s"] + 1:initial["s"] + 16].hex(),
                "writes": [[f"{offset:05X}", f"{value:02X}"] for offset, value in cpu.writes],
                "trace": [[f"{pc:04X}", f"{op:02X}"] for pc, op in cpu.trace],
                "accepted_music": accepted_music, "native_npc_replay": native_npc,
                "error": error,
            })

    def test_emitted_frame_labels_are_expected_fixed_values(self):
        self.assertEqual(OUTER_LABELS["private_return"], 0xB0F9)
        self.assertEqual(BRIDGE_LABELS["native_return"], 0x825F)
        self.assertEqual(BRIDGE[BRIDGE_LABELS["native_call"] - 0x8200:BRIDGE_LABELS["native_return"] - 0x8200], bytes.fromhex("22 05 80 01"))
        self.assertEqual(OUTER[OUTER_LABELS["private_call"] - 0xB000:OUTER_LABELS["private_return"] - 0xB000], bytes.fromhex("22 00 82 20"))

    def test_bridge_caller_mismatch_restores_full_native_abi(self):
        for p in STATUS_SAMPLES:
            for dp, db in ((0x1200, 0), (0x3400, 0xA5)):
                ram = bridge_ram()
                ram[0x1EDB] ^= 1
                with self.subTest(p=p, dp=dp, db=db):
                    self.check_case(f"bridge_wrong_caller_p{p:02X}_dp{dp:04X}_db{db:02X}", BRIDGE, ram, 0x018005, scratch=5, p=p, dp=dp, db=db)

    def test_bridge_each_guard_rejects_without_pending_writes(self):
        for label, offset, value in (("return_low", 0x1EDB, 0xF9),
                                    ("return_high", 0x1EDC, 0xB1),
                                    ("return_bank", 0x1EDD, 0x20),
                                    ("scope", 0x1FF10, 0x5A),
                                    ("phase", 0x1FF11, 4),
                                    ("depth", 0x129B, 1)):
            ram = bridge_ram()
            ram[offset] = value
            with self.subTest(guard=label):
                self.check_case(f"bridge_reject_{label}", BRIDGE, ram, 0x018005, scratch=5, p=0xEF)
        # Scope and depth rejection occur after the routine has entered M=8.
        for p in (0x00, 0x10, 0x20, 0x30):
            ram = bridge_ram()
            ram[0x129B] = 1
            self.check_case(f"bridge_late_reject_p{p:02X}", BRIDGE, ram, 0x018005, scratch=5, p=p)

    def test_npc_fixed_frame_preserves_full_a_b_and_abi(self):
        for p in (0x20, 0x2F, 0xE0, 0xEF):
            self.check_case(f"npc_keep_p{p:02X}", NPC, npc_ram(), 0x01C15E, scratch=3, p=p)

    def test_npc_each_frame_byte_mismatch_runs_original_instructions(self):
        for index in range(11):
            for flag_byte in (0x00, 0x01, 0x80, 0x81):
                ram = npc_ram()
                ram[0x1EDB + index] ^= 1
                ram[0x15F2] = flag_byte
                with self.subTest(frame_offset=index + 1, flag_byte=flag_byte):
                    self.check_case(f"npc_frame_byte{index + 1}_flag{flag_byte:02X}", NPC, ram, 0x01C13E, scratch=3, p=0xEF, native_npc=True)

    def test_npc_matching_frame_elsewhere_does_not_keep_actor(self):
        ram = npc_ram()
        frame = ram[0x1EDB:0x1EE6]
        ram[0x1EDB:0x1EE6] = bytes(11)
        ram[0x1EF0:0x1EFB] = frame
        self.check_case("npc_decoy_frame_ignored", NPC, ram, 0x01C13E, scratch=3, native_npc=True)

    def test_music_accepted_full_native_status_width_abi(self):
        for p in STATUS_SAMPLES:
            for dp, db in ((0x1200, 0), (0x3400, 0xA5)):
                self.check_case(f"music_accept_p{p:02X}_dp{dp:04X}_db{db:02X}", MUSIC, music_ram(), 0x048004, scratch=7, accepted_music=True, p=p, dp=dp, db=db)

    def test_music_each_pending_guard_byte_rejects(self):
        offsets = (0x1FF00, 0x1FF02, 0x1FF03, 0x1FF07, 0x1FF10, 0x1FF11,
                   0x15F0, 0x15F1, 0x126F, 0x1270, 0x1271,
                   0x1700, 0x1701, 0x1702, 0x13F6, 0x165C, 0x165D)
        for offset in offsets:
            ram = music_ram()
            ram[offset] ^= 1
            with self.subTest(offset=f"{offset:05X}"):
                self.check_case(f"music_guard_{offset:05X}", MUSIC, ram, 0x048004, scratch=7, p=0xEF)

    def test_music_normal_and_late_rejections_preserve_full_abi(self):
        for p in STATUS_SAMPLES:
            self.check_case(f"music_ordinary_native_p{p:02X}", MUSIC, base_ram(), 0x048004, scratch=7, p=p, dp=0x3400, db=0xA5)
        for p in (0x00, 0x10, 0x20, 0x30):
            ram = music_ram()
            ram[0x165C] ^= 1
            self.check_case(f"music_late_reject_p{p:02X}", MUSIC, ram, 0x048004, scratch=7, p=p, dp=0x3400, db=0xA5)

    def test_music_vm_stack_boundary_and_alignment(self):
        for pointer in (0x165C, 0x165E, 0x16B2):
            self.check_case(f"music_stack_accept_{pointer:04X}", MUSIC, music_ram(pointer), 0x048004, scratch=7, accepted_music=True)
        for pointer in (0, 0x165A, 0x165B, 0x165D, 0x16B1, 0x16B3, 0x16B4, 0xFFFF):
            ram = music_ram()
            ram[0x1658:0x165A] = pointer.to_bytes(2, "little")
            self.check_case(f"music_stack_reject_{pointer:04X}", MUSIC, ram, 0x048004, scratch=7)

    def test_music_stale_and_prior_music_calls_stay_native(self):
        cases = {
            "unit9_owned_context": {0x1FF10: 0x5A, 0x1FF11: 4},
            "completed_context": {0x1FF11: 5},
            "pending_consumed": {0x1FF02: 0},
            "already_custom_song": {0x1701: 0x30},
            "earlier_same_vm_call": {0x1701: 0x8C, 0x165C: 0x85},
            "native_escape_id7d": {0x15F0: 0x7D},
        }
        for name, changes in cases.items():
            ram = music_ram()
            for offset, value in changes.items():
                ram[offset] = value
            self.check_case(f"music_reject_{name}", MUSIC, ram, 0x048004, scratch=7)
        # Later startup stamps and old Unit9 row fields do not gate this hook.
        ram = music_ram()
        for offset in (0x1FF01, 0x1FF04, 0x1FF05, 0x1FF06, 0x1FF41, 0x129B):
            ram[offset] = 0xA5
        ram[0x129C:0x12A1] = bytes.fromhex("DE AD BE EF 55")
        self.check_case("music_unrelated_owner_and_startup_fields_ignored", MUSIC, ram, 0x048004, scratch=7, accepted_music=True)

    def test_model_fails_closed_on_unimplemented_opcodes(self):
        # JSL deliberately stays unsupported: no invented native-callee model.
        with self.assertRaisesRegex(RuntimeError, "unsupported opcode 22"):
            CPU(bytes.fromhex("22 00 87 20"), base_ram()).run()
        with self.assertRaisesRegex(ValueError, "native E=0"):
            CPU(b"", base_ram(), e=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-root", type=Path, default=HERE / "runs")
    args, remaining = parser.parse_known_args()
    report_root = args.report_root.resolve()
    if not report_root.is_relative_to(HERE):
        parser.error("report-root must remain under opcode-tests")
    run_dir = report_root / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    run_dir.mkdir(parents=True, exist_ok=False)
    for name, content in SOURCE_INPUTS.items():
        (run_dir / (name + ".input.txt")).write_bytes(content)
    (run_dir / "test_unit10_sheryl_opcodes.py.input.txt").write_bytes(Path(__file__).read_bytes())
    inputs = {
        "source_sha256": {name: sha(content) for name, content in SOURCE_INPUTS.items()},
        "test_source_sha256": sha(Path(__file__).read_bytes()),
        "routines": {
            name: {"hex": code.hex(), "sha256": sha(code), "bytes": len(code), "labels": labels}
            for name, code, labels in (("outer_frame_labels_only", OUTER, OUTER_LABELS),
                                      ("bridge", BRIDGE, BRIDGE_LABELS),
                                      ("npc", NPC, NPC_LABELS), ("music", MUSIC, MUSIC_LABELS))
        },
        "independent_expected_stacked_returns": {"bridge_jsl": "20825E", "outer_jsl": "21B0F8"},
        "status_width_samples": list(STATUS_SAMPLES),
        "cpu_model_origin": "/workspace/shared/rs1-sheraha-music/tests/test_unit9_sheraha_music_fixture.py",
        "boundary": "Native E=0 opcode semantics only. No ROM read, build, emulator, accepted bridge callee, live route, audible output, or release proof.",
    }
    (run_dir / "inputs.json").write_text(json.dumps(inputs, indent=2) + "\n")
    stream = io.StringIO()
    program = unittest.main(argv=[sys.argv[0], *remaining], testRunner=unittest.TextTestRunner(stream=stream, verbosity=2), exit=False)
    result = program.result
    log = stream.getvalue()
    (run_dir / "unittest.log").write_text(log)
    (run_dir / "case-outputs.json").write_text(json.dumps(CASE_OUTPUTS, indent=2) + "\n")
    sources_unchanged = all(((TOOLS / name)if(TOOLS / name).exists()else(TOOLS.parent / name)).read_bytes() == value for name, value in SOURCE_INPUTS.items())
    summary = {
        "status": "passed" if result.wasSuccessful() and sources_unchanged else "failed",
        "test_methods": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
        "opcode_cases": len(CASE_OUTPUTS),
        "case_families": dict(Counter(case["case"].split("_", 1)[0] for case in CASE_OUTPUTS)),
        "music_accepted": sum(case["accepted_music"] for case in CASE_OUTPUTS),
        "npc_native_replay": sum(case["native_npc_replay"] for case in CASE_OUTPUTS),
        "source_files_unchanged": sources_unchanged,
        "source_sha256": inputs["source_sha256"], "test_source_sha256": inputs["test_source_sha256"],
        "boundary": inputs["boundary"], "report_directory": str(run_dir),
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(log, end="")
    print(json.dumps(summary, indent=2))
    return 0 if summary["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
