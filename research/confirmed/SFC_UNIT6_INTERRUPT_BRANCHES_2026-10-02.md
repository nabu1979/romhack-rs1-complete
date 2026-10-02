# Unit6: NMI expiry and selected IRQ ownership

2026-10-02. **PASS for the completed bounded supplement. Unit6 remains in progress.**

This extends the prior24-case/512-return NMI evidence without repeating it as new discovery. It closes the countdown-expiry question and records an actual IRQ-enabled battle/native round trip. It does not prove every required native path, every IRQ handler branch, or production safety.

Issue #5 is lightweight tracking under the user's latest instruction and WORKFLOW at main `e27c2f3`. Close it after publishing these results; remaining technical questions belong to the checkpoint/work brief. Neither old Issue acceptance prose nor its tracking state is a technical gate. No replacement Issue or closure-only experiment is required.

## NMI expiry: completed

The final matrix includes8 expiry cases: call/jump × minute58/59 × natural/scheduled NMI, plus one existing native-command0800 return case. All9 finish, with258 matched NMI vector/RTI pairs. The133 distinct executed NMI PCs match original Rev.1 bytes. Each pair restores A/X/Y/DP/DB, stacked P/PC/bank/SP and protected context/scope/mode. There are no NMI accesses to129B..12BB or7F:FF00..FF41 and no observed event/lifecycle reentry.

At initial A0A5 fixture setup only, expiry cases set12F5/12F6 to1 and119E to58 or59. The scheduled cases then set only `cpu.needNmi=true` before the first slot store, at call21:BEB6 or jump21:BC21. Their actual hardware interrupt resumes at21:BEB9 or21:BC24 with exactly one slot byte installed. Natural controls use the same countdown/minute initialization but no pending-NMI intervention. These are controlled expiry states, not proof of naturally timed helper interruption.

The original additional path is00:8569..857D, entered with M8/X16, DP1200 and DB00. It contains no call or indirect transfer; its branches merge at857E. Its entire WRAM access set is12F5/12F6 and119E, plus119F for minute59. It reloads the countdown to0E10, stores59 after58, or stores00 and increments119F after59. Dynamic access logs verify the exact instruction PCs, byte values, widths and common continuation. The static instruction listing is retained separately.

Every scheduled run reaches the same parent/child/depth/scope semantic boundaries as its natural control. Final full-WRAM differences are exactly byte12F5, explained by one additional countdown decrement;119E/119F agree between each control pair. This observed difference is permitted original behavior.

The separate original `08 00` native-command fixture finishes at frame89. Its90 NMI returns include interruptions of native bank01 code, extending the earlier wait-loop-only timing observations. No4200 write or IRQ activation occurs from restore through root exit in this fixture. Native DP1200→1800→1200, original A side effect0000→8822, context and restored non-A registers match prior evidence. CPU bus420B writes provide positive controls for the register-watch callback; absence of4200 writes is not inferred from sampled flags alone.

## IRQ: selected battle/native ownership completed

Two matching runs start from the same postbattle state and redirect the initial parent slot to a private `1B 08 00 15` script at22:B900. This calls the existing **overlay child ID0800**, which enters the established0E09 battle bridge. It is distinct from the original **native command0800** above.

The fixed ROM contains the existing call and jump helpers; the control has neither helper patch. Both preserve the existing connection PoC bridge. To obtain a bounded successful round trip, after the original battle intro returns, the observer sets enemy slot16 current HP to1, leaves maxHP40000, and sets player slots0..5 current/maxHP to9999 once. The preceding values and every intervention are logged. Thereafter only ordinary A pulses are supplied. No IRQ enable, IRQ pending state, source authorization, battle-result flag, cleanup state or return PC is injected.

Both runs finish at frame982. Each observes422 native IRQ vector reads,968 NMI vector reads,37 actual4200 writes and17 matched IRQ-enabled intervals. These battle counts are **vector observations**, not an additional all-register/all-memory IRQ-return safety proof. The selected observer tracks actual4200 writes, internal enable state,7F:8026 counter,7F:802A shadow and relevant event/helper/native boundaries. Register-write callbacks report the pre-write state; subsequent routine-end hooks verify the new flags.

| Enabling JSR | Matching disabling JSR | Intervals per run |
|---|---|---:|
| 02:C08A | 02:C0E9 | 1 |
| 02:88E2 | 02:8909 | 2 |
| 02:8934 | 02:894F | 10 |
| 02:AB1C | 02:AB52 | 1 |
| 02:AC71 | 02:AC9C | 1 |
| 02:C295 | 02:C2A7 | 2 |

