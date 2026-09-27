# SFC expansion-ROM definition-loader checkpoint — 2026-09-16

Reviewed: 2026-09-27

## Source identity

- report size: `7,371 bytes`
- report SHA-256: `6de01ec834c9b2411aaef4c244bb5ed78e87625076609f0ef0d3fca4b409be67`
- ZIP size: `1,438,389 bytes`
- ZIP SHA-256: `26cd6c2364247be25c39073f57318b9bf082d373975c0e0d7d9e1b2f0c38da36`
- entries: `55`
- expanded total: `1,632,420 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 54/54 match
- ZIP report equals separately supplied report

## Review result

Accepted as **expansion-ROM action-definition loader -> dedicated AI evidence**.

Confirmed:

- definition payload at22:8100..810E is15 bytes,
- HP40000 and maxHP40000 loaded from ROM,
- intelligence-equivalent stat80 loaded,
- one action slot64:09 + seven FF:FF slots + count1,
- five converted spell pairs expand to current/max mana and learned masks,
- valid target loads only the documented fields,
- seven fallback cases preserve the full256-byte actor work area,
- all eight cases preserve reviewed return registers and context,
- valid loaded state reaches AI without definition reload,
- selector chooses Whirlpool81:07,
- one combined event->startup->actor init->ROM read->AI selection run reaches frame270,
- all15 payload bytes are observed from ROM,
- original enemy-data region remains unchanged.

Important limits:

- actor ID6D->F5 is still a one-time RAM fixture operation,
- added formation/enemy generation is not implemented,
- full WSC enemy record is not converted,
- armor/other stats/resistances/graphics/name are not included,
- selected Whirlpool is not executed in the combined run.

## Validation

`validation.json`:
- PASS within scoped action-data definition
- valid_loader_cases=1
- unchanged_fallback_cases=7
- register_context_matches=8
- ROM_definition_bytes_observed=15
- combined_event_to_selection=true
- combined_frames=270
- action=81:07
- private_rng_end=52:0F
- native_loads_in_combined_run=1
- original_enemy_data_unchanged=true
- fixture_enemy_id_override=true
- complete_WSC_enemy_conversion=false

## Key source hashes

- build_probe.py: `6482b814de3313e0c65e0a9d94e995d4c0573d24061c7f62dad7abbd098a8ba0`
- capture.lua: `4624afae4515743a014b5d8eb77e420db7aec993f388c2a2b66ccf9594f970b9`
- test_loader.lua: `2ee2615884188e2703b1542f2b40acfb145d68d91fb7d294701661d6a1155b73`
- to_ai.lua: `6916c74d993852a06fce37da20f3538330d58f9042951481688350222c337cb3`
- combined.lua: `a50104be23124129c7d28c79f04cf524cd18607d6d0d94e187653a7c38d9344e`
- verify.py: `83b690371823f37e785c2b6819848c1dbe9b16aaf34990901728a7d480f74f90`
- validation.json: `e0ddedd7bc1c09bc4927db188ce5cbef8d02f05bd91628fe8522a8ff1a9c9f81`
- manifest.json: `89da154abae7a2f661c2b26dc733fe286e517b2227b6cbbacb8b4306814f6750`

## State identities

- loader_entry.mss:162,875 bytes / SHA `36d2c02d60cf805680b217d350352707e876711c3bf6dfdaa2ed10af34d13587`
- loaded.mss:162,879 bytes / SHA `07fff9b75c8c8380dade58e7cce7e7e60e6e15c49878c922de664be913d05f01`
- selected.mss:166,763 bytes / SHA `d7e3971939ceb40616735caedd42ba5b08d40aa7525871024b0901326eb72a0a`
- combined_selected.mss:166,736 bytes / SHA `52c4f69853b520876fe8a4eac0ed82f165457d2ed1dae9be2bdb2c7891427ba2`

Binary states are not stored in GitHub.

## Unit state

Unit2C remains **in progress**.
