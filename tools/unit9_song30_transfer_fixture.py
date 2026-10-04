#!/usr/bin/env python3
"""Build/check the bounded, data-only Unit9 Song0x30 native-transfer fixture.

Private input/output ROMs and SPC files must never be committed or published.
No emulator is invoked. This establishes static fixture properties only, not
native transfer, playback, natural event routing, or Unit10 production adoption.

Example (paths are supplied by the caller):
  python tools/unit9_song30_transfer_fixture.py --target PREDECESSOR/target.sfc \
      --sfc PRIVATE/original.sfc --spc MUSIC/song30-accepted-4voice.spc --work WORK
Repeat with --verify-only to check saved outputs/evidence without writing files.
Only the Python standard library is required. All offsets are unheadered ROM
file offsets. This fixed 2 MiB fixture uses the standard whole-ROM byte-sum
checksum; no size mirroring or copier-header handling is applicable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
from typing import Callable

SCHEMA = "rs1-unit9-song30-data-only-fixture-v1"
IDENTITIES = {
    "predecessor.sfc": (0x200000, "2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7"),
    "original.sfc": (0x100000, "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"),
    "song30-accepted-4voice.spc": (66048, "be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff"),
}
SEQUENCE_SHA = "ca6dc9015cdeb2b1a45e3d0a1aa275e0d59c3da68d17ef44bea167d128bc25fe"
MUSIC_SHA = "0c21af4e473812c1567b31fa947ce67e64bbcb3d19b86cfeacfe5b59835252a4"
SEQUENCE_SIZE = 3564
SPC_SEQUENCE_START = 0x2000
SPC_SEQUENCE_END = 0x2DEC
PLACEMENT = 0x118000
STORED_POINTER = 0x210000
CPU_POINTER = 0x238000
POINTER_SLOT = 0x24890
ASSIGNMENT_SLOT = 0x24F80
CHECKSUM_SLOT = 0x7FDC
MUSIC_START, MUSIC_END = 0x20000, 0x4A875
WHITELIST = (
    ("checksum_complement", CHECKSUM_SLOT, CHECKSUM_SLOT + 4),
    ("song30_pointer", POINTER_SLOT, POINTER_SLOT + 3),
    ("song30_sample_ids", ASSIGNMENT_SLOT, ASSIGNMENT_SLOT + 4),
    ("length_and_accepted_sequence", PLACEMENT, PLACEMENT + 2 + SEQUENCE_SIZE),
)
ANCHORS = {
    "bootstrap_entry": (0x20000, "2008806b"),
    "service_entry": (0x20004, "2039816b"),
    "sequence_destination": (0x201D4, "a200208e4221"),
    "pointer_converter": (0x205B5, "08daa20000c220b521c90005902cc98005b0056980008022c90006b0056900018018c98006b005698001800ec90007b0056900028004186980029511e220b5209510e8e8e8e00f0090bbfa2860"),
}


class GuardError(ValueError):
    """A deterministic, fail-closed input, placement, or preservation rejection."""

    def __init__(self, code: str, detail: str):
        self.code = code
        super().__init__(f"{code}: {detail}")


def require(condition: bool, code: str, detail: str) -> None:
    if not condition:
        raise GuardError(code, detail)


def sha(data: bytes | bytearray) -> str:
    return hashlib.sha256(data).hexdigest()


def identity(name: str, data: bytes) -> None:
    size, digest = IDENTITIES[name]
    require(len(data) == size, "identity_size", name)
    require(sha(data) == digest, "identity_sha256", name)


def validate_sequence(sequence: bytes) -> None:
    require(len(sequence) == SEQUENCE_SIZE, "sequence_size", "accepted payload must be 3564 bytes")
    require(SPC_SEQUENCE_START + len(sequence) == SPC_SEQUENCE_END < 0x3000,
            "sequence_spc_placement", "accepted sequence must end before fixed samples")
    require(len(sequence) % 2 == 0, "sequence_packet_size", "native sequence packets are two bytes")
    require(sha(sequence) == SEQUENCE_SHA, "sequence_sha256", "accepted notes and controls must not change")


def convert_pointer(stored: int) -> int:
    """Literal 04:85B5 converter arithmetic, rejecting wrap rather than hiding it."""
    require(isinstance(stored, int) and 0 <= stored <= 0xFFFFFF,
            "pointer_range", "stored pointer must fit an unsigned 24-bit value")
    upper = stored >> 8
    delta = (0 if upper < 0x0500 else 0x0080 if upper < 0x0580 else
             0x0100 if upper < 0x0600 else 0x0180 if upper < 0x0680 else
             0x0200 if upper < 0x0700 else 0x0280)
    require(upper + delta <= 0xFFFF, "pointer_overflow", "native converter would wrap")
    return ((upper + delta) << 8) | (stored & 0xFF)


def lorom_file(cpu: int) -> int:
    require((cpu & 0xFFFF) >= 0x8000, "pointer_unmapped", "source is outside a LoROM upper half-bank")
    require((cpu >> 16) not in (0x7E, 0x7F), "pointer_wram", "source cannot be WRAM")
    return (((cpu >> 16) & 0x7F) * 0x8000) + (cpu & 0x7FFF)


def validate_placement(target: bytes, sequence: bytes, placement: int, pointer: int) -> None:
    require(isinstance(placement, int) and 0 <= placement and placement + 2 + len(sequence) <= len(target),
            "placement_range", "wrapper and payload must fit the 2 MiB ROM")
    require(placement >= 0x100000, "placement_original_region", "payload must use expansion ROM")
    require((placement & 0x7FFF) + 2 + len(sequence) <= 0x8000,
            "placement_bank_crossing", "bounded fixture is confined to one LoROM bank")
    cpu = convert_pointer(pointer)
    mapped = lorom_file(cpu)
    require(mapped + 2 + len(sequence) <= len(target), "pointer_rom_range", "native source exceeds ROM")
    require(mapped == placement, "pointer_placement_mismatch", "native-converted source differs from placement")
    require(placement == PLACEMENT and pointer == STORED_POINTER and cpu == CPU_POINTER,
            "placement_not_approved", "only the bounded approved temporary placement is allowed")
    require(target[placement:placement + 2 + len(sequence)] == b"\xff" * (2 + len(sequence)),
            "placement_occupied", "wrapper/payload destination is not erased FF space")


def validate_free_slot(target: bytes) -> None:
    require(target[POINTER_SLOT:POINTER_SLOT + 3] == bytes(3),
            "pointer_slot_occupied", "song0x30 pointer slot must be empty")
    require(target[ASSIGNMENT_SLOT:ASSIGNMENT_SLOT + 32] == bytes(32),
            "assignment_slot_occupied", "all sixteen song0x30 sample IDs must be empty")


def static_sources(original: bytes, target: bytes, spc: bytes) -> dict:
    """Check original loader/data/metadata separately from whole-input identities."""
    ram = spc[0x100:0x10100]
    sequence = ram[SPC_SEQUENCE_START:SPC_SEQUENCE_END]
    validate_sequence(sequence)
    require(original[MUSIC_START:MUSIC_END] == target[MUSIC_START:MUSIC_END],
            "original_music_changed", "complete original sound code/data must match")
    require(sha(original[MUSIC_START:MUSIC_END]) == MUSIC_SHA,
            "original_music_sha256", "original sound interval identity")
    for name, (offset, encoded) in ANCHORS.items():
        data = bytes.fromhex(encoded)
        require(original[offset:offset + len(data)] == data, "loader_anchor", name)
    bootstrap = []
    offset = 0x20602
    while True:
        length, destination = struct.unpack_from("<HH", original, offset)
        header = offset
        offset += 4
        if length == 0:
            require(destination == 0x800, "bootstrap_entry", "bootstrap terminator must start original driver")
            break
        require(destination + length <= 65536 and offset + length <= len(original),
                "bootstrap_bounds", "bootstrap block must fit ROM and SPC RAM")
        block = original[offset:offset + length]
        require(block == ram[destination:destination + length], "bootstrap_payload", f"block {header:06X}")
        bootstrap.append({"file_offset": header, "spc_destination": destination, "bytes": length, "sha256": sha(block)})
        offset += length
    songs = []
    for song in range(64):
        pointer = int.from_bytes(original[0x24800 + 3 * song:0x24803 + 3 * song], "little")
        row = original[0x24980 + 32 * song:0x249A0 + 32 * song]
        require(bool(pointer) == (song <= 0x2C), "existing_song_set", f"song {song:02X}")
        if pointer:
            address = lorom_file(convert_pointer(pointer))
            length = int.from_bytes(original[address:address + 2], "little")
            require(address >= MUSIC_START and address + 2 + length <= MUSIC_END,
                    "existing_song_bounds", f"song {song:02X}")
            songs.append({"id": song, "file_offset": address, "bytes": length,
                          "payload_sha256": sha(original[address + 2:address + 2 + length]),
                          "assignment_sha256": sha(row)})
        else:
            require(row == bytes(32), "unused_assignment", f"song {song:02X}")
    samples = []
    for slot, (ident, start, end) in enumerate(((1, 0x4800, 0x587D), (8, 0x587D, 0x659A))):
        ix = ident - 1
        pointer = int.from_bytes(original[0x248C0 + 3 * ix:0x248C3 + 3 * ix], "little")
        address = lorom_file(convert_pointer(pointer))
        length = int.from_bytes(original[address:address + 2], "little")
        payload = original[address + 2:address + 2 + length]
        require(length == end - start and length % 3 == 0 and payload == ram[start:end],
                "active_sample", f"sample {ident}")
        loop = start + int.from_bytes(original[0x25180 + 2 * ix:0x25182 + 2 * ix], "little")
        require(ram[0x1F80 + 4 * slot:0x1F84 + 4 * slot] == struct.pack("<HH", start, loop),
                "sample_directory", f"sample {ident}")
        require(ram[0x1E60 + slot] == original[0x25200 + ix], "sample_tuning", f"sample {ident}")
        require(ram[0x1EC0 + 2 * slot:0x1EC2 + 2 * slot] == original[0x25240 + 2 * ix:0x25242 + 2 * ix],
                "sample_adsr", f"sample {ident}")
        samples.append({"id": ident, "program": 0x20 + slot, "file_offset": address,
                        "bytes": length, "sha256": sha(payload), "accepted_start": start,
                        "accepted_loop": loop, "loop_relative": loop - start})
    require(target.find(sequence) == -1, "duplicate_sequence", "predecessor already contains accepted payload")
    return {"original_sound_start": MUSIC_START, "original_sound_end_exclusive": MUSIC_END,
            "original_sound_sha256": MUSIC_SHA, "bootstrap": bootstrap, "original_songs": songs,
            "active_samples": samples}


def validate_inputs(target: bytes, original: bytes, spc: bytes) -> tuple[bytes, dict]:
    for name, data in (("predecessor.sfc", target), ("original.sfc", original),
                       ("song30-accepted-4voice.spc", spc)):
        identity(name, data)
    sequence = spc[0x100 + SPC_SEQUENCE_START:0x100 + SPC_SEQUENCE_END]
    validate_sequence(sequence)
    source_checks = static_sources(original, target, spc)
    validate_free_slot(target)
    validate_placement(target, sequence, PLACEMENT, STORED_POINTER)
    return sequence, source_checks


def refresh_checksum(rom: bytearray) -> None:
    # These four bytes always sum to 510 for any complementary 16-bit pair.
    rom[CHECKSUM_SLOT:CHECKSUM_SLOT + 4] = bytes.fromhex("ffff0000")
    checksum = sum(rom) & 0xFFFF
    rom[CHECKSUM_SLOT:CHECKSUM_SLOT + 4] = struct.pack("<HH", checksum ^ 0xFFFF, checksum)


def make_fixture(target: bytes, original: bytes, spc: bytes) -> bytes:
    sequence, _ = validate_inputs(target, original, spc)
    result = bytearray(target)
    result[PLACEMENT:PLACEMENT + 2 + len(sequence)] = struct.pack("<H", len(sequence)) + sequence
    result[POINTER_SLOT:POINTER_SLOT + 3] = STORED_POINTER.to_bytes(3, "little")
    result[ASSIGNMENT_SLOT:ASSIGNMENT_SLOT + 4] = struct.pack("<HH", 1, 8)
    refresh_checksum(result)
    verify_fixture(target, original, spc, bytes(result))
    return bytes(result)


def changed_ranges(before: bytes, after: bytes) -> list[dict]:
    require(len(before) == len(after), "output_size", "output size changed")
    runs = []
    start = None
    for offset, (old, new) in enumerate(zip(before, after)):
        if old != new and start is None:
            start = offset
        if old == new and start is not None:
            runs.append((start, offset))
            start = None
    if start is not None:
        runs.append((start, len(before)))
    return [{"start": a, "end_exclusive": b, "bytes": b - a,
             "before_hex": before[a:b].hex(), "after_hex": after[a:b].hex()} for a, b in runs]


def verify_fixture(target: bytes, original: bytes, spc: bytes, output: bytes) -> dict:
    sequence, source_checks = validate_inputs(target, original, spc)
    require(len(output) == len(target), "output_size", "2 MiB must be retained")
    require(output[POINTER_SLOT:POINTER_SLOT + 3] == bytes.fromhex("000021"), "output_pointer", "pointer must be stored210000")
    require(output[ASSIGNMENT_SLOT:ASSIGNMENT_SLOT + 32] == bytes.fromhex("01000800") + bytes(28),
            "output_assignment", "only samples1/8 may be assigned")
    require(output[PLACEMENT:PLACEMENT + 2] == bytes.fromhex("ec0d"), "output_length", "wrapper must be0DEC")
    require(output[PLACEMENT + 2:PLACEMENT + 2 + len(sequence)] == sequence,
            "output_sequence", "accepted sequence must be preserved byte-for-byte")
    complement, checksum = struct.unpack_from("<HH", output, CHECKSUM_SLOT)
    require(complement ^ checksum == 0xFFFF and (sum(output) & 0xFFFF) == checksum,
            "output_checksum", "whole 2 MiB checksum/complement mismatch")
    cursor = 0
    preservation = []
    for _, start, end in WHITELIST:
        require(output[cursor:start] == target[cursor:start], "undeclared_delta", f"outside whitelist at {cursor:06X}..{start:06X}")
        preservation.append({"start": cursor, "end_exclusive": start, "sha256": sha(output[cursor:start])})
        cursor = end
    require(output[cursor:] == target[cursor:], "undeclared_delta", "outside whitelist at ROM tail")
    preservation.append({"start": cursor, "end_exclusive": len(output), "sha256": sha(output[cursor:])})
    normalized_music = bytearray(output[MUSIC_START:MUSIC_END])
    normalized_music[POINTER_SLOT - MUSIC_START:POINTER_SLOT - MUSIC_START + 3] = bytes(3)
    normalized_music[ASSIGNMENT_SLOT - MUSIC_START:ASSIGNMENT_SLOT - MUSIC_START + 4] = bytes(4)
    require(bytes(normalized_music) == original[MUSIC_START:MUSIC_END], "protected_sound_delta", "original sound differs outside registration")
    deltas = changed_ranges(target, output)
    original_nonchecksum = [i for i in range(0x100000) if output[i] != target[i] and not CHECKSUM_SLOT <= i < CHECKSUM_SLOT + 4]
    require(original_nonchecksum == [0x24892, 0x24F80, 0x24F82],
            "original_delta_count", "only three non-checksum original-region bytes may change")
    return {"whitelist": [{"name": name, "start": start, "end_exclusive": end, "bytes": end - start}
                           for name, start, end in WHITELIST],
            "actual_delta_ranges": deltas, "actual_changed_bytes": sum(x["bytes"] for x in deltas),
            "original_nonchecksum_changed_offsets": original_nonchecksum,
            "undeclared_changed_bytes": 0, "preserved_segments": preservation,
            "protected_original_sound_normalized_sha256": sha(normalized_music),
            "checksum": {"complement": complement, "checksum": checksum, "whole_rom_sum": sum(output) & 0xFFFF},
            "source_checks": source_checks}


def mutate(data: bytes, offset: int, value: int | None = None) -> bytes:
    result = bytearray(data)
    result[offset] = (result[offset] ^ 1) if value is None else value
    return bytes(result)


def negative_guards(target: bytes, original: bytes, spc: bytes, output: bytes) -> list[dict]:
    """Guard unit negatives are separated from full-build identity rejection.

    This prevents claiming an occupied-space guard was exercised when an earlier
    pinned-input hash check was the actual reason a full build rejected mutation.
    Every test must reject with its specifically expected GuardError code.
    """
    tests = []

    def reject(name: str, layer: str, code: str, operation: Callable[[], object]) -> None:
        try:
            operation()
        except GuardError as exc:
            require(exc.code == code, "negative_wrong_guard", f"{name}: {exc.code}, expected {code}")
            tests.append({"case": name, "layer": layer, "status": "PASS rejected", "guard": exc.code})
        else:
            raise GuardError("negative_accepted", name)

    inputs = [target, original, spc]
    for index, name in enumerate(("predecessor", "original", "accepted_spc")):
        for kind, bad, code in (("wrong_hash", mutate(inputs[index], 0), "identity_sha256"),
                                ("truncated", inputs[index][:-1], "identity_size"),
                                ("extended", inputs[index] + b"\0", "identity_size")):
            changed = inputs.copy()
            changed[index] = bad
            reject(f"{name}_{kind}", "full_builder", code, lambda x=changed: make_fixture(*x))
    sequence = spc[0x2100:0x2EEC]
    reject("sequence_mutation_full_builder", "full_builder", "identity_sha256",
           lambda: make_fixture(target, original, mutate(spc, 0x2100)))
    for name, bad, code in (("mutation", mutate(sequence, 0), "sequence_sha256"),
                            ("truncation", sequence[:-1], "sequence_size"),
                            ("extension", sequence + b"\0", "sequence_size")):
        reject(f"sequence_{name}", "sequence_guard", code, lambda x=bad: validate_sequence(x))
    for index in range(3):
        reject(f"pointer_slot_byte{index}_occupied", "free_slot_guard", "pointer_slot_occupied",
               lambda i=index: validate_free_slot(mutate(target, POINTER_SLOT + i, 1)))
    for index in range(32):
        reject(f"assignment_slot_byte{index}_occupied", "free_slot_guard", "assignment_slot_occupied",
               lambda i=index: validate_free_slot(mutate(target, ASSIGNMENT_SLOT + i, 1)))
    for name, offset in (("wrapper", PLACEMENT), ("payload_first", PLACEMENT + 2),
                         ("payload_middle", PLACEMENT + 2 + SEQUENCE_SIZE // 2),
                         ("payload_last", PLACEMENT + 1 + SEQUENCE_SIZE)):
        reject(f"destination_{name}_occupied", "placement_guard", "placement_occupied",
               lambda p=offset: validate_placement(mutate(target, p, 0), sequence, PLACEMENT, STORED_POINTER))
    placement_tests = (("negative_placement", -1, STORED_POINTER, "placement_range"),
                       ("beyond_rom", len(target), STORED_POINTER, "placement_range"),
                       ("payload_overrun", len(target) - 2, STORED_POINTER, "placement_range"),
                       ("original_region", 0x80000, STORED_POINTER, "placement_original_region"),
                       ("bank_crossing", 0x11FFFF, STORED_POINTER, "placement_bank_crossing"),
                       ("pointer_mismatch", PLACEMENT + 1, STORED_POINTER, "pointer_placement_mismatch"),
                       ("unapproved_placement", 0x120000, 0x220000, "placement_not_approved"),
                       ("negative_pointer", PLACEMENT, -1, "pointer_range"),
                       ("pointer_25bit", PLACEMENT, 0x1000000, "pointer_range"),
                       ("pointer_converter_wrap", PLACEMENT, 0xFFFFFF, "pointer_overflow"),
                       ("pointer_unmapped", PLACEMENT, 0, "pointer_unmapped"),
                       ("pointer_wram", PLACEMENT, 0x7C0000, "pointer_wram"),
                       ("pointer_beyond_rom", PLACEMENT, 0x410000, "pointer_rom_range"),
                       ("cpu_address_in_stored_slot", PLACEMENT, CPU_POINTER, "pointer_unmapped"))
    for name, placement, pointer, code in placement_tests:
        reject(name, "placement_guard", code,
               lambda p=placement, q=pointer: validate_placement(target, sequence, p, q))
    for name, offset, code, fix_sum in (("sequence", PLACEMENT + 2, "output_sequence", True),
                                      ("length", PLACEMENT, "output_length", True),
                                      ("pointer", POINTER_SLOT, "output_pointer", True),
                                      ("assignment_tail", ASSIGNMENT_SLOT + 31, "output_assignment", True),
                                      ("checksum", CHECKSUM_SLOT, "output_checksum", False),
                                      ("outside_whitelist", 0x100000, "undeclared_delta", True)):
        bad = bytearray(mutate(output, offset))
        if fix_sum:
            refresh_checksum(bad)
        reject(f"output_{name}_tamper", "output_checker", code,
               lambda x=bytes(bad): verify_fixture(target, original, spc, x))
    return tests


def read_inputs(args: argparse.Namespace) -> tuple[bytes, bytes, bytes]:
    return args.target.read_bytes(), args.sfc.read_bytes(), args.spc.read_bytes()


def safe_output(path: Path, input_paths: list[Path]) -> None:
    require(all(path.resolve() != p.resolve() and not (path.exists() and path.samefile(p)) for p in input_paths),
            "output_aliases_input", "output must never overwrite an input")
    require(not path.is_symlink(), "output_symlink", "output must be a regular independent file")


def write_if_absent_or_same(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.is_file() and path.read_bytes() == data, "output_collision", "existing output differs; choose a new work directory")
    else:
        with path.open("xb") as handle:
            handle.write(data)


def run(args: argparse.Namespace) -> dict:
    input_paths = [args.target, args.sfc, args.spc]
    if args.single_output:
        safe_output(args.single_output, input_paths)
        result = make_fixture(*read_inputs(args))
        write_if_absent_or_same(args.single_output, result)
        return {"status": "PASS private static build", "bytes": len(result), "sha256": sha(result)}
    require(args.work is not None, "work_required", "--work is required")
    outputs = [args.work / "target.sfc", args.work / "independent" / "target.sfc"]
    report_path = args.work / "build_evidence.json"
    for path in [*outputs, report_path]:
        safe_output(path, input_paths)
    if not args.verify_only:
        # Independent Python processes, each freshly reading and validating all inputs.
        # The second process never reads the first process's output or in-memory state.
        for path in outputs:
            command = [sys.executable, str(Path(__file__).resolve()), "--target", str(args.target),
                       "--sfc", str(args.sfc), "--spc", str(args.spc), "--single-output", str(path)]
            completed = subprocess.run(command, check=False, capture_output=True, text=True)
            require(completed.returncode == 0, "child_build_failed", completed.stderr.strip())
    target, original, spc = read_inputs(args)
    first, second = (path.read_bytes() for path in outputs)
    require(first == second, "reproducibility", "two independent outputs differ")
    checked = verify_fixture(target, original, spc, first)
    negatives = negative_guards(target, original, spc, first)
    # Re-read inputs at the end; never permit input mutation during the operation.
    require(read_inputs(args) == (target, original, spc), "input_changed_during_check", "inputs changed while verifying")
    report = {
        "schema": SCHEMA, "status": "PASS bounded static data-only fixture; runtime NOT RUN by this tool",
        "scope": {"unit": 9, "song_id": 48, "song_id_hex": "30", "temporary_poc_placement": True,
                  "production_adoption": False, "runtime_claim": False, "natural_event_routing_claim": False,
                  "sound_changed": False, "new_executable_hook_bytes": 0, "new_RAM_bytes": 0,
                  "duplicated_BRR_bytes": 0, "sequence_wrapper_bytes": 2, "sequence_bytes": SEQUENCE_SIZE,
                  "expansion_allocation_bytes": 2 + SEQUENCE_SIZE},
        "tool": {"filename": Path(__file__).name, "sha256": sha(Path(__file__).read_bytes())},
        "inputs": {name: {"bytes": size, "sha256": digest} for name, (size, digest) in IDENTITIES.items()},
        "outputs": {"target.sfc": {"bytes": len(first), "sha256": sha(first)},
                    "independent/target.sfc": {"bytes": len(second), "sha256": sha(second)}},
        "reproducibility": {"independent_fresh_process_builds": 2, "byte_equal": True,
                            "inputs_unchanged": True, "shared_output_input": False},
        "placement": {"file_offset": PLACEMENT, "stored_pointer": STORED_POINTER,
                      "stored_pointer_hex_le": "000021", "native_cpu_address": CPU_POINTER,
                      "length_hex_le": "ec0d", "assignment_hex_le": "01000800" + "00" * 28,
                      "sequence_sha256": SEQUENCE_SHA, "spc_start": SPC_SEQUENCE_START,
                      "spc_end_exclusive": SPC_SEQUENCE_END, "spc_gap_remaining_bytes": 0x3000 - SPC_SEQUENCE_END},
        "verification": checked, "negative_guards": negatives,
        "negative_guard_count": len(negatives),
        "negative_guard_note": "Full-builder identity negatives and focused subordinate guard negatives are explicitly distinguished.",
    }
    encoded = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    if args.verify_only:
        require(report_path.read_bytes() == encoded, "saved_evidence_mismatch", "saved report differs from current checked inputs/tool/output/guards")
    else:
        write_if_absent_or_same(report_path, encoded)
    return {"status": "PASS verify-only" if args.verify_only else "PASS build and check",
            "sha256": sha(first), "bytes": len(first), "actual_changed_bytes": checked["actual_changed_bytes"],
            "negative_guards": len(negatives), "runtime_run": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", type=Path, required=True, help="Pinned predecessor 2 MiB Unit9 fixture")
    parser.add_argument("--sfc", type=Path, required=True, help="Pinned original 1 MiB SFC ROM")
    parser.add_argument("--spc", type=Path, required=True, help="Pinned accepted four-voice SPC")
    parser.add_argument("--work", type=Path, help="Private output directory; new or containing identical outputs")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--verify-only", action="store_true", help="Read-only recheck of both outputs and exact saved evidence")
    modes.add_argument("--single-output", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), sort_keys=True))
    except (GuardError, OSError, struct.error) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
