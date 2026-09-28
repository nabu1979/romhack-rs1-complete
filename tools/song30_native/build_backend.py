#!/usr/bin/env python3
"""Fetch pinned LGPL libgme source and build an instrumented SPC CPU/DSP bridge.

The dependency and resulting binary stay outside the repository. No game data.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request

REV = 'f68963b1de0633149b05732113d3c3113c6f63a1'
FILES = ['Snes_Spc.h', 'Snes_Spc.cpp', 'Spc_Cpu.cpp', 'Spc_Cpu.h',
         'Spc_Dsp.cpp', 'Spc_Dsp.h', 'blargg_common.h', 'blargg_config.h',
         'blargg_endian.h', 'blargg_source.h']


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[2]
    out = args.output.resolve()
    if out.is_relative_to(root):
        raise ValueError('backend output must be outside repository')
    out.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for name in FILES:
        raw = urllib.request.urlopen(f'https://raw.githubusercontent.com/libgme/game-music-emu/{REV}/gme/{name}', timeout=60).read()
        (out/name).write_bytes(raw)
        hashes[name] = hashlib.sha256(raw).hexdigest()
    here = Path(__file__).resolve().parent
    command = ['g++', '-O2', '-std=c++17', '-shared', '-fPIC', '-DBLARGG_LITTLE_ENDIAN=1',
               '-I'+str(out), '-include', str(here/'bridge.h'), str(here/'bridge.cpp')]
    command += [str(out/name) for name in ['Snes_Spc.cpp', 'Spc_Cpu.cpp', 'Spc_Dsp.cpp']]
    command += ['-o', str(out/'librs1spc.so')]
    subprocess.run(command, check=True)
    manifest = dict(repository='https://github.com/libgme/game-music-emu', revision=REV,
                    source_sha256=hashes, license='LGPL-2.1-or-later; notices in source',
                    bridge_sha256={name:hashlib.sha256((here/name).read_bytes()).hexdigest()
                                   for name in ['bridge.cpp', 'bridge.h']},
                    compiler=subprocess.check_output(['g++', '--version'], text=True).splitlines()[0])
    (out/'backend.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(out/'librs1spc.so')


if __name__ == '__main__':
    main()
