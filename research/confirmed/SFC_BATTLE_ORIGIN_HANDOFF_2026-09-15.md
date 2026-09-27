# SFC added-event -> battle-origin context handoff PoC — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- file: `SFC_battle_origin_2026-09-15.md`
- size: `7,590 bytes`
- SHA-256: `4d360127e60eb58e6f9ae810f3e46b8ee053877673642b20289ea79a683337e6`

Checkpoint ZIP:

- file: `SFC_battle_origin_checkpoint_2026-09-15.zip`
- size: `647,144 bytes`
- SHA-256: `67e4346952b9d8a4c3cb5c4a39d35844f82ef661623de53d407adb33c481bb1b`
- entries: `22`
- expanded total: `679,829 bytes`
- ZIP CRC: pass
- ZIP report equals the separately supplied report byte-for-byte

SFC Rev.1 ROM SHA-256:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

No production RAM allocation, dedicated Sheraha AI, final event route or finished ROM was created.

## Main conclusion

A bounded PoC confirms that an added event can hand a one-shot battle request into original battle startup and promote it to an active added-battle context only when multiple origin checks match.

The request is consumed once.

The active context remains present after the original startup routine returns and before action AI begins.

Mismatch/reuse/cleanup cases reject or clear the transient state.

This is a connection mechanism, not a complete Sheraha battle implementation.

## Synthetic added event used by the PoC

The PoC registers only test event ID:

`0800`

Added event bytes in bank22:

`22:8000 = 0E 09`

The byte `09` is an existing battle selector value.

The PoC does **not** change:

- original enemy F5 record,
- enemy formation tables,
- original action AI,
- original PRNG.

The integrated run enters the event resolver from an artificially positioned CPU/event state.

It is not a natural Sheryl -> Sheraha battle run.

## Original connection points

Reviewed original path:

- `00:A172..A18D`
  - field command high/low bytes are stored at `15F1/15F0`,
  - `00:A184` calls `01:8005`,
  - X/Y/DP/DB/P are preserved around the call.
- `01:BEAC..BECB`
  - native command dispatcher.
- `01:C11A..C163`
  - handler for command high byte `0E`,
  - conditionally enters battle sequence through `00:8021`.
- battle VM `1D:80DE`
  - original native call `03 00 80 02`,
  - calls `02:8000` battle preparation.
- battle VM `1D:80E2`
  - startup return point,
  - still before action AI,
  - active added-battle context must remain valid here.

The integrated trace also observes an internal `01:8005` call carrying command `0F FE` that does **not** pass through the field bridge at `00:A184`.

The pending request survives that unrelated internal call.

## Candidate transient layout used by this PoC

Temporary candidate:

`7F:FF00..FF0F`

This remains a candidate, not a globally proven free production allocation.

| offset | role in PoC | value |
|---:|---|---|
| 00 | registered-event ownership mark | 01 |
| 01 | owned event-slot offset | 00 in this test |
| 02 | pending battle request token | C7; consumed to00 |
| 03 | expected battle selector | 09 |
| 04 | active added-battle flag | A5 |
| 05 | added-battle definition ID | 01 |
| 06 | actual battle selector | 09 |
| 07 | field handoff live mark | 01 while handing off |
| 08..0F | unused in this PoC | 00 |

The token values are Work-side test choices, not approved product-format values.

## Handoff lifecycle in the PoC

### 1. Exact event registration

Only an exact event ID `0800` match initializes the 16-byte context and sets the owner mark.

The resolver continues through original handling for non-target events.

### 2. Arm a one-shot request at the field native bridge

Before the field's native command call, the bridge checks:

- owner mark,
- owned slot,
- event bank22,
- cursor8001,
- end8002,
- command `0E 09`.

Only when all checks match:

- expected selector =09,
- pending token =C7,
- handoff-live mark =01.

The bridge always delegates to original `01:8005`.

After that native call returns, pending/live handoff fields are cleared unless battle startup has already consumed/promoted them through the tested sequence.

### 3. Consume/promote at battle start

Immediately before original `02:8000`, the wrapper rechecks:

- pending token,
- owner mark,
- handoff-live mark,
- owned slot/depth,
- event bank/location,
- expected selector,
- current battle command,
- battle VM bank/cursor.

On an exact match:

- active flag = A5,
- added-battle definition ID =01,
- actual selector =09.

The pending request is consumed to00 whether the start-side checks match or reject.

Original CPU inputs are restored before original `02:8000` is called.

### 4. Clear paths

The PoC clears all 16 bytes at:

