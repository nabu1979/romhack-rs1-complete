# Unit 6 checkpoint: hook-role audit and next proof gap — 2026-10-01

## Current result

GitHub Issue #3, `[Unit 6] Audit minimal surviving hook roles and isolate remaining proof gap`, was reviewed by Chat and accepted as **Acceptance B**.

This checkpoint records the reviewed synthesis of existing confirmed Unit 6 evidence. It does **not** add new runtime evidence and does not make Unit 6 PASS.

Issue #3 was audited against technical main `38f4a5f9080bbc74ae6764988d0f253d4173e10e`. The later `24c297ae84ba2d312fc28d7a9f3a0497874392e2` commit changed only the project workflow policy and did not supersede the Unit 6 technical basis.

## Reviewed responsibility classification

The older five candidate hook roles are not treated as five required production hooks. The current reviewed classification is:

| responsibility | reviewed status | current basis |
|---|---|---|
| Authorized overlay entry | **required** | original-origin execution must not be captured solely by numeric ID; approved content-specific activation remains necessary |
| Direct-jump transition | **required** | reviewed official paths require overlay→original and overlay→overlay jumps; raw WSC-style `04xx` collides with the SFC native range, while bounded source-authorized replacement and original low-ID delegation are confirmed |
| Call transition | **required; exact boundary unresolved** | reviewed Magic Island path requires one overlay→overlay call, `0407 → 041F`; original engine call-depth/context creation is confirmed, but the minimum extension-side classification point is not |
| Resolver dispatch around `00:A01A` | **conditional** | original forwarding ABI and active-overlay→original-child resolution are confirmed, but whether A01A alone retains enough source information to authorize an overlay child is not |
| Ordinary return reconciliation | **conditional** | for the confirmed overlay-parent→original-child case, original `A154/A168` is sufficient; this has not yet been proven after installing an overlay child identity |
| Lifecycle invalidation | **required** | root completion, load handling and whole-conversation abort must not leave stale provenance; the abort stale-scope defect was observed directly |

“Required” means the extension must satisfy that responsibility. It does not imply one independent patch or one fixed hook address per row.

## Important review correction

The Work result classified ordinary return as `original engine sufficient` with an explicit limitation to the tested original-child case.

For the Unit 6-wide role table, Chat reviewed this as **conditional**:

- `overlay parent → original child → overlay parent` is already confirmed to return correctly through original `A154/A168`;
- the official required `0407 → 041F` path uses an overlay child;
- after overlay child identity is installed, it remains unproven that the same original return path alone reselects the correct overlay parent without any separate extension-side reconciliation.

This is the remaining call/return proof gap, not evidence that a return hook is required.

## Next proof gap

The next bounded question is:

> Can the required one-level overlay→overlay call corresponding to `0407 → 041F` be completed without adding a new extension hook in the B385-side call path, by allowing the original engine to create/advance the call context first and performing source authorization plus overlay-child resolution at the post-context `A01A` boundary; and can the child then return to the same overlay parent through original `A154/A168` without an independent return hook?

The preferred outcome is not assumed. A failure of an A01A-only candidate does **not** automatically prove that a B385 hook is required.

## Next bounded runtime work

Build one bounded fixture for a single authorized overlay parent call to an overlay child and return to the same parent.

The work should observe at least:

- `B385`: authorized parent source/call position and parent depth,
- `B399 → 9FF7 → A01A`: original depth/context creation, parent cursor advance, parent end preservation, and what source/target information is still available,
- resolver completion → `A0A5`: correct overlay child slot/identity without globally reserving WSC `04xx`,
- child end → `A154/A168 → A0A5`: whether original unwind alone restores the saved overlay parent exactly once,
- a minimal original-child/non-authorized control sufficient to detect accidental overlay capture.

Work may inspect B385/B399/A01A and related state as deeply as needed to answer this question, and may adjust observation technique within this bounded goal. It should not expand into a separate token design, generic interrupt/reentry solution, final RAM placement, or another Unit unless the current question directly requires that evidence.

## After this proof

Only after the surviving call mechanism is known should Unit 6 narrow interrupt/reentry review to the actual remaining mutation windows.

The existing direct-jump helper still writes five current-slot bytes individually and has no shared request token. Its reachable observer/reentry exposure remains pending.

Also still pending:

- child-depth/generalization limits of the currently depth0 direct-jump fixture,
- failed-load return to a live overlay caller, only if a required official path can reach it,
- final RAM/flag placement in Unit 7,
- production implementation, which still requires separate explicit approval in Unit 10.

No additional repeated/multi-level-unwind fixture is currently required by the reviewed official target graph.

## Safe restart point

Start from this checkpoint and the confirmed evidence referenced by Issue #3. The immediate next work unit is the single `0407 → 041F`-equivalent overlay-call fixture described above.

Recommended model: **GPT-6 Astra / High**, because the result determines the minimal hook boundary across source authorization, original call-context creation and parent-return semantics.

## 2026 10 02 overlay child proof completed

Issue4 now satisfies Acceptance A using new10-case runtime evidence. Original call context creation followed by A01A-only registered-source authorization/overlay-child installation succeeds, and original A154/A168 resumes the same parent once. No new B385/ordinary-return hook is used. The earlier table and proof gap above remain historical as of2026-10-01; current bounded responsibility status and next work are in `UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.md`. Unit6 remains in progress. Actual write-window inventory is static only; reachable interrupt/reentry observer evidence remains pending. Current WORKFLOW permits self-validated promotion without a separate review gate.
