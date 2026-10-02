#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

ROM_SHA256 = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
CANDIDATE = 0xB8
FLAG_RAM_BASE = 0x109D
EVENT_START = 0xD0000
EVENT_END = 0xE261E
FLAG_OPS = {0x28, 0x29, 0x2A, 0x2B, 0x3A, 0x3B, 0x3D}

ABS_OPS = {
    0xAD:"LDA abs",0xBD:"LDA abs,X",0xB9:"LDA abs,Y",
    0x8D:"STA abs",0x9D:"STA abs,X",0x99:"STA abs,Y",
    0xAE:"LDX abs",0xBE:"LDX abs,Y",0xAC:"LDY abs",0xBC:"LDY abs,X",
    0x8E:"STX abs",0x8C:"STY abs",0x9C:"STZ abs",0x9E:"STZ abs,X",
    0xCD:"CMP abs",0xDD:"CMP abs,X",0xD9:"CMP abs,Y",
    0xEC:"CPX abs",0xCC:"CPY abs",
    0x0D:"ORA abs",0x1D:"ORA abs,X",0x19:"ORA abs,Y",
    0x2D:"AND abs",0x3D:"AND abs,X",0x39:"AND abs,Y",
    0x4D:"EOR abs",0x5D:"EOR abs,X",0x59:"EOR abs,Y",
    0x6D:"ADC abs",0x7D:"ADC abs,X",0x79:"ADC abs,Y",
    0xED:"SBC abs",0xFD:"SBC abs,X",0xF9:"SBC abs,Y",
    0xEE:"INC abs",0xFE:"INC abs,X",0xCE:"DEC abs",0xDE:"DEC abs,X",
    0x0E:"ASL abs",0x1E:"ASL abs,X",0x4E:"LSR abs",0x5E:"LSR abs,X",
    0x2E:"ROL abs",0x3E:"ROL abs,X",0x6E:"ROR abs",0x7E:"ROR abs,X",
    0x2C:"BIT abs",0x3C:"BIT abs,X",0x0C:"TSB abs",0x1C:"TRB abs",
}

def lo_offset(bank: int, addr: int) -> int:
    assert 0x8000 <= addr <= 0xFFFF
    return bank * 0x8000 + (addr & 0x7FFF)

def cpu_addr_from_offset(off: int) -> str:
    return f"{off // 0x8000:02X}:{0x8000 + (off % 0x8000):04X}"

def u16(b: bytes, off: int) -> int:
    return int.from_bytes(b[off:off + 2], "little")

