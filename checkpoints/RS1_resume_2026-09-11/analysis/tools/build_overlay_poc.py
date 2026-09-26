#!/usr/bin/env python3
"""Build a non-release 2 MiB resolver-overlay PoC from the Rev 1 ROM.

This proves the dispatch boundary only.  It does not implement the Sheraha
event and must never be treated as a release patch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


BASE_SHA256 = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
HOOK_OFF = 0x00201A
STUB_OFF = 0x100000       # LoROM $20:8000
TEST_EVENT_OFF = 0x110000 # LoROM $22:8000
TEST_BOOT_OFF = 0x100100  # LoROM $20:8100
TEST_CONT_OFF = 0x100200  # LoROM $20:8200

# LDX $1F; CPX #$0800; BCS overlay
# Original path replays the overwritten PHX/LDA.l and returns to $00:A01F.
# Overlay path writes a $22:8000 event pointer into the current event slot.
STUB = bytes.fromhex(
    "08 DA A6 1F E0 00 08 B0 0B "
    "FA 28 DA AF 1E A6 1C 5C 1F A0 00 "
    "FA 28 "
    "A9 00 99 9C 12 "
    "A9 80 99 9D 12 "
    "A9 22 99 9E 12 "
    "A9 00 99 9F 12 "
    "A9 80 99 A0 12 "
    "BB 5C 70 A0 00"
)
HOOK = bytes.fromhex("5C 00 80 20 EA")  # JML $20:8000; NOP

# Test-only boot: native mode, 8-bit A/16-bit index, invoke resolver first with
# original index 0000 and then overlay index 0800. RTS returns through $00:8105.
TEST_BOOT = bytes.fromhex(
    "78 18 FB C2 30 A2 FF 1D 9A A9 00 00 5B E2 20 A9 00 48 AB 9C 84 16 "
    "A9 00 8D FE 1F A2 00 00 86 1F A0 00 00 "
    "F4 04 81 5C 1A A0 00"
)
TEST_CONT = bytes.fromhex(
    "AD FE 1F D0 14 A9 01 8D FE 1F "
    "A2 00 08 86 1F A0 08 00 F4 04 81 5C 1A A0 00 "
    "80 FE"
)


def snes_checksum(buf: bytearray) -> tuple[int, int]:
    # For this power-of-two PoC image the standard additive checksum applies.
    buf[0x7FDC:0x7FE0] = b"\x00\x00\x00\x00"
    checksum = (sum(buf) + 0x1FE) & 0xFFFF
    complement = checksum ^ 0xFFFF
    buf[0x7FDC:0x7FDE] = complement.to_bytes(2, "little")
    buf[0x7FDE:0x7FE0] = checksum.to_bytes(2, "little")
    return complement, checksum


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("base", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--test-boot", action="store_true")
    args = ap.parse_args()
    base = args.base.read_bytes()
    actual = hashlib.sha256(base).hexdigest()
    if actual != BASE_SHA256:
        raise SystemExit(f"wrong base SHA-256: {actual}")
    out = bytearray(base + b"\xFF" * (0x200000 - len(base)))
    original_hook = bytes(out[HOOK_OFF:HOOK_OFF + len(HOOK)])
    out[HOOK_OFF:HOOK_OFF + len(HOOK)] = HOOK
    out[STUB_OFF:STUB_OFF + len(STUB)] = STUB
    # Copy one original event solely as inert test payload.  The resolver PoC
    # never changes the original event or pointer table.
    out[TEST_EVENT_OFF:TEST_EVENT_OFF + 0x25] = base[0xD0000:0xD0025]
    test_changes = []
    if args.test_boot:
        # $00:8100 enters the expanded test harness.  $00:8105 is the RTS
        # trampoline back to its continuation.  The normal PoC omits both.
        for off, data, reason in (
            (0x100, bytes.fromhex("5C 00 81 20"), "test reset trampoline"),
            (0x105, bytes.fromhex("5C 00 82 20"), "test RTS continuation trampoline"),
            (0x7FFC, bytes.fromhex("00 81"), "test reset vector"),
        ):
            before = bytes(out[off:off + len(data)])
            out[off:off + len(data)] = data
            test_changes.append({"start": off, "end": off + len(data),
                                 "before": before.hex(), "after": data.hex(),
                                 "reason": reason})
        out[TEST_BOOT_OFF:TEST_BOOT_OFF + len(TEST_BOOT)] = TEST_BOOT
        out[TEST_CONT_OFF:TEST_CONT_OFF + len(TEST_CONT)] = TEST_CONT
    out[0x7FD7] = 0x0B  # 2 MiB size code
    complement, checksum = snes_checksum(out)
    args.output.write_bytes(out)
    manifest = {
        "schema_version": 1,
        "purpose": "non-release dialogue resolver overlay PoC",
        "base_sha256": actual,
        "output_sha256": hashlib.sha256(out).hexdigest(),
        "allowed_original_changes": [
            {"start": HOOK_OFF, "end": HOOK_OFF + len(HOOK),
             "before": original_hook.hex(), "after": HOOK.hex(), "reason": "resolver JML hook"},
            {"start": 0x7FD7, "end": 0x7FD8, "reason": "2 MiB header size"},
            {"start": 0x7FDC, "end": 0x7FE0, "reason": "checksum/complement"},
        ] + test_changes,
        "overlay_segments": [
            {"name": "resolver_stub", "start": STUB_OFF, "end": STUB_OFF + len(STUB),
             "snes": "20:8000"},
            {"name": "inert_test_event_copy", "start": TEST_EVENT_OFF,
             "end": TEST_EVENT_OFF + 0x25, "snes": "22:8000"},
        ] + ([
            {"name": "test_boot", "start": TEST_BOOT_OFF,
             "end": TEST_BOOT_OFF + len(TEST_BOOT), "snes": "20:8100"},
            {"name": "test_continuation", "start": TEST_CONT_OFF,
             "end": TEST_CONT_OFF + len(TEST_CONT), "snes": "20:8200"},
        ] if args.test_boot else []),
        "checksum": checksum,
        "complement": complement,
    }
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
