#!/usr/bin/env python3
"""Extract RS1 text-like runs from mixed event bytecode without interpreting opcodes."""

from __future__ import annotations

import argparse
from pathlib import Path
from rs1_charset import SINGLE, KANJI


def runs(data: bytes, base: int = 0, minimum: int = 4):
    current: list[str] = []
    start = None
    i = 0
    while i < len(data):
        b = data[i]
        token = None
        width = 1
        if b == 0x3F and i + 1 < len(data) and data[i + 1] in KANJI:
            token = KANJI[data[i + 1]]
            width = 2
        elif b in SINGLE:
            token = SINGLE[b]
        elif b in (0x10, 0xFE):
            token = " "
        if token is not None:
            if start is None:
                start = i
            current.append(token)
            i += width
            continue
        text = "".join(current).strip()
        if start is not None and len(text.replace(" ", "")) >= minimum:
            yield base + start, base + i, text
        current = []
        start = None
        i += 1
    text = "".join(current).strip()
    if start is not None and len(text.replace(" ", "")) >= minimum:
        yield base + start, base + len(data), text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom", type=Path)
    ap.add_argument("--start", type=lambda x: int(x, 0), default=0)
    ap.add_argument("--end", type=lambda x: int(x, 0))
    ap.add_argument("--minimum", type=int, default=4)
    ap.add_argument("--contains")
    args = ap.parse_args()
    data = args.rom.read_bytes()
    end = len(data) if args.end is None else args.end
    for a, b, text in runs(data[args.start:end], args.start, args.minimum):
        if args.contains and args.contains not in text:
            continue
        print(f"{a:08X}-{b-1:08X}\t{text}")


if __name__ == "__main__":
    main()
