#!/usr/bin/env python3
"""Reject every original-1MiB change not present in a PoC manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("base", type=Path)
    ap.add_argument("candidate", type=Path)
    ap.add_argument("manifest", type=Path)
    args = ap.parse_args()
    base, candidate = args.base.read_bytes(), args.candidate.read_bytes()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if len(base) != 0x100000 or len(candidate) < len(base):
        raise SystemExit("FAIL: invalid base size or truncated candidate")
    if hashlib.sha256(base).hexdigest() != manifest["base_sha256"]:
        raise SystemExit("FAIL: baseline hash mismatch")
    allowed = set()
    for r in manifest["allowed_original_changes"]:
        if not 0 <= r["start"] < r["end"] <= len(base):
            raise SystemExit("FAIL: invalid allowlist range")
        if "before" in r and base[r["start"]:r["end"]].hex() != r["before"]:
            raise SystemExit("FAIL: expected original bytes mismatch")
        if "after" in r and candidate[r["start"]:r["end"]].hex() != r["after"]:
            raise SystemExit("FAIL: expected replacement bytes mismatch")
        allowed.update(range(r["start"], r["end"]))
    changed = {i for i, (a, b) in enumerate(zip(base, candidate)) if a != b}
    unexpected = sorted(changed - allowed)
    missing = sorted(allowed - changed)
    result = {"changed_original_bytes": len(changed), "allowed_addresses": len(allowed),
              "unexpected": unexpected, "allowed_but_unchanged": missing,
              "pass": not unexpected}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["pass"] else 1)


if __name__ == "__main__":
    main()
