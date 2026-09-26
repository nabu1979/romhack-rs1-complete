# SFC event0355 placement checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_0355_placement.zip`
- Size: `4,831 bytes`
- SHA-256: `180f0d3e544cefad81eb1c9b34487c3a2647cb810d79b9db9f14604044b72d5f`
- Entries: `4`
- Expanded total: `12,904 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

## Review result

Accepted with evidence levels separated.

### Direct ROM confirmation

- placement block index15: `0C0C7D..0C0CF2`
- target record: `0C0CB6`
- raw: `00 0F 3C 4D 04 0D 55 03 00`
- parsed event field: `0355`
- bounded parser is structurally consistent with the map0A control record that points to the naturally observed event034D

### Strong inference

- map header name index `2F` corresponds to the fixed-width name record interpreted as **オービル**
- bytes `3C 4D` are interpreted as initial placement coordinate `(60,77)`
- when combined with event0355 child text006E/0070, the target is likely an Orville guide/ship-information NPC

These are not promoted to direct runtime proof because the SFC placement loader/display-name lookup was not dynamically traced.

### Not confirmed

- rendered NPC identity
- runtime loader semantics for all placement fields
- current live coordinates/facing
- visibility/condition rules
- natural interaction -> event0355
- reachability from the current Ismas state

## Source identities

- report: `0be5c72fb8b1793a9be94027867d07b468fa7deac50bbeac6da42656ac898ebe`
- script: `495c42234ef1bca43bbf3de06b934ee394f10a18c7951a17eec7170ccdd539db`
- JSON: `5b871748abf85d3497b6556aa1bc7b366dd2b62ef58e77a83454452717fce45d`

## Repository-native evidence

- `research/confirmed/SFC_0355_PLACEMENT_REFERENCE_2026-09-12.md`
- `research/evidence/SFC_0355_PLACEMENT_2026-09-12.json`
- `tools/sfc_0355_placement.py`

## Historical old-Work question

The old Work response ended by asking whether Orville is quickly reachable from the early-Ismas state.

That question is preserved only as historical workflow context. It is not a current user request and is not answered or adopted as the next task by this checkpoint review.
