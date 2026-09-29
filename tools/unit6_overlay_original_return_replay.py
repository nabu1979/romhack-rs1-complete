"""Bounded Unit 6 overlay -> original child -> overlay parent replay."""
from __future__ import annotations
import argparse, hashlib, json, os, subprocess
from pathlib import Path

POC="b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749"
STATE="d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839"
CORE="15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57"
PAYLOAD=bytes.fromhex("1B 00 2E 15")
CASES={"active":False,"scope_inactive_control":True}

def digest(p:Path):return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
    if isinstance(v,bool):return "true" if v else "false"
    if isinstance(v,str):return json.dumps(v)
    if isinstance(v,dict):return "{"+",".join(f"[{lua(k)}]={lua(x)}" for k,x in v.items())+"}"
    return str(v)
def parse(p:Path):
    out=[]
    for line in p.read_text().splitlines():
        c=line.split("\t");r={"frame":int(c[0]),"tag":c[1]};r.update(x.split("=",1) for x in c[2:]);out.append(r)
    return out
def subseq(tags,want):
    i=0
    for x in tags:
        if i<len(want) and x==want[i]:i+=1
    assert i==len(want),(want,tags)
def build(base:bytes):
    b=bytearray(base);off=0x113900
    assert b[off:off+len(PAYLOAD)]==b"\xff"*len(PAYLOAD)
    b[off:off+len(PAYLOAD)]=PAYLOAD
    b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&0xffff
    b[0x7fdc:0x7fe0]=(cs^0xffff).to_bytes(2,"little")+cs.to_bytes(2,"little")
    return bytes(b)
