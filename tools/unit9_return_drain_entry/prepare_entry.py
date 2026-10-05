#!/usr/bin/env python3
"""Prepare only the native-contact drain observer; never launches the game."""
from pathlib import Path
import argparse, ctypes, ctypes.util, json, os
from build import BASE, build, sha, need, off

HERE=Path(__file__).resolve().parent
HELPER_SHA='450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7'
def lua(v):
    if isinstance(v,dict):return'{'+','.join('['+json.dumps(str(k))+']='+lua(x) for k,x in v.items())+'}'
    if isinstance(v,list):return'{'+','.join(map(lua,v))+'}'
    if isinstance(v,str):return json.dumps(v)
    if v is None:return'nil'
    return str(v).lower()
def syntax(path):
    lib=ctypes.CDLL(ctypes.util.find_library('lua5.4'));lib.luaL_newstate.restype=ctypes.c_void_p
    lib.luaL_loadfilex.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p];lib.lua_tolstring.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];lib.lua_tolstring.restype=ctypes.c_char_p;lib.lua_close.argtypes=[ctypes.c_void_p]
    s=lib.luaL_newstate()
    try:
        if lib.luaL_loadfilex(s,os.fsencode(path),None):raise ValueError(lib.lua_tolstring(s,-1,None).decode())
    finally:lib.lua_close(s)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--rom',type=Path,required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--capture',type=Path,required=True)
    for n in ['state','ram','cpu','out']:p.add_argument('--'+n,type=Path)
    p.add_argument('--state-sha256');p.add_argument('--ram-sha256');a=p.parse_args()
    rom,m=build(a.base.read_bytes());need(a.rom.read_bytes()==rom,'exact corrected candidate');need(sha(a.capture.read_bytes())==HELPER_SHA,'mandatory capture helper')
    observer=HERE/'observe_entry.lua';syntax(observer);syntax(a.capture)
    source=observer.read_text();need(source.count('emu.loadSavestate(')==1 and source.count("shared.capture(c.output,'final')")==1 and 'emu.createSavestate'not in source and 'emu.write('not in source and 'emu.setState('not in source,'one real-state load/shared terminal capture/no setup writes')
    result=dict(status='ENTRY_OBSERVER_SYNTAX_ONLY_NO_INPUT_BOUND',observer_sha256=sha(observer.read_bytes()),ROM_sha256=m['sha256'],runtime_started=False,body_executed=False)
    supplied=[a.state,a.ram,a.cpu,a.out,a.state_sha256,a.ram_sha256]
    if any(v is not None for v in supplied):
        need(all(v is not None for v in supplied),'provide all actual contact files, output, and exact state/RAM pins')
        r=a.ram.read_bytes();need(sha(a.state.read_bytes())==a.state_sha256 and sha(r)==a.ram_sha256 and len(r)==0x20000,'actual contact state/RAM pins')
        rawcpu=json.loads(a.cpu.read_text());rawcpu=rawcpu.get('cpu',rawcpu);cp={k.removeprefix('cpu.'):v for k,v in rawcpu.items() if k.removeprefix('cpu.') in ['k','pc','sp','a','x','y','ps','d','dbr','emulationMode']}
        for k,v in dict(k=1,pc=0xc0d6,x=0x72,sp=0x1f14,d=0x1800,dbr=1).items():need(cp.get(k)==v,'actual contact CPU '+k)
        need(cp.get('ps',0)&0x30==0x20,'actual contact M8/X16');need(r[0x10f9]==0x20 and r[0x1ff10:0x1ff12]==bytes(2) and r[0x101d:0x1099]==bytes([255])*124,'actual accepted contact provenance')
        out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
        (out/'observe.lua').write_bytes(observer.read_bytes())
        start=off(m['helper_labels']['snapshot']);finish=off(m['helper_labels']['pump']);sig=bytes.fromhex('b965110940996511');at=rom.index(sig,start,finish)
        native={}
        for baseaddr in [0x14ba,0x14bb,0x14f8,0x14f9]:
            atn=rom.index(bytes([0x9d])+baseaddr.to_bytes(2,'little'),0xda0f,0xda41);native[str(0x010000+atn+3)]=True
        ranges=[[0x45,0x62],[0x100b,0x100c],[0x1015,0x109c],[0x10bc,0x10ec],[0x10f2,0x10f2],[0x10f5,0x10f5],[0x10f9,0x10fc],[0x1125,0x116a],[0x1182,0x1183],[0x119d,0x119d],[0x11a0,0x11a0],[0x11b2,0x11b3],[0x129b,0x12a0],[0x1400,0x14b9],[0x15e0,0x15e1],[0x1805,0x1806],[0x180a,0x180f],[0x18f6,0x18f7],[0x1ff00,0x1ff11],[0x1ff20,0x1ff41],[0xa400,0xa5ef]]
        # LoROM file10xxxx maps to21:xxxx; callback PC is after the three-byte STA.
        cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.ram.resolve()),capture_helper=str(a.capture.resolve()),rom_sha256=m['sha256'],state_sha256=a.state_sha256,ram_sha256=a.ram_sha256,restore_cpu=cp,L=m['helper_labels'],C=m['caller_labels'],cursor_acquire_next=0x210000+(at-0x100000)+8,cursor_restore_next=m['helper_labels']['restore_cursor']+3,native_motion_next=native,protected_ranges=ranges)
        job=out/'job.lua';job.write_text('return '+lua(cfg)+'\n');syntax(job)
        result.update(status='ENTRY_OBSERVER_PREPARED_NOT_RUN',job=str(job),state_sha256=a.state_sha256,ram_sha256=a.ram_sha256,restore_cpu=cp,entry_frame_cap=128,drain_frame_cap='actual M+2; M=max of four-byte sums,0..1020',neutral_frame_cap=128,runner_seconds=180,process_seconds=190)
        (out/'prepared.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
