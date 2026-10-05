#!/usr/bin/env python3
"""Read-only finite CFG/stack/write audit of native RS1 actor rendering.

Import ``audit(rom_bytes)`` or run ``python audit_native.py --rom ROM.sfc``.
The CLI prints deterministic JSON; it never writes files or runs game code.
The immutable native span is pinned, while code elsewhere may be a candidate.

This is a control-flow decoder, not a CPU emulator. Both outcomes of every
conditional branch are explored. It carries M width and an abstract typed
hardware stack through direct calls, returns, pushes and pulls. Data/register
values and interrupts are not executed. The actor-index/write-range argument
therefore retains the native entry preconditions reported in the result.
"""
from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path

START = 0xD836
END = 0xEC1E
NATIVE_SHA256 = "200e91c5dd81945d1a7fd3e5b4e13a60d3eb47d2c9f955c32df88ec0465fa4b3"

# Opcode, mnemonic, encoded length; 'm' means an accumulator-width immediate.
OPS = {
    0xA6: ("LDX dp", 2), 0xDA: ("PHX", 1), 0x64: ("STZ dp", 2),
    0xA5: ("LDA dp", 2), 0xC9: ("CMP imm", "m"), 0xB0: ("BCS", 2),
    0x20: ("JSR", 3), 0xE6: ("INC dp", 2), 0xE8: ("INX", 1),
    0x80: ("BRA", 2), 0xFA: ("PLX", 1), 0x86: ("STX dp", 2),
    0x60: ("RTS", 1), 0xC2: ("REP", 2), 0x25: ("AND dp", 2),
    0xAA: ("TAX", 1), 0xE2: ("SEP", 2), 0xBD: ("LDA abs,X", 3),
    0x89: ("BIT imm", "m"), 0xD0: ("BNE", 2), 0x38: ("SEC", 1),
    0xED: ("SBC abs", 3), 0x18: ("CLC", 1), 0x69: ("ADC imm", "m"),
    0x82: ("BRL", 3), 0x3A: ("DEC A", 1), 0x0A: ("ASL A", 1),
    0xE9: ("SBC imm", "m"), 0x85: ("STA dp", 2), 0xF0: ("BEQ", 2),
    0x65: ("ADC dp", 2), 0x45: ("EOR dp", 2), 0x1A: ("INC A", 1),
    0x8A: ("TXA", 1), 0x4A: ("LSR A", 1), 0xA9: ("LDA imm", "m"),
    0x9D: ("STA abs,X", 3), 0x29: ("AND imm", "m"), 0xE5: ("SBC dp", 2),
    0x30: ("BMI", 2), 0xC6: ("DEC dp", 2), 0x48: ("PHA", 1),
    0x68: ("PLA", 1), 0xBF: ("LDA long,X", 4), 0x05: ("ORA dp", 2),
    0x24: ("BIT dp", 2), 0xEB: ("XBA", 1), 0x09: ("ORA imm", "m"),
    0x90: ("BCC", 2),
}
BRANCHES = {0x80, 0x82, 0xB0, 0x90, 0xD0, 0xF0, 0x30}
WRITES = {0x85, 0x86, 0x64, 0xE6, 0xC6, 0x9D}
EXPECTED_DP_BYTES = (
    {0x00, 0xC8}
    | set(range(0x62, 0x7A))
    | set(range(0xAE, 0xB2))
    | {0xC4, 0xC5, 0xCE, 0xCF, 0xFA, 0xFB}
)
EXPECTED_ABSOLUTE_WRITES = {
    (0x14BA, 1), (0x14BB, 1), (0x14F8, 1), (0x14F9, 1),
    (0x1A00, 1), (0x1A01, 1), (0x1A02, 2),
    (0x1A04, 1), (0x1A05, 1), (0x1A06, 2),
    (0x1A08, 1), (0x1A09, 1), (0x1A0A, 2),
    (0x1A0C, 1), (0x1A0D, 1), (0x1A0E, 2), (0x1C00, 1),
}


