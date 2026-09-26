# SFC HP load-candidates checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_HP_load_candidates.zip`
- Size: `4,288 bytes`
- SHA-256: `b9deae218984d6a4a575ec555b21f408f45104a8ce866dcb3b57c125948ca173`
- Entries: `4`
- Expanded total: `7,026 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

## Review result

Accepted as **Unit2A candidate narrowing only**.

Directly retained:

- selected enemy-record raw values,
- 16-byte record spacing,
- common-bytecode block around `0EA3EE..0EA440`,
- candidate base `8A08`,
- called raw block `0ED8F3 = 27 96 27 96 06`.

Candidate interpretation only:

- bank selection,
- ×16 index arithmetic,
- base addition,
- word read/cursor advance,
- HP semantics.

Not confirmed:

- HP RAM destination,
- current/max HP identity,
- signed/range behavior,
- damage,
- healing,
- defeat check,
- HP40000 safety or required patch,
- SFC upper limit.

## Source identities

- report: `f232a463cbce40908d3588968428fcea642c663e0b66f15b44de0699c7bfb376`
- script: `9e3f4cc75685963cd1eb2497d9ed1258b24c8082f9ab2c72107acc3c3738f340`
- JSON: `e9aaae3d21384ae176f0dc422a1b90825fc1741f7e04f8c0778d83ea44b444ad`

## Repository-native evidence

- `research/evidence/SFC_HP_LOAD_CANDIDATES_2026-09-12.md`
- `research/evidence/SFC_HP_LOAD_CANDIDATES_2026-09-12.json`
- `tools/sfc_hp_load_candidates.py`

Unit2A is **in progress**, not complete.

The old Work prompt asking to continue into HP destination tracing is not carried forward as a current user request.
