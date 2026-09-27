# SFC added-battle context + enemy-ID dispatch boundary PoC — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:
- `SFC_battle_dispatch_2026-09-15.md`
- size: `5,792 bytes`
- SHA-256: `2b03974368e356519108a3e64b84d716375061f398f5def1d4db434daa2f943d`

Checkpoint ZIP:
- `SFC_battle_dispatch_checkpoint_2026-09-15.zip`
- size: `782,271 bytes`
- SHA-256: `68611634a35f0fedce706715e0b3edfdea1fd8006ad0d8284529dd12bd7fdf35`
- entries: `45`
- expanded total: `818,380 bytes`
- ZIP CRC: pass
- `analysis/work/sfc_battle_dispatch/file_hashes.json`: 44/44 listed payload hashes match
- ZIP report equals separately supplied report byte-for-byte

SFC Rev.1 SHA-256:
`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

No WSC selector implementation or finished Sheraha battle was created.

## Main conclusion

The active added-battle context from the previous origin-handoff PoC can be combined with the current enemy ID at action-entry time so that **only the intended F5 actor enters a dedicated branch**.

Non-target cases fall back to original SFC action selection.

The dedicated branch in this checkpoint uses a fixed test spell only. It is not WSC AI.

## Action-entry dispatch

Action entry:
`1D:8451`

The original first8 VM bytes are moved to added space.

The replacement calls native dispatcher:
`20:8800`

Non-target path:
- execute the moved original VM bytes,
- restore VM bank1D,
- restore cursor8459,
- preserve data-reference bank1D.

Target path requires every condition to match:

- `7F:FF04 = A5` active added-battle mark,
- `7F:FF05 = 01` test battle-definition ID,
- `7F:FF06 = 09` actual battle selector,
- `7F:FF03 = 09` expected/request battle selector,
- `7F:FF02 = 00` no unconsumed request remains,
- `7F:FF07 = 00` no field handoff is still live,
- `00:130C = F5` current actor enemy ID.

These values are PoC values, not approved production constants.

## Target branch

On exact match, the PoC sets fixed action:

`81:07`

then reconnects at:

`1D:853A`

Original spell-action preparation generates metadata and reaches:

`1D:864C`.

This fixed action exists only to make branch selection visible.

Not covered here:
- WSC spell selection,
- WSC PRNG,
- target selection,
- actual spell execution,
- effect behavior.

## Non-target comparison

The suite runs 12 original cases and12 patched cases.

Target cases:2
- exact context + F5 at rank/correction0,
- exact context + F5 at rank/correction15.

Both take the fixed test branch.

Non-target cases:10
- F5 with no active context, rank0/15,
- each relevant context field independently mismatched,
- valid added-battle context with enemy7D, rank0/15.

For the10 fallback cases, original vs patched match for:
- selected action,
- metadata,
- PRNG state,
- CPU SP,
- VM stack position,
- data-reference bank,
- context bytes,
- action-entry fallback information,
- full `1300..13FF` work area (256 bytes).

This is a bounded equality check.

It is not proof of:
- all WRAM equality,
- all CPU-register equality,
- timing equality,
- all game-state equality.

## Startup-boundary composition

The combined test ROM also reruns the synthetic event-origin handoff.

It reaches VM80E2 after142 frames with context:

`01000009A50109000000000000000000`

Therefore adding the action-entry dispatch code did not break the prior request->active context handoff.

However, the action-selection comparison then copies those16 context bytes from the post-startup state into the existing action-AI entry fixture.

Therefore:

> **battle start -> action entry is not a single continuous gameplay execution in this checkpoint.**

This is an interface/boundary test:
- origin-handoff output format,
- action-dispatch input format.

Enemy ID and related fixture state are also artificially prepared.

## ROM-change boundary

The probe checks that original 1MiB edits remain limited to the expected PoC hook areas:
- added event resolver,
- field bridge,
- battle-start hooks,
- load/cleanup invalidation,
- action-entry hook,
- header/build mechanics.

Original enemy-data region:
`F0000..FFFFF`

remains unchanged.

Original PRNG code also remains unchanged.

## Validation

`validation.json`:

- status: `PASS within boundary fixtures`
- original_cases:12
- patched_cases:12
- fallback_matches:10
- action_work_bytes_compared_per_fallback:256
- selected_test_actions:2
- startup_in_combined_rom: PASS
- full_startup_to_AI_continuous: false
- WSC_AI_implemented: false
- original_enemy_data_changed: false
- original_rng_code_changed: false

## Unit 2C implication

This closes the local dispatch boundary:

> active added-battle context + current enemy ID -> dedicated branch only for intended F5 actor; otherwise original AI.

This supports preserving original F5 and other enemies outside the explicit added-battle context.

Still unresolved:
- replace fixed action with reconstructed WSC selector,
- run startup through action selection continuously in one game state,
- connect added enemy data/formation,
- natural intended Sheryl/Sheraha route,
- target/effect execution equivalence,
- final RAM allocation,
- complete battle exit/abort lifecycle.

Unit2C remains **in progress**.

## Historical next-step text

Any old-Work proposal to integrate the WSC selector next is historical workflow text and is not automatically executed by this review.


## Later 2026-09-15 WSC-selector update

A later reviewed checkpoint replaces the fixed test action in the dedicated branch with the reconstructed WSC normal Sheraha selector.

Confirmed there:

- the selector itself runs as SFC 65816 code,
- 4138 local selector cases match the model,
- 4096 canonical states directly match the prior WSC original-CPU logs,
- every checked RNG draw and final private RNG state match,
- 10 non-target cases still return to original SFC behavior.

The private seed policy remains provisional, and startup -> selector is still not one continuous gameplay run.

See:

`research/confirmed/SFC_WSC_AI_SELECTOR_2026-09-15.md`
