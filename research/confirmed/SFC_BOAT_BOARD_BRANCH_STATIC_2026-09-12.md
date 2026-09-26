# SFC boat conversation board/decline branch — static analysis — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_boat_board_branch.zip`
- size: `5,395 bytes`
- SHA-256: `67f2cb37411e3a240fd4dc701aca612d2aafa9c649644efb4ac5394d7c055015`
- entries: `4`
- expanded total: `9,479 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

Source report:

- `deliverables/SFC_boat_board_branch.md`
- size: `4,166 bytes`
- SHA-256: `3884ea5825e4735428d32cb6d82a91eb7af5d50c2bf216fa1aa427e6b51fd2bc`

No gameplay operation, ROM modification, CPU/RAM injection, or savestate update was performed.

Base ROM:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

## Confirmed: decline branch terminates the conversation

Event `01FF`:

- file range: `0x0D8B49..0x0D8B4B`
- raw: `40 4B`

The native dispatch table for command40/subcommand4B resolves to CPU `00:B861`.

Relevant code:

`PLX; JSR A334; STZ $9B; JMP A0DE`

Therefore this path explicitly clears event call depth `$9B` and transfers to the event-exit side.

This upgrades the prior dynamic interpretation:

> selecting "のらない" is not an ordinary child-end -> parent-resume path; it explicitly terminates the active conversation stack.

This is now supported by both:

- prior runtime observation of depth returning to0 / conversation close,
- direct native-handler code inspection.

## Confirmed: selection structure enters a distinct board path

Within child event `0015`, the selection command around file `0x0D0B72` uses the existing choice handler `00:B427`.

Under the reviewed handler behavior:

- choice0 advances to the `01 FF` target, matching the previously observed decline runtime path,
- choice1 advances to the sequence beginning at file `0x0D0B77`.

Do not model the choice instruction as an unconditional fixed two-target table in a future encoder; the native choice handler includes invalid/cancel-state handling.

## Static board-path sequence

From file `0x0D0B77`:

- `15 10 15` — display-related sequence; detailed semantics not fully decoded here
- `1E 1F` — common processing1F
- `28 3F 00 01 C9` — conditional branch involving state3F and event01C9
- `47 17 01 1C` — state-update command; individual argument semantics not fully established
- `1E 0B` — common processing0B
- event0015 ends at `0x0D0B87`

The common-process bodies for1F and0B were sampled only within this bounded analysis and are **not fully decoded**.

## Confirmed: insufficient-funds path

Event `01C9`:

- file range: `0x0D8609..0x0D8615`
- contains the text corresponding to `お金がたりません`
- ends with `40 4B`

Because `40 4B` is the confirmed conversation-stack termination path, the insufficient-funds branch terminates the conversation rather than resuming parent0130.

This does not establish the full fare-calculation semantics, payer count, deduction timing, or all return values of common processing1F.

## Conditional static path toward parent resume

The final sequence in child0015 is `1E 0B`.

The generic `1E` handler:

- reads its argument,
- dispatches through common processing,
- when that common processing returns normally, resumes at `A0D2`.

Existing event-engine analysis already established:

`A0D2 -> cursor advance -> end check -> if depth != 0, A154/A168 -> parent context -> A0A5`

Therefore:

> **If** common processing0B returns normally without resetting depth or redirecting the event flow, and child0015 reaches its end at `1A:8B87` while depth remains1, the original engine has a path back to parent0130 at cursor `1A:E8A7`.

This is a **conditional static conclusion only**.

Still unconfirmed:

- common0B preserves depth,
- the successful "board" path reaches child end normally,
- parent0130 actually resumes at A0A5,
- payment/boarding/map-move side effects,
- exact meaning of state-update command47 in this sequence.

## Unit 1 implication

Unit1 now has:

- natural parent0130 -> child0015 call: confirmed dynamically,
- decline branch whole-conversation termination: confirmed dynamically + statically,
- insufficient-funds branch whole-conversation termination: confirmed statically,
- successful board-path ordinary child-end -> parent0130 resume: **not confirmed**.

Thus the Unit1 exit condition remains open only on the parent-resume side.

## Design implication

Overlay provenance handling must support at least two child outcomes:

1. ordinary child return preserving/restoring parent provenance,
2. explicit whole-conversation termination that clears the active call stack and must invalidate that conversation's provenance rather than restoring the former parent.

This is directly relevant to later return/invalidation design.

No RAM layout, hook placement, or final overlay encoding is selected here.

## Historical next-step text

The old Work response proposed loading the saved choice screen, selecting "のる", and stopping at parent resume.

That proposal is historical workflow text from the old Work response. It is not a current user request and does not automatically authorize gameplay/payment/map movement.
