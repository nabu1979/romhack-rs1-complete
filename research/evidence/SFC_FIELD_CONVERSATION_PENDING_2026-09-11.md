# SFC normal-field conversation reachability — pending

Reviewed: 2026-09-27

## Status

**Resolved for the approved Unit 1 scope. Natural field conversation, child call, and ordinary child-end parent resume are now confirmed in one example.**

The checkpoint shows field movement and verified input delivery, but does not show a natural normal-field conversation entering the event resolver or completing parent/child call-return.

No ROM patch, CPU register injection, or RAM injection was used.

## Progress chain

The reused v14 interior state was advanced through short, bounded input scripts:

1. `sfc_field_approach.lua`
2. `sfc_field_exit.lua`
3. `sfc_field_door.lua`
4. `sfc_field_contact.lua`
5. `sfc_field_input_diagnostic.lua`

Each segment saved a successor state and stopped explicitly.

The visual interpretation of an upper-room object was corrected during the work: it is treated as symmetric room equipment, not a confirmed NPC.

A human-shaped display was later seen in the corridor, but:

- exact relative position is unconfirmed,
- contact/collision is unconfirmed,
- A once did not start a resolver path,
- no resolver/parent-child event trace resulted.

Therefore "normal conversation reachable" is not established.

## Latest state

`analysis/work/sfc_field_input_diagnostic/last.mss`

- frame at stop: 7528
- size: `128,225 bytes`
- SHA-256: `0cbff606861db826cdffc2aa06e93a973abdcf05d3f5312dbc6c1c537e471f72`
- created from a main-CPU exec callback
- **reload not yet verified**

Do not promote this state to a verified resume checkpoint until it is reloaded and its expected state/screen are checked.

## Input diagnostic at latest corridor state

The diagnostic begins from frame7514 and records:

- mode1684=00
- DP=1200
- current/end context remains `1A:FA5F / 1A:FA5F`

Right input:

- request frames 2–4
- JOY1/game-side reception frames 3–5 = `0100`
- releases to zero

A input:

- request frames 8–10
- JOY1/game-side reception frames 9–11 = `0080`
- releases to zero

No watched resolver/call-return point fires during this bounded diagnostic.

## Invalid / limited evidence

Do not infer conversation failure from waiting duration.

Do not infer an NPC merely from sprite-like appearance.

Do not treat camera movement or field-like graphics as proof that the player is positioned for conversation.

Do not treat the prior artificial `0046 -> 002E` fixture as natural reachability evidence.

One image artifact:

`analysis/work/sfc_field_exit/screen_024.ppm`

was incomplete/truncated and was excluded from visual interpretation.

## Next question

Starting from the latest corridor state after first reload-verifying it:

> Which game-side position/facing/movement/contact/conversation-acceptance condition prevents this A press from entering a normal conversation?

Trace from the already-confirmed JOY1/game-RAM input reception toward the relevant acceptance logic only as far as necessary.

Stop when either:

- a natural conversation starts and can be traced through the planned normal-field example, or
- the concrete reject condition is identified.

No repeated waiting or periodic A resend.


## 2026-09-12 static candidate update

A later read-only ROM analysis identified a stronger natural parent/child conversation target without changing gameplay state.

Event `0355`:

- file `0x0DFC8E..0x0DFC96`
- raw `1B 00 6E 1B 00 70 00 71`
- calls child `006E` and then child `0070`

The child records are ship-guidance text fragments.

This does **not** establish:

- NPC identity,
- map,
- coordinates,
- current-save reachability,
- natural runtime execution.

Do not infer co-location from numerical proximity to the previously observed natural conversation `034D`.

Current next step is static NPC/map reference tracing for `0355`, before further gameplay input.

See `research/confirmed/SFC_NATURAL_CALL_CANDIDATES_2026-09-12.md`.


## 2026-09-12 natural conversation update

A later natural-input run resolved the earlier reachability problem.

Confirmed:

- field conversation parent `0130`,
- normal resolver / mode1684=00,
- DP=1200,
- parent depth0,
- opcode1B child call to `0015`,
- child depth1,
- parent cursor/end retained during child execution.

The supplied decline branch then exits the conversation and returns to the field.

Not confirmed:

- child0015 ending through `A154 -> A168`,
- parent0130 continuation through `A0A5`.

Thus the previous "natural conversation not established" status is superseded. The remaining Unit 1 gap is specifically the ordinary child-end -> parent-resume path.

See `research/confirmed/SFC_NATURAL_FIELD_CHILD_CALL_2026-09-12.md`.


## 2026-09-12 Unit 1 closure

A later continuation of the same natural guide-NPC conversation confirms the missing ordinary parent-return path.

Confirmed:

- child0015 current=end `1A:8B87`,
- A154 at depth1,
- A168 returns depth to0,
- parent0130 context remains `1A:E8A7..1A:EB00`,
- A0A5 is reached with parent cursor `1A:E8A7`,
- checker PASS,
- runner exit code0.

Therefore this file is no longer the current open-status record for Unit1.

See:

`research/confirmed/SFC_NATURAL_FIELD_PARENT_RETURN_2026-09-12.md`
