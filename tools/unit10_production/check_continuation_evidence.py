#!/usr/bin/env python3
"""Recheck retained Unit10 evidence, without launching an emulator.

Default: rebuild the compact reports in memory and require exact agreement with
the published JSON. --write creates/replaces only those three compact reports.
Requires the private source artifacts at their recorded paths. No ROM, SRAM,
savestate, observer, or historical report is modified. Missing private inputs
are a verification failure, never a skipped pass. Uses explicit checks under -O.
The only subprocess is the pinned, inspected, no-emulator NPC-pair checker.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import sys

CANDIDATE = "ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b"
PREPARATION = "0f11ff9606b5c502491519055787cbcaf8fd606e84ba7b711d922780a10c5393"
COLD_OBSERVER = "00dae9630a7152f8cf7f1b142645212788f8a945813d4dff193a15d2712a9608"
PAIR_CHECKER = "d348c8ee0761ed3d653bc77a4edf6662c3385ea0cb47fde776f51381f5ce4f5c"
ORDER = ["prepare_native_save", "candidate_cold_load", "01_acceptance",
         "02_upper_tunnel", "03_east_bend", "04_native_slide", "05_exit_drain",
         "05_exit_drain_bound", "06_stairs_surface", "07_shore_approach",
         "08_normal_battle_menu", "09_weapon_check"]
EXPECTED = ["PREPARATION_NATIVE_SAVE", "COLD_LOAD_FIELD", "PASS_PREPARED_ENTRY_CASE",
            "PASS_SEGMENT", "PASS_SEGMENT", "STOP_NATIVE_PENDING", "STOP_OBSERVER_GUARD",
            "STOP_FIELD_TRANSITION_SETTLED", "STOP_FIELD_TRANSITION_SETTLED",
            "STOP_NATIVE_PENDING", "NATIVE_COMMAND_MENU_INSPECT", "NATIVE_WEAPON_MENU_INSPECT"]
READ_INPUT_APIS = {"addEventCallback", "addMemoryCallback", "createSavestate",
                  "getAccessCounters", "getState", "loadSavestate", "read",
                  "removeMemoryCallback", "reset", "setInput", "stop", "takeScreenshot"}
PUB = Path(__file__).resolve().parents[2]


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def sha(path):
    return digest(Path(path).read_bytes())


def read_json(path):
    return json.loads(Path(path).read_text())


def identity(path, expected=None):
    p = Path(path)
    need(p.is_file(), "Required private artifact missing: " + str(p))
    b = p.read_bytes()
    h = digest(b)
    if expected is not None:
        need(h == expected, "SHA-256 mismatch: " + str(p))
    return {"path": str(p), "bytes": len(b), "sha256": h}


def verify_identity(value):
    got = identity(value["path"], value["sha256"])
    if "bytes" in value:
        need(got["bytes"] == value["bytes"], "Size mismatch: " + value["path"])
    return got


def nested_identities(value):
    found = []
    if isinstance(value, dict):
        if "path" in value and "sha256" in value:
            found.append(verify_identity(value))
        for child in value.values():
            found.extend(nested_identities(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(nested_identities(child))
    return found


def ram(path):
    b = Path(path).read_bytes()
    need(len(b) == 0x20000, "WRAM size: " + str(path))
    return b


def word(b, offset):
    return int.from_bytes(b[offset:offset + 2], "little")


def boat(b):
    return b[0x1015:0x1019] + b[0x11b2:0x11b4]


def bag(b):
    return b[0x101d:0x1099]


def facts(b):
    return {"B8B9_hex": f"{b[0x10f9]:02X}", "B8": b[0x10f9] >> 4,
            "B9": b[0x10f9] & 15, "bag124_sha256": digest(bag(b)),
            "bag_empty": bag(b) == b"\xff" * 124, "boat6_hex": boat(b).hex(),
            "context18_zero": b[0x1ff00:0x1ff12] == bytes(18),
            "context_and_legacy66_zero": b[0x1ff00:0x1ff42] == bytes(66),
            "scope_zero": b[0x1ff10:0x1ff12] == bytes(2),
            "field_hp": word(b, 14), "field_max_hp": word(b, 16),
            "field_equipment30_all_FF": b[0x45:0x63] == b"\xff" * 30,
            "party_count": b[0x119d], "depth": b[0x129b], "mode": b[0x1684],
            "map_word_hex": f"{word(b, 0x15e0):04X}",
            "position_word_hex": f"{word(b, 0x100b):04X}"}


def sram_preservation(path, current):
    s = Path(path).read_bytes()
    need(len(s) == 8192, "SRAM size: " + str(path))
    checksum = sum(word(s, i) for i in range(0, 0x9fc, 2)) & 0xffff
    need(checksum == word(s, 0x9fc) and s[0x9fe:0xa00] == b"\xcd\xcd", "Slot-1 native checksum")
    need(s[0x8f9] == current[0x10f9], "Serialized B8/B9 preservation")
    need(s[0x81d:0x899] == bag(current), "Serialized bag preservation")
    need(s[0x815:0x819] + s[0x9b2:0x9b4] == boat(current), "Serialized boat preservation")
    return {"source_sram": identity(path), "slot": 1, "checksum_valid": True,
            "checksum_hex": f"{checksum:04X}", "B8B9_bag124_boat6_preserved": True,
            "layout": "WRAM1000..11FB maps to slot+0800..09FB; checksum at 09FC, CDCD at 09FE.",
            "comparison_scope": "B8/B9, 124 bag bytes and six boat bytes only; not whole SRAM equality."}


def observer_check(directory, pre):
    p = Path(directory)
    inputs = pre.get("inputs", pre)
    observer = Path(inputs["observer"]["path"])
    source = observer.read_text()
    calls = sorted(set(re.findall(r"emu\.(\w+)\s*\(", source)))
    job = Path(inputs["job"]["path"]).read_text()
    need(job.lstrip().startswith("return {"), "Literal job configuration required")
    need(not re.search(r"\b(?:dofile|loadfile|require|emu)\b", job), "Executable configuration rejected")
    cold = sha(observer) == COLD_OBSERVER
    need(set(calls) <= READ_INPUT_APIS | ({"write"} if cold else set()), "Unexpected observer emulator API")
    need("emu[" not in source and "emu [" not in source, "Dynamic emulator API unsupported")
    result = {"observer": identity(observer), "job": identity(inputs["job"]["path"]),
              "emulator_API_calls": calls, "CPU_setState_calls": 0,
              "method": "Pinned source inspection plus exact job and retained setup logs; no Lua execution."}
    if cold:
        need('mode="load"' in job and "fixture" not in job and "state" not in job, "Cold-load-only config")
        need(pre["cold_boot"] and not pre["state_restore"] and not pre["memory_injection"], "Cold-load contract")
        lines = (p / "setup.tsv").read_text().splitlines()
        need(all(line.split("\t")[1] == "NATIVE_RESULT_WRITE" for line in lines), "Observed fixture mutation")
        need(source.count("emu.write(") == 1, "Cold source writer count")
        result.update({"source_contains_dormant_fixture_writer": True,
                       "fixture_and_state_absent_from_job": True, "fixture_write_log_rows": 0,
                       "native_result_write_observation_rows": len(lines),
                       "claim": "Legacy fixture writer branches disabled for this exact load-only job. Native CPU writes are observations."})
    else:
        need("emu.write" not in source and "emu.setState" not in source, "Observer RAM/CPU write API")
        result.update({"source_contains_dormant_fixture_writer": False,
                       "claim": "No direct RAM/CPU write API in pinned observer; state restore and native inputs are disclosed."})
    if "capture" in inputs:
        capture = Path(inputs["capture"]["path"])
        code = capture.read_text()
        need(set(re.findall(r"emu\.(\w+)\s*\(", code)) <= READ_INPUT_APIS, "Capture helper mutates state")
        result["capture"] = identity(capture)
    return result


def case(directory, expected_rom, expected_diagnostics=0):
    p = Path(directory)
    pre = read_json(p / "preflight.json")
    run = read_json(p / "runtime.json")
    result = read_json(p / "result.json")
    inputs = pre.get("inputs", {k: v for k, v in pre.items() if isinstance(v, dict) and "sha256" in v})
    checked = {key: verify_identity(value) for key, value in inputs.items()}
    need(inputs["rom"]["sha256"] == expected_rom, "Unexpected ROM identity: " + str(p))
    manifest = run.get("files", run.get("artifacts"))
    need(isinstance(manifest, dict) and manifest, "Runtime artifact manifest absent")
    for name, entry in manifest.items():
        verify_identity(entry) if isinstance(entry, dict) else identity(p / name, entry)
        if isinstance(entry, dict):
            identity(p / name, entry["sha256"])
    need(run["exit_code"] == 0 and not run.get("timeout", False), "Runtime failure: " + str(p))
    diagnostics = ((p / "stdout.log").read_bytes() + (p / "stderr.log").read_bytes()).count(b"Uninitialized memory read")
    need(diagnostics == run["diagnostics"] == expected_diagnostics, "Diagnostic count mismatch")
    need(not pre.get("setup_mutations"), "Unexpected setup mutations")
    for key in ("setup_writes", "observer_RAM_CPU_writes"):
        if key in result:
            need(result[key] == 0, "Observer wrote state")
    return {"source": str(p), "preflight": identity(p / "preflight.json"),
            "runtime": identity(p / "runtime.json"), "result_identity": identity(p / "result.json"),
            "inputs": checked, "runtime_artifact_count": len(manifest),
            "runtime_artifact_manifest_sha256": digest(encode(manifest)),
            "all_recorded_runtime_artifact_hashes_verified": True,
            "exit_code": run["exit_code"], "timeout_recorded": run.get("timeout"),
            "diagnostics": diagnostics, "result": result,
            "observer_review": observer_check(p, pre),
            "final_ram": identity(p / "final.ram"), "final_mss": identity(p / "final.mss"),
            "endpoint": facts(ram(p / "final.ram"))}


def magic_report(root):
    m = root / "rs1-unit10-magic"
    status = read_json(m / "trajectory-status.json")
    need(status["candidate"] == CANDIDATE and status["status"] == "PAUSED_ORDINARY_ENEMY_NO_WEAPON_DECISION", "Trajectory status")
    recorded = {x["segment"]: x for x in status["segments"]}
    need(set(recorded) == set(ORDER), "Exact retained twelve-segment inventory")
    segments = []
    for i, name in enumerate(ORDER):
        c = case(m / name, PREPARATION if i == 0 else CANDIDATE)
        row = recorded[name]
        actual = c["result"].get("result", "PREPARATION_NATIVE_SAVE")
        need(actual == EXPECTED[i] == row["result"], "Retained result changed: " + name)
        need(c["result"]["frames"] == row["frames"], "Frame count changed")
        need(c["final_mss"]["sha256"] == row["output_mss_sha256"], "Trajectory MSS digest")
        need(c["inputs"]["rom"]["sha256"] == row["rom_sha256"], "Trajectory ROM digest")
        need(c["diagnostics"] == row["diagnostics"] and c["exit_code"] == row["exit_code"], "Trajectory runtime counters")
        for key in ("state", "sram"):
            need(c["inputs"].get(key, {}).get("sha256") == row[key + "_sha256"], "Trajectory source digest")
        if i >= 2:
            need(c["inputs"]["state"]["sha256"] == segments[-1]["final_mss"]["sha256"], "Broken chronological MSS chain")
            need(c["inputs"]["ram"]["sha256"] == segments[-1]["final_ram"]["sha256"], "Broken reference WRAM chain")
        c["segment"] = name
        segments.append(c)
    prepared = ram(m / "prepare_native_save/final.ram")
    cold = ram(m / "candidate_cold_load/final.ram")
    prep = segments[0]["result"]
    need(prep["saves"] == prep["save_returns"] == 1 and not prep["reset_requested"], "Separate native SAVE preparation")
    need(segments[1]["inputs"]["sram"]["sha256"] == sha(m / "prepare_native_save/final.sram"), "Unchanged preparation SRAM input")
    preservation = sram_preservation(m / "prepare_native_save/final.sram", cold)
    need(bag(prepared) == bag(cold) and boat(prepared) == boat(cold), "Preparation/load preservation")
    need(cold[0x10f9] == 0x10 and word(cold, 14) == 83 and word(cold, 16) == 110, "Unboosted starting field")
    for c in segments:
        f = c["endpoint"]
        need(f["field_hp"] == 83 and f["field_max_hp"] == 110 and f["field_equipment30_all_FF"], "Unboosted field values")
        need(f["boat6_hex"] == "e5061d3010ed" and f["context_and_legacy66_zero"], "Boat/context endpoint")
    for c in segments[2:]:
        need(c["endpoint"]["B8B9_hex"] == "20" and c["endpoint"]["bag_empty"], "Post-acceptance B8/bag endpoint")
    accepted = segments[2]["result"]
    need(accepted["counts"]["npc_calls"] == accepted["counts"]["npc_returns"] == 1 and accepted["returned_frame"] == 1387, "Bounded acceptance return")
    need((m / "01_acceptance/setup_writes.tsv").read_text().splitlines() == ["address\tbefore\tafter"], "Acceptance setup journal")
    need(read_json(m / "01_acceptance/job.json")["setup"] == [], "Acceptance setup configuration")
    final = ram(m / "09_weapon_check/final.ram")
    need(word(final, 0x1600e) == 83 and word(final, 0x16010) == 110 and word(final, 0x1700e) == 65, "Native battle endpoint HP")
    need(final[0x16045:0x16055] == b"\xff" * 16, "Eight native weapon records")
    for name in ("08_normal_battle_menu", "09_weapon_check"):
        observer = (m / name / "observer.lua").read_text()
        need("x.right=t>=10 and t<12" in observer and "a=false" in observer, "Menu inspection input")
        need(not re.search(r"\b(?:x|inp)\.a\s*=", observer), "No action confirmation input")
    need(segments[6]["result"]["frames"] == 0 and segments[6]["result"]["detail"] == "pending event at restore", "Zero-frame observer failure retained")
    pre = read_json(m / "01_acceptance/preflight.json")
    candidate_bytes = Path(pre["inputs"]["rom"]["path"]).read_bytes()
    for span in pre["exact_magic_source_ranges"]:
        need(digest(candidate_bytes[span["offset"]:span["offset"] + span["bytes"]]) == span["sha256"], "Owned Magic ROM span hash")
    return {"status": "VERIFIED_RETAINED_UNBOOSTED_PREFIX_ONLY", "candidate_sha256": CANDIDATE,
            "trajectory_status_identity": identity(m / "trajectory-status.json"),
            "chronological_order": ORDER, "preparation_ROM_is_separate": True,
            "same_candidate_from": "candidate_cold_load", "same_candidate_MSS_links_verified": 10,
            "segments": segments, "initial_SRAM_load_preservation": preservation,
            "acceptance_owned_ROM_ranges_checked": len(pre["exact_magic_source_ranges"]),
            "terminal": {"segment": "09_weapon_check", "field_and_battle_hp": 83,
                         "field_and_battle_max_hp": 110, "native_enemy0_hp": 65,
                         "weapon_records": 8, "weapon_record_bytes": 2, "all_weapon_records_FF": True,
                         "native_battle_entry_observed_in_segment08": 1,
                         "native_action_confirmed_by_observer": False,
                         "B8": 2, "B9": 0, "bag_empty": True, "context18_zero": True},
            "limits": ["Recovery, port arrival and B8=3 were not reached in this prefix.",
                       "No ordinary battle outcome is established; this is a command/weapon-menu stop.",
                       "Pre-start strengthening approval remains pending; none is implemented here.",
                       "Existing prepared input includes prior boat alignment; no fresh natural-story or stone-acquisition proof.",
                       "Preparation used its own recorded 0f11 ROM; only cold LOAD onward uses candidate ed4365.",
                       "STOP_NATIVE_PENDING and the zero-frame STOP_OBSERVER_GUARD are retained, not relabeled passes.",
                       "candidate_cold_load runtime omits a timeout field; exit code 0 is recorded, timeout=false is not invented.",
                       "No emulator run, new gameplay or release-readiness claim is made by this checker."],
            "preparation_and_route_script_identities": [identity(m / x) for x in ("prepare_walk.py", "run_case.py", "battle_watch.lua")]}


def save_report(root):
    s = root / "rs1-unit10-saves"
    saved = read_json(s / "checked-saves.json")
    need(saved["status"] == "BOUNDED_SAVE_CASES_VERIFIED", "Saved summary status")
    out = []
    for n, flag, diag in (("stage1_native_save", 0x1d, 16), ("stage2_cold_load", 0x2d, 0), ("stage3_cold_load", 0x3d, 0)):
        c = case(s / n, CANDIDATE, diag)
        old = saved["cases"][n]
        need(c["result"] == old["result"] and c["diagnostics"] == old["diagnostics"], "Saved summary result mismatch")
        b = ram(s / n / "final.ram")
        need(b[0x10f9] == flag and old["B8B9"] == f"{flag:02X}", "Save case B8/B9")
        need(digest(bag(b)) == old["bag_sha256"] and boat(b).hex() == old["boat_hex"], "Saved field summary")
        need(c["endpoint"]["context18_zero"] and old["transient18_zero"], "Save endpoint closed context")
        c["case"] = n
        if n == "stage1_native_save":
            source = ram(c["inputs"]["ram"]["path"])
            setup = ram(s / n / "setup.ram")
            need(source == setup, "Stage1 unmodified restored full WRAM")
            need(bag(source) == bag(b) and boat(source) == boat(b) and source[0x10f9] == b[0x10f9], "Stage1 roundtrip fields")
            need(source[0x45:0x63] == b[0x45:0x63], "Stage1 source/final equipment preservation")
            c["field_equipment_preservation"] = {"source_and_final_equal": True,
                                                  "WRAM_span": "0045..0062 inclusive",
                                                  "bytes": 30, "sha256": digest(b[0x45:0x63])}
            need(word(b, 14) == 522 and word(b, 16) == 110, "Stage1 fixture caveat")
            need(c["result"]["saves"] == c["result"]["save_returns"] == 1 and c["result"]["title_loads"] == 4, "Native SAVE/reset/LOAD")
            c["preservation"] = sram_preservation(s / n / "final.sram", b)
            need((s / n / "save_1_return.sram").read_bytes() == (s / n / "final.sram").read_bytes(), "SRAM unchanged after native SAVE")
            c["same_native_SAVE_SRAM_through_final_LOAD"] = True
        else:
            p = Path(c["inputs"]["sram"]["path"]).parent
            c["preservation"] = sram_preservation(p / "final.sram", b)
            source = ram(p / "final.ram")
            need(bag(source) == bag(b) and boat(source) == boat(b) and source[0x10f9] == b[0x10f9], "Historical source/current save fields")
            hist = read_json(p / "identity.json")
            original_inputs = [identity(path, h) for path, h in hist["inputs"].items()]
            hr = read_json(p / "result.json")
            need(hist["exit_code"] == 0 and hr["saves"] == hr["save_returns"] == 1 and hr["flagbyte"] == flag, "Historical native SAVE result")
            c["historical_native_save"] = {"identity": identity(p / "identity.json"), "inputs": original_inputs,
                                           "result": identity(p / "result.json"), "source_ram": identity(p / "final.ram"),
                                           "runtime_json_present": (p / "runtime.json").is_file(),
                                           "limit": "Source native-SAVE folder has no runtime.json artifact journal; identity inputs and actual source SRAM/RAM verified."}
            need(not c["historical_native_save"]["runtime_json_present"], "Historical availability changed; review claim")
        out.append(c)
    drive = case(root / "rs1-unit10-protection/drive_cold_load", CANDIDATE)
    need(drive["result"]["result"] == "COLD_LOAD_FIELD" and drive["result"]["frames"] == 639,
         "Drive source native LOAD result")
    need(drive["endpoint"]["B8B9_hex"] == "00" and drive["endpoint"]["context18_zero"], "Drive loaded endpoint")
    drive["preservation"] = sram_preservation(drive["inputs"]["sram"]["path"],
                                               ram(root / "rs1-unit10-protection/drive_cold_load/final.ram"))
    drive["scope_limit"] = "Untouched early Drive save; no immediate Magic preacceptance or reached-state claim. Runtime timeout field absent."
    return {"status": "VERIFIED_BOUNDED_SLOT1_SAVE_AND_NPC_PROTECTION", "candidate_sha256": CANDIDATE,
            "checked_saves_identity": identity(s / "checked-saves.json"), "save_cases": out,
            "untouched_Drive_cold_load": drive,
            "save_limits": saved["limits"],
            "save_script_identities": [identity(s / x) for x in ("run_cold_load.py", "run_saved_case.py", "source/menu_save.lua")],
            "npc_protection": pair_report(root)}


def pair_report(root):
    p = root / "rs1-unit10-protection/npc_pair"
    checker = identity(p / "check_pair.py", PAIR_CHECKER)
    snapshot = identity(PUB / "tools/unit10_production/check_npc_pair_snapshot.py", PAIR_CHECKER)
    snapshot["path"] = "tools/unit10_production/check_npc_pair_snapshot.py"
    proof = read_json(p / "corrected/compatibility.json")
    verified = nested_identities(proof)
    roms = [Path(proof["inputs"][k]["path"]).read_bytes() for k in ("original", "candidate", "historical_rom")]
    for span in proof["compatible_spans"]:
        for b in roms:
            need(digest(b[span["offset"]:span["end"]]) == span["sha256"], "Native migration ROM closure")
    checks = [case(p / "corrected" / name, proof["inputs"][name]["sha256"]) for name in ("original", "candidate")]
    for c in checks:
        need(c["result"]["frames"] == 5 and c["result"]["result"] == "PASS_BOUNDED_NPC_DELEGATION", "Native pair result")
    outputs = []
    for optimize in (False, True):
        command = [sys.executable, "-B"] + (["-O"] if optimize else []) + [str(p / "check_pair.py")]
        process = subprocess.run(command, capture_output=True, timeout=60, check=False)
        need(process.returncode == 0 and not process.stderr, "Saved native-pair checker failed: " + process.stderr.decode(errors="replace"))
        outputs.append(process.stdout)
    need(outputs[0] == outputs[1], "Native pair normal/-O mismatch")
    result = json.loads(outputs[0])
    need(result == read_json(p / "pair.json"), "Saved pair report differs from recomputation")
    boundaries = []
    for row in result["common_boundary_rows"]:
        row = dict(row)
        live = bytes.fromhex(row.pop("live"))
        row.update(live_stack_bytes=len(live), live_stack_sha256=digest(live))
        boundaries.append(row)
    failure = read_json(p / "retained_failure.json")
    need(failure["result"] == read_json(p / "original/result.json") and failure["result"]["result"] == "FAIL", "Retained prior pair failure")
    # The prior unsuccessful attempt's complete recorded runtime journal is checked too.
    prior = read_json(p / "original/runtime.json")
    for name, item in prior["artifacts"].items():
        verify_identity(item)
        identity(p / "original" / name, item["sha256"])
    return {"status": result["status"], "saved_checker": checker,
            "unchanged_published_checker_snapshot": snapshot,
            "snapshot_usage": "Exact source copy. To execute separately, place it alongside private corrected/ and original/ evidence directories; recorded private input paths must exist. It launches no emulator. The continuation checker executes the matching private original and checks this snapshot has the same pinned hash.",
            "checker_stdout_sha256": digest(outputs[0]), "normal_and_optimized_identical": True,
            "saved_pair_report": identity(p / "pair.json"), "compatibility": identity(p / "corrected/compatibility.json"),
            "compatibility_input_identities": verified, "compatible_ROM_spans_checked": len(proof["compatible_spans"]),
            "runs": checks, "common_boundary_rows_without_raw_stack": boundaries,
            "CPU_full_A_P_DP_DB_S_and_live_stack_equal": result["CPU_full_A_P_DP_DB_S_and_live_stack_equal"],
            "non_stack_WRAM_equal": result["non_stack_WRAM_equal"], "protected_WRAM_equal": result["protected_WRAM_equal"],
            "explained_dead_stack_differences": result["dead_stack_differences"],
            "prior_failure": {"identity": identity(p / "retained_failure.json"), "result": failure["result"],
                              "runtime_identity": identity(p / "original/runtime.json"), "artifact_count_verified": len(prior["artifacts"]),
                              "causal_correction_identity": identity(p / "corrected/correction.json")},
            "instruction_count_limit": result["instruction_count"], "SRAM_comparison": result["SRAM_comparison"],
            "scope": result["scope"], "limits": result["limitations"], "claim": result["claim"]}


def lineage_report(root):
    p = root / "rs1-unit10-saves/input_audit.json"
    a = read_json(p)
    identities = nested_identities(a)
    ids = a["identities"]
    aligned = ram(ids["aligned_ram"]["path"])
    before = ram(ids["prealignment_ram"]["path"])
    landed = ram(ids["native_landed_ram"]["path"])
    changes = [i for i, (x, y) in enumerate(zip(before, aligned)) if x != y]
    need(changes == [0x11b2, 0x11b3], "Exact historical boat alignment changes")
    need(boat(aligned) == boat(landed) and before[0x11b2:0x11b4] == bytes.fromhex("67dc") and aligned[0x11b2:0x11b4] == bytes.fromhex("10ed"), "Historical boat alignment")
    need(aligned[:0x1000] == before[:0x1000], "Character stats/equipment unchanged by alignment")
    need(facts(aligned)["field_hp"] == 83 and facts(aligned)["field_max_hp"] == 110, "Unboosted audited source")
    roms = {name: Path(ids[name]["path"]).read_bytes() for name in ("original_rom", "candidate_rom")}
    for span in a["native_setter_comparisons"]:
        lo, hi = int(span["file_start"], 16), int(span["file_end_exclusive"], 16)
        for name, field in (("original_rom", "original_sha256"), ("candidate_rom", "candidate_sha256")):
            need(digest(roms[name][lo:hi]) == span[field], "Native boat setter bytes")
        need(roms["original_rom"][lo:hi] == roms["candidate_rom"][lo:hi], "Native boat setters changed")
    historical = a["historical_boat_provenance"]
    need(not historical["departure_observer_retained"], "Historical observer availability claim")
    departure_identity = read_json(historical["departure_identity"]["path"])
    missing_observer_paths = [path for path, h in departure_identity["inputs"].items()
                              if h == historical["recorded_missing_observer_sha256"]]
    need(len(missing_observer_paths) == 1 and not Path(missing_observer_paths[0]).is_file(),
         "Historical observer source availability changed; review evidence limit")
    # A missing recorded observer body remains a limit; its digest is not proof of its contents.
    return {"status": "VERIFIED_EXISTING_INPUT_LINEAGE_WITH_HISTORICAL_GAPS", "audit_identity": identity(p),
            "source_audit_status": a["status"], "source_status_time_note": "Audit predates the separately retained native-save preparation; it is not the current trajectory status.",
            "verified_private_identities": identities, "initial_alignment": a["initial_alignment"],
            "aligned_endpoint": facts(aligned), "native_setter_ranges_verified": len(a["native_setter_comparisons"]),
            "native_setter_comparisons": a["native_setter_comparisons"],
            "missing_historical_departure_observer": {"body_available": False,
                 "recorded_private_source_path": missing_observer_paths[0],
                 "present_at_recorded_path": False,
                 "recorded_sha256_only": historical["recorded_missing_observer_sha256"],
                 "consequence": "Cannot independently audit the historical departure observer or establish a complete six-address runtime writer journal."},
            "historical_boat_provenance_limits": historical["limits"],
            "no_natural_story_or_fresh_same_candidate_boat_generation_claim": True,
            "drive_saved_input": {"identity": ids["drive_sram"], "slots": a["drive_check"]["slots"],
                                  "assessment": a["drive_check"]["assessment"],
                                  "limit": "Historical Drive inventory is reported by the pinned audit; no live Drive re-query in this checker."}}


def build(root):
    reports = {"UNIT10_MAGIC_PREFIX_2026-10-06.json": magic_report(root),
               "UNIT10_SAVE_PROTECTION_2026-10-06.json": save_report(root),
               "UNIT10_MAGIC_INPUT_LINEAGE_2026-10-06.json": lineage_report(root)}
    for report in reports.values():
        report["schema"] = "unit10-compact-continuation-evidence-v1"
        report["checker_identity"] = identity(__file__)
        report["checker_identity"]["path"] = "tools/unit10_production/check_continuation_evidence.py"
        report["recheck_scope"] = {"emulator_launches": 0, "game_artifact_mutations": 0, "Git_actions": 0,
                                  "binary_publications": 0, "private_sources_required": True,
                                  "not_a_full_trajectory_or_release_PASS": True}
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=PUB.parent)
    parser.add_argument("--output-root", type=Path, default=PUB / "research/evidence")
    parser.add_argument("--write", action="store_true", help="Write compact JSON only; otherwise verify existing exact bytes")
    args = parser.parse_args()
    reports = build(args.source_root.resolve())
    if args.write:
        args.output_root.mkdir(parents=True, exist_ok=True)
    files = []
    for name, report in reports.items():
        data = encode(report)
        destination = args.output_root / name
        if args.write:
            destination.write_bytes(data)
        else:
            need(destination.read_bytes() == data, "Published evidence differs: " + str(destination))
        files.append({"file": name, "bytes": len(data), "sha256": digest(data)})
    print(json.dumps({"status": "VERIFIED_BOUNDED_EVIDENCE_WITH_LIMITATIONS", "files": files,
                      "Magic_segments": 12, "candidate_prefix_segments": 11, "save_cases": 3,
                      "untouched_Drive_cold_load_cases": 1,
                      "native_pair_checker_normal_and_O_identical": True,
                      "emulator_launches": 0, "whole_trajectory_complete": False}, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "FAIL_CLOSED", "error": str(error)}, sort_keys=True), file=sys.stderr)
        sys.exit(1)
