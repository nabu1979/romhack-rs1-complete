# Unit 6 minimal overlay connection contract — 2026-10-02

Status: **PASS for the approved Unit 6 exit condition.**

This document is the confirmed minimal connection contract derived from the existing reviewed and runtime evidence. It is not a production ROM patch, a final hook/RAM layout, a general interrupt-safety proof, or Unit 10 approval.

The approved Unit 6 exit is:

> settle only required paths: provenance, ABI, context lifetime, permitted differences; do not exhaustively decode unknown paths

No new emulator run was required for this synthesis. The current evidence does not identify a concrete required-content residual whose result would change the contract.

## 1. Scope of the required graph

The reviewed official-addition graph requires:

- overlay -> original direct jumps such as `0406 -> 03FA`, `040E/041E -> 0072`, and exits to `00FF`;
- overlay -> overlay direct jumps such as `0405 -> 0412/0413/0414`, `0406 -> 0407`, and `040B -> 040C`;
- one required overlay child call represented by `0407 -> 041F`;
- subsequent `041F -> 0420 -> 0421` progression by jumps;
- original child calls inside existing event `0072`, without a required additional overlay multi-level unwind.

Therefore arbitrary nesting and another repeated/multi-level-unwind fixture are not part of the current Unit 6 exit.

## 2. Provenance and authorization

### Original provenance is never captured numerically

Original-origin execution keeps original SFC semantics regardless of numeric event ID or pointer/bank value.

- A numeric threshold is not overlay authorization.
- WSC `04xx` IDs are specification references, not a globally reserved SFC event namespace.
- Original low IDs reached from an active overlay scope still use the original resolver.
- Scope-inactive, unregistered-source and original-bank controls delegate to original behavior.

The same numeric `00FF` is confirmed to resolve to the added entry only under the approved entry context and to the original `1A:E04E..E04F` event after the added scope is gone.

### Overlay provenance is source-authorized

Overlay activation or transition must come from an approved content-specific entry or a registered overlay-origin source context.

For the confirmed one-level overlay child call, the original engine first creates the child call context. At `00:A01A`, the surviving target, depth, parent cursor/end, active scope and registered ROM source are sufficient to authorize and install the overlay child. No independent B385-side pending request token is required for that path.

For overlay direct jump, source position/metadata identifies the registered overlay target before the SFC `04+` native-command classification would consume it. Numeric `04xx` alone is never sufficient.

## 3. Resolver and ABI contract

### Original resolver forwarding

When a request remains original:

- the original `00:A01A` resolver path is retained;
- the displaced original instructions and continuation ABI are preserved;
- tested PC/register/flag/DP/DB/SP and live-stack state match the original control at the forwarding boundary.

Artificial resolver fixtures that changed A left one byte at the current SP position in three cases. That byte is outside the live stack and is recorded as an intermediate residue; those cases are not described as full-WRAM-equal.

### Overlay child resolution

For the confirmed required one-level overlay call:

1. original opcode1B processing consumes the target and advances the parent cursor;
2. original engine context creation increments depth;
3. `A01A` uses the registered surviving source context to classify the child;
4. the child slot is installed;
5. ordinary original `A154/A168` unwind reselects the preserved parent exactly once.

This path does not require a separate B385 extension hook or an ordinary-return hook.

## 4. Call and return contract

### overlay -> original child -> same overlay parent

A confirmed depth `0 -> 1 -> 0` fixture shows:

- the overlay parent remains the surviving parent context;
- the original child is resolved and executed as original;
- overlay scope remains active while the child owns the current slot;
- original `A154/A168` reselects the parent;
- the next dispatcher resumes the overlay parent;
- normal root completion then invalidates the scope.

The active-scope and scope-inactive controls finish with byte-identical full WRAM in the bounded fixture.

### overlay -> overlay child -> same overlay parent

The required one-level overlay-child fixture confirms the same original context creation and ordinary unwind structure. A01A-only registered-source authorization is sufficient for the tested required call.

No result here authorizes arbitrary-depth overlay nesting.

### Whole-conversation abort is not ordinary return

The original `40 4B -> B861 -> STZ $9B -> A0DE` path discards the call chain and does not run ordinary parent return. Overlay provenance must therefore be invalidated, not restored.

The bounded abort-tail candidate clears only the active overlay scope/lifetime marks needed by the PoC before continuing the original termination path. Exact final addresses remain Unit 7 work.

## 5. Direct-jump contract

A direct jump does not add call depth; it replaces the current logical event identity.

- overlay -> original low-ID target: keep the original SFC jump/resolver path at the same depth;
- overlay -> registered overlay target: classify by approved source metadata and replace the current slot at the same depth;
- scope-inactive/original/native source: retain original SFC semantics, including the `04+` native-command branch.

The patched low-ID supplement confirms that adding the candidate jump classifier does not capture original `00FF`; the four bounded cases finish with identical full WRAM.

## 6. Context lifetime

The confirmed lifetime rules for the required contract are:

