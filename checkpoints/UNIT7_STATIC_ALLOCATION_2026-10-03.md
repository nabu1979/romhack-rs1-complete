# Unit 7 static allocation checkpoint — 2026-10-03

Status: **Unit 7 in progress. Static allocation is narrowed; bounded runtime validation remains.**

## Current confirmed inputs

SFC Rev.1 ROM supplied by the user and rechecked:

- raw ROM bytes: `1,048,576`
- raw ROM SHA-256: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- uploaded ZIP SHA-256 observed in the current execution environment: `9aeb6c3251c1e7b51393e4ed80143a15cb568a93994ba02a8a4a85e7f4a371bf`

Private Unit 6 handoff supplied by the user:

- filename: `RS1_UNIT6_INTERRUPT_BRANCHES_2026-10-02.zip`
- ZIP SHA-256 observed in the current execution environment: `acb75455f5970eae23d38cc165e3ee6329363e712f5d08e355872c7d1f9fe02d`
- manifest entries verified: **633/633 size and SHA-256 match**
- private PoC ROM: `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`
- private savestate: `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839`

The handoff intentionally does **not** contain the emulator core.

Its recorded Windows runtime identity is:

- MesenCore.dll bytes: `7,143,424`
- SHA-256: `65f69a7bdb25c35fdca77c9c73e71ef3e8ec233380204d94cfc0179933048c74`
- Mesen 2.1.1 source commit: `137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1`

Historical Linux runtime identity used by earlier checkpoints:

- MesenCore.so SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`

## Static persistent allocation

Confirmed record:

- `research/confirmed/SFC_UNIT7_FLAG_ALLOCATION_STATIC_2026-10-03.md`
- evidence: `research/evidence/UNIT7_FLAG_ALLOCATION_STATIC_2026-10-02.json`

Selected candidate:

- original SFC event flag `B8`
- WRAM `$10F9` high nibble
- native save slot `+0x8F9`

Logical encoding:

- 0 = PRE_SHERYL
- 1 = SHERYL_DONE
- 2 = MAGIC_RETURN_READY
- 3 = MAGIC_DONE

The reviewed official path is ordered because Magic Island explicitly requires Diamond `E4`, which belongs to the Sheryl/Sheraha reward path before Emerald completion.

Do not allocate three independent persistent flags unless later required-path evidence invalidates this ordered model.

## Static transient allocation

Confirmed record:

- `research/confirmed/SFC_UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.md`
- evidence: `research/evidence/UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.json`

Preferred candidate:

- `7F:FF00..FF0F` — added-battle/transient selector context
- `7F:FF10..FF11` — overlay scope/lifetime

Total: **18 bytes**

The old PoC `FF20..FF40` parent backup and `FF41` valid mark are not retained. Later Unit 6 evidence showed the required parent survives in original execution slots and ordinary `A154/A168` unwind is sufficient.

The direct-control-flow audit found no reachable bank7F long-address base at or above `F000`. The one reachable absolute `$FF00` access at `01:EF40` executes with DBR `7E`, so it is not bank7F. Reviewed block-move destinations stay below the candidate except the original reset clear, which intentionally zeroes it.

This remains a bounded required-path result, not a universal proof covering every possible indirect dispatch in the game.

## Existing runtime evidence already reused

Do not rerun these merely for repetition:

- reset clears the candidate high-WRAM region;
- normal save does not serialize bank7F;
- battle request/active context lifecycle and mismatch/cleanup behavior;
- load invalidates `FF00..FF11` before original load validation in the existing PoC;
- NMI matrices do not access the protected candidate around required overlay helper windows;
- selected real battle IRQ ownership did not overlap the required helper/event boundaries.

These are already recorded in the existing confirmed Unit 2C / Unit 6 material.

## Exact runtime residual

The next execution should modify the existing bounded native save/load fixture rather than create a new exploratory test.

Use the original save entry already used by `tools/unit6_scope_load_probe.lua`:

- save fixture entry: `00:8652`
- synthetic RTS return: `00:8FFF`

Use the original load entry:

- load fixture entry: `00:8797`

Add Unit 7 observations:

1. before SAVE, set `$10F9` to a controlled byte whose high nibble is one of B8 values1/2/3 and whose low nibble B9 is a nonzero sentinel;
2. execute original SAVE;
3. verify slot `+0x8F9` contains that exact byte and native checksum/terminator remain valid;
4. mutate live `$10F9` to a distinct byte;
5. seed nonzero transient data in `7F:FF00..FF11`;
6. execute original/PоC LOAD as appropriate;
7. verify B8 restores exactly;
8. verify adjacent B9 is preserved exactly;
9. verify transient `FF00..FF11` is invalidated on the PoC path;
10. retain original-ROM control and neighboring flag/RAM controls.

The same fixture should cover at least B8=1,2,3. B8=0 is already structurally guaranteed by new-game zero initialization but may be included as a negative control.

## Consumer boundary after persistence roundtrip

After the byte-level roundtrip is demonstrated, the remaining Unit 7 consumer checks are:

- Sheryl revisit/rebattle gate reads B8>=1;
- Magic return-ready gate reads B8==2;
- Magic completion / normal travel suppression reads B8==3.

These can be bounded branch fixtures. Full official event integration remains Unit 9; do not pull all Unit 9 implementation into Unit 7.

## Runtime environment blocker in the current Chat

The private handoff supplies the required PoC ROM and savestate but intentionally omits MesenCore.

Historical Library entries for the old resume checkpoint are visible, including the large `RS1_resume_checkpoint_2026-09-11(1).zip`, but the current Project cannot materialize their raw bytes into the execution container.

Therefore no new emulator run is promoted by this checkpoint.

A runtime continuation needs one of:

- the historical Linux runtime bundle containing the core with SHA-256 `15df6e...`, or
- the recorded Mesen 2.1.1 Windows runtime/core with SHA-256 `65f69a...` in a compatible execution host.

Do not treat core absence as a technical game-design failure.

## Unit 7 exit remains

Unit 7 reaches PASS only after the selected persistent value and transient block receive the bounded runtime validation above and the required consumer semantics are demonstrated.

Unit 8/9/10 boundaries are unchanged. Unit 10 still requires separate explicit user approval.
