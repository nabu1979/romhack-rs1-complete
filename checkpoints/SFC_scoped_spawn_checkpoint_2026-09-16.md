# SFC scoped-spawn checkpoint — 2026-09-16

Reviewed: 2026-09-27

- report SHA-256: `b5f661719102ff180051aa60fac4837acc29307db4ebcb55717233dd6b1dc343`
- checkpoint ZIP size: `1,849,576 bytes`
- checkpoint ZIP SHA-256: `157d519a7c7357c2ccfc71cfe97dbc7606551323332d6c51f5fd5dc319d2211d`
- entries: `85`
- expanded total: `2,213,760 bytes`
- ZIP CRC: pass

Accepted as evidence that ROM-side scoped F5 generation can replace the previous Lua enemy-ID override and reach the dedicated selector.

Key validation:
- fallback cases: 6,
- compared formation bytes per fallback: 8192,
- enemy-ID harness override: false,
- artificial event entry: true,
- action: `81:07`,
- private RNG end: `52:0F`,
- original data bank preserved.

Later status: spawn proof remains valid, but the inherited definition-loader hook placement is superseded by the repaired base-stats checkpoint because the earlier hook overlapped the original allocation-failure branch target.

Binary states/ROM are not stored in GitHub; this file records checkpoint identity and reviewed scope.
