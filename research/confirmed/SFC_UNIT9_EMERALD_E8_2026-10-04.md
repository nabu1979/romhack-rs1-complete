# E8 native equipment / battle transfer (bounded)

Base main `cf1f6e820d46e2bb5e031957c5488eb639ed9c3d`. This closes the approved E8-only equipment/transfer acceptance conditions, not Unit9 or Unit10.

- Current predecessor `737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248` -> fixed `2f6ae88efc1bdc399c0520022aeb2f69e1e210b47aca4466c0a8fa4bde1f631f`, both 2MiB. Independent builds match. Only `0EE108:08->18`, checksum `007FDC/007FDE` change. All music, helpers, other items and remaining bytes identical; allocation0.
- Source class08 is **head index0**, not finger. Original `00:A837` reads definition, `BIT08`, `AND07`, compares selected armor index `1614`. Existing native D3 class08 and actual menu pixels confirm the head slot. Original full equipment VM `0ED54D..0ED625` remains byte-identical.
- Six ordinary-menu cases: E8 predecessor/fixed, native BE predecessor/fixed, bag-only predecessor/fixed. Preparation writes exactly128 bag bytes `101D..109C`; item/count1 then the existing seven stones/count1, restFF. Progress/equipment/derived fields are not seeded. Existing mapAA approach state retains historical06CD-warp lineage; no new warp.
- E8 is legally moved by original menu to `0045/0046`, bag item becomesFF00. Defense remains0. E8 predecessor field resistance0000; fixed8000. Trace reads actual E8 definition and records original VM `1D:D60F` OR through `00:E0F3`, VM next `1D:D61E`, into0069=80.
- Four ordinary A/acceptance battle entries: each calculated word is transferred to `16068/16069`. Character128bytes, bag, progress0D, max enemyHP40000 preserved. No equipment, resistance, PC, event cursor, choice or battle-result injection.
- Full paired WRAM: E8 menu differs only0069 (00->80) and13C9 (definition08->18); E8 battle differs only0069 and16069. BE menu/battle and bag-only pairs are completely byte-identical. BE’s existing five-byte definition equals fixedE8 exactly.
- 10 processes exit0; menu660frames, battle653frames. Nine processes have0 diagnostics. BE-fixed battle has24,152 uninitialized-read diagnostics, retained with unproven cause; its final main-CPU WRAM is identical to BE predecessor. State-restored debugger access metadata and asynchronous process stop are distinct from functional snapshots. No clean-global-regression claim.
- Saved checker normal and `-O` PASS:180 artifact hashes,8 semantic negatives+3 builder negatives. Screenshot `e8_fixed/final.png` was pixel-inspected and shows head/Emerald/defense0.

## Portable reproduction

Place `fixture.py`, `replay.py`, `probe.lua`, `check.py` together, e.g. `tools/unit9_emerald_e8/`. The input arguments are hash-pinned. Use pre-existing runtime; no installation.

```sh
python tools/unit9_emerald_e8/fixture.py --parent "$PARENT" --wsc "$WSC" --output "$INDEPENDENT" --manifest "$MANIFEST"
python tools/unit9_emerald_e8/replay.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --work "$WORK"
python tools/unit9_emerald_e8/check.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --independent "$INDEPENDENT" --work "$WORK"
python tools/unit9_emerald_e8/check.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --independent "$INDEPENDENT" --work "$WORK" --verify-only
python -O tools/unit9_emerald_e8/check.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --independent "$INDEPENDENT" --work "$WORK" --verify-only
```

Sanitized publishable aggregate: `runs/evidence.json`. ROM/runtime/state/raw RAM/PNG/logs stay private. No new bundle.

Limits: explicit initial possession, one character/mapAA, native calculation and transfer only. No damage/status/immunity-name, WSC live-effect or full-engine claim. E0/E2/E3/E5/E6/E7’s six other official0x10 differences remain confirmed data facts with adoption pending; unchanged. No music change, escape-policy reopening, long traversal or Unit10 architecture/layout/BPS work.

Next: parent may promote this narrow result and choose the next remaining approved Unit9 required path. Recommended GPT-6.1 Sol / Medium for bounded source/evidence reconciliation; no automatic expansion of the E8 acceptance criteria.

Published aggregate: `research/evidence/UNIT9_EMERALD_E8_2026-10-04.json`; portable sources are kept together under `tools/unit9_emerald_e8/`. This E8 scope was selected from the approved Magic/Emerald target. The separate six definitions require adoption-scope confirmation before any changes: E0/E2/E3/E5/E6/E7 each differs from official WSC by the same enabling0x10 bit, but a technical difference table alone is not implementation authorization. See `research/confirmed/WSC_PRIMARY_FACTS_2026-09-08.md` and the approved plan; current candidate deliberately preserves all six SFC bytes.
