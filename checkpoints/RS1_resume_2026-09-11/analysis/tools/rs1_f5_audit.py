#!/usr/bin/env python3
"""Conservative structured/literal audit of SFC enemy ID F5."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


RANGES = {
    "event_scripts": (0xD0000, 0xE2620),
    "fixed_battles_80_ff": (0xF0308, 0xF0408),
    "monster_table": (0xF0408, 0xF0808),
    "monster_party": (0xF0808, 0xF0908),
    "unknown_f0908": (0xF0908, 0xF0A08),
    "enemy_status_00_cf": (0xF0A08, 0xF1708),
    "enemy_loadout_a": (0xF1708, 0xF1888),
    "enemy_status_e8_ff": (0xF1888, 0xF1A08),
    "enemy_loadout_b": (0xF1A08, 0xF20A4),
    "enemy_graphic_class": (0xF32E8, 0xF33E8),
}


def hits(buf: bytes, start: int, end: int, value: int = 0xF5) -> list[int]:
    return [start + i for i, b in enumerate(buf[start:end]) if b == value]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("rom", type=Path)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    rom = args.rom.read_bytes()
    fixed = []
    for ident in range(0x80, 0x100):
        off = 0xF0308 + (ident - 0x80) * 2
        pair = list(rom[off:off + 2])
        if 0xF5 in pair:
            fixed.append({"battle_id": ident, "offset": off, "raw": pair})
    # The 24 high-ID status records occupy E8..FF, 16 bytes each.
    f5_status_off = 0xF1888 + (0xF5 - 0xE8) * 16
    result = {
        "schema_version": 1,
        "rom": {"size": len(rom), "sha256": hashlib.sha256(rom).hexdigest()},
        "target_enemy_id": 0xF5,
        "structured": {
            "fixed_battle_records_containing_literal_f5": fixed,
            "enemy_name": {"offset": 0xE6340 + 0xF5 * 10,
                           "raw": list(rom[0xE6340 + 0xF5 * 10:0xE6340 + 0xF5 * 10 + 10])},
            "enemy_status": {"offset": f5_status_off,
                             "raw": list(rom[f5_status_off:f5_status_off + 16])},
            "graphic_class": {"offset": 0xF32E8 + 0xF5,
                              "value": rom[0xF32E8 + 0xF5]},
        },
        "literal_hits": {name: hits(rom, a, b) for name, (a, b) in RANGES.items()},
        "caveat": "Literal F5 bytes in variable bytecode/data are not references without decoder evidence.",
    }
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
