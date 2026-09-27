# SFC Sheraha defense / armor / resistance mapping — 2026-09-21

Reviewed: 2026-09-27

## Source identity
- report size: 5,380 bytes
- report SHA-256: `0be7cba1c8ce85c940f988992217f645050d4fb2d0648bc558df914b8ee9aa36`
- checkpoint ZIP size: 2,524,663 bytes
- checkpoint SHA-256: `7cda2e402e199c673236c26bece8363a7bf19bfadb3a7d393640e3746dd9ffa9`
- entries: 146
- expanded total: 3,171,204 bytes
- ZIP CRC: pass

## Main conclusion
WSC Sheraha defense and five armor records were traced to their runtime contribution and matched to SFC structures.

Enemy-body defense:
- WSC F5 `+03 = B4`,
- initializes actor `+66`,
- decimal defense = 180.

Armor IDs and shared five-byte definitions:
- BE -> `18 00 80 00 00`
- CE -> `18 44 00 00 00`
- D1 -> `18 10 00 00 00`
- D3 -> `18 01 00 00 00`
- C1 -> `18 00 3C 00 00`

All five are type1 for the reviewed path. Defense-add fields are zero; resistance bits OR into actor `+68/+69`.

Combined initialized bytes: `B4 00 55 BC 00 00` for actor `+66..+6B`, matching previously captured WSC battle RAM.

## Prototype implementation
The expansion definition adds six bytes at `22:8118..811D` and writes them to `+66..+6B` only after the existing added-context/F5 guard succeeds.

The prototype writes the post-initialization result rather than reinserting all five armor IDs into the SFC action/equipment sequence. This is a scoped implementation choice.

Build validation confirmed:
- loader growth 567 -> 591 bytes,
- repaired hook remains at `09:F3B8`,
- 20 branch destinations checked,
- ROM write scope bounded,
- original enemy-data region unchanged.

Probe ROM SHA-256: `8a9e866c7bf3828df9d0b4b3df03d546d10c7135c0b75351620c848022778e83`.

## Limits
Static mapping/build only at this checkpoint. Runtime retention and battle-end evidence are in `SFC_ARMOR_RUNTIME_2026-09-21.md`.

Individual set bits are not independently mapped here to every named resistance/effect.