def need(condition: bool, message: str) -> None:
    """Use explicit checks so python -O retains every verification."""
    if not condition:
        raise ValueError(message)


def audit(rom_bytes: bytes) -> dict:
    """Audit the pinned renderer and return concise deterministic metadata."""
    rom = bytes(rom_bytes)
    need(len(rom) >= 0x10E965, "ROM too short for native renderer adapter")
    native_sha = hashlib.sha256(rom[START:END]).hexdigest()
    need(native_sha == NATIVE_SHA256, "Native D836..EC1D source span changed")
    need(rom[0x10E95E:0x10E965] == bytes.fromhex("f414805c36d801"),
         "21:E95E PEA8014/JML01D836 adapter changed")
    need(rom[0x8015] == 0x6B, "01:8015 native RTL target changed")

    # A JSL return (3 bytes) is beneath the synthetic RTS return (PEA, 2).
    # Each stack item is (byte width, DATA/RET/RTL, return PC).
    initial_stack = ((3, "RTL", 0), (2, "RET", -1))
    pending = deque([(START, True, initial_stack)])
    seen = set()
    decoded = {}
    calls = set()
    writes = set()
    ends = set()
    maximum = 0
    peak = None

    while pending:
        pc, m8, stack = pending.popleft()
        state = (pc, m8, stack)
        if state in seen:
            continue
        seen.add(state)
        need(len(seen) <= 100000, "Unexpected unbounded CFG/stack exploration")
        need(START <= pc < END, f"Control leaves renderer at {pc:06X}")
        opcode = rom[pc]
        need(opcode in OPS, f"Unknown or unsupported opcode {opcode:02X} at {pc:06X}")
        mnemonic, length = OPS[opcode]
        if length == "m":
            length = 2 if m8 else 3
        need(pc + length <= END, "Instruction crosses native span end")
        operand = int.from_bytes(rom[pc + 1:pc + length], "little")
        next_pc = pc + length
        if pc in decoded:
            need(decoded[pc][0] == length, f"M-width decode conflict at {pc:06X}")
        decoded[pc] = (length, mnemonic, operand, m8)

        depth = sum(item[0] for item in stack)
        if depth > maximum:
            maximum = depth
            peak = (pc, stack)
        need(depth <= 64, "Unexpected recursive/unbounded native stack")

        if opcode in WRITES:
            width = 2 if opcode == 0x86 else (1 if m8 else 2)
            writes.add((pc, mnemonic, operand, width))

        if opcode in (0xC2, 0xE2):
            need(operand == 0x20, f"Unexpected index/status change at {pc:06X}")
            m8 = opcode == 0xE2

        if opcode == 0x20:
            calls.add((pc, operand))
            pending.append((operand, m8, stack + ((2, "RET", next_pc),)))
            continue
        if opcode == 0x60:
            need(bool(stack) and stack[-1][1] == "RET", f"RTS type imbalance at {pc:06X}")
            if stack[-1][2] == -1:
                ends.add((m8, stack[:-1]))
                continue
            pending.append((stack[-1][2], m8, stack[:-1]))
            continue
        if opcode in (0xDA, 0x48):
            width = 2 if opcode == 0xDA or not m8 else 1
            stack += ((width, "DATA", 0),)
        if opcode in (0xFA, 0x68):
            width = 2 if opcode == 0xFA or not m8 else 1
            need(bool(stack) and stack[-1][:2] == (width, "DATA"),
                 f"Pull width/type imbalance at {pc:06X}")
            stack = stack[:-1]

        if opcode in BRANCHES:
            displacement = int.from_bytes(rom[pc + 1:pc + length], "little", signed=True)
            pending.append((next_pc + displacement, m8, stack))
            if opcode in (0x80, 0x82):
                continue
        pending.append((next_pc, m8, stack))

    need(ends == {(True, ((3, "RTL", 0),))}, "Unexpected root return mode/stack")
    need(maximum == 19, "Unexpected renderer stack peak")
    need(len(decoded) == 2498 and len(seen) == 2875, "Unexpected native CFG extent")

    dp_bytes = set()
    absolute_writes = set()
    for _, mnemonic, address, width in writes:
        if mnemonic == "STA abs,X":
            absolute_writes.add((address, width))
        else:
            dp_bytes.update(range(address, address + width))
    need(dp_bytes == EXPECTED_DP_BYTES, "Unexpected direct-page write set")
    need(absolute_writes == EXPECTED_ABSOLUTE_WRITES, "Unexpected indexed write set")

    # Pin the finite scan and monotone hidden-motion path used by the helper.
    scan = bytes.fromhex("a6aedaa60e6400a500c91fb0092050d8e600e8e880f1fa86ae60")
    need(rom[0xD836:0xD850] == scan, "Actor00..1E scan changed")
    hidden = bytes.fromhex("e220bdba14f0063a9dba14801fbdbb14f0063a9dbb148014bdf814f0063a9df8148009bdf914f0043a9df91420e4e3e22060")
    need(rom[0xDA0F:0xDA41] == hidden, "Hidden one-byte drain path changed")

    return {
        "schema": "rs1-native-renderer-static-audit-v1",
        "status": "PASS_CONDITIONAL_SOURCE_CLOSURE_NO_RUNTIME",
        "source_span": {"file_start": "00D836", "file_end_exclusive": "00EC1E", "sha256": native_sha},
        "adapter_anchors": {"21:E95E": "F414805C36D801", "01:8015": "6B"},
        "cfg": {
            "instructions": len(decoded), "control_stack_states": len(seen),
            "direct_call_sites": len(calls),
            "direct_call_targets": [f"01:{x:04X}" for x in sorted({b for _, b in calls})],
            "outside_span_calls": 0, "indirect_calls": 0,
            "root_return": "M8/X16; balanced RTS; remaining JSL return consumed by native8015 RTL",
        },
        "stack": {
            "maximum_below_helper_idle": maximum,
            "includes": "JSL3 plus PEA2 native RTS/RTL adapter",
            "peak_pc": f"01:{peak[0]:04X}",
            "ledger": [5, 2, 2, 2, 2, 2, 2, 2],
            "path": "adapter; D836 PHX; JSR D850; JSR DA41; DA41 PHX; direction JSR; direction PHX; readiness JSR",
            "offscreen_including_adapter": 13,
        },
        "writes": {
            "direct_page_bytes": [f"{x:02X}" for x in sorted(dp_bytes)],
            "indexed_operands": [{"base": f"{a:04X}", "width": w} for a, w in sorted(absolute_writes)],
            "conditional_physical_ranges": [
                "14BA..14F7 actor vertical motion", "14F8..1535 actor horizontal motion",
                "1A00..1BEF OAM", "1C00..1C1E OAM metadata",
                "1800", "1862..1879", "18AE..18B1", "18C4..18C5", "18C8", "18CE..18CF", "18FA..18FB", "hardware stack",
            ],
            "protected_gameplay_writes": "No cursor1165, coordinates1127, flags1400, settings143E, kind145D, player11A0, boat1015..1018/11B2 or queue writes",
        },
        "required_preconditions": [
            "Native-mode entry M8/X16, DB01, DP1800, decimal clear; DP0D word00FF and DP0E word0000",
            "Renderer scans all actors00..1E, including1D/1E; motion and OAM changes for them are within the audit",
            "Protected actor00..05/1D..1E motion must initially be zero if unchanged motion is required",
            "Hidden06..1C cursorbit40 stays set; DA0F decrements one first-nonzero motion byte per actor per call",
            "D836 does not drain1400 flags; any zero1400 ownership precondition must be checked independently",
            "Interrupt/NMI/quiet-service guards and noninterference are separate preconditions, not proved by this decoder",
        ],
        "hidden_motion": {"byte_priority": ["14BA+2i", "14BB+2i", "14F8+2i", "14F9+2i"], "maximum_calls_per_actor": 1020, "actors_drain_concurrently": True},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.rom.read_bytes()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
