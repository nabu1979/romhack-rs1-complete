# SFC armor-mapping checkpoint — 2026-09-21

Reviewed: 2026-09-27

- report SHA-256: `0be7cba1c8ce85c940f988992217f645050d4fb2d0648bc558df914b8ee9aa36`
- ZIP size: `2,524,663 bytes`
- ZIP SHA-256: `7cda2e402e199c673236c26bece8363a7bf19bfadb3a7d393640e3746dd9ffa9`
- entries: `146`
- expanded total: `3,171,204 bytes`
- ZIP CRC: pass

Accepted as static WSC/SFC defense-and-resistance mapping plus bounded prototype-build evidence.

Key payload: `B4 00 55 BC 00 00`
Actor fields: `+66..+6B`

The checkpoint verifies source mapping, build, branch destinations, ROM-write scope and preservation of the original enemy-data bank. It does not itself prove emulator runtime retention of the new six-byte initialization.

Runtime confirmation is recorded separately in `SFC_armor_runtime_checkpoint_2026-09-21.md`.
