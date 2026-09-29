"""Bounded Unit 6 active-overlay native-return and whole-conversation-abort replay.

Requires the reconstructed 2026-09-23 connection PoC and reviewed postbattle
savestate in the private workspace. Produces private ROM/run artifacts and a
machine-readable summary; no user save file is modified.
"""
from __future__ import annotations
import argparse, hashlib, json, os, subprocess
from pathlib import Path

POC = "b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749"
STATE = "d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839"
CORE = "15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57"
ABORT_HANDLER = bytes.fromhex("64 9B 4C DE A0") # B865: STZ $9B; JMP $A0DE
HOOK = bytes.fromhex("5C 00 BA 21 EA")
HELPER = bytes.fromhex(
    "08 C2 20 48 E2 20 AF 10 FF 7F C9 5A F0 03 82 0E 00 "
    "A9 00 8F 10 FF 7F 8F 11 FF 7F 8F 41 FF 7F "
    "C2 20 68 28 64 9B 5C DE A0 00"
)
CASES = {
    "native": dict(payload="08 00 15", finish=0xB903, fixed=False),
    "abort_stale": dict(payload="1B 01 FF 15", finish=0xB904, fixed=False,
                        backup_fixture=True, finish_after_abort=True),
    "abort_fix": dict(payload="1B 01 FF 15", finish=0xB904, fixed=True,
                      backup_fixture=True),
    "abort_control_unpatched": dict(payload="1B 01 FF 15", finish=0xB904,
                                    fixed=False, scope_control=True),
    "abort_control_fixed": dict(payload="1B 01 FF 15", finish=0xB904,
                                fixed=True, scope_control=True),
}


def digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lua(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, dict): return "{" + ",".join(f"[{lua(k)}]={lua(x)}" for k,x in v.items()) + "}"
    return str(v)


def parse(path: Path):
    out=[]
    for line in path.read_text().splitlines():
        cells=line.split("\t")
        row={"frame": int(cells[0]), "tag": cells[1]}
        row.update(x.split("=",1) for x in cells[2:])
        out.append(row)
    return out


def build_rom(base: bytes, payload: bytes, fixed: bool) -> bytes:
    b=bytearray(base)
    # Private fixture script at CPU 22:B900 / file 0x113900.
    off=0x113900
    assert b[off:off+len(payload)] == b"\xff"*len(payload)
    b[off:off+len(payload)] = payload
    if fixed:
        # Preserve B861..B864 (PLX; JSR A334). Hook only the original
        # B865 STZ-depth + JMP-exit tail.
        assert b[0x3865:0x386A] == ABORT_HANDLER
        b[0x3865:0x386A] = HOOK
        helper_off=0x10BA00 # CPU 21:BA00
        assert b[helper_off:helper_off+len(HELPER)] == b"\xff"*len(HELPER)
        b[helper_off:helper_off+len(HELPER)] = HELPER
    # Keep the private probe ROM internally checksummed.
    b[0x7FDC:0x7FE0]=bytes(4)
    cs=(sum(b)+510)&0xFFFF
    b[0x7FDC:0x7FE0]=(cs^0xFFFF).to_bytes(2,"little")+cs.to_bytes(2,"little")
    return bytes(b)


def subsequence(tags, expected):
    i=0
    for tag in tags:
        if i<len(expected) and tag==expected[i]: i+=1
    assert i==len(expected), (expected,tags)


def row_fields(r):
    return {k:r[k] for k in ("a","x","y","p","d","db","sp","depth","ptr","end","mode")}


