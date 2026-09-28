"""Replay/check the bounded next-root experiment on the restored 9/23 PoC.

Requires the private checkpoint tree, matching native MesenCore, a rebuilt
runner, and user-supplied original ROMs. Never copies ROM/state/image data to
the repository. Pillow is required for the decoded screenshot comparison.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

from PIL import Image

SFC_HASH = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
POC_HASH = "b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749"
CORE_HASH = "15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57"
SOURCE_HASH = "f79889cef6f4f9ee99aa9b20040ff501831534801e51ee6b3eb4a19964215e74"
NAMES = ["gate_save", "gate_reload", "leave_target", "original_next_probe",
         "original_next_control", "original_end_probe", "original_end_control"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    result = []
    for line in path.read_text().splitlines():
        columns = line.split("\t")
        row = dict(item.split("=", 1) for item in columns[2:])
        row.update(frame=int(columns[0]), tag=columns[1])
        result.append(row)
    return result


def lua(value):
    if isinstance(value, str):
        # Input paths are local values; quoted strings go into Lua, not a shell.
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, dict):
        return "{" + ",".join("[" + lua(k) + "]=" + lua(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "{" + ",".join(lua(v) for v in value) + "}"
    return str(value)


def run_all(workspace, out, source, runner, original, poc):
    observer = Path(__file__).with_suffix(".lua").with_name("unit6_lifecycle_probe.lua").resolve()
    movement = [dict(first=0, last=30, buttons=dict(down=True)),
                dict(first=45, last=75, buttons=dict(left=True))]
    pulses = [dict(first=i, last=i + 2, buttons=dict(a=True)) for i in range(10, 600, 45)]
    jobs = {
        "gate_save": dict(source=str(source), frames=0),
        "gate_reload": dict(source=str(out / "gate_save/state.mss"), frames=0),
        "leave_target": dict(source=str(source), frames=120, inputs=movement),
    }
    for kind in ("probe", "control"):
        jobs["original_next_" + kind] = dict(source=str(source), frames=180, fixture_x=0x0204, inputs=movement)
        jobs["original_end_" + kind] = dict(source=str(out / ("original_next_" + kind) / "state.mss"),
                                              frames=600, finish_after_end=30, inputs=pulses)
    execution = {}
    for name in NAMES:
        dest = out / name
        dest.mkdir(parents=True, exist_ok=True)
        job = jobs[name] | {"output": str(dest)}
        (dest / "job.lua").write_text("return " + lua(job) + "\n")
        command = [str(runner), str(original if name.endswith("control") else poc), str(observer), "45"]
        with (dest / "runner.log").open("w") as log:
            p = subprocess.run(command, cwd=workspace,
                               env=os.environ | {"RS1_UNIT6_JOB": str(dest / "job.lua")},
                               stdout=log, stderr=subprocess.STDOUT, timeout=55)
        execution[name] = {"exit_code": p.returncode}
        (out / "execution.json").write_text(json.dumps(execution, indent=2) + "\n")
        if p.returncode:
            raise RuntimeError(f"{name}: runner returned {p.returncode}; see its log")


def verify(out):
    execution = json.loads((out / "execution.json").read_text())
    records = {n: rows(out / n / "trace.tsv") for n in NAMES}
    for n in NAMES:
        assert execution[n]["exit_code"] == 0, n
        assert records[n][-1]["tag"] == "SAVED", n
        assert (out / n / "state.mss").stat().st_size > 0
        log = (out / n / "runner.log").read_text()
        assert not any(x in log for x in ["bad argument", "stack traceback", "cannot open", "assertion failed"]), n
    assert records["gate_save"][0] == records["gate_reload"][0]
    assert (out / "gate_save/ram.bin").read_bytes() == (out / "gate_reload/ram.bin").read_bytes()
    fresh = records["leave_target"]
    entry = next(r for r in fresh if r["pc"] == "01:C0D6")
    initial = next(r for r in fresh if r["pc"] == "00:980C")
    resolved = next(r for r in fresh if r["pc"] == "00:A070")
    assert entry["scope"] == "0000" and initial["scope"] == "5A00"
    assert resolved["scope"] == "5A01" and resolved["slots"].startswith("00B022")
    comparisons = {}
    for stage in ["original_next", "original_end"]:
        left, right = records[stage + "_probe"], records[stage + "_control"]
        common_left = [r for r in left if r["tag"] == "HOOK" and r["pc"] != "21:B000"]
        common_right = [r for r in right if r["tag"] == "HOOK"]
        assert common_left == common_right
        assert all(r["scope"] == "0000" and r["backup"] == "00" and r["owner"] == "0" * 32 for r in left + right)
        ldir, rdir = out / (stage + "_probe"), out / (stage + "_control")
        assert (ldir / "ram.bin").read_bytes() == (rdir / "ram.bin").read_bytes()
        limg = Image.open(ldir / "screen.png").convert("RGB")
        rimg = Image.open(rdir / "screen.png").convert("RGB")
        assert limg.size == rimg.size and limg.tobytes() == rimg.tobytes()
        comparisons[stage] = dict(common_hook_rows_equal=len(common_left),
                                  full_wram_equal=True, screenshot_rgb_equal=True,
                                  final_frame=left[-1]["frame"])
    for kind in ["probe", "control"]:
        changes = [r for r in records["original_next_" + kind] if r["tag"] == "FIXTURE_X_ONLY"]
        assert len(changes) == 1 and changes[0]["x"] == "0204"
        end = records["original_end_" + kind]
        same_id = next(r for r in end if r["pc"] == "00:A01A")
        pointer = next(r for r in end if r["pc"] == "00:A070")
        assert same_id["x"] == "00FF" and same_id["scope"] == "0000"
        assert pointer["slots"].startswith("4EE01A4FE0")
        assert any(r["pc"] == "00:A0DE" for r in end)
        assert any(r["pc"] == "00:9FB0" for r in end)
        assert end[-1]["field"] == "0000" and end[-1]["depth"] == "00"
    return dict(
        status="PASS bounded next-root lifecycle and original fallback fixture",
        savestate_cpu_and_full_wram_roundtrip=True,
        target_root_fresh_scope=["0000", "5A00", "5A01"],
        same_numeric_id_original_resolution="00FF -> 1A:E04E..E04F with scope=0000",
        comparisons=comparisons,
        uninitialized_read_diagnostics={n: (out / n / "runner.log").read_text().count("Uninitialized memory read") for n in NAMES},
        limitations=["One NPC ID-redirection fixture; not natural travel to another NPC",
                     "Unmodified control ROM is resumed from a PoC-origin savestate",
                     "Some runs emitted core uninitialized-read diagnostics; no Lua exception; cause not established by this test",
                     "No interrupt/reentry/load/abort/other-map coverage or global RAM reservation",
                     "Unit 6 as a whole remains incomplete"],
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workspace", type=Path)
    ap.add_argument("--runs", type=Path)
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    workspace = args.workspace.resolve()
    out = (args.runs or workspace / "unit6_runs").resolve()
    original = workspace / "analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc"
    poc = workspace / "analysis/work/sheryl_event/connection_probe.sfc"
    source = workspace / "analysis/work/sheryl_event/ui_fixed_dialogue/state.mss"
    core = workspace / "recovery/runtime/base/analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so"
    runner = workspace / "analysis/work/runtime_restored/runner"
    for path, expected in [(original, SFC_HASH), (poc, POC_HASH), (source, SOURCE_HASH), (core, CORE_HASH)]:
        assert digest(path) == expected, str(path)
    identities = {"sfc_rom": SFC_HASH, "poc_rom": POC_HASH, "core": CORE_HASH,
                  "source_state": SOURCE_HASH, "runner": digest(runner),
                  "observer": digest(Path(__file__).with_name("unit6_lifecycle_probe.lua"))}
    if not args.verify_only:
        out.mkdir(parents=True, exist_ok=True)
        if (out / "execution.json").exists():
            raise RuntimeError("Use a fresh --runs directory to preserve earlier evidence")
        (out / "environment.json").write_text(json.dumps(identities, indent=2) + "\n")
        run_all(workspace, out, source, runner, original, poc)
    recorded = json.loads((out / "environment.json").read_text())
    assert recorded == identities, "Verifier inputs differ from the recorded execution environment"
    report = verify(out)
    report["identities"] = recorded
    report["files"] = {f"{n}/{name}": {"sha256": digest(out / n / name), "bytes": (out / n / name).stat().st_size}
                       for n in NAMES for name in ["trace.tsv", "state.mss", "ram.bin", "screen.png", "runner.log", "job.lua"]}
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
