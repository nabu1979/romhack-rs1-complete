#!/usr/bin/env python3
"""Read-only ROM source gates and optional actual D169 capture prerequisites.

This does not emulate, alter a fixture, or establish runtime/interrupt safety.
Supply the full emu.getState() TSV and its matching 128 KiB WRAM capture.
"""
import argparse
import hashlib
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def need(value, description):
    if not value:
        raise ValueError(description)


def read_state(path):
    result = {}
    for line in path.read_text().splitlines():
        key, value = line.split("\t", 1)
        try:
            result[key] = json.loads(value)
        except json.JSONDecodeError:
            result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--source", type=Path,
                        default=Path(__file__).with_name("source-candidates.json"))
    parser.add_argument("--state-tsv", type=Path)
    parser.add_argument("--ram", type=Path)
    args = parser.parse_args()
    need(bool(args.state_tsv) == bool(args.ram),
         "Supply both --state-tsv and --ram, or neither")
    spec = json.loads(args.source.read_text())
    original, candidate = args.original.read_bytes(), args.candidate.read_bytes()
    need(len(original) == 0x100000 and len(candidate) == 0x200000,
         "Expected unheadered 1 MiB original and 2 MiB candidate")
    need(sha(original) == spec["original_sha256"], "Original ROM identity mismatch")
    need(sha(candidate) == spec["candidate_sha256"], "Candidate ROM identity mismatch")
    checked = []
    for span in spec["spans"]:
        start, end = int(span["start"], 16), int(span["end_exclusive"], 16)
        offset = (start >> 16) * 0x8000 + (start & 0x7fff)
        size = end - start
        need(size == span["size"], "Invalid span size: " + span["name"])
        a, b = original[offset:offset+size], candidate[offset:offset+size]
        need(sha(a) == span["sha256"], "Original span mismatch: " + span["name"])
        need(a == b, "Candidate changes native span: " + span["name"])
        checked.append(span["name"])
    result = dict(status="PASS_STATIC_BYTES_CAPTURE_NOT_SUPPLIED",
                  source_sha256=sha(args.source.read_bytes()),
                  original_sha256=sha(original), candidate_sha256=sha(candidate),
                  unchanged_spans=checked, runtime_attribution=False,
                  original_runtime_comparison_performed=False)
    if args.state_tsv:
        state, ram = read_state(args.state_tsv), args.ram.read_bytes()
        need(len(ram) == 0x20000, "Expected full 128 KiB WRAM capture")
        for key, value in {"cpu.k": 1, "cpu.pc": 0xd169,
                           "cpu.d": 0x1800, "cpu.emulationMode": False}.items():
            need(key in state and state[key] == value, "Capture prerequisite: " + key)
        ps, sp = state["cpu.ps"], state["cpu.sp"]
        need(ps & 0x30 == 0x20, "Capture requires A8/X16")
        need(0x213 <= sp <= 0x1ffd, "Stack outside bounded WRAM range")
        need(ram[sp+1:sp+3] == bytes.fromhex("34bd"),
             "Expected native JSR BD32 return address BD34 on stack")
        need(ram[0x180e:0x1810] == b"\0\0", "DP0E must supply upload X=0000")
        need(ram[0x1980] == 8, "1980!=08 expands NMI path beyond this gate")
        for key in ["internalRegisters.enableHorizontalIrq",
                    "internalRegisters.enableVerticalIrq",
                    "internalRegisters.irqFlag", "internalRegisters.irqLevel"]:
            need(key in state and state[key] is False, "IRQ prerequisite: " + key)
        for key in ["cpu.irqSource", "cpu.prevIrqSource", "internalRegisters.needIrq"]:
            need(key in state and state[key] == 0, "IRQ prerequisite: " + key)
        need("internalRegisters.enableNmi" in state and "cpu.needNmi" in state,
             "Capture must retain NMI enable and pending state")
        result.update(status="PASS_STATIC_BYTES_AND_CAPTURE_PREREQUISITES",
                      capture_state_sha256=sha(args.state_tsv.read_bytes()),
                      capture_ram_sha256=sha(ram),
                      entry_cpu={key: state[key] for key in state if key.startswith("cpu.")},
                      entry_nmi_enabled=state["internalRegisters.enableNmi"],
                      entry_nmi_pending=state["cpu.needNmi"],
                      entry_1980=ram[0x1980],
                      conservative_stack_floor=f"{sp-19:04X}",
                      requires_runtime_checks=[
                          "Original load preserves this full savestate, clocks and RAM exactly.",
                          "Stop before BD35 executes; verify SP=entrySP+2 and X=4000.",
                          "Only D169..D18D and pinned native NMI closure execute.",
                          "NMI entries and RTIs balance; no IRQ or unexpected path.",
                          "No setup writes suppress interrupts or alter 1980.",
                          "Compare actual reads, CPU/WRAM/VRAM and diagnostics within this seam only."])
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
