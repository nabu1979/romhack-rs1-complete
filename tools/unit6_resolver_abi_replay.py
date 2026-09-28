"""Bounded original-resolver ABI comparison against SFC Rev.1.

This compares the CPU/WRAM at 00:A01F after original 00:A01A..A01E. It does
not execute potentially invalid event pointers for out-of-range IDs.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

SFC = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
POC = "b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749"
CORE = "15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57"
STATE = "f79889cef6f4f9ee99aa9b20040ff501831534801e51ee6b3eb4a19964215e74"
CASES = {
    "natural_0204": {"id": 0x0204},
    "low_0000": {"id": 0x0000},
    "last_03ff": {"id": 0x03FF},
    "threshold_0400": {"id": 0x0400},
    "above_07ff": {"id": 0x07FF},
    "higher_0800": {"id": 0x0800},
    "wrap_ffff": {"id": 0xFFFF},
    "a16_0400": {"id": 0x0400, "a": 0xB731, "p": 0x00},
    "flags_0400": {"id": 0x0400, "a": 0xD722, "y": 4, "p": 0xA1},
    "dp_db_0400": {"id": 0x0400, "a": 0xC735, "y": 6, "d": 0x1300, "db": 0x7E},
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lua(value):
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, dict):
        return "{" + ",".join("[" + lua(k) + "]=" + lua(v) for k, v in value.items()) + "}"
    return str(value)


def parse(path):
    rows = []
    for line in path.read_text().splitlines():
        cells = line.split("\t")
        row = {"tag": cells[0]}
        row.update(c.split("=", 1) for c in cells[1:])
        rows.append(row)
    return rows


def run(workspace, out, observer, runner, state, original, poc):
    execution = {}
    for case, opts in CASES.items():
        for kind, rom in [("probe", poc), ("control", original)]:
            name = case + "_" + kind
            folder = out / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "job.lua").write_text("return " + lua({"source": str(state), "output": str(folder)} | opts) + "\n")
            command = [str(runner), str(rom), str(observer), "20"]
            with (folder / "runner.log").open("w") as log:
                p = subprocess.run(command, cwd=workspace,
                                   env=os.environ | {"RS1_UNIT6_ABI_JOB": str(folder / "job.lua")},
                                   stdout=log, stderr=subprocess.STDOUT, timeout=30)
            execution[name] = {"exit_code": p.returncode}
            (out / "execution.json").write_text(json.dumps(execution, indent=2) + "\n")
            if p.returncode:
                raise RuntimeError(f"{name}: runner returned {p.returncode}; see its log")


def verify(out):
    execution = json.loads((out / "execution.json").read_text())
    details = {}
    for name, opts in CASES.items():
        sides = {}
        for kind in ["probe", "control"]:
            folder = out / (name + "_" + kind)
            assert execution[name + "_" + kind]["exit_code"] == 0
            log = (folder / "runner.log").read_text()
            assert not any(s in log for s in ("bad argument", "stack traceback", "assertion failed"))
            rows = parse(folder / "trace.tsv")
            assert [r["tag"] for r in rows] == ["RESTORED", "NPC_BEFORE", "NPC_FIXTURE_X0204",
                                                    "RESOLVER_BEFORE", "RESOLVER_FIXTURE", "AFTER_5_BYTES"]
            assert rows[3]["pc"] == rows[4]["pc"] == "00:A01A"
            assert rows[4]["x"] == f"{opts['id']:04X}" and rows[4]["index"] == f"{((opts['id'] * 2) & 0xffff):04X}"[2:4] + f"{((opts['id'] * 2) & 0xffff):04X}"[0:2]
            assert rows[4]["scope"] == rows[5]["scope"] == "0000"
            assert rows[4]["backup"] == rows[5]["backup"] == "00"
            assert rows[5]["pc"] == "00:A01F" and rows[5]["sp"] != rows[4]["sp"]
            ram = (folder / "ram.bin").read_bytes()
            assert len(ram) == 131072
            sides[kind] = (rows, ram, log)
        probe, control = sides["probe"], sides["control"]
        assert probe[0][4] == control[0][4], name + ": fixture mismatch"
        p_after, c_after = probe[0][5], control[0][5]
        assert {k: v for k, v in p_after.items() if k != "stack"} == {k: v for k, v in c_after.items() if k != "stack"}, name + ": CPU/metadata mismatch"
        sp = int(p_after["sp"], 16)
        assert sp == int(c_after["sp"], 16) and 0x1e00 <= sp < 0x2000
        # Stack grows down. SP is the next write position; SP+1..1FFF is live.
        assert probe[1][sp + 1:0x2000] == control[1][sp + 1:0x2000], name + ": live stack mismatch"
        differing = [i for i, (a, b) in enumerate(zip(probe[1], control[1])) if a != b]
        expected = [sp] if "a" in opts else []
        assert differing == expected, f"{name}: WRAM differences {differing[:16]}, expected {expected}"
        if differing:
            assert probe[1][sp] == (opts["a"] & 0xff) and control[1][sp] == 0
        details[name] = {
            "input_id": f"{opts['id']:04X}",
            "index_low_high": probe[0][4]["index"],
            "entry_pc": probe[0][4]["pc"],
            "original_continuation_pc": probe[0][5]["pc"],
            "registers_and_live_stack_equal": True,
            "full_wram_equal": not differing,
            "wram_differences": [{"address": f"7E:{i:04X}", "probe": f"{probe[1][i]:02X}",
                                  "control": f"{control[1][i]:02X}", "role": "current SP, next push position"}
                                 for i in differing],
            "control_uninitialized_diagnostics": control[2].count("Uninitialized memory read"),
            "probe_uninitialized_diagnostics": probe[2].count("Uninitialized memory read"),
        }
    return {"status": "PASS bounded original resolver entry CPU and live-stack ABI with recorded dead-stack residue",
            "case_count": len(details), "runner_processes": len(details) * 2,
            "cases": details,
            "limitations": ["All cases use an explicit source NPC-ID fixture; only 0204 is an ordinary original call input",
                            "High IDs and unusual CPU flags/registers are injected and stopped before downstream pointer use",
                            "Only the first five bytes and 00:A01F boundary are compared; not full event resolution or an interrupt test",
                            "Artificial A inputs leave one differing byte at 7E:SP (next push position); arbitrary later stack-relative reads of that unused slot are not proven absent",
                            "No global RAM/ID reservation, nested overlay/original return or Unit 6 completion claim"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workspace", type=Path)
    ap.add_argument("--runs", type=Path)
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    workspace = args.workspace.resolve()
    out = (args.runs or workspace / "unit6_abi_runs").resolve()
    original = workspace / "analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc"
    poc = workspace / "analysis/work/sheryl_event/connection_probe.sfc"
    state = workspace / "analysis/work/sheryl_event/ui_fixed_dialogue/state.mss"
    core = workspace / "recovery/runtime/base/analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so"
    runner = workspace / "analysis/work/runtime_restored/runner"
    observer = Path(__file__).with_name("unit6_resolver_abi_probe.lua").resolve()
    for path, expected in [(original, SFC), (poc, POC), (state, STATE), (core, CORE)]:
        assert digest(path) == expected, str(path)
    env = {"original_rom": SFC, "probe_rom": POC, "source_state": STATE, "core": CORE,
           "runner": digest(runner), "observer": digest(observer)}
    if not args.verify_only:
        out.mkdir(parents=True, exist_ok=True)
        if (out / "execution.json").exists():
            raise RuntimeError("Use a fresh --runs directory")
        (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
        run(workspace, out, observer, runner, state, original, poc)
    assert json.loads((out / "environment.json").read_text()) == env
    report = verify(out)
    report["identities"] = env
    report["files"] = {f"{name}/{suffix}": {"sha256": digest(out / name / suffix),
                                              "bytes": (out / name / suffix).stat().st_size}
                       for case in CASES for name in (case + "_probe", case + "_control")
                       for suffix in ("trace.tsv", "ram.bin", "job.lua", "runner.log")}
    data = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data)
    print(data)


if __name__ == "__main__":
    main()
