#!/usr/bin/env python3
"""Decode the WSC RS1 music bytecode used by song 0x30.

The command widths and state writes below are taken from the ROM-identical WSR
driver jump table at F000:17DE and handlers F000:1852..1E56.  Musical names are
only assigned where the handler makes the meaning unambiguous.  Otherwise the
verified channel-state destination is retained so that no guessed semantics
enter the intermediate representation.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


SONG_OFFSET = 0x330000
SONG_END = 0x330C3C
TRACK_STARTS = (0x000D, 0x01B8, 0x05D2, 0x0878)

# opcode: (encoded width, verified handler effect)
# Widths follow the increment performed at F1F9F/F1FA1.
COMMANDS: dict[int, tuple[int, str]] = {
    0x80: (1, "track_stop"),
    0x81: (1, "channel_stop"),
    0x82: (2, "set_instrument_table_index"),
    0x83: (2, "set_state_0e"),
    0x84: (2, "set_state_0f"),
    0x85: (2, "set_state_10"),
    0x86: (2, "set_state_11"),
    0x87: (2, "set_low_nibble_state_0c"),
    0x88: (2, "set_high_nibble_state_0c"),
    0x89: (1, "enable_flag_08"),
    0x8A: (1, "enable_flag_10"),
    0x8B: (2, "loop_push_count"),
    0x8C: (1, "loop_decrement_or_return"),
    0x8D: (2, "set_note_offset"),
    0x8E: (2, "set_state_1f"),
    0x8F: (2, "set_pitch_table_index_enable"),
    0x90: (2, "set_high_nibble_mod_table_index"),
    0x91: (2, "set_low_nibble_mod_table_index"),
    0x92: (1, "key_state_reset"),
    0x93: (1, "enable_flag_40"),
    0x94: (1, "enable_pitch_table"),
    0x95: (1, "disable_pitch_table"),
    0x96: (1, "enable_high_nibble_mod_table"),
    0x97: (1, "enable_low_nibble_mod_table"),
    0x98: (1, "disable_high_nibble_mod_table"),
    0x99: (1, "disable_low_nibble_mod_table"),
    0x9A: (1, "loop_return_if_last"),
    0x9B: (1, "mark_sequence_position"),
    0x9C: (2, "set_state_19_enable"),
    0x9D: (2, "set_state_0e_0f"),
    0x9E: (2, "set_state_10_11"),
    0x9F: (2, "set_equal_pan_nibbles"),
    0xA0: (2, "set_mod_table_pair_enable"),
    0xA1: (1, "enable_flags_08_10"),
    0xA2: (1, "enable_state_19"),
    0xA3: (1, "disable_state_19"),
    0xA4: (1, "sequence_position_zero"),
    0xA5: (1, "restore_marked_sequence_position"),
    0xA6: (4, "set_word_state_32_and_byte_state_30"),
    0xA7: (1, "enable_flag_20"),
    0xA8: (1, "disable_flag_20"),
    0xA9: (1, "increment_note_offset"),
    0xAA: (1, "decrement_note_offset"),
    0xAB: (2, "set_signed_nibble_state_34"),
    0xAC: (2, "add_note_offset"),
    0xAD: (2, "subtract_note_offset"),
    0xAE: (3, "set_global_timing_word_0474"),
    0xAF: (1, "no_op"),
    0xB0: (1, "no_op"), 0xB1: (1, "no_op"),
    0xB2: (1, "no_op"),
    0xB3: (4, "set_high_nibble_modulation"),
    0xB4: (1, "no_op"), 0xB5: (1, "no_op"),
    0xB6: (4, "set_low_nibble_modulation"),
    0xB7: (1, "no_op"), 0xB8: (1, "no_op"),
    0xB9: (4, "set_both_nibble_modulation"),
}


def decode_track(block: bytes, start: int, end: int) -> dict:
    events = []
    pos = start
    unknown = []
    while pos < end:
        op = block[pos]
        if op < 0x80:
            if pos + 1 >= end:
                events.append({"offset": pos, "kind": "truncated_note", "raw": [op]})
                break
            duration = block[pos + 1]
            events.append({
                "offset": pos, "kind": "note_or_rest",
                "pitch": None if op == 0x7F else op,
                "rest": op == 0x7F, "duration": duration,
                "raw": [op, duration],
            })
            pos += 2
            continue
        width, effect = COMMANDS.get(op, (1, "unknown_command"))
        raw = list(block[pos:min(pos + width, end)])
        event = {"offset": pos, "kind": "command", "opcode": op,
                 "effect": effect, "raw": raw}
        if width > 1 and len(raw) == width:
            event["operand"] = raw[1] if width == 2 else raw[1:]
        events.append(event)
        if effect == "unknown_command":
            unknown.append({"offset": pos, "opcode": op})
        pos += width
        if op in (0x80, 0x81):
            break
    return {"start": start, "declared_end": end, "decoded_end": pos,
            "events": events, "unknown_commands": unknown}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("rom", type=Path)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    rom = args.rom.read_bytes()
    block = rom[SONG_OFFSET:SONG_END]
    starts = (*TRACK_STARTS, len(block))
    result = {
        "schema_version": 1,
        "source": {"song_id": 0x30, "rom_offset": SONG_OFFSET,
                   "upper_bound": SONG_END, "header": list(block[:13])},
        "evidence": {
            "command_table": "ROM-identical WSR driver F000:17DE",
            "handlers": "F000:1852..1E56",
            "note_encoding": "driver F000:1155..1202",
        },
        "tracks": [decode_track(block, a, b) for a, b in zip(starts, starts[1:])],
    }
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