- alternate battle-start path `02:8050`,
- normal load entry,
- known battle cleanup entry.

This is not proof that every possible end/abort path is covered.

## Integrated trace

The integrated run starts at an artificial resolver entry and does not edit the 16-byte context from Lua after entry.

Observed states:

| point | frame | context |
|---|---:|---|
| artificial resolver input | 0 | `00000000000000000000000000000000` |
| field-call entry | 0 | `01000000000000000000000000000000` |
| original native-command entry | 0 | `0100C709000000010000000000000000` |
| battle-start wrapper | 92 | `0100C709000000010000000000000000` |
| original `02:8000` entry | 93 | `01000009A50109000000000000000000` |
| VM `1D:80E2` return | 142 | `01000009A50109000000000000000000` |

This establishes:

- pending request survives the intervening original processing,
- request is consumed once at matching battle start,
- active context persists after startup returns.

## Twenty-two guard/cleanup cases

All 22 cases pass.

### Field-side — 8 cases

- valid,
- missing owner,
- owned-slot mismatch,
- event-bank mismatch,
- cursor mismatch,
- end mismatch,
- command-low mismatch,
- command-high mismatch.

Only the valid case arms pending/live handoff state.

### Battle-start side — 11 cases

- valid,
- pending absent,
- pending wrong value,
- expected-selector mismatch,
- owner absent,
- live mark absent,
- slot-depth mismatch,
- event-bank mismatch,
- VM-bank mismatch,
- VM-cursor mismatch,
- consumed token reuse.

Only the valid case activates the added-battle context.

Every start-side attempt consumes the pending token so a rejected/consumed request cannot be reused.

### Clear paths — 3 cases

- cleanup,
- load,
- alternate battle start.

All clear the full 16-byte candidate context.

## Register and boundary checks

For the 20 cases that delegate to an original target routine, the PoC verifies preservation of:

- A, including upper 8 bits,
- X,
- Y,
- DP,
- DB,
- P.

The observed SP change matches the additional call depth expected by the bridge.

For all 22 cases, adjacent sentinel bytes remain intact:

- `7F:FEFF = 69`,
- `7F:FF10 = 96`.

This is a local CPU/input/context-boundary check.

It is not full-RAM or timing equivalence.

## Validation result

`validation.json`:

- integration: `PASS; synthetic resolver entry to original startup return`,
- guard cases: 22,
- register entry checks: 20,
- neighbor checks: 22,
- production implementation: false,
- global RAM availability proven: false.

## Recovery/reconstruction provenance

The source report records that the immediately preceding unsaved work directory was no longer present when the unit resumed.

The PoC source was reconstructed from the handoff/resume record, then:

- ROM/core/runner hashes were checked,
- the integrated run was executed again,
- all 22 guard/cleanup cases were executed again,
- the current report was generated from those rerun logs.

Therefore the reviewed evidence is the **rerun checkpoint contained in this ZIP**, not an unsupported recollection of the missing directory.

## Unit 2C implication

This closes the previously open local segment:

> added-event ownership/request -> original field processing -> one-shot battle-start consumption -> active added-battle context surviving startup return.

It also demonstrates fail-closed rejection for the tested mismatch/reuse cases.

Still unresolved:

- natural Sheryl/Sheraha entry using the real intended added event,
- final enemy formation/data connection,
- dedicated WSC selector integration,
- final allocation of `7F:FF00..FF0F` or another production range,
- multiple added events / nested-event generalization,
- all battle exit/abort lifetime paths,
- interrupt/reentry/full-game equivalence.

Unit2C remains **in progress**.

## Historical next-step text

The source proposes integrating the dedicated Sheraha AI next.

That is historical workflow text, not a current user request, and is not automatically executed by this review.


## Later 2026-09-15 action-dispatch boundary update

A later reviewed checkpoint combines the active added-battle context with the current enemy ID at action entry.

Confirmed there:

- exact context + enemy F5 enters a dedicated test branch,
- context mismatch or a different enemy returns to original SFC AI,
- 10 fallback cases match original action/metadata/RNG and the reviewed 256-byte action work area,
- 2 exact-match cases enter a fixed test spell branch,
- prior event-origin -> startup handoff still succeeds in the combined ROM.

The action test is still a boundary composition: the post-startup context bytes are copied into a pre-existing AI-entry fixture, so startup -> action selection is not yet one continuous gameplay run.

The dedicated branch is not WSC AI.

See:

`research/confirmed/SFC_BATTLE_DISPATCH_BOUNDARY_2026-09-15.md`