def verify(runs:Path):
    rows={n:parse(runs/n/"trace.tsv") for n in CASES}; by={n:{r["tag"]:r for r in rs} for n,rs in rows.items()}
    a=rows["active"];tags=[r["tag"] for r in a]
    subseq(tags,["INJECT_AFTER","CALL_BEGIN","CALL_CHILD_CREATED","RESOLVE_ENTRY","RESOLVE_CORE","RETURN_UNWIND","RETURN_PARENT","PARENT_RESUMED","EVENT_EXIT","FIELD_RETURN","WRAPPER_CLEAR_BEGIN","WRAPPER_CLEAR_DONE","FINISH"])
    assert "ABORT_B861" not in tags
    b=by["active"]
    assert b["CALL_BEGIN"]["depth"]=="00" and b["CALL_BEGIN"]["current"]=="22:B900-B904"
    assert b["CALL_CHILD_CREATED"]["depth"]=="01" and b["CALL_CHILD_CREATED"]["scope"]=="5A03"
    assert b["RESOLVE_ENTRY"]["x"]=="002E" and b["RESOLVE_ENTRY"]["depth"]=="01"
    assert b["RESOLVE_CORE"]["y"]=="0008" and b["RESOLVE_CORE"]["scope"]=="5A03"
    # Original child 002E is resolved into slot1 at 1A:90B8..90E1; at A154 it is at end.
    assert b["RETURN_UNWIND"]["depth"]=="01" and b["RETURN_UNWIND"]["current"]=="1A:90E1-90E1"
    assert b["RETURN_UNWIND"]["scope"]=="5A03"
    assert b["RETURN_PARENT"]["depth"]=="00" and b["RETURN_PARENT"]["current"]=="22:B903-B904"
    assert b["PARENT_RESUMED"]["depth"]=="00" and b["PARENT_RESUMED"]["current"]=="22:B903-B904" and b["PARENT_RESUMED"]["scope"]=="5A03"
    assert b["EVENT_EXIT"]["current"]=="22:B904-B904" and b["EVENT_EXIT"]["scope"]=="5A03"
    assert b["WRAPPER_CLEAR_BEGIN"]["scope"]=="5A03" and b["WRAPPER_CLEAR_DONE"]["scope"]=="0000"
    # Compare corresponding control-flow rows. Scope is the intentional difference while active.
    c=by["scope_inactive_control"]
    for tag in ("CALL_BEGIN","CALL_CHILD_CREATED","RESOLVE_ENTRY","RESOLVE_CORE","RETURN_UNWIND","RETURN_PARENT","EVENT_EXIT","FIELD_RETURN","WRAPPER_CLEAR_DONE"):
        for k in ("pc","a","x","y","p","d","db","sp","depth","current","mode"):
            assert b[tag][k]==c[tag][k],(tag,k,b[tag][k],c[tag][k])
    ar=(runs/"active"/"final.ram").read_bytes();cr=(runs/"scope_inactive_control"/"final.ram").read_bytes()
    assert ar==cr
    return {
      "status":"PASS bounded overlay-to-original-child-to-overlay-parent ordinary return",
      "path":["22:B900 parent","00:B385 call","original 002E / 1A:90B8..90E1","00:A154","00:A168","22:B903 parent resume","22:B904 root end"],
      "depth":"0->1->0","scope_active_through_child_and_parent_resume":True,
      "original_child_id":"002E","parent_slot_retained":"22:B903..B904","parent_resumed":True,
      "abort_path_used":False,"scope_cleared_only_at_root_wrapper_exit":True,
      "scope_inactive_control_common_cpu_equal":True,"scope_inactive_control_final_full_wram_equal":True,
      "limitations":[
        "The overlay parent is a controlled four-byte mini-script redirected at A0A5 from the reviewed postbattle savestate.",
        "Original child 002E is selected because its ordinary return behavior is already reviewed; this does not claim Sheryl naturally calls 002E.",
        "Periodic A input advances the original child; side effects are fixture-local and the active/control comparison shares the same input sequence.",
        "This does not prove arbitrary depth, direct jump, repeated unwind, interrupt/reentry, or final RAM allocation."
      ]}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("workspace",type=Path);ap.add_argument("--runs",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--verify-only",action="store_true");args=ap.parse_args()
    root=args.workspace.resolve();runs=args.runs.resolve();poc=root/"analysis/work/sheryl_event/connection_probe.sfc";state=root/"analysis/work/sheryl_event/ui_fixed_return/state.mss";core=root/"recovery/runtime/base/analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so";runner=root/"analysis/work/runtime_restored/runner";observer=Path(__file__).with_name("unit6_overlay_original_return_probe.lua").resolve()
    assert digest(poc)==POC and digest(state)==STATE and digest(core)==CORE
    env={"poc_rom":POC,"source_state":STATE,"core":CORE,"runner":digest(runner),"observer":digest(observer)}
    if not args.verify_only:
        runs.mkdir(parents=True,exist_ok=True)
        if (runs/"environment.json").exists():raise RuntimeError("Use a fresh --runs directory")
        (runs/"environment.json").write_text(json.dumps(env,indent=2)+"\n")
        rom=runs/"overlay_original_return.sfc";rom.write_bytes(build(poc.read_bytes()));(runs/"rom.json").write_text(json.dumps({"sha256":digest(rom)},indent=2)+"\n")
        exe={}
        for name,control in CASES.items():
            d=runs/name;d.mkdir();job={"source":str(state),"output":str(d),"ptr":0xB900,"finish":0xB904,"scope_control":control};(d/"job.lua").write_text("return "+lua(job)+"\n")
            with (d/"runner.log").open("w") as log:
                p=subprocess.run([str(runner),str(rom),str(observer),"20"],cwd=root,env=os.environ|{"RS1_UNIT6_OVERLAY_ORIGINAL_JOB":str(d/"job.lua")},stdout=log,stderr=subprocess.STDOUT,timeout=30)
            exe[name]={"exit_code":p.returncode};(runs/"execution.json").write_text(json.dumps(exe,indent=2)+"\n")
            if p.returncode:raise RuntimeError(f"{name}: exit {p.returncode}")
    assert json.loads((runs/"environment.json").read_text())==env
    report=verify(runs);report["identities"]=env;report["probe_rom"]=json.loads((runs/"rom.json").read_text())
    report["files"]={}
    for n in CASES:
        for f in ("trace.tsv","result.txt","restored.ram","injected.ram","final.ram","runner.log","job.lua"):
            p=runs/n/f;report["files"][f"{n}/{f}"]={"sha256":digest(p),"bytes":p.stat().st_size}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n");print(json.dumps({"status":report["status"],"cases":len(CASES)},ensure_ascii=False))
if __name__=="__main__":main()