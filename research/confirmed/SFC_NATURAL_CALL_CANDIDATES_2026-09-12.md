# SFC 通常会話の子呼出し候補 — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_natural_call_candidates.zip`
- size: `4,095 bytes`
- SHA-256: `1a936729d8048d43cd9df4cecf33157a98218a94768aa437b4c4d824cbf4f4e5`
- entries: `4`
- expanded total: `7,985 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 listed files match

Source report:

- `deliverables/SFC_natural_call_candidates.md`
- size: `2,788 bytes`
- SHA-256: `a5fae259be938860622d65d6f947e83888056a8c7af02d31ad80e5d1180953fc`

No gameplay operation, ROM modification, save-state update, or artificial runtime-state test was performed in this unit.

## Base ROM

SFC Rev.1:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

## Confirmed ROM structure

### Event 0355

Pointer-defined event range:

- file start: `0x0DFC8E`
- end exclusive: `0x0DFC96`

Raw:

`1B 00 6E 1B 00 70 00 71`

Using the already-reviewed opcode1B interpretation:

1. parent 0355 calls child `006E`,
2. after return, parent cursor is `1B:FC91`,
3. parent then calls child `0070`,
4. after return, parent cursor is `1B:FC94`,
5. the final `00 71` handling is interpreted using the existing event-instruction analysis; this unit did not dynamically execute it.

Thus 0355 is retained as a strong candidate for a natural normal-table parent event with two child calls.

### Child 006E

Range:

- `0x0D2E2E..0x0D2E3C`

Raw:

`2D D1 A6 A3 FF 2D C0 8B 90 A2 3F 70 5B 10`

The source analysis identifies this as a ship-guidance text fragment including place-name expansion.

### Child 0070

Range:

- `0x0D2E4A..0x0D2E58`

Raw:

`2D CB A6 A3 FF 2D B5 8B 90 A2 3F 70 5B 10`

Likewise retained as a ship-guidance text fragment with place-name expansion.

### Event 0077

Range:

- `0x0D2F64..0x0D2F98`

Starts:

`1B 00 45`

Thus 0077 is another original event-entry candidate that calls 0045.

It is kept as a fallback candidate only; this unit did not identify its NPC/location either.

## Scope of the entry-head scan

The supplied script searches pointer-defined event entries and reports cases whose first byte is known opcode `1B`.

This is **not**:

- a complete event decoder,
- a complete list of all call instructions,
- proof that each candidate is naturally reachable in the current save,
- proof of NPC or map placement.

The script intentionally avoids arbitrary byte scanning inside event bodies.

## Relation to prior work

The prior artificial fixture `0046 -> 002E -> 0046` has already confirmed the normal-table call/return mechanism under a controlled entry-ID redirection.

This unit does **not** use that fixture as natural-reachability evidence.

A previously observed natural conversation `034D` completed by natural input, but it contains no child call.

Do not infer that 0355 belongs to the same NPC/map merely because the IDs are numerically close.

## Not yet confirmed

Still unknown:

- which NPC references 0355,
- which map contains that NPC,
- the NPC placement coordinates,
- the conditions under which that NPC uses 0355,
- whether the current corridor save can reach it cheaply,
- whether 0077 would be a cheaper natural call candidate.

## Next bounded unit

Trace only the static reference relationship for event `0355`:

1. find references from NPC/map placement or actor/conversation tables to 0355,
2. identify one map,
3. identify the corresponding NPC/actor entry,
4. record coordinates/facing/conditions if present,
5. determine whether the existing save can plausibly reach it without unrelated event progression.

If 0355 requires materially distant progression, compare the reachability cost with candidate 0077.

Do not broaden into a full NPC-placement decoder.

Do not perform gameplay input or update savestates in this unit.

Before later gameplay operation, present the identified map/NPC target for review.


## Follow-up placement reference

A later targeted static placement check is recorded in:

`research/confirmed/SFC_0355_PLACEMENT_REFERENCE_2026-09-12.md`

It establishes, within the bounded placement parser:

- map index15 contains one parsed record referencing event0355 at `0C0CB6`.

It strongly supports, but does not dynamically prove:

- map index15 = オービル,
- initial target coordinate = `(60,77)`,
- the event0355 target being an Orville guide/ship-information NPC.

On-screen NPC identity, runtime interaction, visibility conditions, and reachability from the current Ismas state remain unconfirmed.

The old Work reachability question is historical context only and is not automatically adopted as the next task.
