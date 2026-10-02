# Unit6 checkpoint after bounded NMI exposure

2026-10-02. **Twenty real helper interruption points pass in the recorded NMI state; Unit6 remains in progress.** No mandatory model-review gate.

## Completed

Issue4's one-level A01A-only overlay call and original return remains completed. Its ten cases and controls are preserved. This continuation tested the actual call/direct-jump helper authorization and five-byte installation windows:24 cases,512 NMI returns,20 scheduled points,2 natural controls and2 no-op controls. All observed CPU/protected context restores; no NMI reads/writes scope/depth/slots and no observed event/lifecycle reentry. Original124 executed handler PCs were checked against SFC Rev1. Full WRAM in scheduled cases differs by one byte12F5, fully explained by the extra original16-bit NMI countdown decrement. Natural/no-op WRAM is identical.

Report: `research/confirmed/SFC_UNIT6_NMI_EXPOSURE_2026-10-02.md`.
Evidence: `research/evidence/UNIT6_NMI_EXPOSURE_2026-10-02.json`.
Replay/checker: `tools/unit6_interrupt_replay.py`, observer: `tools/unit6_interrupt_probe.lua`.

This is pending-NMI intervention evidence at existing instructions. Natural NMI in these fixtures returned only to00:893B/893E. Both IRQ enable flags are false at every sampled boundary. The original NMI countdown stays nonzero. Handler scratch changes and uninitialized-read diagnostics remain explicit in the report.

## Exact restart boundary

Identify whether required overlay entry/native paths reach the unobserved handler branches or enable IRQ while either helper may execute. Use original writes to4200 and the required field/native control paths to decide relevance. The specific unexecuted NMI countdown-expiry branch is00:8569..857D; the unexecuted native IRQ chain is00:FFEE→00:898F→02:800C. Do not assume either relevant or irrelevant from numerical addresses alone. If relevant, observe that concrete path with before/after controls and the existing protected-window checker. If not relevant, preserve the scope/evidence for the negative conclusion. Retain the remaining failed-load live-caller question only if required-path reachability demands it.

Do not repeat the completed24 cases as new discovery, introduce an abstract token design, broaden nesting, change accepted music, finalize RAM, or start Unit7/9/10 or production. Before Unit6 PASS, reconcile the required-path evidence into the minimal overlay contract and check the plan's remaining exit criteria; this report alone does not freeze the contract.

## Private continuation input

`RS1_UNIT6_NMI_EXPOSURE_CONFIRMED_2026-10-02.zip` — SHA256 `ef6a1cf560a6134ef8a1eb9cabe3e238d4944ec9c1ab58bcfe2c178634126b57`, 5888604 bytes, 1270 payload files. Includes exact probe/state and raw final evidence, excludes original ROM/runtime/generated ROMs. Follow HANDOFF.md for manifest verification, runtime provisioning, ROM regeneration and frozen checking. Source basefefb1e4; fetch latest GitHub main and use recorded source hashes. No runtime/input blocker remains in this Windows workspace.

## Later bounded supplement

The completed expiry/native and selected battle-owner supplement is recorded in `UNIT6_INTERRUPT_BRANCHES_2026-10-02.md`. Use that checkpoint and its contract-integration work brief as the current restart boundary. This historical24-case evidence remains unchanged; Issue5 tracking closure is independent of Unit6 technical completion.
