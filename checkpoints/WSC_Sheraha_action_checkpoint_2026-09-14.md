# WSC Sheraha action-analysis checkpoint — 2026-09-14

Reviewed: 2026-09-27

## Source identity

Report:

- size: `14,709 bytes`
- SHA-256: `d21e54432e68a70e43b5e91d06f16751869ec9192286e88268b441593810a431`

ZIP:

- size: `259,717 bytes`
- SHA-256: `038bb99211a202c0c58fc09c76e05d1b470141816057192359ce6bb9dc3b0fc7`
- entries: `54`
- expanded total: `1,166,718 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 53/53 match
- ZIP report equals separately supplied report byte-for-byte

## Review result

Accepted as **WSC normal-state Sheraha action-selection reconstruction**.

Confirmed:

- F5 action decision is not a fixed sequence table,
- 12 learned spells are not uniformly sampled,
- school choice uses current mana and PRNG,
- magic-attempt test uses enemy AI + rank-dependent common bonus,
- learned bits are scanned high-to-low within the chosen school,
- mana-insufficient candidates are skipped without the adoption RNG call,
- per-spell adoption threshold depends on intelligence + rank-dependent table,
- fallback is Drain,
- mana is consumed and persists,
- tracked normal main path has no direct own-HP/elapsed-turn action switch,
- target selection is downstream,
- 4096 incoming PRNG states match model vs original CPU,
- 27 representative/state-variant cases match,
- action/RNG mismatches = 0.

Not established:

- measured in-battle action frequencies,
- complete status-condition branches,
- complete targeting/range semantics,
- all effects/animations,
- SFC equivalence,
- F5 collision safety.

## Important interpretation limits

The 4096 table is a conditional enumeration, not a battle-frequency distribution.

The zero Ice Javelin count under the fixed initial condition is not "never uses Ice Javelin"; another mana condition selects it.

Healing Water at HP40000 plus equal HP1/20000/40000 case results reject a simple low-HP healing switch **for the tracked main path only**.

## Key source hashes

- evidence.json: `77906a78a7324a299695f367893d3d82387f41179261b8c8b25d58e2d18961c6`
- model.py: `2d61d81b22f05fe4dc33fdaaf901d3488f45233be8daafb7159d91155a9e13d0`
- verify.py: `dc41d5fc39f75962c666d79d438c5c14b731a0dd3bef71e81c8bb7a90dac22ec`
- validation.json: `a6c1802a94f7046d4b54ab1990d8f6af5df36206ada3197b95c47b8110bd7c8a`
- seed_enumeration.json: `0e370502cf5447a7d794799e5e50231c2ca8a033262c55a8faeef48b77a5f970`
- replay.tsv: `d365e62216b16d47ec6c5bf4766d96f94e7b882802771ed28fee7deb143391b9`
- seed_replay.tsv: `dcfd2bcd98a4b5b7bbceb8de73f7c126f9d5b0ac3c745000f90e898d937b5aec`
- observe_corrected.tsv: `123c1b1b76f2099d6cb3fec596c1c33438690f9ffa645534cbdcf5782091174e`
- mana_trace.tsv: `643821b8b4d720ea4ad01462f22cc63af9ff4f26cb5137811f3cc6a277eed942`

## Key state identities

- `analysis/work/sheraha_action/ai_entry.mst`
  - 23,619 bytes
  - SHA-256 `dd5898ca822b079631fbd7a8e707ac8c00dbe8c5eb09e0cd8b5dafd1414353c4`
- `analysis/work/sheraha_action/ai_exit.mst`
  - 23,734 bytes
  - SHA-256 `bc1bbf02f8d8357eeb44a43665d2ab88f9b6fbf6551a25d2f1891a191ac62018`

Binary states are not stored in GitHub.

## Repository-native evidence

- `research/confirmed/WSC_SHERAHA_ACTION_SELECTION_2026-09-14.md`
- `research/evidence/WSC_SHERAHA_ACTION_SELECTION_2026-09-14.json`
- `checkpoints/WSC_Sheraha_action_2026-09-14/model.py`
- `checkpoints/WSC_Sheraha_action_2026-09-14/verify.py`
- `checkpoints/WSC_Sheraha_action_2026-09-14/validation.json`
- `checkpoints/WSC_Sheraha_action_2026-09-14/seed_enumeration.json`

Unit2C remains **in progress**.
