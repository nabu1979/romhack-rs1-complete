#!/usr/bin/env python3
"""Bounded Unit9 Sheraha start-call -> accepted Song30 routing fixture.

Private, unheadered ROMs only; no emulator, upload, or network is invoked.
This does not establish natural routing, audibility, or Unit10 adoption.
Run the independent opcode-model tests in ../tests before live replay.

  python tools/unit9_sheraha_music_fixture.py --target PREDECESSOR.sfc \
      --sfc original.sfc --work PRIVATE_OUTPUT
  # Add --verify-only to check saved output and manifest without writing.

Only the pending, provenance-guarded native start call changes song02 to30.
All rejection paths tail-call original 04:8004 with caller ABI intact.
No RAM allocation, driver/sample/sequence edits, or escape-ID change.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

SCHEMA = "rs1-unit9-sheraha-song30-routing-v1"
PREDECESSOR_SHA = "8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77"
ORIGINAL_SHA = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
HOOK_CPU, HOOK_FILE = 0x1DD39C, 0x0ED39C
# Native VM call setup leaves the target address high byte in hidden A/B.
# Keep address8004 identical to the original destination; changing the bank alone
# preserves that caller-visible value before the wrapper starts saving registers.
WRAPPER_CPU, WRAPPER_FILE, CAPACITY = 0x248004, 0x120004, 0x200
CHECKSUM = 0x7FDC
SONG30_START, SONG30_END = 0x118000, 0x118DEE
ANCHORS = {
    "pending_owner_20_8200": (0x100200, 0x100291, "85fe4f0b7d7c897ed4c0386c9dd8f3328f217946eec9b5185c274d42b6fe57c4"),
    "owner_dispatch_20_8400": (0x100400, 0x1004C1, "264db338096a8b62b5b01585a8feb8341ebdedb0840f0ca6a880b096fca393c6"),
    "vm_callstack": (0x5F7C, 0x5FC3, "2121f9490401087e7161c8c738892d250b6c2e5fc207628078c8a81168c0f10b"),
    "native_call_stub": (0x5FD0, 0x6000, "06122884c6267faf8ace17c9a59373fd47e22ac854e3505df3eff90c45c18c9a"),
}


class GuardError(ValueError):
    def __init__(self, code: str, detail: str):
        self.code = code
        super().__init__(f"{code}: {detail}")


def require(condition: bool, code: str, detail: str) -> None:
    if not condition:
        raise GuardError(code, detail)


def sha(data: bytes | bytearray) -> str:
    return hashlib.sha256(data).hexdigest()


def lorom_file(cpu: int) -> int:
    require(0 <= cpu <= 0xFFFFFF and cpu & 0x8000 != 0 and cpu >> 16 not in (0x7E, 0x7F),
            "lorom_address", f"{cpu:06X}")
    return ((cpu >> 16) & 0x7F) * 0x8000 + (cpu & 0x7FFF)


class Code:
    """Tiny label assembler; long rejection branches cannot silently overflow."""
    def __init__(self):
        self.data = bytearray()
        self.labels: dict[str, int] = {}
        self.fixups: list[tuple[int, str]] = []

    def emit(self, encoded: str):
        self.data.extend(bytes.fromhex(encoded))

    def reject_unless(self, success_opcode: int):
        self.data.extend((success_opcode, 3, 0x82, 0, 0))  # condition +3; BRL native
        self.fixups.append((len(self.data) - 2, "native"))

    def check(self, name: str, address: int, expected: int, width: int = 1, indexed: bool = False):
        self.labels["guard_" + name] = len(self.data)
        self.data.extend((0xBF if indexed else 0xAF,))
        self.data.extend(address.to_bytes(3, "little"))
        self.data.append(0xC9)
        self.data.extend(expected.to_bytes(width, "little"))
        self.reject_unless(0xF0)  # BEQ

    def finish(self) -> bytes:
        for pos, label in self.fixups:
            displacement = self.labels[label] - pos - 2
            require(-32768 <= displacement <= 32767, "branch_range", label)
            self.data[pos:pos + 2] = displacement.to_bytes(2, "little", signed=True)
        return bytes(self.data)


def wrapper() -> tuple[bytes, dict[str, int]]:
    q = Code()
    # Native E=0 ABI. Save full A (including B when M=1), X, Y and original P.
    # DP and DB are never modified; every RAM operand uses explicit long addressing.
    q.emit("08 C230 48 DA 5A E220")
    for name, address, value in (
        ("active", 0x7FFF00, 1), ("pending", 0x7FFF02, 0xC7),
        ("event", 0x7FFF03, 9), ("armed", 0x7FFF07, 1),
        ("scope", 0x7FFF10, 0x5A), ("accepted", 0x7FFF11, 4),
        ("battle_marker", 0x7FFF41, 0x5A),
    ):
        q.check(name, address, value)
    # $129B is depth, FF01 the owner's row offset. Reject 8-bit shift wrap.
    q.labels["guard_owner_depth"] = len(q.data)
    q.emit("AF9B127E C920"); q.reject_unless(0x90)  # BCC: depth <32
    q.emit("0A 0A 0A CF01FF7F"); q.reject_unless(0xF0)
    q.emit("C220 29FF00 AA E220")
    q.check("owner_bank", 0x7E129E, 0x22, indexed=True)
    q.emit("C220")
    q.check("owner_cursor", 0x7E129C, 0x8001, 2, indexed=True)
    q.check("owner_end", 0x7E129F, 0x8002, 2, indexed=True)
    q.check("command", 0x7E15F0, 0x0E09, 2)
    # Interpreter DP is1200; actual cursor is126F..1271, not bank-zero006F.
    q.check("vm_cursor", 0x7E126F, 0xD3A0, 2)
    q.emit("E220")
    q.check("vm_bank", 0x7E1271, 0x1D)
    q.check("command_kind", 0x7E1700, 1)
    q.check("requested_song", 0x7E1701, 2)
    q.check("command_parameter", 0x7E1702, 0x0F)
    q.check("native_battle_song", 0x7E13F6, 2)
    q.emit("C220")
    #1658 points above a word return stack beginning165A.16B2 begins native stub.
    q.labels["guard_vm_stack_pointer"] = len(q.data)
    q.emit("AF58167E C95C16"); q.reject_unless(0xB0)  # BCS >=165C
    q.emit("C9B316"); q.reject_unless(0x90)  # BCC <=16B2
    q.emit("4A"); q.reject_unless(0x90)  # BCC: original pointer even
    q.emit("0A 3A 3A AA")
    q.check("vm_return", 0x7E0000, 0x80BC, 2, indexed=True)
    q.labels["rewrite_song"] = len(q.data)
    q.emit("E220 A930 8F01177E")
    q.labels["native"] = len(q.data)
    q.emit("C230 7A FA 68 28 5C048004")
    return q.finish(), q.labels


def occupied_expansion_pages(rom: bytes) -> list[str]:
    return [f"{off:06X}" for off in range(0x100000, len(rom), 256)
            if rom[off:off + 256] != b"\xff" * 256]


def validate_inputs(predecessor: bytes, original: bytes) -> None:
    for name, data, size, digest in (("predecessor", predecessor, 0x200000, PREDECESSOR_SHA),
                                     ("original", original, 0x100000, ORIGINAL_SHA)):
        require(len(data) == size, "identity_size", name)
        require(sha(data) == digest, "identity_sha256", name)
    require(lorom_file(HOOK_CPU) == HOOK_FILE and lorom_file(WRAPPER_CPU) == WRAPPER_FILE,
            "mapping", "hook/wrapper LoROM addresses")
    require(WRAPPER_CPU & 0xFFFF == 0x8004, "vm_call_abi", "preserve native stub's hidden A/B high byte")
    require(predecessor[HOOK_FILE:HOOK_FILE + 4] == original[HOOK_FILE:HOOK_FILE + 4] == bytes.fromhex("03048004"),
            "hook_anchor", "expected VM opcode03 followed by native04:8004")
    for name, (lo, hi, digest) in ANCHORS.items():
        require(sha(predecessor[lo:hi]) == digest, "anchor_sha256", name)
    code, _ = wrapper()
    require(len(code) <= CAPACITY and (WRAPPER_FILE & 0x7FFF) + len(code) <= 0x8000,
            "wrapper_capacity", "bounded free pocket")
    require(predecessor[WRAPPER_FILE:WRAPPER_FILE + CAPACITY] == b"\xff" * CAPACITY,
            "placement_occupied", "complete reserved pocket must be erased")


def refresh_checksum(rom: bytearray) -> None:
    rom[CHECKSUM:CHECKSUM + 4] = bytes.fromhex("FFFF0000")
    checksum = sum(rom) & 0xFFFF
    rom[CHECKSUM:CHECKSUM + 4] = struct.pack("<HH", checksum ^ 0xFFFF, checksum)


def verify_fixture(predecessor: bytes, original: bytes, result: bytes) -> dict:
    validate_inputs(predecessor, original)
    require(len(result) == len(predecessor), "output_size", "ROM size changed")
    code, labels = wrapper()
    edits = [(CHECKSUM, CHECKSUM + 4), (HOOK_FILE + 1, HOOK_FILE + 4),
             (WRAPPER_FILE, WRAPPER_FILE + len(code))]
    changes = [i for i, (a, b) in enumerate(zip(predecessor, result)) if a != b]
    require(all(any(lo <= i < hi for lo, hi in edits) for i in changes),
            "diff_whitelist", "change outside checksum/call target/wrapper")
    require(result[HOOK_FILE:HOOK_FILE + 4] == b"\x03" + WRAPPER_CPU.to_bytes(3, "little"),
            "hook_target", "VM opcode03 must target the wrapper")
    require(result[WRAPPER_FILE:WRAPPER_FILE + len(code)] == code, "wrapper_bytes", "generated code differs")
    require(result[0x20000:0x4A875] == predecessor[0x20000:0x4A875],
            "music_preservation", "driver, existing music, Song30 mapping or samples changed")
    require(result[SONG30_START:SONG30_END] == predecessor[SONG30_START:SONG30_END],
            "sequence_preservation", "accepted four-voice Song30 changed")
    complement, checksum = struct.unpack_from("<HH", result, CHECKSUM)
    require(complement ^ checksum == 0xFFFF and (sum(result) & 0xFFFF) == checksum,
            "checksum", "invalid whole-ROM checksum/complement")
    return {"schema": SCHEMA, "predecessor_sha256": sha(predecessor), "original_sha256": sha(original),
            "output_sha256": sha(result), "wrapper_sha256": sha(code), "wrapper_bytes": len(code),
            "wrapper_cpu": f"{WRAPPER_CPU:06X}", "wrapper_file": WRAPPER_FILE,
            "hook_cpu": f"{HOOK_CPU:06X}", "hook_file": HOOK_FILE,
            "labels_cpu": {name: f"{WRAPPER_CPU + offset:06X}" for name, offset in labels.items()},
            "whitelist": [{"start": lo, "end_exclusive": hi} for lo, hi in edits],
            "changed_bytes": len(changes), "changed_original_offsets": [f"{i:06X}" for i in changes if i < 0x100000],
            "predecessor_occupied_expansion_pages_256b": occupied_expansion_pages(predecessor),
            "new_ram_bytes": 0, "accepted_song30_unchanged": True, "sound_region_unchanged": True,
            "native_escape_and_all_other_predecessor_code_unchanged": True,
            "abi": "Native E=0; A including B, X, Y, P, S, DP, DB preserved before tail JML04:8004; VM stack read-only",
            "boundary": "Static fixture only; live provenance/playback/result routing require separate replay. Unit9 bounded integration, not Unit10."}


def build(predecessor: bytes, original: bytes) -> tuple[bytes, dict]:
    validate_inputs(predecessor, original)
    code, _ = wrapper()
    result = bytearray(predecessor)
    result[HOOK_FILE + 1:HOOK_FILE + 4] = WRAPPER_CPU.to_bytes(3, "little")
    result[WRAPPER_FILE:WRAPPER_FILE + len(code)] = code
    refresh_checksum(result)
    final = bytes(result)
    return final, verify_fixture(predecessor, original, final)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--sfc", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    try:
        predecessor, original = args.target.read_bytes(), args.sfc.read_bytes()
        output, metadata = build(predecessor, original)
        rom_path, report_path = args.work / "target.sfc", args.work / "fixture.json"
        require(not {rom_path.resolve(), report_path.resolve()} & {args.target.resolve(), args.sfc.resolve()},
                "output_overwrites_input", "choose a separate output directory")
        if args.verify_only:
            require(rom_path.read_bytes() == output, "saved_output", "output is not reproducible")
            require(json.loads(report_path.read_text()) == metadata, "saved_manifest", "metadata differs")
        else:
            args.work.mkdir(parents=True, exist_ok=True)
            rom_path.write_bytes(output)
            report_path.write_text(json.dumps(metadata, indent=2) + "\n")
        print(json.dumps({"status": "verified" if args.verify_only else "built", "output_sha256": sha(output),
                          "wrapper_bytes": metadata["wrapper_bytes"], "changed_bytes": metadata["changed_bytes"]}))
        return 0
    except (GuardError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