def verify(runs: Path):
    rows={name:parse(runs/name/"trace.tsv") for name in CASES}
    bytag={name:{r["tag"]:r for r in rs} for name,rs in rows.items()}

    n=rows["native"]; nt=[r["tag"] for r in n]
    subsequence(nt,["INJECT_AFTER","NATIVE_BEGIN","NATIVE_JSL","NATIVE_INTERNAL","NATIVE_RETURN",
                    "NATIVE_RESTORED","EVENT_CONTINUE","EVENT_EXIT","FIELD_RETURN",
                    "WRAPPER_CLEAR_BEGIN","WRAPPER_CLEAR_DONE","FINISH"])
    nb=bytag["native"]
    assert nb["NATIVE_BEGIN"]["scope"]==nb["NATIVE_RESTORED"]["scope"]=="5A03"
    assert nb["NATIVE_BEGIN"]["context"]==nb["NATIVE_RESTORED"]["context"]
    for k in ("x","y","p","d","db","sp"):
        assert nb["NATIVE_BEGIN"][k]==nb["NATIVE_RESTORED"][k],k
    assert nb["NATIVE_BEGIN"]["a"] != nb["NATIVE_RESTORED"]["a"]
    assert nb["NATIVE_INTERNAL"]["d"]=="1800" and nb["NATIVE_RESTORED"]["d"]=="1200"
    assert nb["WRAPPER_CLEAR_BEGIN"]["scope"]=="5A03"
    assert nb["WRAPPER_CLEAR_DONE"]["scope"]=="0000"
    assert "ABORT_B861" not in nt

    stale=bytag["abort_stale"]
    assert stale["ABORT_B861"]["depth"]=="01" and stale["ABORT_B861"]["scope"]=="5A03"
    assert stale["EVENT_EXIT"]["depth"]=="00" and stale["EVENT_EXIT"]["scope"]=="5A03"
    assert bytag["abort_stale"]["ABORT_OBSERVED_FINISH"]["scope"]=="5A03"
    assert all(r["tag"] not in ("RETURN_UNWIND","RETURN_PARENT","PARENT_RESURRECTED")
               for r in rows["abort_stale"] if r["frame"]>=stale["ABORT_B861"]["frame"])

    fixed=bytag["abort_fix"]
    assert fixed["ABORT_B861"]["depth"]=="01" and fixed["ABORT_B861"]["scope"]=="5A03"
    assert fixed["ABORT_B861"]["backup"]=="5A"
    assert fixed["EVENT_EXIT"]["depth"]=="00" and fixed["EVENT_EXIT"]["scope"]=="0000" and fixed["EVENT_EXIT"]["backup"]=="00"
    assert fixed["ABORT_FIELD_FINISH"]["scope"]=="0000"
    assert "PARENT_RESURRECTED" not in [r["tag"] for r in rows["abort_fix"]]
    # Hook must preserve the original abort CPU/event exit state.
    assert row_fields(stale["EVENT_EXIT"]) == row_fields(fixed["EVENT_EXIT"])

    # Scope-inactive control must be behavior/RAM neutral.
    cu=bytag["abort_control_unpatched"]; cf=bytag["abort_control_fixed"]
    assert row_fields(cu["EVENT_EXIT"]) == row_fields(cf["EVENT_EXIT"])
    ram_cu=(runs/"abort_control_unpatched"/"final.ram").read_bytes()
    ram_cf=(runs/"abort_control_fixed"/"final.ram").read_bytes()
    assert ram_cu==ram_cf

    ram_stale=(runs/"abort_stale"/"final.ram").read_bytes()
    ram_fix=(runs/"abort_fix"/"final.ram").read_bytes()
    diff=[i for i,(a,b) in enumerate(zip(ram_stale,ram_fix)) if a!=b]
    assert diff==[0x1FF10,0x1FF11,0x1FF41],diff
    inj=(runs/"abort_fix"/"injected.ram").read_bytes()
    assert inj[0x1FF20:0x1FF41] == ram_fix[0x1FF20:0x1FF41]
    assert inj[0x1FF41]==0x5A and ram_fix[0x1FF41]==0

    return {
      "status":"PASS bounded active-overlay native return and guarded whole-conversation abort invalidation",
      "native_return":{
        "path":["00:A17F","00:A184","01:BEB7","00:A188","00:A18D","00:A0D2"],
        "scope_survives_native":True,"event_context_equal_begin_restored":True,
        "cpu_non_A_preserved":True,"a_side_effect_preserved":True,
        "dp_excursion":"1200->1800->1200","scope_cleared_only_after_root_exit":True,
      },
      "abort_before_fix":{
        "path":["overlay parent","01FF","00:B861","00:A0DE","field"],
        "parent_resurrected":False,"depth_cleared":True,"stale_scope_observed":"5A03",
      },
      "abort_fix":{
        "hook":"00:B865 replaces only STZ $9B; JMP $A0DE tail with JML 21:BA00",
        "clears":["7F:FF10","7F:FF11","7F:FF41"],
        "backup_payload_retained":True,"parent_resurrected":False,"field_scope_after_abort":"0000",
        "scope_inactive_control_full_wram_equal":True,
        "active_stale_vs_fixed_wram_differences":["7F:FF10","7F:FF11","7F:FF41"],
        "event_exit_cpu_equal_to_unfixed":True,
      },
      "limitations":[
        "The active parent is a controlled mini-script redirected at the reviewed A0A5 dispatcher from the 9/23 postbattle savestate.",
        "The abort target 01FF is an original event and B861 is naturally existing original termination behavior, but this is not a natural gameplay route into 01FF from Sheryl.",
        "The B865/21:BA00 patch is a Unit 6 PoC candidate, not final production hook/RAM allocation.",
        "Interrupt/reentry, overlay jump, repeated unwind, and final RAM allocation remain open.",
      ]
    }


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workspace",type=Path)
    ap.add_argument("--runs",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--verify-only",action="store_true")
    args=ap.parse_args(); root=args.workspace.resolve();runs=args.runs.resolve()
    poc=root/"analysis/work/sheryl_event/connection_probe.sfc"
    state=root/"analysis/work/sheryl_event/ui_fixed_return/state.mss"
    core=root/"recovery/runtime/base/analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so"
    runner=root/"analysis/work/runtime_restored/runner"
    observer=Path(__file__).with_name("unit6_native_abort_probe.lua").resolve()
    assert digest(poc)==POC and digest(state)==STATE and digest(core)==CORE
    env={"poc_rom":POC,"source_state":STATE,"core":CORE,"runner":digest(runner),"observer":digest(observer)}
    if not args.verify_only:
        runs.mkdir(parents=True,exist_ok=True)
        if (runs/"environment.json").exists(): raise RuntimeError("Use a fresh --runs directory")
        (runs/"environment.json").write_text(json.dumps(env,indent=2)+"\n")
        base=poc.read_bytes(); execution={}; roms={}
        for name,opt in CASES.items():
            d=runs/name;d.mkdir()
            rom_data=build_rom(base,bytes.fromhex(opt["payload"]),opt.get("fixed",False))
            rom=runs/(name+".sfc");rom.write_bytes(rom_data);roms[name]=digest(rom)
            job={"mode":name,"source":str(state),"output":str(d),"ptr":0xB900,"finish":opt["finish"]}
            for k in ("backup_fixture","scope_control","finish_after_abort"):
                if opt.get(k): job[k]=True
            (d/"job.lua").write_text("return "+lua(job)+"\n")
            with (d/"runner.log").open("w") as log:
                p=subprocess.run([str(runner),str(rom),str(observer),"20"],cwd=root,
                    env=os.environ|{"RS1_UNIT6_NATIVE_ABORT_JOB":str(d/"job.lua")},stdout=log,stderr=subprocess.STDOUT,timeout=30)
            execution[name]={"exit_code":p.returncode}
            (runs/"execution.json").write_text(json.dumps(execution,indent=2)+"\n")
            if p.returncode: raise RuntimeError(f"{name}: exit {p.returncode}")
        (runs/"roms.json").write_text(json.dumps(roms,indent=2)+"\n")
    assert json.loads((runs/"environment.json").read_text())==env
    report=verify(runs);report["identities"]=env
    report["probe_roms"]=json.loads((runs/"roms.json").read_text())
    report["files"]={}
    for name in CASES:
        for f in ("trace.tsv","result.txt","restored.ram","injected.ram","final.ram","runner.log","job.lua"):
            p=runs/name/f
            report["files"][f"{name}/{f}"]={"sha256":digest(p),"bytes":p.stat().st_size}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"status":report["status"],"cases":len(CASES)},ensure_ascii=False))

if __name__=="__main__": main()