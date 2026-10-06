# Unit10 Sheryl: bounded current-candidate interrupt result

2026-10-06. **PASS for the executed finite representative NMI observations, with the separately verified static composition argument and the limits below.** This is not a Unit10-wide PASS or adoption/release decision.

Candidate remains `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b`. Product/source ROM, canonical SRAM, game data, PC, P/I and IRQ configuration were not edited. The only simulated intervention was setting `cpu.needNmi` from false to true once in each declared isolated case. Complete exposed machine-state snapshots verify that no other field changed at that intervention, and before/after full WRAM is identical. Normal game execution and restoring the explicitly identified input snapshots are distinct from intervention writes.

## Executed result

- Four natural controls, thirteen simulated cases, one no-op control: **18 completed observations**.
- Actual emulator launches:22, comprising those18 observations, two successful snapshot preparations and two retained frame0 observer failures. All22 have0 uninitialized-read diagnostics.
- **13 actual planned window hits**, each proved by a native hardware vector read and its stacked post-instruction PC. These are simulated pending-NMI timings. **Natural window hits:0**.
- **1,075 matched NMI vector/post-RTI pairs in the18 observations**, with full A (including its high byte), X/Y/P/DP/DB/SP, live stack and protected data restored. The separately recorded cleanup-preparation restore check has one additional matched natural NMI; it is excluded from this observation count.
- **3,693 changed-window instruction samples**: horizontal/vertical IRQ disabled and pending IRQ source0. No4200 writes occur in the four natural or fourteen intervention observations. IRQ was not forced.
- **584,800 actual OAM-source reads**, exactly544 per NMI, provide a positive DMA callback control. Selected MDMA transfer source ranges/direction/B-bus destinations and all observed protected CPU/DMA accesses were checked.
- All18 runs: **0 uninitialized-read diagnostics**, no unmatched/nested interrupt, no event/VM/lifecycle/award reentry, no unexpected field mutation.
- Runtime NMI instruction starts:124. All are contained in the234-PC original-byte-verified static graph. The static graph and runtime coverage are separate; unexecuted branches are not recast as runtime observations.
- Vector-read to actual post-RTI elapsed master clocks:7,408..24,662. This includes the observed DMA work after vector read, but excludes the earlier hardware-entry pushes. It is an observed range, not a universal latency or nesting bound.

## Exact simulated witnesses

All cases have one and only one forced hit, with a matched return. The opcode executes before interrupt delivery. Saved P and metadata agree both with the instruction semantics and the corresponding unforced instruction boundary.

| Case | Instruction / extra selection | Actual stacked return | Saved P | Important interrupted state |
|---|---|---|---|---|
| accepted scope clear | 21:B0ED | 21:B0F1 |23| scope0004, new resolver closed |
| pending before armed |20:824C|20:8250|A1| pendingC7, armed0 |
| armed publication |20:8252|20:8256|21| complete pending metadata |
| music reader M16 compare |24:80C5|24:80C8|03| full A80BC; CMP flags before BEQ |
| startup armed clear |20:874C, X0003|20:8750|20| live FF07 cleared; saved armed byte retained on caller stack |
| active before consume |20:8481|20:8485|21| A5/01/09 installed; pendingC7 still rejects active readers |
| active consume |20:8487|20:848B|23| pending0; active metadata valid |
| cleanup early scratch |20:870C, X000F|20:8710|20| first scratch byte cleared while active metadata remains valid |
| cleanup identity invalidation |20:870C, X0006|20:8710|20| FF06 cleared; active metadata first rejected |
| post scope publication |21:B106|21:B10A|21| intermediate5A00 still exists, but no resolver reentry |
| post final scope clear |21:B123|21:B127|23| scope0003; new resolver closed |
| LOAD battle-context clear |20:870C, X000F|20:8710|20| real LOAD caller, naturally zero transient input |
| LOAD scope clear |21:B80C|21:B810|22| real LOAD scope-clear ABI |

The clear/republication exposures identified in ASSESSMENT.md remain real intermediate states. This result establishes that the observed native interrupts neither consume those states nor reenter their readers; it does not claim the stores have become an atomic protocol.

## Semantic continuation and full-WRAM differences

Every simulated endpoint has exactly the same final CPU state, excluding elapsed cycle count, and the same live stack/protected projection as its matching natural control. Prefix cases reach the same active battle-start boundary at52frames. Post cases reach the same field return at198frames, with one E4/count1 reward and B8B9=1D. Cleanup and LOAD local cases complete within the current frame, at02:C006 and00:879C respectively. Their zero frame count means a short sub-frame local continuation, not zero executed instructions.

Every terminal WRAM difference was enumerated in `aggregate-runtime-evidence.json`. There are **no unclassified addresses or unexplained protected-projection differences**. This is a lifetime/allowed-effect classification, not complete last-writer attribution for all WRAM:

- All thirteen added-NMI cases have one additional native countdown decrement at12F5, with observed writer00:8565.
- The two cleanup cases also have native input-repeat countdown1217 changing30→2F, with observed writer00:82C3.
- Remaining differences are already-popped/free stack bytes at or below the equal terminalSP. Every live stack byte aboveSP is equal. Their exact last writers are **not exhaustively observed**: interrupt stack writes were recorded, but later native mainline stack writes were not comprehensively traced. Per-byte evidence explicitly marks the missing last-writer attribution and, where available, gives the observed interrupt write and whether its value matches the final byte. No final-writer PC is invented. Excluding those non-live bytes is sufficient for the stated protected-projection equivalence; it is not proof of complete whole-WRAM causal attribution.

