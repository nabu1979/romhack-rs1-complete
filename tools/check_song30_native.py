#!/usr/bin/env python3
"""Native RS1 key-gate test, corrupted-sequence rejection and SPC portability.

Only aggregate results are written to --summary. Temporary SPC/trace/PCM data
are private and deleted at exit. The optional system libgme check verifies SPC
container portability; it is not a second independent SPC hardware design.
"""
import argparse
import ctypes as C
import ctypes.util
import json
from pathlib import Path
import struct
import tempfile

import numpy as np
import song30_native_preview as p
from song30_representability import identified,SFC_SHA,WSC_SHA,decode_wsc,require


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sfc',type=Path,required=True)
    ap.add_argument('--wsc',type=Path,required=True)
    ap.add_argument('--backend',type=Path,required=True)
    ap.add_argument('--spc',type=Path,required=True)
    ap.add_argument('--summary',type=Path,required=True)
    args=ap.parse_args()
    sfc=identified(args.sfc,0x100000,SFC_SHA)
    wsc=identified(args.wsc,0x400000,WSC_SHA)
    engine=p.Engine(args.backend)
    checks=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        # Independent, synthetic stream: note192, tie192, rest192, note192.
        seq=bytearray(16)
        struct.pack_into('<H',seq,0,0x2010)
        seq.extend([0xd2,174,0xf3,6,0xd4,120,0xd6,64,0xf4,0,0xeb,5,
                    0x00,0xc3,0xb4,0x00,0xff])
        data,_=p.initial(sfc,bytes(seq))
        engine.load(engine.start(data))
        engine.trace(root/'gate.trace')
        engine.play(32000*6)
        engine.trace(None)
        rows=[line.split(',') for line in (root/'gate.trace').read_text().splitlines()]
        events=[int(v[1]) for v in rows if v[0]=='C' and v[2]=='0a62']
        kon=[int(v[1]) for v in rows if v[0]=='D' and v[2]=='4c' and int(v[3])&1]
        koff=[int(v[1]) for v in rows if v[0]=='D' and v[2]=='5c' and int(v[3])&1]
        require(len(events)==4 and len(kon)==2,'synthetic note count')
        require(not any(kon[0]<t<=events[1] for t in koff),'C3 failed to hold')
        require(any(events[1]<t<events[2] for t in koff),'B4 failed to release')
        checks.append(dict(name='original driver: C3 tie / B4 rest',status='PASS',
                           decoded_segments=4,note_attacks=2))
        # Fresh rendering with the original Battle2 bytes checks startup and all
        # eight original programs without changing their sequence or samples.
        data,samples=p.initial(sfc,minimal=False)
        engine.load(engine.start(data))
        engine.trace(root/'battle2.trace')
        pcm=engine.play(32000*32)
        engine.trace(None)
        regs={};mask=0
        for line in (root/'battle2.trace').read_text().splitlines():
            v=line.split(',')
            if v[0]=='D':
                regs[int(v[2],16)]=int(v[3])
                if v[2]=='4c':
                    mask|=int(v[3])
        require(mask==255 and np.max(np.abs(pcm.astype('int32')))>1000,
                f'Battle2 startup: active voice mask {mask:02X}')
        checks.append(dict(name='original Battle2 sequence/sample startup',status='PASS',
                           active_voice_mask=mask,dynamic_samples=len(samples),
                           peak=int(np.max(np.abs(pcm.astype('int32'))))))
        _,tracks=decode_wsc(wsc)
        seq,meta=p.encode(tracks)
        bad=bytearray(seq)
        row=next(e for e in meta[0]['segments'] if e['kind']=='note')
        pos=row['pc']-0x2000-1
        bad[pos]+=15 if bad[pos]//15<11 else -15
        data,_=p.initial(sfc,bytes(bad))
        engine.load(engine.start(data))
        engine.trace(root/'bad.trace')
        engine.play(32000*128)
        engine.trace(None)
        try:
            p.verify_trace(root/'bad.trace',meta)
        except ValueError as error:
            checks.append(dict(name='reject altered native pitch opcode',status='PASS',reason=str(error)))
        else:
            raise ValueError('altered native pitch accepted')
    system=ctypes.util.find_library('gme')
    if system:
        lib=C.CDLL(system)
        lib.gme_open_file.argtypes=[C.c_char_p,C.POINTER(C.c_void_p),C.c_int]
        lib.gme_open_file.restype=C.c_char_p
        lib.gme_start_track.argtypes=[C.c_void_p,C.c_int]
        lib.gme_start_track.restype=C.c_char_p
        lib.gme_play.argtypes=[C.c_void_p,C.c_int,C.c_void_p]
        lib.gme_play.restype=C.c_char_p
        lib.gme_delete.argtypes=[C.c_void_p]
        emu=C.c_void_p()
        require(not lib.gme_open_file(str(args.spc.resolve()).encode(),C.byref(emu),32000),'SPC open')
        try:
            require(not lib.gme_start_track(emu,0),'SPC start')
            pcm=np.empty(32000*2*128,dtype=np.int16)
            require(not lib.gme_play(emu,len(pcm),pcm.ctypes.data),'SPC play')
            require(np.max(np.abs(pcm.astype('int32')))>1000,'SPC silent')
            checks.append(dict(name='system libgme C API SPC playback',status='PASS',seconds=128,
                               peak=int(np.max(np.abs(pcm.astype('int32'))))))
        finally:
            lib.gme_delete(emu)
    else:
        checks.append(dict(name='system libgme C API SPC playback',status='SKIP: library unavailable'))
    args.summary.parent.mkdir(parents=True,exist_ok=True)
    args.summary.write_text(json.dumps(checks,indent=2)+'\n')
    print(json.dumps(checks,indent=2))


if __name__=='__main__':
    main()
