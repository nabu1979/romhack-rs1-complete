# Unit 7 persistence mapping checkpoint — 2026-10-02

Status: **partial Unit 7 progress; runtime allocation work remains.**

Current confirmed synthesis:

- `research/confirmed/SFC_UNIT7_PERSISTENCE_BOUNDARY_2026-10-02.md`

## Completed — do not restart

The static/state-model part is complete enough to avoid redoing WSC state interpretation.

Use these logical states:

- `SHERYL_DONE`
- `MAGIC_RETURN_READY`
- `MAGIC_DONE`

Do not allocate separate persistent state for:

- C3;
- 3D / 3F;
- F0C0 / C000;
- Unit 6 overlay scope / backup;
- transient added-battle request/active context;
- C0=1 refusal unless a later required-path consumer is actually found.

The SFC native save format already persists 192 4-bit event flags in WRAM `109D..10FC` through the original save-slot `+89D..+8FC` area. Prefer this mechanism for the three logical persistent states if safe flag indices can be proven.

Do not use the current `7F:FFxx` transient candidate as the sole home for persistent official state; original SAVE does not persist bank7F.

## Exact next technical boundary

The next blocker is **allocation proof**, not more WSC interpretation.

A specific SFC event-flag allocation cannot be selected safely from the current GitHub-only material because the repository does not yet contain a full Rev.1 occupancy/initialization audit for candidate unused indices.

The next bounded work requires the identified original SFC Rev.1 ROM:

SHA-256:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

Tasks:

1. audit candidate event-flag indices across original event bytecode and relevant native flag access;
2. verify new-game/reset initialization of selected candidate nibbles;
3. choose the smallest safe allocation for the three logical states;
4. audit the complete final transient high-WRAM range rather than assuming the existing PoC `7F:FFxx` region is globally free;
5. build a bounded persistence fixture;
6. original SAVE -> live mutation -> original LOAD;
7. verify persistent flags restore while transient overlay/battle state is invalidated;
8. exercise the three required logical consumers:
   - Sheryl initial/revisit;
   - Magic return-ready/non-ready;
   - Magic complete/normal travel suppression.

Negative controls must keep neighboring original flag state and original paths unchanged.

## What does not need to be supplied yet

The previous private Unit 6 handoff bundle is not the missing input for this step.

The decisive missing binary is the **original Rev.1 SFC ROM matching the recorded SHA-256**. Existing private savestate/runtime material may later accelerate dynamic tests, but the flag-occupancy decision begins from the original ROM.

Do not create another handoff artifact unless the user explicitly asks for one.

## Exit condition

Unit 7 reaches PASS only after:

- persistent official state and transient metadata are assigned to non-conflicting storage;
- native save/reload and initialization are demonstrated for the persistent states;
- required revisit/return/completion behavior is demonstrated;
- transient state is shown not to survive load incorrectly;
- final RAM/flag placement is recorded with its evidence boundary.

Unit 8/9/10 boundaries remain unchanged.
