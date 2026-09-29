"""Compare latest connection PoC and unmodified SFC at bounded save/load boundaries.

Requires the private runtime paths documented in the Unit 6 checkpoint.
This uses synthetic native routine entry, not a menu load traversal.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess

from unit6_resolver_abi_replay import SFC, POC, CORE, STATE, digest, lua, parse

CASES = {
    "success_pre": {"slot": 0, "scope_phase": 1, "reject": "none"},
    "success_post": {"slot": 1, "scope_phase": 3, "reject": "none"},
    "bad_checksum": {"slot": 0, "scope_phase": 1, "reject": "checksum"},
    "bad_terminator": {"slot": 0, "scope_phase": 3, "reject": "terminator"},
}
FILES = ("trace.tsv", "saved.sram", "load_input.sram", "after_load.sram",
         "before_load.ram", "after_load.ram", "runner.log", "job.lua")


def verify(runs):
    executions = json.loads((runs / "execution.json").read_text())
    results = {}
    clear = set(range(0x1ff00, 0x1ff12)) | {0x1ff41}
    for case, opts in CASES.items():
        sides = {}
        for kind in ("original", "poc"):
            name = f"{case}_{kind}"
            d = runs / name
            assert executions[name]["exit_code"] == 0
            trace = parse(d / "trace.tsv")
            tags = [row["tag"] for row in trace]
            for tag in ("RESTORED", "SAVE_FIXTURE", "SAVE_RETURN", "LOAD_FIXTURE", "LOAD_RETURN"):
                assert tags.count(tag) == 1, (name, tag, tags)
            assert tags[-1] == "LOAD_RETURN"
            assert "HOOK_00879C" in tags
            assert ("HOOK_21B800" in tags) == (kind == "poc")
            assert ("HOOK_208700" in tags) == (kind == "poc")
            assert ("HOOK_00885A" in tags) == (opts["reject"] == "checksum")
            assert ("HOOK_008860" in tags) == (opts["reject"] == "terminator")
            selected = {row["tag"]: row for row in trace}
            if kind == "poc":
                entry, restored = selected["LOAD_FIXTURE"], selected["HOOK_208604"]
                for field in ("a", "x", "y", "p", "d", "db", "sp"):
                    assert entry[field] == restored[field], (name, field)
                ctx = bytes.fromhex(restored["context"])
                assert ctx[1:19] == bytes(18) and ctx[0x42] == 0
                assert tags.index("HOOK_208604") < tags.index("HOOK_00879C")
            before = (d / "before_load.ram").read_bytes()
            after = (d / "after_load.ram").read_bytes()
            assert len(before) == len(after) == 0x20000
            assert before[0x1ff10:0x1ff12] == bytes((0x5a, opts["scope_phase"]))
            assert before[0x1ff41] == 0x5a
            for i in range(0x1feff, 0x1ff43):
                expected = 0 if kind == "poc" and i in clear else before[i]
                assert after[i] == expected, (name, hex(i), after[i], expected)
            saved = (d / "saved.sram").read_bytes()
            inp = (d / "load_input.sram").read_bytes()
            assert len(saved) == len(inp) == 8192
            off = opts["slot"] * 0xa00
            slot = saved[off:off + 0xa00]
            checksum = sum(int.from_bytes(slot[i:i+2], "little") for i in range(0, 0x9fc, 2)) & 0xffff
            assert checksum == int.from_bytes(slot[0x9fc:0x9fe], "little")
            assert slot[0x9fe:0xa00] == b"\xcd\xcd"
            expected_input = bytearray(saved)
            if opts["reject"] == "checksum": expected_input[off + 0x9fc] ^= 1
            if opts["reject"] == "terminator": expected_input[off + 0x9fe] = 0
            assert inp == expected_input
            assert (d / "after_load.sram").read_bytes() == inp
            ret = selected["LOAD_RETURN"]
            assert ret["pc"] == "00:8FFF" and ret["sp"] == "1F01"
            assert int(ret["a"], 16) & 255 == {"none": 255, "checksum": 1, "terminator": 0}[opts["reject"]]
            log = (d / "runner.log").read_text()
            assert not any(term in log for term in ("bad argument", "stack traceback", "assertion failed"))
            sides[kind] = (selected, before, after, saved, log)
        ori, poc = sides["original"], sides["poc"]
        for tag in ("SAVE_FIXTURE", "SAVE_RETURN", "LOAD_FIXTURE"):
            assert ori[0][tag] == poc[0][tag], (case, tag)
        assert ori[1] == poc[1] and ori[3] == poc[3]
        reg = lambda side: {k: v for k, v in side[0]["LOAD_RETURN"].items() if k != "context"}
        assert reg(ori) == reg(poc), (case, reg(ori), reg(poc))
        assert ori[2][0x1f02:0x2000] == poc[2][0x1f02:0x2000]
        diff = [i for i, (a, b) in enumerate(zip(ori[2], poc[2])) if a != b]
        other = [i for i in diff if i not in clear]
        # Do not label dead-stack differences as full-RAM equality; record each byte.
        assert all(0x1ed0 <= i <= 0x1f01 for i in other), (case, other)
        results[case] = {
            "fixture": opts, "load_return_cpu": reg(poc), "return_cpu_equal": True,
            "save_images_equal": True, "load_does_not_modify_sram": True,
            "clear_precedes_original_validation": True, "clear_hook_entry_cpu_restored": True,
            "original_context_retained": True, "poc_clear_addresses": [f"7F:{i-0x10000:04X}" for i in sorted(clear)],
            "backup_payload_retained_and_flag_cleared": True, "adjacent_sentinels_preserved": True,
            "live_stack_equal": True, "other_wram_equal_outside_dead_stack": True,
            "dead_stack_differences": [{"address": f"7E:{i:04X}", "original": f"{ori[2][i]:02X}", "poc": f"{poc[2][i]:02X}"} for i in other],
            "core_uninitialized_read_diagnostics": {"original": ori[4].count("Uninitialized memory read"), "poc": poc[4].count("Uninitialized memory read")},
        }
    return {"status": "PASS bounded scope-active load success and two rejection paths", "case_pairs": len(results),
            "runner_processes": len(results)*2, "cases": results,
            "limitations": ["Synthetic native save/load entries with IRQ/NMI/DMA disabled; not menu/gameplay reachability",
                            "Scope, battle context and backup marks/payload are controlled fixtures",
                            "Backup payload is invalidated by flag clearing, not erased",
                            "Failed-load return to a live outer overlay may need special treatment; routine-local clear is not proof of safe conversation continuation",
                            "Native child, abort, pending outer wrapper return, interrupts/reentry and final RAM allocation remain open"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workspace", type=Path)
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--verify-only", action="store_true")
    args = ap.parse_args()
    root, runs = args.workspace.resolve(), args.runs.resolve()
    inputs = {
        "original_rom": (root / "analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc", SFC),
        "poc_rom": (root / "analysis/work/sheryl_event/connection_probe.sfc", POC),
        "state": (root / "analysis/work/sheryl_event/ui_fixed_dialogue/state.mss", STATE),
        "core": (root / "recovery/runtime/base/analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so", CORE),
    }
    for path, expected in inputs.values(): assert digest(path) == expected, path
    runner = root / "analysis/work/runtime_restored/runner"
    observer = Path(__file__).with_name("unit6_scope_load_probe.lua").resolve()
    helper = Path(__file__).with_name("unit6_resolver_abi_replay.py").resolve()
    env = {key: value[1] for key, value in inputs.items()} | {"runner": digest(runner), "observer": digest(observer), "shared_helper": digest(helper)}
    if not args.verify_only:
        runs.mkdir(parents=True, exist_ok=True)
        if (runs / "environment.json").exists(): raise RuntimeError("Use a fresh --runs directory")
        (runs / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
        execution = {}
        for case, opts in CASES.items():
            for kind in ("original", "poc"):
                name = case + "_" + kind
                d = runs / name; d.mkdir()
                job = {"source": str(inputs["state"][0]), "output": str(d)} | opts
                (d / "job.lua").write_text("return " + lua(job) + "\n")
                with (d / "runner.log").open("w") as log:
                    p = subprocess.run([str(runner), str(inputs[kind + "_rom"][0]), str(observer), "20"], cwd=root,
                                       env=os.environ | {"RS1_UNIT6_SCOPE_LOAD_JOB": str(d / "job.lua")}, stdout=log, stderr=subprocess.STDOUT, timeout=30)
                execution[name] = {"exit_code": p.returncode}
                (runs / "execution.json").write_text(json.dumps(execution, indent=2) + "\n")
                if p.returncode: raise RuntimeError(f"{name}: exit {p.returncode}")
    assert json.loads((runs / "environment.json").read_text()) == env
    report = verify(runs)
    report["identities"] = env
    report["files"] = {f"{case}_{kind}/{name}": {"sha256": digest(runs / f"{case}_{kind}" / name), "bytes": (runs / f"{case}_{kind}" / name).stat().st_size}
                       for case in CASES for kind in ("original", "poc") for name in FILES}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "case_pairs": report["case_pairs"], "runner_processes": report["runner_processes"]}))


if __name__ == "__main__": main()
