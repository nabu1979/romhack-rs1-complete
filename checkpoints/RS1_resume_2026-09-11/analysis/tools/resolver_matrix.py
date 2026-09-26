#!/usr/bin/env python3
"""Test-only reset harness: compare 1024 resolver inputs on base and overlay.

Not an event interpreter test, and not a release-ROM builder.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from build_overlay_poc import BASE_SHA256, HOOK, HOOK_OFF, STUB, STUB_OFF, snes_checksum

ROOT = Path(__file__).resolve().parents[2]

def harness(db=0, slot=0, ram_table=False):
    b = bytearray()
    def emit(s): b.extend(bytes.fromhex(s))
    # Native, M8 X16, deterministic stack/DP/DB; disable hardware interrupts.
    emit('78 18 FB C2 30 A2 FF 1D 9A A9 00 00 5B E2 20 A9 00 48 AB')
    emit('9C 00 42')
    b.extend([0xa9,db,0x48,0xab])
    emit('9C 84 16 9C F0 1F 9C F1 1F 9C FF 1F')
    if ram_table:
        assert db==0x7e
        # Deterministic synthetic RAM table, not game initialization evidence.
        emit('C2 20 A2 00 00 A9 00 40')
        table_loop=0x8100+len(b)
        emit('9D 00 F0 1A E8 E8 E0 02 08 B0 04')
        b.extend([0x5c,table_loop&255,table_loop>>8,0x20])
        emit('E2 20 A9 01 8D 84 16')
    loop = 0x8100 + len(b)
    # Clear exactly the observed context and scratch to make unwritten bytes visible.
    for addr in [*range(0x129c+slot,0x12a4+slot), *range(0x1fe0,0x1fee)]:
        b.extend([0x9c, addr & 255, addr >> 8])
    emit('C2 20 AD F0 1F 0A 85 1F AA E2 20')
    b.extend([0xa0,slot&255,slot>>8])
    emit('F4 04 81 5C 1A A0 00')
    # RTS is in bank 00 and the trampoline returns here with JML.
    continuation = 0x8100 + len(b)
    emit('08 8D E0 1F 8E E2 1F 8C E4 1F 68 8D E6 1F')
    emit('C2 20 3B 8D E8 1F 7B 8D EA 1F E2 20 8B 68 8D EC 1F')
    emit('C2 20 AD F0 1F 0A 0A 0A 0A 0A AA E2 20')
    # Per record: 8 context bytes and 14 register/scratch bytes, 10 zero padding.
    for n,addr in enumerate([*range(0x129c+slot,0x12a4+slot), *range(0x1fe0,0x1fee)]):
        dest=0x2000+n
        b.extend([0xad,addr&255,addr>>8,0x9f,dest&255,dest>>8,0x7e])
    emit('C2 20 EE F0 1F AD F0 1F C9 00 04 E2 20 B0 04')
    b.extend([0x5c,loop&255,loop>>8,0x20])
    emit('A9 A5 8D FF 1F 80 FE')
    return bytes(b), continuation

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('base',type=Path)
    ap.add_argument('--out',type=Path,default=ROOT/'analysis/work/resolver_matrix')
    ap.add_argument('--db',type=lambda s:int(s,0),choices=[0,0x7e],default=0)
    ap.add_argument('--slot',type=lambda s:int(s,0),choices=[0,8,16],default=0)
    ap.add_argument('--ram-table',action='store_true')
    args=ap.parse_args()
    base=args.base.read_bytes()
    assert hashlib.sha256(base).hexdigest()==BASE_SHA256
    args.out.mkdir(parents=True,exist_ok=True)
    code,cont=harness(args.db,args.slot,args.ram_table)
    traces={}
    for variant in ('baseline','overlay'):
        rom=bytearray(base+b'\xff'*0x100000)
        rom[0x100:0x104]=bytes.fromhex('5c 00 81 20')
        rom[0x105:0x109]=bytes([0x5c,cont&255,cont>>8,0x20])
        rom[0x7ffc:0x7ffe]=bytes.fromhex('00 81')
        rom[0x100100:0x100100+len(code)]=code
        rom[0x7fd7]=0x0b
        if variant=='overlay':
            rom[HOOK_OFF:HOOK_OFF+len(HOOK)]=HOOK
            rom[STUB_OFF:STUB_OFF+len(STUB)]=STUB
        snes_checksum(rom)
        path=args.out/(variant+'.sfc');path.write_bytes(rom)
        ranges=[(0x100,0x104,'test reset trampoline'),
                (0x105,0x109,'test continuation trampoline'),
                (0x7ffc,0x7ffe,'test reset vector'),
                (0x7fd7,0x7fd8,'2 MiB test container'),
                (0x7fdc,0x7fe0,'checksum')]
        if variant=='overlay':ranges.append((HOOK_OFF,HOOK_OFF+len(HOOK),'resolver hook'))
        manifest={'base_sha256':BASE_SHA256,'allowed_original_changes':[
            {'start':a,'end':b,'before':base[a:b].hex(),'after':rom[a:b].hex(),'reason':r}
            for a,b,r in ranges]}
        manifest_path=args.out/(variant+'_manifest.json')
        manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
        check=subprocess.run([sys.executable,str(ROOT/'analysis/tools/verify_original_protection.py'),
                              str(args.base),str(path),str(manifest_path)],capture_output=True,text=True)
        assert check.returncode==0,check.stdout+check.stderr
        trace=args.out/(variant+'.bin')
        script=args.out/(variant+'.lua')
        # Generated test script, no frame-boundary CPU-state injection.
        script.write_text('''local frames=0
emu.addEventCallback(function()
 frames=frames+1
 if emu.read(0x1fff,emu.memType.snesWorkRam)==0xa5 then
  local f=assert(io.open(%s,"wb"))
  for i=0,1023 do
   for j=0,21 do
    f:write(string.char(emu.read(0x2000+i*32+j,emu.memType.snesWorkRam)))
   end
  end
  f:close(); emu.stop()
 elseif frames>600 then error("resolver matrix did not finish") end
end,emu.eventType.endFrame)
''' % json.dumps(str(trace.resolve())))
        if trace.exists():
            raise SystemExit(f'Refusing stale result overwrite: {trace}; select new --out')
        runner=ROOT/'analysis_wsc/tools/mesen_headless_runner'
        result=subprocess.run([str(runner),str(path),str(script),'20'],capture_output=True,text=True)
        assert trace.exists(), (variant,result.returncode,result.stdout,result.stderr)
        traces[variant]=trace.read_bytes()
        assert len(traces[variant])==1024*22
    different=[]
    bad_stacks=[]
    for i in range(1024):
        a=traces['baseline'][i*22:(i+1)*22]
        b=traces['overlay'][i*22:(i+1)*22]
        if a!=b: different.append({'id':i,'baseline':a.hex(),'overlay':b.hex()})
        if int.from_bytes(a[16:18],'little')!=0x1dff: bad_stacks.append(i)
    report={'case_count':1024,'differing_cases':different,'bad_stacks':bad_stacks,
            'pass':not different and not bad_stacks,
            'inputs':{'dp_1f':'2 * event ID','caller_x':'2 * event ID','y':args.slot,
                      'db':args.db,'dp':0,'M':8,'X':16,'memory_1684':int(args.ram_table)},
            'scope':'Resolver output context and captured A/X/Y/P/SP/DP/DB only; no event execution or invalid-ID compatibility. RAM table, when enabled, is synthetic.'}
    (args.out/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    assert report['pass']

if __name__=='__main__':main()