The no-op control assigns already-false `cpu.needNmi=false` at the same early scope point. Its full131,072-byte WRAM **and entire exposed final machine-state dictionary** are identical to the natural control. The raw observer field named `forced=true` in this no-op result means its intervention callback ran; `kind=NOOP_PENDING_FLAG_FALSE_TO_FALSE`, `forced_hit=false`, the machine-state snapshots and zero window hits establish that no NMI was forced.

## Input lineage, preparation and retained failures

The two existing source snapshots for prefix/post are unchanged. The cleanup preparation reuses the existing after-combat input, including its already declared historical HP/equipment/enemy/RNG fixture. No new combat value was written. The original victory controller phase is `(absolute_frame - battle846)%45<2`; post starts at absolute2092 and cleanup preparation at1026.

- Cleanup preparation:990frames to20:8640 before the context clear; diagnostics0.
- LOAD preparation:normal cold boot from the unchanged test SRAM to the first preview LOAD at20:8600,307frames; diagnostics0.
- Their captured MSS/RAM/CPU bindings and exact JSL entry instructions are recorded in `prepared-input-bindings.json`. They were decoded offline before the local control runs, then full restored RAM/CPU and the actual entry-instruction postconditions were checked at runtime.

Two frame0 observer failures remain unchanged on disk and are excluded from the successful matrix:

1. `prefix_natural`: the observer incorrectly expected a newly registered callback for the restored21:B09B instruction. The exact CPU/RAM restore was correct. PHP actually completed, yielding21:B09C/SP−1/+3 CPU cycles/+22 master clocks. One approved observer-only correction checked this exact postcondition instead; no PC was reset.
2. `prepare_cleanup`: an overly narrow first-instruction model did not include the existing input's00:893B LDA$1206. One approved correction bound its actual M8/DB00 load, A/N/Z effects and the real following NMI. The natural vector stacked893E, the first handler instruction arrived after12 CPU cycles/+94 master clocks, and RTI restored the expected893E state before preparation continued.

No simulated target, source fixture, hardware setting or frame cap was shifted to repair these observer errors. There were no automatic timing retries.

## Address/callback provenance caveat

The original per-run observer copies and preflight hashes are immutable. Three successful-observation observer versions are explicitly retained. The early prefix/post logs contain raw7E/7F DMA callback bus addresses, although the callback was registered for WRAM; frozen checking normalizes them to physical offsets. Later observers record both normalized offsets and raw addresses. This normalization is an offline interpretation of the original logs, not a claim that old runs used the later observer.

Interrupt-access instruction PCs are cached from exec callbacks. Hardware bus-write callback CPU.pc can already point beyond decoded operands; it must not be interpreted blindly as an instruction-start address. DMA positive counts and source/register data are used with that distinction.

## Scope of closure

The source audit, all store-prefix metadata inventory, full-P ABI observations and finite current-ROM hits support the requested bounded Sheryl publish/consume/clear-window result. In particular, the early active-valid cleanup interval and intermediate5A00 republication were interrupted successfully without introducing extra RAM, masking, tokens or a new design.

This remains deliberately bounded:

- Thirteen representatives are not every instruction timing. Initial offer/revisit scope-store points, earlier publication stores, seed stores, other clear-loop iterations and the other reader-guard boundaries rely on the separately stated composition argument, not invented runtime hits.
- IRQ was disabled/not pending in the observed changed windows. No whole-game IRQ handler matrix, unobserved owner guarantee or arbitrary nesting proof is claimed. Preparations traversed native4200 writes outside the tested local windows; these are not IRQ-window hits.
- Source CPU non-reentry/nonaccess covers the full decoded NMI graph, including branches not executed here. DMA conclusions apply to observed transfer configurations/accesses. HDMA direction and B-bus targets were checked, but no global future HDMA-table bound is claimed.
- LOAD naturally had zero transient context. Unconditional source clear stores plus composition support value independence; no forged active LOAD context was injected.
- This work does not resolve unrelated reset-diagnostic history, Magic upper-contact reachability, final listening/visual review, formal adoption or distribution.

## Verification artifacts

- `aggregate-runtime-evidence.json`: aggregate result, each exact case, full terminal WRAM-difference lists, observer identities and limits.
- `check_runtime.py`: saved runtime/input/hash, vector/RTI, source-PC, intervention/P/data, DMA, semantic and no-op checks.
- `summarize_runtime.py`: eighteen-case aggregation and exhaustive terminal-difference accounting.
- `analyze_windows.py` / `static-evidence.json`: separate original-byte-verified NMI graph and emitter/window inventory.
- `finite-plan.json`, `prepared-input-bindings.json`, `RUNTIME_PROGRESS.md`: original finite plan, captured input identity and correction chronology.

Both saved checkers/aggregation and source analysis pass ordinary Python and Python `-O`. These verification reruns read saved files only; they do not restart the emulator. Raw ROM/RAM/MSS/runtime evidence remains private and is not intended for repository publication.
