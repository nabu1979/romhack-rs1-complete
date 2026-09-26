# SFC HP arithmetic-path checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_HP_arithmetic_path.zip`
- Size: `13,130 bytes`
- SHA-256: `ccb628001eb501c89abdf23e84f5f621e62b431c47282d9197f8e5a1e2aaf552`
- Entries: `7`
- Expanded total: `29,110 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 6/6 match

## Review result

Accepted as **Unit2A completion evidence**.

Confirmed for the reviewed path:

- `7F:600E + slot*100` = current HP,
- `7F:6010 + slot*100` = maximum HP,
- subtract-and-floor-zero path,
- heal-and-cap-at-max path,
- unsigned comparison behavior,
- no 32767-specific clamp in the reviewed arithmetic,
- zero-HP branch to a battle-slot state update.

Not confirmed:

- full defeat completion,
- display,
- battle return,
- all HP paths,
- live HP40000 safety,
- safe SFC maximum.

## Source identities

- report: `18f4c32b2542c4e69f33c27c8e61a7934ec143034aaeb70bb412fe3b1276eaa2`
- evidence script: `0895eabd73248422eb812bab67df999c57ca5d2186b2be851110ad063911bf54`
- evidence JSON: `84975f859d732c6f8edb27939884ba241c796f66d01ee5a0662955483ce81e6d`

## Repository-native evidence

- `research/confirmed/SFC_HP_ARITHMETIC_PATH_2026-09-12.md`
- `research/evidence/SFC_HP_ARITHMETIC_PATH_2026-09-12.json`
- `tools/sfc_hp_arithmetic_evidence.py`

## Unit status

- Unit2A: **PASS / complete**
- Unit2B: **planned next / not started**

The old Work proposal to start boundary-value execution is not treated as a current user instruction.
