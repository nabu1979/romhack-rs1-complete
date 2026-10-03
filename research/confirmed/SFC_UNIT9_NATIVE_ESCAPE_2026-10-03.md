# Unit 9: actual native escape, non-award and context lifetime

2026-10-03 UTC. **Bounded non-award/lifetime PASS. Official WSC normal-escape suppression remains unimplemented. Unit 9 continues.**

Baseline main: `5ea14e0230ca677856e946a3948e9f0091f3bd1c`.
Results and exact identities: [evidence JSON](../evidence/UNIT9_NATIVE_ESCAPE_2026-10-03.json).
Reproduction/next boundary: [checkpoint](../../checkpoints/UNIT9_NATIVE_ESCAPE_2026-10-03.md).

## Actual native input path

The unchanged 2 MiB E4 integration fixture was loaded from the recorded initialized battle state (scope `5A05`, current/max enemy HP40000). No HP, stats, RNG, action, result, progress, inventory, context or CPU writes were introduced after restoring the state. Ordinary right/down/A input selected the original menu's `にげる`; subsequent A pulses advanced native combat messages.

The native cursor was `0041` after opening the menu and `0043` after moving down. At frame154, original VM `1D:8377` wrote action ID `7D` through CPU `00:E0E4`. The existing deliberately patched enemy selector ran later; its native attack reduced hero HP472 to83. At frame484, original VM `1D:AF03` wrote the hero state high byte08, producing state `0800`. Enemy HP remained40000. These action/state writes came from original game execution, not observer injection.

Native cleanup was entered at frame684. Battle result word `$15F2` remained `0100` (low victory bit0 is clear); this is not assigned a WSC result-code name. The qualification helper changed scope `5A05->5A07`, the nonvictorious-cleanup phase, and the battle context was cleared. Cleanup returned at original `02:8007` in the same frame. Original field restore ran at frame726.

At frame764, the ordinary award authorization helper `21:C200` was called once under scope `5A07` and returned0. **Reward storage was called zero times.** The native NPC caller returned in that frame with scope/context zero. The run stopped at frame794,30 frames after caller return. B8/B9 stayed `0/D`; common inventory and equipment were unchanged; E4 was absent. Final transient `FF00..FF11`, depth, mode and FF41 were zero. Native combat HP/state changes are not described as party-data preservation.

## Original protection controls

Two bounded target/original pairs use the same naturally generated source snapshots, with no CPU or result injection:

| Control | Start / stop | Observed comparison |
|---|---|---|
| Menu/action selection | Native battle wait -> VM `1D:8451`, before the deliberately patched enemy selector | Both stop at frame178; CPU, live stack and **all WRAM** identical |
| Native cleanup | Unchanged `02:8004` JSR C001 call entry -> original RTS return at `02:8007` | Both return at frame0 with identical A/X/Y/P/DP/DB/SP and live stack;13 WRAM bytes differ, all in `7F:FF00..FF11` |

The cleanup target clears the abandoned context and changes phase05 to07; the original control retains the supplied transient bytes. Exact13 byte differences are in the evidence JSON. There are no observed used-stack differences in either pair. The checker permits only used-stack or explicitly designated transient-context differences, and rejects other WRAM differences.

The cleanup source is captured at the common `02:8004` instruction, not at the patched `02:C001` opcode. The control stops before the overlay caller resumes. The menu control stops before modified enemy AI. These controls therefore verify the native menu/cleanup boundaries, not a complete original-ROM Sheraha battle with identical enemy actions.

## Cancel and fresh reentry

Selecting the native flee row and pressing B instead of A leaves the initialized battle waiting for240 frames, without action7D, cleanup, qualification, award, storage or field/NPC return. This distinguishes cancellation from actual escape.

After the full escape, a new native conversation starts with scope0000 and registers a fresh `22:BA` initial-choice root. The lower/cancel choice closes normally at frame312. The ordinary authorization helper runs once under the fresh conversation and returns0; storage and new battle calls are zero. Inventory/B8/B9 remain unchanged and scope/depth/mode end at zero. The old battle context is not resumed.

## Historical parent context

Actual escape uses the inherited parent-restoration mechanism:36 reads and1 write in `7F:FF20..FF41`. Read PCs are `21:B47D/B488/B492/B711/C122`; the write is at `21:B49E`. FF41 is zero at final field return, but the historical parent payload bytes remain in FF20..FF40. Therefore **full FF00..FF41 zeroing is not claimed**.

This confirms the current PoC lifetime, not independence from the legacy allocation. The approved Unit7 production allocation remains FF00..FF11; FF20..FF41 is not reinstated.

## Compatibility gap with WSC F7

[Confirmed WSC analysis](WSC_ESCAPE_EFFECT_F7_CONSTRAINT_2026-09-09.md) connects acceptance event0403's `3D=2` to the suppression of ordinary normal-state ID7D escape. [Exception analysis](WSC_ESCAPE_EXCEPTION_CANDIDATES_2026-09-09.md) does not establish a normal-play bypass through Magical Shelter or state0008.

The current SFC historical fixture demonstrably allows the ordinary ID7D path. It therefore does **not** yet preserve this confirmed WSC restriction. The observed SFC non-award result is a bounded protection result for that fixture; it is not official escape eligibility or WSC post-result/reward parity. No new official escape behavior is adopted, and no WSC live battle was run here.

The next bounded task is to identify the original SFC normal-escape suppression mechanism and connect the confirmed F7 normal-state restriction in the Sheryl fixture. Special states, other selection paths, items and bugs are separate reachability questions. A WSC result02 must not be invented from this SFC result word.

## Validation and limits

Seven formal runtime processes exited0: full escape, paired menu controls, paired cleanup controls, menu cancel and fresh conversation cancel. Final `--verify-only` reproduced the complete report and verified all155 formal payload identities; Python syntax passed. No Lua exceptions occurred. Original cleanup reported36 uninitialized-memory-read diagnostics; all other formal runs reported0. The diagnostics are retained in raw logs and their cause is not newly resolved. Register/live-stack/WRAM comparison still passed at the specified return boundary.

The ROM is unchanged:2 MiB, SHA-256 `597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`, zero additional allocation. Native menu, escape-effect and cleanup-call byte ranges match the original ROM; ranges/hashes are in the evidence JSON. The same common save/reload/input-delivery gate, source-state lineage, matching Mesen core and built input runner from the preceding LOAD unit were retained.

Private evidence: `RS1_UNIT9_NATIVE_ESCAPE_EVIDENCE_2026-10-03.zip`,8,000,020 bytes, SHA-256 `1a7f6173e5def1711b725d7b19688ce2366d109d5421c4acba02b99291dab209`. Its198 payload files and manifest passed CRC/size/SHA checks. Only completed formal v2 executions are promoted. Earlier exploratory timeouts, an unsuitable cleanup control anchor and interrupted consecutive-state-save runs are excluded.

Coverage remains one recorded map02 position and one-member ordinary-state party. Gameplay-menu SAVE, other interruptions, broader map/party coverage, WSC live escape comparison, Magic Island, Song30 routing, final RAM/hook conversion and full regression remain open. Unit9 is not complete; Unit10 still requires separate approval.
