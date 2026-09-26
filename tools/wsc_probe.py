#!/usr/bin/env python3
"""Reproducible probes for the RS1 WSC primary-source analysis.

This program only reads ROMs.  It emits offsets, raw bytes, and hashes; it
does not create or patch a playable ROM.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import zlib
from pathlib import Path


STONE_NAMES = [
    "Ruby", "Aquamarine", "Topaz", "Opal", "Diamond",
    "Black Diamond", "Moonstone", "Obsidian Sword", "Emerald", "Amethyst",
]


def hashes(data: bytes) -> dict[str, str | int]:
    return {
        "size": len(data),
        "crc32": f"{zlib.crc32(data) & 0xFFFFFFFF:08X}",
        "md5": hashlib.md5(data).hexdigest(),
        "sha1": hashlib.sha1(data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("wsc", type=Path)
    ap.add_argument("--sfc", type=Path)
    args = ap.parse_args()
    w = args.wsc.read_bytes()
    if len(w) != 0x400000:
        raise SystemExit(f"unexpected WSC size: {len(w):#x}")

    tail = w[-10:]
    result: dict[str, object] = {
        "identity": hashes(w),
        "cartridge_header": {
            "offset": "0x3FFFF6",
            "raw": tail.hex(" "),
            "developer": tail[0],
            "minimum_system": tail[1],
            "cartridge_id": tail[2],
            "revision": tail[3],
            "rom_size_code": tail[4],
            "save_type": tail[5],
            "flags": tail[6],
            "rtc": tail[7],
            "checksum_stored": struct.unpack_from("<H", tail, 8)[0],
            "checksum_computed": sum(w[:-2]) & 0xFFFF,
            "reset_far_jump": w[-16:-11].hex(" "),
        },
    }

    armor_base = 0x1D4890
    stone_off = armor_base + 0x7E0
    stones = []
    for i, name in enumerate(STONE_NAMES):
        raw = w[stone_off + i * 5: stone_off + (i + 1) * 5]
        stones.append({"id": f"0x{0xE0+i:02X}", "name": name,
                       "offset": f"0x{stone_off+i*5:07X}", "raw": raw.hex(" ")})
    result["destiny_stones"] = stones

    enemy_base = 0x1F0000
    f5 = enemy_base + 0xF5 * 0x28
    result["sheraha_enemy"] = {
        "id": "0xF5", "record_base": "0x1F0000", "record_size": 0x28,
        "offset": f"0x{f5:07X}", "raw": w[f5:f5+0x28].hex(" "),
        "decoded_core": {
            "hp": struct.unpack_from("<H", w, f5 + 1)[0],
            "defense": w[f5 + 3], "unknown_04": w[f5 + 4],
            "strength": w[f5 + 5], "vitality": w[f5 + 6],
            "dexterity": w[f5 + 7], "agility": w[f5 + 8],
            "intelligence": w[f5 + 9], "spirit": w[f5 + 10],
            "love": w[f5 + 11], "charisma": w[f5 + 12],
            "resistance_mask": w[f5 + 13],
        },
        "monster_name_record": w[0x1D2720+0xF5*10:0x1D2720+0xF6*10].hex(" "),
    }

    result["event_anchors"] = {
        "magic_island_eight_stone_condition": {
            "offset": "0x0B502A", "raw": w[0xB502A:0xB505E].hex(" "),
            "listed_item_ids": ["0x26", "0xE0", "0xE1", "0xE2", "0xE3", "0xE4", "0xE6", "0xE9"],
            "note": "0x26/Obsidian interpretation requires opcode-level confirmation",
        },
        "stone_removal": {"offset": "0x0A2578", "raw": w[0xA2578:0xA25A8].hex(" ")},
        "stone_restore_plus_emerald": {"offset": "0x0B33E4", "raw": w[0xB33E4:0xB3418].hex(" ")},
        "emerald_reclaim_line": {"offset": "0x0B932A"},
        "diamond_explanation_variants": ["0x0A602A", "0x0A65A2", "0x0A6626", "0x0B6105", "0x0B6990"],
    }

    battle_base = 0x1E23D8
    result["fixed_battle_f7"] = {
        "offset": f"0x{battle_base+(0xF7-0x80)*2:07X}",
        "raw": w[battle_base+(0xF7-0x80)*2:battle_base+(0xF7-0x80)*2+2].hex(" "),
    }

    music_table = 0x340018
    tracks = []
    for i in range(0x31):
        ptr, bank = struct.unpack_from("<HH", w, music_table + i * 4)
        tracks.append({"id": f"0x{i:02X}", "pointer": f"0x{ptr:04X}", "mapped_bank": f"0x{bank:02X}"})
    result["music"] = {
        "pointer_table": "0x340018", "tracks": tracks,
        "sheraha_track_id": "0x30", "sheraha_sequence_offset": "0x330000",
        "sheraha_header": w[0x330000:0x33000D].hex(" "),
        "channel_relative_offsets_le16": ["0x000D", "0x01B8", "0x05D2", "0x0878"],
        "upper_bound_before_next_sequence": "0x330C3C",
    }

    if args.sfc:
        s = args.sfc.read_bytes()
        sstone = 0xEE0E0
        result["sfc_minimal_resistance_delta"] = [
            {"id": f"0x{0xE0+i:02X}", "offset": f"0x{sstone+i*5:06X}",
             "sfc": f"0x{s[sstone+i*5]:02X}", "wsc": f"0x{w[stone_off+i*5]:02X}"}
            for i in range(10) if s[sstone+i*5] != w[stone_off+i*5]
        ]

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