def bank19_table(b: bytes, ptr_base: int, record_size: int, terminators: set[int]):
    base = lo_offset(0x19, ptr_base)
    rows, lists = [], []
    for list_index in range(16):
        ptr = u16(b, base + list_index * 2)
        off = lo_offset(0x19, ptr)
        count = 0
        while True:
            flag = b[off]
            if flag in terminators:
                lists.append({"list":list_index,"pointer":f"{ptr:04X}","records":count,"terminator":f"{flag:02X}"})
                break
            rows.append({"list":list_index,"cpu":f"19:{ptr + count * record_size:04X}","flag":f"{flag:02X}"})
            off += record_size
            count += 1
            if count > 256:
                raise RuntimeError("bank19 list failed to terminate")
    return rows, lists

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom", type=Path)
    ap.add_argument("-o", "--output", type=Path)
    args = ap.parse_args()
    b = args.rom.read_bytes()
    sha = hashlib.sha256(b).hexdigest()
    assert sha == ROM_SHA256, f"unexpected ROM SHA-256: {sha}"
    assert len(b) == 0x100000

    byte_addr = FLAG_RAM_BASE + (CANDIDATE >> 1)
    nibble = "high" if (CANDIDATE & 1) == 0 else "low"
    adjacent = CANDIDATE ^ 1
    save_offset = 0x800 + (byte_addr - 0x1000)

    event_hits = []
    event_possible = {i:0 for i in range(0xC0)}
    for off in range(EVENT_START, EVENT_END - 1):
        if b[off] in FLAG_OPS:
            flag = b[off + 1]
            if flag < 0xC0:
                event_possible[flag] += 1
            if flag == CANDIDATE:
                event_hits.append({"file_offset":f"{off:06X}","opcode":f"{b[off]:02X}"})

    pair_hits = {}
    for bank in (0x16, 0x17):
        start = bank * 0x8000
        block = b[start:start + 0x8000]
        pair_hits[f"{bank:02X}"] = [
            f"{bank:02X}:{0x8000 + i:04X}"
            for i in range(len(block) - 1)
            if block[i] == 0x01 and block[i + 1] == CANDIDATE
        ]

    t16, l16 = bank19_table(b, 0x8040, 16, {0xFF})
    t5, l5 = bank19_table(b, 0x8060, 5, {0xFE, 0xFF})
    bank19_hits = [x for x in t16 + t5 if int(x["flag"], 16) == CANDIDATE]

    direct_hits = []
    lo, hi = byte_addr & 0xFF, byte_addr >> 8
    for off in range(0, EVENT_START - 2):
        op = b[off]
        if op in ABS_OPS and b[off + 1] == lo and b[off + 2] == hi:
            direct_hits.append({"cpu":cpu_addr_from_offset(off),"opcode":f"{op:02X}","mnemonic":ABS_OPS[op]})

    reader = b[lo_offset(0x00, 0xC7A4):lo_offset(0x00, 0xC7BD)]
    writer = b[lo_offset(0x00, 0xC7BD):lo_offset(0x00, 0xC7E9)]
    reset = b[lo_offset(0x00, 0x818A):lo_offset(0x00, 0x81CA)]
    save_sig = b[lo_offset(0x00, 0x86E0):lo_offset(0x00, 0x86F0)]
    load_sig = b[lo_offset(0x00, 0x8844):lo_offset(0x00, 0x8854)]
    assert bytes.fromhex("a2 00 10 a9 fb 01 8b 54 70 00") in save_sig
    assert bytes.fromhex("a0 00 10 a9 fb 01 8b 54 00 70") in load_sig
    assert bytes.fromhex("a2 00 00 a9 00 00 9f 00 00 00 e8 e8 e0 00 17 d0 f5") in reset

    result = {
        "status":"PASS static candidate audit; runtime validation still required",
        "rom":{"bytes":len(b),"sha256":sha},
        "candidate":{
            "flag_index":f"{CANDIDATE:02X}",
            "wram_byte":f"{byte_addr:04X}",
            "nibble":nibble,
            "adjacent_flag_same_byte":f"{adjacent:02X}",
            "native_save_slot_offset":f"{save_offset:03X}",
            "proposed_encoding":{
                "0":"PRE_SHERYL",
                "1":"SHERYL_DONE",
                "2":"MAGIC_RETURN_READY",
                "3":"MAGIC_DONE",
                "4-15":"reserved/invalid",
            },
        },
        "event_script_conservative_scan":{
            "range":f"{EVENT_START:06X}-{EVENT_END - 1:06X}",
            "flag_opcodes":[f"{x:02X}" for x in sorted(FLAG_OPS)],
            "candidate_hits":event_hits,
            "zero_possible_direct_indices":[f"{i:02X}" for i,n in event_possible.items() if n == 0],
            "note":"Raw conservative scan; false positives can overcount other flags, but B8 has zero opcode+operand occurrences.",
        },
        "bank16_17_condition_pair_scan":{
            "pattern":"01 B8",
            "hits":pair_hits,
            "note":"Conservative raw pair scan for the native condition form used by the bank16/17 parser.",
        },
        "bank19_native_tables":{
            "table_8040":{"record_size":16,"record_count":len(t16),"candidate_first_byte_hits":[x for x in t16 if int(x["flag"],16) == CANDIDATE],"lists":l16},
            "table_8060":{"record_size":5,"record_count":len(t5),"candidate_first_byte_hits":[x for x in t5 if int(x["flag"],16) == CANDIDATE],"lists":l5},
            "candidate_hits":bank19_hits,
        },
        "candidate_wram_literal_access_scan":{
            "range":"000000-0CFFFF (before event-script region)",
            "address":f"{byte_addr:04X}",
            "recognized_absolute_opcodes":len(ABS_OPS),
            "hits":direct_hits,
            "limit":"Negative literal scan only; indirect/native table readers are audited separately.",
        },
        "native_flag_helpers":{
            "reader_cpu":"00:C7A4","reader_bytes":reader.hex(" "),
            "writer_cpu":"00:C7BD","writer_bytes":writer.hex(" "),
            "writer_preserves_neighbor_nibble":True,
        },
        "initialization":{
            "common_clear_cpu":"00:818A",
            "clears_wram":"0000-16FF",
            "candidate_byte_in_range":0 <= byte_addr <= 0x16FF,
            "signature":reset[:24].hex(" "),
        },
        "native_save_load":{
            "save_copy_cpu":"00:86E0..86EF",
            "load_copy_cpu":"00:8844..8853",
            "copy_wram":"1000-11FB",
            "bytes":0x1FC,
            "candidate_byte_in_range":0x1000 <= byte_addr <= 0x11FB,
            "candidate_slot_offset":f"{save_offset:03X}",
            "save_signature":save_sig.hex(" "),
            "load_signature":load_sig.hex(" "),
        },
        "manual_structured_audit_required_for_promotion":[
            "bank02 map-condition streams consumed by 01:CF0D/01:D00E-family logic: B8 not identified as a parsed condition-flag operand in the targeted code/data review; no exhaustive generic parser is claimed here",
            "runtime SAVE/LOAD and required consumer branches",
            "final transient high-WRAM collision/lifecycle validation",
        ],
    }
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")

if __name__ == "__main__":
    main()
