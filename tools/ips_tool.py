#!/usr/bin/env python3
"""Minimal IPS parser/applier and record reporter (standard IPS, including RLE)."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def parse_ips(blob: bytes):
    if not blob.startswith(b"PATCH"):
        raise ValueError("not an IPS patch")
    pos = 5
    records = []
    while blob[pos:pos + 3] != b"EOF":
        if pos + 5 > len(blob):
            raise ValueError("truncated IPS record header")
        offset = int.from_bytes(blob[pos:pos + 3], "big")
        size = int.from_bytes(blob[pos + 3:pos + 5], "big")
        pos += 5
        if size:
            data = blob[pos:pos + size]
            if len(data) != size:
                raise ValueError("truncated IPS record data")
            pos += size
            records.append({"offset": offset, "size": size, "rle": False, "data": data})
        else:
            if pos + 3 > len(blob):
                raise ValueError("truncated IPS RLE record")
            run_size = int.from_bytes(blob[pos:pos + 2], "big")
            value = blob[pos + 2]
            pos += 3
            records.append({"offset": offset, "size": run_size, "rle": True,
                            "value": value, "data": bytes([value]) * run_size})
    pos += 3
    truncate_to = None
    if len(blob) - pos == 3:
        truncate_to = int.from_bytes(blob[pos:pos + 3], "big")
        pos += 3
    if pos != len(blob):
        raise ValueError(f"unexpected {len(blob) - pos} trailing bytes")
    return records, truncate_to


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ips", type=Path)
    ap.add_argument("--rom", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--prepend-zero-header", type=int, default=0,
                    help="prepend this many zero bytes before applying the IPS")
    args = ap.parse_args()

    ips = args.ips.read_bytes()
    records, truncate_to = parse_ips(ips)
    result = None
    original_size = None
    if args.rom:
        src = (b"\x00" * args.prepend_zero_header) + args.rom.read_bytes()
        original_size = len(src)
        dst = bytearray(src)
        for rec in records:
            end = rec["offset"] + rec["size"]
            if end > len(dst):
                dst.extend(b"\x00" * (end - len(dst)))
            dst[rec["offset"]:end] = rec["data"]
        if truncate_to is not None:
            del dst[truncate_to:]
        result = bytes(dst)
        if args.out:
            args.out.write_bytes(result)

    summary = {
        "ips_sha256": sha256(ips),
        "record_count": len(records),
        "literal_records": sum(not r["rle"] for r in records),
        "rle_records": sum(r["rle"] for r in records),
        "encoded_payload_bytes": sum((r["size"] if not r["rle"] else 3) for r in records),
        "decoded_write_bytes": sum(r["size"] for r in records),
        "min_offset": min(r["offset"] for r in records),
        "max_end_exclusive": max(r["offset"] + r["size"] for r in records),
        "truncate_to": truncate_to,
        "source_size": original_size,
        "output_size": len(result) if result is not None else None,
        "source_sha256": sha256(args.rom.read_bytes()) if args.rom else None,
        "output_sha256": sha256(result) if result is not None else None,
        "records": [
            {k: v for k, v in r.items() if k != "data"}
            for r in records
        ],
    }
    rendered = json.dumps(summary, ensure_ascii=False, indent=2)
    if args.json:
        args.json.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
