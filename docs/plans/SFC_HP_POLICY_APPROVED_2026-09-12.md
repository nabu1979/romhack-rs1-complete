# SFC HP policy delta — approved 2026-09-12

Source artifact:

`SFC_remaining_work_HP_policy.md`

Source identity:

- size: `4,571 bytes`
- lines: `37`
- SHA-256: `997cd09dd60784cfbc3aad32621d8c84099742bf3dd7e4a90b133746fc18d7cc`

Reviewed: 2026-09-27

## Status

**User-approved policy delta for the remaining SFC research plan.**

This document changes the decision rule for Shelah HP investigation. It does not start a new ROM analysis, gameplay test, or implementation.

## Approved HP decision rule

1. If HP40000 can be reproduced safely with the original SFC behavior or a small, well-bounded local correction, keep WSC HP40000.
2. If supporting HP40000 requires broad or invasive changes to battle arithmetic, enemy representation, or shared original behavior, stop pursuing 40000 and use an experimentally confirmed safe SFC-original upper limit instead.
3. The safe SFC upper limit is **not yet known**.
4. Do not rebuild the whole enemy-data format solely for HP.
5. This HP policy does not authorize changes to Shelah's other stats, behaviors, resistances, equipment, or other official specification.

## Important correction to prior assumptions

The project must **not** currently assume any of the following as confirmed facts:

- SFC enemy HP is limited to 32767,
- SFC HP arithmetic has a signed-limit defect affecting HP40000,
- HP40000 necessarily requires a patch,
- the exact safe SFC upper limit is already known.

Earlier historical material that described a signed-limit problem remains historical evidence, but the claim is not carried forward as current confirmed fact because the reviewed material does not yet contain a directly traced SFC HP processing path proving it.

Likewise, merely storing a large HP value is not evidence that all related arithmetic, damage, healing, range checks, and defeat checks are safe.

## F5 status

Existing `f5_audit.json` remains a conservative literal scan only.

It does not prove:

- no indirect F5 references,
- no collision with special routes,
- no interaction with known bugs,
- F5 is globally safe as the final Shelah enemy ID.

F5 therefore remains **undecided**.

## Revised Unit 2 decomposition

Keep the existing overall Unit2 scope, but split execution into bounded subunits.

### Unit 2A — HP storage / processing-path map

Question:

> Does HP40000 require any SFC-side correction at all?

Required static map:

- source enemy HP field,
- load destination,
- maximum-HP storage,
- current-HP storage,
- damage subtraction,
- sign/range comparisons,
- defeat/zero judgment,
- only the healing/max-HP/display/save paths that are actually reached by the same HP data.

Exit condition:

- identify the relevant reference path,
- identify the smallest dynamic observation points needed to decide safety,
- do **not** call HP40000 safe from static analysis alone.

### Unit 2B — HP boundary runtime test / change-size evaluation

Only after Unit2A identifies the relevant points.

Compare values such as 32767 / 32768 / 40000 **only where necessary**.

Observe:

- value load/retention,
- nonlethal damage,
- lethal damage / defeat judgment,
- relevant healing/max-HP behavior,
- any related conversion/range behavior.

If a failure exists:

- identify the exact failing path,
- describe the smallest local correction,
- describe whether it affects original enemies or shared battle behavior.

Artificial setup is allowed only when its scope and proof limits are explicit.

### Unit 2C — enemy format / F5 bounded audit

After HP representation requirements are understood sufficiently.

Determine:

- whether the original variable-length enemy format can express required Shelah behavior,
- action/equipment/resistance representation,
- structural F5 references,
- known special-route residual risk.

Do not treat absence of a literal F5 in one fixed-battle table as global safety.

## Stop rule for HP40000

- If original SFC processing already works: **do not patch it**.
- If a small, bounded correction is sufficient and its blast radius is explainable: present that local option.
- If support requires broad battle-engine or enemy-format changes: stop pursuing HP40000 and determine an empirically safe original-limit candidate.
- Complexity is judged by affected shared behavior and regression risk, not only by patch-count.

## Reference-use rule

The G&S 65535 HP correction is an **exploration hint only**.

Do not copy it as the SFC solution before identifying a concrete SFC-specific failure. If such a failure is found, inspect only the corresponding technical area as reference.

## Display / save scope

- Do not invent or modify an HP UI unless an actual relevant display path exists.
- Investigate save behavior only if in-battle HP is shown to enter persisted save-state/save-file behavior relevant to this project.

## Preserved project decisions

Unchanged:

- Phase1 A/B/C completion status,
- SFC Rev.1 base,
- original-game protection requirements,
- current branch-dispatch/overlay direction as a candidate,
- image/music work need not wait for total provenance closure,
- final implementation still requires separate explicit approval.

## Current execution status

Unit0: complete.  
Unit1: complete.  
Unit2: **not started in this policy review**.

The old Work response's request to begin HP processing analysis is historical workflow text, not a current user instruction.


## 2026-09-27 reviewed progress

Unit2A is now **PASS / complete**.

For the reviewed path, current/max HP storage, unsigned subtraction, heal cap, and zero judgment are connected. No 32767-specific failure was found in those operations.

This does **not** yet approve HP40000 as battle-safe.

Unit2B boundary runtime testing remains required before the final HP decision.

Current status:

- Unit0: complete
- Unit1: complete
- Unit2A: complete
- Unit2B: planned next / not started
- Unit2C: not started


## 2026-09-27 boundary-runtime result

Unit2B is now **PASS / complete**.

For the reviewed original arithmetic path:

- 26/26 artificial Mesen cases passed,
- 32767 / 32768 / 40000 boundaries behaved as expected,
- HP40000 survives the tested subtraction/heal-cap/zero-branch logic,
- no local HP40000 arithmetic correction is required,
- this test does not require fallback to32767.

Current HP implementation policy therefore becomes:

> retain WSC HP40000 and add no HP arithmetic patch unless a later real-battle integration check reveals a separate concrete failure.

This is not a claim that40000 is the global SFC maximum or that65535 is safe.

The full 26-case suite process exit was124 because of the outer runner timeout after observations completed. A separately saved case26 replay completed with exit0. Both facts are retained.

Current status:

- Unit0: complete
- Unit1: complete
- Unit2A: complete
- Unit2B: complete
- Unit2C: planned next / not started

Real-battle defeat/removal/victory/battle-return remains unconfirmed.
