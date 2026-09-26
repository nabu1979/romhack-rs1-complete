# SFC Aisha defeat / rescue / forced rematch — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_Aisha_defeat_rescue_checkpoint.zip`
- size: `2,770,391 bytes`
- SHA-256: `b55633314a72d3d8214648c8817b7e3198dead5c03ba9ec164314e7b0c373067`
- entries: `97`
- expanded total: `2,892,533 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 96/96 listed files match

Source report:

- `SFC_Aisha_defeat_rescue_trace.md`
- size: `3,126 bytes`
- SHA-256: `25726e0068c941be35c40ba22cf89c1603b6fa8ce5b1f48fc4e82cae787a4ad8`

No ROM patch, CPU register injection, HP/RAM injection, or artificial event-ID redirection was used for the defeat/rescue sequence.

The battle was reached and played with controller input.

## Direct runtime sequence

The reviewed sequence establishes:

1. Aisha enters the observed battle with HP50.
2. The script repeatedly selects the normal `うしろにさがる` command.
3. Observed incoming damage values include 11, 4, 16, 11, 7 and the final hit sufficient to reduce HP1 to0.
4. HP reaches zero through the normal battle damage path.
5. The zero-HP branch executes.
6. The battle ends and the game returns to the grassland field.
7. With no player input, the rescue NPC approaches and joins.
8. Aisha is restored to HP1/50.
9. The joined character is initialized at HP100/100.
10. The game automatically enters a rematch against two observed enemies.

This is a natural original-game defeat/rescue series.

## HP-zero VM path

At the final hit:

- `C6DA`: subtraction entry
- `C6F3`: result is zero
- `9902`: zero-HP branch
- `C6F4`: state update
- `CF8A`
- `D030`

The observed battle-slot status byte changes:

`00 -> 20`

This dynamically connects the Unit2A zero-HP branch to a real defeat transition.

## Transition timeline

From the bounded no-input transition capture:

| relative frame | Aisha | second slot |
|---:|---|---|
| 0 | 0/50, status20 | 0/0, status80 |
| 15..135 | 0/50, status20 | 0/0, status80 |
| 150 | 0/50, status80 | 0/0, status80 |
| 165 | 1/50, status00 | 100/100, status00 |
| 180 | 1/50, status00 | 100/100, status00 |

At frame180 the screen is already the two-enemy rematch battle.

The joined character is therefore activated between the frame150 and frame165 observations.

## Enemy-symbol limitation

Do not infer a battle formation from the field enemy symbol's appearance.

The evidence in this checkpoint is based on the actual enemies that appeared **after contact**, not on the sprite/symbol used to trigger the battle.

Accordingly, damage values and enemy count in this report apply to the observed encountered formation only.

## Recovery environment

The previously recorded MesenCore file at the expected old path was found truncated:

- observed size: `106,323,456 bytes`
- observed SHA-256: `871b9efb00004d9411654d970a1ec07d8f5d10c421aa39c3c03d12a28daceeed`
- expected old size: `146,887,344 bytes`
- expected old SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`

The truncated file was preserved and not redefined as the prior baseline.

A recovery core and input runner were built from the same local source tree:

Recovery MesenCore:

- size: `202,340,864 bytes`
- SHA-256: `6c52fdaf7c3ed8ef7060c762d005ce32c03d25efde5a2c4c09ce9c24a327a6a3`

Recovery runner:

- size: `40,312 bytes`
- SHA-256: `fc891899146c3c6fa436699d5f534c6c18b00abaf6121f3a53f476ca8d3bc7e0`

Within the tested scope, the recovery environment passed:

- old MSS restore,
- input readback,
- normal movement,
- new battle entry,
- savestate re-save,
- re-restore,
- explicit normal exit.

Compatibility is confirmed only for the tested grassland / movement / contact / battle / defeat-rescue series.

Do not substitute the recovery hashes for the historical environment hashes in older evidence.

## Key state identities

Field-ready source:

- `analysis/work/aisha_battle/field_ready/last.mss`
- size: `132,248 bytes`
- SHA-256: `906e49e86b43239e0feab7240f953efba1cd936770963c24dcf07b54cdb65182`

Defeat-transition source:

- `analysis/work/aisha_battle/rescue_plant_finish/last.mss`
- size: `131,468 bytes`
- SHA-256: `d3c14056ca2a87ceb3088312bc06d2cdd6cf04f2d410d84ca9d989ac97db091f`

No-input transition end / rematch screen:

- `analysis/work/aisha_battle/rescue_transition_sequence/last.mss`
- size: `130,975 bytes`
- SHA-256: `cdacdb38017deae10e9fc35494689f221ada561df511685a88d92b06aab0cc90`

Binary savestates are not stored in GitHub.

## Design relevance

This original path is a useful baseline for later fixed-battle defeat handling.

It shows that an original defeat path can legitimately continue through:

- battle HP-zero processing,
- battle termination,
- field return,
- event/NPC rescue,
- party-state changes,
- forced rematch.

Therefore an added fixed-battle design must not assume that every loss simply returns to the event immediately or shares one generic battle-return contract.

The exact Shelah defeat behavior remains a separate specification/integration question.

## Scope limits

This checkpoint does **not** establish:

- enemy HP40000 in a natural battle,
- enemy defeat/removal,
- victory handling,
- generic battle-return semantics,
- Shelah fixed-battle loss behavior,
- rematch party UI correctness,
- rematch controller/game-side input acceptance,
- completion of the forced rematch.

The HP40000 arithmetic decision from Unit2B is unchanged.

## Defeat-repetition decision

For this original Aisha defeat/rescue baseline, the natural loss and rescue chain is sufficiently observed.

Repeatedly forcing the same defeat is not needed unless a later test exposes a specific unresolved condition that depends on reproducing it again.

## Historical next-step text

The old Work response proposed checking two-person party display and normal input acceptance after the forced rematch begins.

That is historical workflow text, not a current user request, and does not automatically start the follow-up run.