The shared02:BC1C routine increments7F:8026, sets shadow bit20 and writes it to4200. The paired02:BC51 decrements a nonzero counter and clears bit20 when the count reaches0; zero-count cleanup also clears it. In the observed intervals, the counter is0→1→0 and shadow81→A1→81. Original cleanup02:C001 invokes an additional zero-count disable at02:C01A.

For these six owners, a mechanical intraprocedural control-flow check confirms that every return after enabling passes the matching disable. Calls are treated as returning calls; this check does **not** prove their transitive call graphs or exclude every alternate reentry route. Raw original bytes and decoded owner blocks are retained for that boundary.

During the actual enabled intervals, neither event dispatcher/resolver nor the registered helper install windows execute. The fixed run encounters call/jump helpers only as rejecting/delegating paths; it never authorizes either synthetic source while in battle. Cleanup occurs at frame900, field return at942, native restoration at976 and root completion at982. IRQ is disabled at those boundaries. The final131072-byte WRAM images are identical between fixed and control; corresponding native/field/protected-state boundaries match.

## Corrections to Issue #5's planning disassembly

The original Rev.1 bytes determine the addresses, not the old Issue text:

- IRQ: `00:FFEE → 00:898F → 02:800C`;800C is `20 C0 BC` (`JSR BCC0`), followed by `40` (`RTI`) at800F. Planning confused this with the neighboring wrapper: **02:8010** is the neighboring `JSR C2D2 / RTL` wrapper.
- Enable read/OR/shadow-store/4200-store are02:BC3D/BC40/BC42/BC45. Planning'sBC3B/BC3E/BC40/BC43 sequence was shifted. Disable atBC75/BC78/BC7A/BC7D was correct.

## Design consequence and remaining uncertainty

The expiry branch is reachable in controlled representative partial-slot states and benign with respect to protected overlay state. No extra token, mask, commit marker or return hook is justified by that branch. The tested battle round trip has actual IRQ activity, but its enabled intervals do not overlap event/helper execution; it likewise provides no demonstrated corruption requiring a synchronization mechanism. Existing ordinary-return and lifecycle-invalidation responsibilities remain unchanged.

This is not an unconditional statement that IRQ and helpers can never overlap. The observed owner set does not cover every original IRQ caller, and the intraprocedural balance check abstracts over callees. Other direct-call candidates include02:BE8B,C178,C2FD,C331,C35D,C380; their relevance to the required final content has not been established. They are candidate starting points, **not a required six-item completion checklist**. Do not test them merely to eliminate old Issue bullets. Reconcile the minimal contract and approved Unit6 exit first, and investigate only a concrete remaining path that could change that decision.

Full Magic Island implementation, arbitrary nesting, generic interrupt safety, final RAM placement and Unit10 production approval are outside this result. Failed-load live caller remains conditional on actual required-path relevance. No Unit6-wide PASS is recorded.

## Evidence and reproducibility

- `research/evidence/UNIT6_INTERRUPT_BRANCHES_2026-10-02.json`: results, input/source identities, private delivery identity.
- `research/evidence/UNIT6_INTERRUPT_BRANCH_STATIC_2026-10-02.json`: original bytes/decodes and scope limits.
- `tools/unit6_interrupt_branch_replay.py`: build, run, frozen verification and selected-owner control-flow check.
- `tools/unit6_interrupt_branch_probe.lua`, `tools/unit6_irq_ownership_probe.lua`: observers.

Input identities remain the pinned SFC Rev.1, connection PoC and postbattle savestate from the prior NMI report, with the same official Windows Mesen2.1.1 core. The saved matrix contains625 frozen files. It predates the final Issue-policy change: its literal historical status says Issue5 remains open. The current checker preserves that frozen metadata while printing a tracking-neutral result and accepting only the pinned acquisition/current replay identity. A JSON integer-key/string-key comparison fix affects frozen checking only. No emulator experiment was restarted for the policy change.

Uninitialized-memory-read diagnostics remain explicit:1963–6063 per NMI/native case and21402/21401 in battle fixed/control. They are recognized and preserved, not interpreted as generic memory-safety PASS. Earlier frame-limit/battle timeouts and checker development corrections are retained in private failure history and excluded from successful-run conclusions.

Private bundle: `RS1_UNIT6_INTERRUPT_BRANCHES_2026-10-02.zip`,3194243 bytes, SHA256 `acb75455f5970eae23d38cc165e3ee6329363e712f5d08e355872c7d1f9fe02d`,633 payload files. It includes the exact private probe/state, final raw evidence and diagnostic history; excludes the original ROM, generated per-case ROMs and core. HANDOFF.md gives manifest verification, provisioning, ROM regeneration and frozen-check instructions.

Delivery verification extracted the private ZIP into a fresh directory, verified633 manifest entries, regenerated the five ROMs, and rechecked all625 frozen files and semantic results with the current checker. All passed; the validation identity is in the public evidence.
