# SFC natural-call candidates checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_natural_call_candidates.zip`
- Size: `4,095 bytes`
- SHA-256: `1a936729d8048d43cd9df4cecf33157a98218a94768aa437b4c4d824cbf4f4e5`
- Entries: `4`
- Expanded total: `7,985 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

## Review result

Accepted as **static ROM candidate identification**.

Confirmed:

- event0355 raw = `1B 00 6E 1B 00 70 00 71`,
- 0355 calls 006E and then 0070 under the already-reviewed opcode1B semantics,
- 006E and 0070 are ship-guidance text fragments,
- 0077 starts with a call to 0045,
- event-head inventory was generated from pointer-defined event entries on the base ROM.

Not confirmed:

- NPC,
- map,
- placement,
- natural reachability from the current save,
- natural call/return execution of 0355,
- natural call/return execution of 0077.

## Source identities

- report: `a5fae259be938860622d65d6f947e83888056a8c7af02d31ad80e5d1180953fc`
- script: `b0e5100519ccdcefbe847125a8129a1197ef3779e24973c9fef2066f2938fcf1`
- output JSON: `1d84bbc7564310d712abbc6209a9c8c2395127d949baf1f4dea18966503d745e`

## Repository-native evidence

- `tools/sfc_call_heads.py`
- `research/evidence/SFC_CALL_HEADS_2026-09-12.json`
- `research/confirmed/SFC_NATURAL_CALL_CANDIDATES_2026-09-12.md`

## Next unit

Identify the NPC/map placement reference for 0355 only.

If 0355 is expensive to reach, compare against 0077 before any gameplay operation.