- approved added entry creates a fresh overlay scope; stale bytes left in old execution slots do not authorize a new root;
- normal overlay root completion invalidates that scope;
- an ordinary original child call does **not** end the overlay parent lifetime;
- the tested native `0800` excursion does **not** end the event/overlay lifetime and must not blindly restore A over the native side effect;
- whole-conversation abort invalidates the active conversation provenance and must not resurrect discarded parents;
- load invalidates transient conversation/battle provenance before original load validation completes, including bounded successful and rejected loads;
- reset already clears the tested high-WRAM candidate, but final transient RAM placement is not fixed here;
- battle-origin request/active context is transient and has bounded setter -> startup promotion -> cleanup/load/alternate-start behavior; exact production placement remains later work.

A failed load returning to a still-live overlay caller is not established as a required official path. It therefore does not block this Unit 6 exit. If Unit 7/9 establishes such a reachable required path, its continuation policy must be tested there rather than inferred from the current direct-load fixture.

## 7. Interrupt/reentry consequence

The surviving call and direct-jump helpers update a slot with five individual stores and use no shared pending-transition token.

Confirmed bounded NMI evidence covers:

- scheduled and natural/no-op controls around the real call/jump write windows;
- 512 matched returns in the first matrix;
- countdown-expiry/minute-rollover representatives and native0800 in a further 258 matched returns;
- no observed NMI access to the protected scope/depth/slot state and no observed event/lifecycle reentry.

The selected battle/native comparison confirms actual IRQ-enabled intervals for six observed owners, with IRQ disabled before the observed event/helper/native-return boundaries and identical final WRAM between helper/control runs.

Contract consequence:

- no extra shared token, interrupt mask, commit marker or return hook is currently justified;
- this is **not** a universal claim that every IRQ owner or transitive callee can never overlap a future production helper;
- unobserved IRQ callers become required work only if a concrete final required path reaches them in a way that can change this contract.

## 8. Permitted bounded differences

The contract does not replace evidence-specific comparisons with a blanket "full WRAM must always match" rule.

Recorded permitted observations include:

- resolver artificial-A fixtures: one unused current-SP byte can differ while CPU/live stack match;
- rejected-load fixtures: three already-used stack bytes can differ in addition to the intended transient invalidation;
- patched low-ID and overlay-call controls: popped/used stack residue can differ at intermediate boundaries while live stack and required CPU/context match;
- an explicitly scheduled extra NMI can leave the measured one-decrement difference in the original countdown state.

These differences are permitted only within the documented fixtures and explanations. They are not a general allowance for arbitrary RAM differences.

Where the evidence establishes final full-WRAM equality, that stronger result remains valid for that fixture.

## 9. What Unit 6 does not decide

The following are intentionally outside this Unit 6 PASS:

- final transient RAM addresses and proof of globally safe placement;
- mapping and persistence of official WSC event state such as Sheryl completion/revisit and Magic Island completion;
- required save/reload/initialization/revisit behavior for those persistent states;
- final hook byte layout and production ASM placement;
- measured total ROM capacity and reproducible production build;
- full official-condition/reward/event integration and regression;
- arbitrary nesting, exhaustive unknown-path decoding, generic IRQ safety;
- final implementation approval.

Those remain Unit 7, 8, 9 and 10 work under the approved plan.

## 10. Exit evaluation

The required official-addition transitions identified by the reviewed WSC graph are covered by the confirmed entry/fallback, resolver ABI, original/overlay call, ordinary return, direct jump, native lifetime, abort lifetime and bounded interrupt evidence.

The remaining uncertainties are either:

- outside the approved Unit 6 artifact (final RAM/save/persistent-state/production placement), or
- not connected to a currently required official path (arbitrary nesting, unobserved IRQ callers, failed-load live overlay caller).

Accordingly, the approved Unit 6 exit condition is satisfied.

**Unit 6: PASS / completed 2026-10-02.**

## Evidence basis

Primary current inputs:

- `research/confirmed/SFC_UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md`
- `research/confirmed/SFC_UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md`
- `research/confirmed/SFC_UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.md`
- `research/confirmed/SFC_UNIT6_NATIVE_ABORT_RUNTIME_2026-09-29.md`
- `research/confirmed/SFC_UNIT6_OVERLAY_ORIGINAL_RETURN_RUNTIME_2026-09-29.md`
- `research/confirmed/SFC_UNIT6_DIRECT_JUMP_RUNTIME_2026-09-29.md`
- `research/confirmed/SFC_UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.md`
- `research/confirmed/SFC_UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.md`
- `research/confirmed/SFC_UNIT6_INTERRUPT_BRANCHES_2026-10-02.md`
- `research/confirmed/SFC_UNIT6_OVERLAY_BOUNDARY_REVIEW_2026-09-28.md`
- `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md`
- `research/confirmed/WSC_MAGIC_ISLAND_RETURN_TO_EXIT_CONNECTION_2026-09-09.md`
- `research/confirmed/WSC_SHERYL_DIALOGUE_STATE_MAPPING_2026-09-09.md`

Historical design input, superseded where later runtime evidence narrowed it:

- `docs/design/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.md`

The candidate's logical provenance rules remain useful, but its hook-role discussion must not be read as a mandatory five-hook production design.
