#!/usr/bin/env python3
"""Read-only, standard-library audit of an existing Unit10 evidence tree.

Does not execute the builder, emulator, observers, or ROM. Outputs JSON only.
Pass the Unit10 directory (or its parent) as workroot. Missing evidence is a
limitation, never an inferred pass. A nonzero exit means a contradictory check.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

CANDIDATE = "ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b"
ORIGINAL = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
SEED = bytes.fromhex("08 C22048 E220 AF101200 8F08FF7F AF111200 290F 8F09FF7F C2206828 A9A5 8F04FF7F 6B")
EQUIPMENT = bytes([255,255,129,1,255,255,255,255,255,255,255,255,255,255,4,15,8,0,255,255,255,255,255,255,255,255,255,255,255,255])
FIRST_PCS = {0x1760: "04:8024", 0x1761: "04:8024"} | {
    a: f"01:{0xd105 + ((a-0xa4e2)//2)*8:04X}" for a in range(0xa4e2, 0xa4f0)
}
BOUNDARIES = {"CHOICE_WAIT", "CONVERSATION_RETURN", "PRIVATE_CALL", "STARTUP", "BATTLE",
              "CLEANUP", "NPC_KEEP", "PRIVATE_RETURN", "AWARD", "STORAGE", "FIELD_RETURN",
              "CONSOLE_RESET", "RESET", "LOAD_RETURN_4", "LOAD_RETURN_8"}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest(path: Path) -> str:
    return sha(path.read_bytes())


def read_json(path: Path):
    return json.loads(path.read_text())


def tsv(path: Path):
    return [line.split("\t") for line in path.read_text().splitlines() if line] if path.exists() else []


def trace_rows(path: Path):
    return [{"frame": int(p[0]), "tag": p[1], **dict(x.split("=", 1) for x in p[2:] if "=" in x)}
            for p in tsv(path)]


def word(ram: bytes, addr: int):
    return int.from_bytes(ram[addr:addr + 2], "little")


def region(ram: bytes, addr: int, size: int):
    return ram[addr:addr + size].hex().upper()


def lo_offset(pc: str):
    bank, addr = (int(s, 16) for s in pc.split(":"))
    return (bank & 0x7f) * 0x8000 + (addr & 0x7fff)


class Checks:
    def __init__(self):
        self.errors = []
        self.count = 0

    def check(self, cond, message):
        self.count += 1
        if not cond:
            self.errors.append(message)
        return bool(cond)


def original_path(root: Path, explicit):
    if explicit:
        return Path(explicit)
    pre = root / "runs/original_talk/preflight.json"
    if pre.exists():
        return Path(read_json(pre)["inputs"]["rom"]["path"])
    return root / "original.sfc"


def audit_build(root: Path, original: Path, c: Checks):
    manifest = read_json(root / "build-v4/build.json")
    rom = (root / "build-v4/candidate.sfc").read_bytes()
    c.check(sha(rom) == CANDIDATE == manifest["sha256"], "build-v4 candidate hash")
    c.check(len(rom) == 0x200000 == manifest["bytes"], "candidate length")
    c.check(rom[0x108400:0x108400 + len(SEED)] == SEED, "RNG seed bytes must read $001210/$001211, mask high nibble")
    ranges = manifest["owned_ranges"]
    coverage = bytearray(len(rom))
    for p in ranges:
        a, b = p["start"], p["end"]
        c.check(0 <= a < b <= len(rom) and b-a == p["bytes"], "owned range bounds: " + p["owner"])
        c.check(not any(coverage[a:b]), "overlapping owned range: " + p["owner"])
        coverage[a:b] = b"\1" * (b-a)
        c.check(sha(rom[a:b]) == p["data_sha256"], "owned data hash: " + p["owner"])
    reserved = sum(p["bytes"] for p in ranges if p["start"] >= 0x100000)
    c.check(reserved == 35972 == manifest["expansion_reserved_bytes"], "expansion reservation total")
    c.check(all(covered or byte == 0xff for covered, byte in zip(coverage[0x100000:], rom[0x100000:])),
            "unowned expansion byte is not FF")
    forbidden = []
    for p in ranges:
        if p["start"] >= 0x100000 and not any(t in p["owner"] for t in ("data", "palette", "image", "sequence", "script", "cost", "definition")):
            block = rom[p["start"]:p["end"]]
            for addr in range(0xff20, 0xff42):
                if addr.to_bytes(2, "little") + b"\x7f" in block:
                    forbidden.append(p["owner"])
    c.check(not forbidden, "legacy long-address literal in classified executable owned range")
    result = {"sha256": sha(rom), "bytes": len(rom), "expansion_reserved_bytes": reserved,
              "owned_range_count": len(ranges), "legacy_literal_scan_hits": len(forbidden),
              "rng_seed_source": "$001210 low byte; $001211 & 0x0F high byte",
              "repeated_candidate_hashes": {}, "source_tree_sha256": {}}
    for d in ("build-v4-repeat", "build-v4-optimized"):
        p = root / d / "candidate.sfc"
        if p.exists():
            result["repeated_candidate_hashes"][d] = digest(p)
            c.check(digest(p) == CANDIDATE, d + " output differs")
    for p in sorted((root / "source").rglob("*.py")):
        result["source_tree_sha256"][str(p.relative_to(root))] = digest(p)
    if original.exists():
        src = original.read_bytes()
        c.check(sha(src) == ORIGINAL == manifest["original_sha256"], "original identity")
        diffs = [i for i, (a, b) in enumerate(zip(src, rom)) if a != b]
        c.check(len(src) == 0x100000, "original length")
        c.check(len(diffs) == 89 == manifest["original_changed_bytes"], "original changed-byte count")
        c.check([f"{i:06X}" for i in diffs] == manifest["original_changed_offsets"], "original changed-offset manifest")
        c.check(all(coverage[i] or 0x7fdc <= i < 0x7fe0 for i in diffs), "unowned original change")
        c.check(rom[0x2184:0x2188] == src[0x2184:0x2188], "original A184 bytes")
        for p in ranges:
            a,b=p["start"],p["end"]
            preimage = src[a:b] if a < 0x100000 else b"\xff" * (b-a)
            c.check(sha(preimage) == p["preimage_sha256"], "owned preimage hash: " + p["owner"])
        source_pcs = sorted(set(FIRST_PCS.values()) | {"00:81B0"})
        for pc in source_pcs:
            off = lo_offset(pc)
            c.check(rom[off:off+8] == src[off:off+8], "observed original diagnostic/clear PC changed: " + pc)
        result.update(original_sha256=sha(src), original_changed_bytes=len(diffs), original_preimages_verified=True,
                      original_A184_restored=True, diagnostic_and_cold_clear_pcs_unchanged=source_pcs)
    else:
        result.update(original_sha256_expected=ORIGINAL, original_preimages_verified=False,
                      limitation="Original ROM unavailable; original diff/preimage claims are not independently verified.")
    return result


def audit_fixture(d: Path, pre, ram, rows, c: Checks):
    fixture = pre["cfg"].get("fixture")
    log = tsv(d / "setup.tsv")
    writes = [p for p in log if p[1] != "NATIVE_RESULT_WRITE"]
    if not fixture:
        c.check(not writes, d.name + ": undeclared fixture writes")
        return {"declared": False, "recorded_fixture_writes": len(writes),
                "absence_scope": "Recorded setup writes only; missing observer snapshots limit source audit."}
    allowed_labels = {"existing_equipment_recipe", "existing_combat_recipe", "existing_combat_rng"}
    c.check(fixture in ("legacy_victory", "legacy_escape"), d.name + ": unknown declared fixture")
    c.check(pre.get("memory_injection") is True, d.name + ": fixture must declare memory injection")
    c.check(all(p[1] in allowed_labels for p in writes), d.name + ": unknown fixture label")
    eq = {0x45+i: b for i,b in enumerate(EQUIPMENT)}
    combat = {0x16054: 15, 0x1ff08: 83, 0x1ff09: 9}
    for a,v in [(0x1600e,999), (0x16010,999), (0x1700e,50 if fixture == "legacy_victory" else 40000)]:
        combat[a],combat[a+1] = v & 255, v >> 8
    for k in range(8):
        combat[0x16016+k] = combat[0x1601e+k] = 4 if k == 3 else 99
    eqlog = [p for p in writes if p[1] == "existing_equipment_recipe"]
    colog = [p for p in writes if p[1] in ("existing_combat_recipe", "existing_combat_rng")]
    def recorded(log):
        return {int(p[2],16): int(p[4],16) for p in log}
    c.check(len(eqlog) == len(eq) and recorded(eqlog) == eq, d.name + ": equipment recipe/write whitelist")
    c.check(len(colog) == len(combat) and recorded(colog) == combat, d.name + ": combat recipe/write whitelist")
    c.check(not ({0x10f9, 0x15f2, 0x15f3} & (set(eq) | set(combat))), d.name + ": result or persistent event flag fixture mutation")
    checks = {}
    for name, expected, selected in [("equipment", eq, eqlog), ("combat_fixture", combat, colog)]:
        before, after = ram.get("before_" + name), ram.get("after_" + name)
        if before is not None:
            c.check(all(before[int(p[2],16)] == int(p[3],16) for p in selected), d.name + ": setup before values: " + name)
        if before is not None and after is not None:
            simulated=bytearray(before)
            for a,v in expected.items():
                simulated[a]=v
            changed=[i for i,(a,b) in enumerate(zip(before,after)) if a!=b]
            exact = c.check(bytes(simulated)==after, d.name + ": unwhitelisted immediate snapshot delta: " + name)
            checks[name]={"immediate_diff_verified":exact,"changed_bytes":len(changed),
                          "changed_addresses":[f"{a:05X}" for a in changed]}
        else:
            checks[name]={"immediate_diff_verified":False,"limitation":"Missing " + ("before" if before is None else "after") + " snapshot; write whitelist/log alone is not an exact RAM-diff proof."}
    before = ram.get("before_combat_fixture")
    after = ram.get("after_combat_fixture")
    if before and after:
        c.check(word(before,0x1700e)==40000 and word(before,0x17010)==40000, d.name + ": initialized enemy must begin at current=max 40000")
        c.check(word(after,0x17010)==40000, d.name + ": max enemy HP fixture change")
        c.check(before[0x1ff04:0x1ff07]==b"\xa5\1\x09", d.name + ": initialized ownership before fixture")
        c.check(before[0x45:0x63]==EQUIPMENT, d.name + ": later equipment values")
        initial=ram.get("before_equipment")
        if initial:
            for a,n,label in ((0x101d,124,"bag"),(0x10f9,1,"B8B9"),(0x100b,2,"field coordinates"),(0x15e0,2,"field map")):
                c.check(initial[a:a+n]==before[a:a+n],d.name+": equipment-to-combat preserved "+label)
    return {"declared":True,"name":fixture,"recorded_fixture_writes":len(writes),
            "equipment_writes":len(eqlog),"combat_writes":len(colog),"snapshot_checks":checks,
            "enemy_before_current_max":[word(before,0x1700e),word(before,0x17010)] if before else None,
            "enemy_after_current_max":[word(after,0x1700e),word(after,0x17010)] if after else None,
            "limitation":"Boosted party/equipment and fixed private RNG. Victory additionally lowers current enemy HP to 50; max HP remains 40000. This is a fixture-assisted outcome, not a full-strength natural victory."}


def audit_case(d: Path, c: Checks):
    pre = read_json(d / "preflight.json")
    if not (d / "result.json").exists() or not (d / "runtime.json").exists():
        return {"complete":False,"classification":"INCOMPLETE_EVIDENCE","candidate_sha256":pre["inputs"]["rom"]["sha256"]}
    prehash=digest(d/"preflight.json")
    result=read_json(d/"result.json")
    runtime=read_json(d/"runtime.json")
    limits=[]
    hashes={}
    for name, expected in runtime["files"].items():
        p=d/name
        c.check(p.exists(), d.name+": missing runtime-manifest file "+name)
        if p.exists():
            hashes[name]=digest(p)
            c.check(hashes[name]==expected,d.name+": runtime file hash "+name)
    hashes["runtime.json"]=digest(d/"runtime.json")
    c.check(runtime["exit_code"]==0 and runtime["timeout"] is False,d.name+": incomplete runner termination")
    if pre["cfg"].get("state"):
        c.check(pre["cold_boot"] is False and pre["state_restore"] is True,d.name+": continuation must declare state restoration")
        limits.append("Same-ROM continuation from the fixture-assisted victory snapshot, not an independent cold/SRAM-load revisit.")
    else:
        c.check(pre["cold_boot"] is True and pre["state_restore"] is False,d.name+": not declared cold/no-restore")
    observer=d/"observer.lua"
    observer_ok=observer.exists() and digest(observer)==pre["inputs"]["observer"]["sha256"]
    if observer.exists():
        c.check(observer_ok,d.name+": observer snapshot hash")
    else:
        limits.append("Historical observer source snapshot missing; preflight hash retained, current observer is not substituted.")
    c.check(digest(d/"job.lua")==pre["inputs"]["job"]["sha256"],d.name+": job hash")
    external_inputs={}
    for name in ("core", "runner", "sram"):
        p=Path(pre["inputs"][name]["path"])
        external_inputs[name]="verified" if p.exists() else "unavailable_recorded_hash_only"
        if p.exists():
            c.check(digest(p)==pre["inputs"][name]["sha256"],d.name+": external input identity: "+name)
    # Resolve local ROM without trusting absolute paths after evidence relocation.
    romtag=Path(pre["inputs"]["rom"]["path"]).parent.name
    local_rom=d.parent.parent/romtag/"candidate.sfc"
    if local_rom.exists():
        c.check(digest(local_rom)==pre["inputs"]["rom"]["sha256"],d.name+": run ROM hash")
    rows=trace_rows(d/"trace.tsv")
    groups={tag:[r for r in rows if r["tag"]==tag] for tag in {r["tag"] for r in rows}}
    first=lambda tag: groups.get(tag,[None])[0]
    c.check(bool(rows) and rows[-1]["tag"]==result["result"],d.name+": terminal trace/result disagreement")
    c.check(rows[-1]["frame"]==result["frames"],d.name+": terminal frame disagreement")
    observed_counts=Counter(r["tag"] for r in rows[:-1])
    for tag,count in result["counts"].items():
        if tag!="DEFEAT":
            c.check(observed_counts[tag]==count,d.name+": trace/count disagreement: "+tag)
    ram={p.stem:p.read_bytes() for p in d.glob("*.ram")}
    for name,data in ram.items():
        c.check(len(data)==0x20000,d.name+": RAM capture size: "+name)
    final=ram.get("final")
    c.check(final is not None,d.name+": missing final RAM")
    if final is None:
        return {"complete":False,"classification":"MISSING_FINAL_RAM","limitations":limits}
    c.check(region(final,0x1ff10,2)==result["scope"],d.name+": final scope mismatch")
    c.check(final[0x10f9]==result["B8B9"],d.name+": final B8B9 mismatch")
    c.check(region(final,0x15f2,2)==rows[-1]["result"],d.name+": native result trace/RAM mismatch")
    for tag in ("CONVERSATION_RETURN","PRIVATE_CALL","PRIVATE_RETURN","BATTLE","NPC_KEEP"):
        r=first(tag)
        if r and tag in ram:
            for key,addr,size in (("depth",0x129b,1),("slot",0x129c,8),("scope",0x1ff10,2),("context",0x1ff00,16),("result",0x15f2,2),("B8B9",0x10f9,1)):
                c.check(region(ram[tag],addr,size)==r[key],d.name+": "+tag+" "+key+" trace/RAM mismatch")
    loaded=ram.get("loaded_4",ram.get("loaded",ram.get("continuation")))
    continuation_verified=None
    if pre["cfg"].get("state"):
        stated=Path(pre["cfg"]["state"])
        source=d.parent/stated.parent.name/stated.name
        source_pre=d.parent/stated.parent.name/"preflight.json"
        source_ram=source.with_suffix(".ram")
        c.check(source.exists() and digest(source)==pre["resume_state_sha256"],d.name+": continuation savestate identity")
        c.check(source_pre.exists() and read_json(source_pre)["inputs"]["rom"]["sha256"]==pre["inputs"]["rom"]["sha256"],d.name+": restored snapshot ROM identity")
        continuation_verified=c.check(source_ram.exists() and ram.get("continuation")==source_ram.read_bytes(),d.name+": initial continuation RAM is not source final RAM")
    bagdiff=[]
    if loaded:
        bagdiff=[{"slot":i,"before":region(loaded,0x101d+2*i,2),"after":region(final,0x101d+2*i,2)} for i in range(62) if loaded[0x101d+2*i:0x101f+2*i]!=final[0x101d+2*i:0x101f+2*i]]
    legacy=tsv(d/"legacy.tsv")
    unexpected=[p for p in legacy if p[4]!="00:81B0" or not (0x1ff20 <= (int(p[2],16)&0x1ffff) <= 0x1ff41)]
    c.check(not unexpected,d.name+": legacy access outside original cold-clear PC")
    diagnostic_bytes=(d/"stdout.log").read_bytes()+(d/"stderr.log").read_bytes()
    diag=diagnostic_bytes.count(b"Uninitialized memory read")
    c.check(diag==runtime["diagnostics"],d.name+": diagnostic count mismatch")
    reads=tsv(d/"first_reads.tsv")
    sheryl=first("SHERYL")
    pc_ok=bool(reads) and all(int(p[1],16) in FIRST_PCS and p[3]==FIRST_PCS[int(p[1],16)] for p in reads)
    read_set={int(p[1],16) for p in reads}
    if reads:
        c.check(pc_ok and read_set==set(FIRST_PCS) and len(reads)==16,d.name+": sampled first-read attribution")
        c.check(all(p[4]=="writes=0" and p[5]=="prior=none" for p in reads),d.name+": first reads already written")
        if sheryl:
            c.check(all(int(p[0])<sheryl["frame"] for p in reads),d.name+": sampled diagnostic read after Sheryl")
    elif not pre["cfg"].get("state"):
        limits.append("No sampled first_reads.tsv; diagnostic PCs/values cannot be attributed independently for this run.")
    root=first("CONVERSATION_RETURN")
    private=first("PRIVATE_CALL")
    startup=first("STARTUP")
    battle=first("BATTLE")
    lifetime=tsv(d/"lifetime.tsv")
    boundary={}
    if private:
        c.check(root is not None,d.name+": private call without root return")
        if root:
            c.check(rows.index(root)<rows.index(private),d.name+": private call before root return")
            c.check(root["depth"]=="00" and root["slot"]=="53BA2253BA000000" and root["scope"]=="5A04",d.name+": accepted root finish state")
        c.check(private["depth"]=="00" and private["scope"]=="0000" and private["context"]=="00"*16,d.name+": private call boundary ownership")
        cleared=[p for p in lifetime if int(p[0])==private["frame"] and (int(p[1],16)&0x1ffff) in (0x1ff10,0x1ff11) and int(p[2],16)==0 and p[3] in ("21:B0F1","21:B0F5")]
        c.check({int(p[1],16)&0x1ffff for p in cleared}=={0x1ff10,0x1ff11},d.name+": scope clear before private call")
        boundary["root_finished_before_private_call"]=True
    if battle:
        c.check(private is not None and startup is not None,d.name+": battle missing ownership boundaries")
        if startup and private:
            c.check(rows.index(private)<rows.index(startup)<rows.index(battle),d.name+": private/startup/battle order")
            c.check(startup["scope"]=="0000" and startup["depth"]=="00",d.name+": startup root scope/depth")
            context=bytes.fromhex(startup["context"])
            c.check(context[0]==1 and context[2]==0xc7 and context[3]==9 and context[7]==1,d.name+": startup pending token")
            c.check(startup["music"][2:4]=="30",d.name+": Song30 request at startup")
        context=bytes.fromhex(battle["context"])
        c.check(battle["scope"]=="0000" and battle["depth"]=="00" and context[2]==0 and context[4:8]==b"\xa5\1\x09\0",d.name+": battle ownership/token consumption")
        seed_writes=[(i,p) for i,p in enumerate(lifetime) if int(p[0])==battle["frame"] and p[3] in ("21:840E","21:8418","21:8422")]
        c.check(len(seed_writes)==3 and [(int(p[1],16)&0x1ffff,p[3]) for _,p in seed_writes]==[(0x1ff08,"21:840E"),(0x1ff09,"21:8418"),(0x1ff04,"21:8422")],d.name+": seed low/high must be written before A5 ownership marker")
        if len(seed_writes)==3:
            c.check([int(p[2],16) for _,p in seed_writes]==[context[8],context[9],0xa5],d.name+": seed lifetime values versus battle context")
        seedram=ram.get("BATTLE",ram.get("before_equipment"))
        if seedram:
            c.check(seedram[0x1ff08]==seedram[0x1210] and seedram[0x1ff09]==(seedram[0x1211]&15),d.name+": private seed differs from initialized $1210/11")
            boundary["rng_native_1210_1211"]=region(seedram,0x1210,2)
            boundary["rng_private_ff08_ff09"]=region(seedram,0x1ff08,2)
        else:
            limits.append("No battle-entry RAM snapshot to compare private seed with native $1210/11.")
        boundary.update(scope_zero_before_native_battle=True,pending_consumed=True,song30_at_startup=True)
    fixture=audit_fixture(d,pre,ram,rows,c)
    mode=pre["cfg"]["mode"]
    classification=result["result"]
    if d.name=="accept_v3":
        classification="INCOMPLETE_OLD_OBSERVER_ACCEPT_ATTEMPT"
        c.check(result["result"]=="FRAME_LIMIT" and battle is None,d.name+": historical accept-v3 classification")
        limits.append("FRAME_LIMIT is not successful battle acceptance. Supplied historical explanation: the old observer stopped A after choice; missing historical source prevents this checker from independently verifying that cause.")
    elif d.name=="original_talk":
        classification="ORIGINAL_NO_ENTRY_CONTROL_ONLY"
        c.check(result["result"]=="FRAME_LIMIT" and not sheryl and not battle and not first("NPC_CONTACT"),d.name+": original control unexpectedly entered event")
        c.check(not bagdiff and loaded is not None and final[0x10f9]==loaded[0x10f9],d.name+": original no-entry control state changes")
        limits.append("No NPC event entry observed; this does not prove original Sheryl conversation compatibility.")
    elif result["result"]=="DEFEAT_RESET":
        classification="NATURAL_DEFEAT_RESET"
        c.check(battle is not None and len(groups.get("RESET",[]))>=2 and not first("PRIVATE_RETURN"),d.name+": defeat/reset evidence")
        c.check(region(final,0x1ff00,18)=="00"*18,d.name+": defeat transient context not cleared")
        limits.append("Run was named escape but reached defeat/reset. Post-reset B8B9/bag are volatile reset RAM, not persistent-save or escape evidence.")
    elif pre["cfg"].get("fixture")=="legacy_victory" and result["result"]=="FIELD_RETURN":
        classification="FIXTURE_ASSISTED_VICTORY_RETURN"
        c.check(word(final,0x15f2)==1 and first("STORAGE") is not None,d.name+": victory native result/storage")
        c.check(loaded is not None and final[0x10f9]==((loaded[0x10f9]&15)|16),d.name+": victory B8B9 stage")
        free=next((i for i in range(62) if loaded[0x101d+2*i]==255 or loaded[0x101e+2*i]==0),None) if loaded else None
        c.check(len(bagdiff)==1 and bagdiff[0]["slot"]==free and bagdiff[0]["after"]=="E401",d.name+": exact first-free reward bag change")
    elif pre["cfg"].get("fixture")=="legacy_escape" and result["result"]=="FIELD_RETURN":
        classification="FIXTURE_ASSISTED_ESCAPE_RETURN"
        c.check(word(final,0x15f2)==0x100 and first("PRIVATE_RETURN") is not None and first("CLEANUP") is not None,d.name+": escape native return")
        c.check(first("STORAGE") is None and not bagdiff and loaded is not None and final[0x10f9]==loaded[0x10f9],d.name+": escape reward/bag preservation")
        c.check(word(final,0x1700e)==40000 and word(final,0x17010)==40000,d.name+": escape enemy HP")
    elif result["result"]=="INTERRUPTED_COLD_LOAD_FIELD":
        classification="RESET_AND_NATIVE_RELOAD"
        c.check(first("CONSOLE_RESET") is not None and result["loads"]==8 and "loaded_8" in ram,d.name+": reset/reload evidence")
        c.check(region(final,0x1ff00,18)=="00"*18 and not bagdiff and loaded is not None and final[0x10f9]==loaded[0x10f9],d.name+": reset/reload cleared ownership/preserved SRAM state")
        if mode=="reset_pending":
            c.check(private is not None and startup is None and battle is None,d.name+": pending reset crossed startup")
            c.check(bytes.fromhex(first("CONSOLE_RESET")["context"])[2]==0xc7,d.name+": reset did not interrupt the pending token")
        elif mode=="reset_battle":
            c.check(battle is not None and bytes.fromhex(first("CONSOLE_RESET")["context"])[4:7]==b"\xa5\1\x09",d.name+": reset did not interrupt owned battle")
    elif mode=="load" and result["result"]=="COLD_LOAD_FIELD":
        classification="COLD_NATIVE_LOAD_FIELD_ONLY"
        c.check(sheryl is None and battle is None and result["loads"]==4,d.name+": cold-load scope")
        c.check(not bagdiff and loaded is not None and final[0x10f9]==loaded[0x10f9] and region(final,0x1ff00,18)=="00"*18,d.name+": cold-load state preservation")
    elif mode=="decline" and result["result"]=="FIELD_RETURN":
        classification="DECLINE_RETURN"
        c.check(private is None and startup is None and battle is None,d.name+": decline starts battle")
        c.check(not bagdiff and loaded is not None and final[0x10f9]==loaded[0x10f9],d.name+": decline persistent state")
    elif mode=="revisit" and result["result"]=="FIELD_RETURN":
        classification="SAME_ROM_POST_VICTORY_REVISIT"
        c.check(sheryl is not None and private is None and startup is None and battle is None and first("STORAGE") is None,d.name+": revisit event/absence of duplicate battle and reward")
        c.check(final[0x10f9]==0x1d and not bagdiff,d.name+": revisit B8B9/bag preservation")
        c.check(final[0x129b]==0 and region(final,0x129c,5)=="0FBC220FBC",d.name+": revisit root finish cursor/depth")
    elif mode=="accept" and result["result"]=="OWNED_BATTLE_STARTED":
        classification="OWNED_NATIVE_BATTLE_START_ONLY"
        c.check(battle is not None and word(final,0x1700e)==40000 and word(final,0x17010)==40000,d.name+": owned full-HP battle start")
        c.check(not bagdiff and loaded is not None and final[0x10f9]==loaded[0x10f9],d.name+": accept changes persistent state before reward")
    if result["result"]=="FIELD_RETURN":
        c.check(region(final,0x1ff00,18)=="00"*18,d.name+": field return transient ownership remains")
        if first("PRIVATE_RETURN"):
            c.check(region(ram["PRIVATE_RETURN"],0x1ff00,18)=="00"*18,d.name+": private return context remains")
            npc=final[0x15f9]
            c.check(final[0x145d+npc]==0x48 and word(final,0x147c+2*npc)==0xff and not (final[0x1165+npc]&0x40),d.name+": Sheryl actor not retained")
    c.check(prehash==digest(d/"preflight.json"),d.name+": evidence changed during audit")
    return {"complete":True,"classification":classification,"rom_sha256":pre["inputs"]["rom"]["sha256"],
            "result":result,"native_result_word":f"{word(final,0x15f2):04X}","observer_snapshot_verified":observer_ok,
            "input_sha256":{k:v["sha256"] for k,v in pre["inputs"].items()},"capture_sha256":hashes,
            "external_input_hash_checks":external_inputs,"cold_boot":pre["cold_boot"],"state_restore":pre["state_restore"],"continuation_ram_matches_source":continuation_verified,
            "boundary_checks":boundary,"boundaries":[{k:r[k] for k in ("frame","tag","pc","depth","slot","scope","context","result","B8B9","music") if k in r} for r in rows if r["tag"] in BOUNDARIES],
            "bag": {"before_sha256":sha(loaded[0x101d:0x1099]) if loaded else None,"after_sha256":sha(final[0x101d:0x1099]),"record_changes":bagdiff},
            "B8B9_before":f"{loaded[0x10f9]:02X}" if loaded else None,"B8B9_after":f"{final[0x10f9]:02X}",
            "legacy": {"observed_accesses":len(legacy),"allowed_original_clear_pc":"00:81B0","added_or_unattributed_accesses":len(unexpected)},
            "diagnostics":{"emitted_count":diag,"sampled_first_reads":len(reads),"original_pcs_verified":pc_ok,
                           "before_sheryl":all(int(p[0])<sheryl["frame"] for p in reads) if sheryl and reads else None,
                           "values_sha256":sha(bytes(int(p[2],16) for p in reads)) if reads else None,
                           "pcs":sorted({p[3] for p in reads}),"caveat":"Zero emitted diagnostics does not mean these first reads were initialized. Sampled reads have no prior writes; cold-RAM values vary. No universal harmlessness claim."},
            "fixture":fixture,"limitations":limits}


def audit_recipes(root: Path, c: Checks):
    folder=root/"verification/recipe_sources"
    paths={n:folder/n for n in ("target_prepare_job.lua","target_victory_observer.lua","target_escape_fast_observer.lua")}
    if not all(p.exists() for p in paths.values()):
        return {"verified":False,"limitation":"Archived historical recipe sources unavailable."}
    text=paths["target_prepare_job.lua"].read_text()
    c.check("equipment={"+",".join(str(x) for x in EQUIPMENT)+"}" in text,"archived historical equipment recipe")
    phrases=["ww(0x16010,999,'combat_fixture')", "k==3 and 4 or 99", "w(0x16054,15,'combat_fixture')",
             "ww(0x1700e,cfg.mode=='victory'and 50 or 40000,'combat_fixture')", "w(0x1ff08,83,'combat_rng')", "w(0x1ff09,9,'combat_rng')"]
    for name in ("target_victory_observer.lua","target_escape_fast_observer.lua"):
        text=paths[name].read_text()
        c.check(all(p in text for p in phrases),"archived combat recipe mismatch: "+name)
    return {"verified":True,"source_sha256":{n:digest(p) for n,p in paths.items()},
            "scope":"Archived historical mutation recipes agree with the explicit address/value whitelist; historical state-restoration procedure is not reused or asserted here."}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workroot",type=Path)
    ap.add_argument("--original",help="Optional original ROM path for independent preimage/diff verification")
    ap.add_argument("--output",type=Path,help="JSON destination, constrained to workroot/verification")
    ap.add_argument("--cases",nargs="*",help="Optional case names; default audits every run containing preflight.json")
    ap.add_argument("--pretty",action="store_true")
    ap.add_argument("--compact-summary",type=Path,help="Also write a compact public JSON summary inside verification")
    args=ap.parse_args()
    root=args.workroot.resolve()
    if not (root/"build-v4/build.json").exists() and (root/"rs1-unit10-sheryl").is_dir():
        root=root/"rs1-unit10-sheryl"
    c=Checks()
    cases=[root/"runs"/name for name in args.cases] if args.cases else sorted(p.parent for p in (root/"runs").glob("*/preflight.json"))
    report={"schema":"rs1-unit10-evidence/v1","scope":"Existing evidence only; no ROM edits, source execution, runtime reruns, or release/adoption decision.",
            "candidate":audit_build(root,original_path(root,args.original),c),"recipe_provenance":audit_recipes(root,c),
            "runs":{d.name:audit_case(d,c) for d in cases}}
    diagnostics={k:v["diagnostics"]["emitted_count"] for k,v in report["runs"].items() if v.get("complete")}
    report["cross_run_diagnostics"]={"counts":diagnostics,"observed_counts":sorted(set(diagnostics.values())),
                                     "same_instrumented_addresses_vary_in_cold_ram":len({v["diagnostics"]["values_sha256"] for v in report["runs"].values() if v.get("complete") and v["diagnostics"]["values_sha256"]})>1}
    report["limitations"]=["Only recorded paths and watched WRAM ranges are verified; absence of global regression, unrelated native-battle safety, complete source reconstruction, and natural full-strength victory are not claimed.",
                           "Some historical observers were not archived. Their preflight hashes cannot reconstruct their exact historical source.",
                           "Fixture equipment after-snapshots may be missing; the report distinguishes exact combat snapshot diffs from log-only equipment checks.",
                           "Song30 byte/request evidence is not an audio/SPC-transfer equivalence test.",
                           "Diagnostic counts of 0 or 16 and varying cold RAM do not justify dismissing uninitialized reads as universally harmless."]
    report["checks"]={"count":c.count,"errors":c.errors,"status":"FAIL" if c.errors else "BOUNDED_CHECKS_PASS_WITH_REPORTED_GAPS"}
    if args.compact_summary:
        out=args.compact_summary.resolve()
        if not out.is_relative_to((root/"verification").resolve()):
            ap.error("--compact-summary must be inside workroot/verification")
        summary={"schema":"rs1-unit10-evidence-summary/v1","scope":report["scope"],
                 "checker_sha256":digest(Path(__file__)),"checks":report["checks"],
                 "candidate":{k:v for k,v in report["candidate"].items() if k!="source_tree_sha256"},
                 "source_tree_manifest_sha256":sha(json.dumps(report["candidate"]["source_tree_sha256"],sort_keys=True,separators=(",",":")).encode()),
                 "recipe_provenance":report["recipe_provenance"],"runs":{},"limitations":report["limitations"],
                 "cross_run_diagnostics":report["cross_run_diagnostics"]}
        for name,run in report["runs"].items():
            if not run.get("complete"):
                summary["runs"][name]=run
                continue
            summary["runs"][name]={k:run[k] for k in ("classification","rom_sha256","native_result_word","observer_snapshot_verified","boundary_checks","B8B9_before","B8B9_after","cold_boot","state_restore","continuation_ram_matches_source","legacy","limitations")}
            short=summary["runs"][name]
            short["result"]=run["result"]["result"]
            short["frames"]=run["result"]["frames"]
            short["bag_changed_records"]=len(run["bag"]["record_changes"])
            short["reward_bag_change"]=run["bag"]["record_changes"] if len(run["bag"]["record_changes"])<3 else "Volatile reset RAM; see full report."
            short["diagnostic_count"]=run["diagnostics"]["emitted_count"]
            short["sampled_first_reads"]=run["diagnostics"]["sampled_first_reads"]
            short["key_evidence_sha256"]={k:v for k,v in run["capture_sha256"].items() if k in ("runtime.json","result.json","preflight.json","trace.tsv","final.ram","setup.tsv","observer.lua","first_reads.tsv")}
            short["fixture"]={k:v for k,v in run["fixture"].items() if k not in ("absence_scope","limitation")}
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    data=json.dumps(report,ensure_ascii=False,indent=2 if args.pretty else None,separators=None if args.pretty else (",",":"))+"\n"
    if args.output:
        out=args.output.resolve()
        if not out.is_relative_to((root/"verification").resolve()):
            ap.error("--output must be inside workroot/verification")
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(data)
        print(json.dumps({"status":report["checks"]["status"],"checks":c.count,"errors":c.errors,"runs":{k:v["classification"] for k,v in report["runs"].items()}}))
    else:
        print(data,end="")
    return 1 if c.errors else 0


if __name__=="__main__":
    raise SystemExit(main())
