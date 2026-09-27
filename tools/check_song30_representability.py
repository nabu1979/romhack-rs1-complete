#!/usr/bin/env python3
"""Reject malformed inputs and structural-core regressions; no ROM output."""
import argparse
import json
import tempfile
from pathlib import Path
import song30_representability as probe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sfc', type=Path, required=True)
    ap.add_argument('--wsc', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    sfc = probe.identified(args.sfc, 0x100000, probe.SFC_SHA)
    wsc = probe.identified(args.wsc, 0x400000, probe.WSC_SHA)
    _, tracks = probe.decode_wsc(wsc)
    lengths = list(sfc[probe.SPC_FILE_BASE+0x19F4:probe.SPC_FILE_BASE+0x1A03])
    core, metadata = probe.make_sfc_core(tracks, lengths)
    probe.verify_sfc_core(core, metadata, tracks, lengths)
    checks = [dict(name='unmodified structural core', status='PASS')]

    def reject(name, operation):
        try:
            operation()
        except (ValueError, KeyError) as exc:
            checks.append(dict(name=name, status='PASS: rejected', reason=str(exc)))
        else:
            raise ValueError('unexpected acceptance: '+name)

    for label, raw, sha in [('SFC', sfc, probe.SFC_SHA), ('WSC', wsc, probe.WSC_SHA)]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'modified.rom'
            bad = bytearray(raw)
            bad[100] ^= 1
            path.write_bytes(bad)
            reject(label+' wrong hash', lambda: probe.identified(path, len(raw), sha))
    for label, offset, value in [
        ('duration', metadata[0]['start'], core[metadata[0]['start']]+1),
        ('loop target', metadata[0]['end']-2, 0),
        ('unknown command', metadata[0]['start'], 0xFE),
    ]:
        bad = bytearray(core)
        bad[offset] = value
        reject('SFC core '+label, lambda: probe.verify_sfc_core(bytes(bad), metadata, tracks, lengths))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(checks, indent=2)+'\n')
    print(f'{len(checks)} checks: PASS')


if __name__ == '__main__':
    main()
