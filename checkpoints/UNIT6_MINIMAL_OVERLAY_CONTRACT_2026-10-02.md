# Unit 6 completion checkpoint — 2026-10-02

Status: **Unit 6 PASS / completed.**

Confirmed contract:

- `research/confirmed/SFC_UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md`

This checkpoint closes the approved Unit 6 artifact only. It does not approve final implementation, final RAM/flag placement, generic interrupt safety, arbitrary nesting, or Unit 10.

## Why Unit 6 can close

The approved exit condition requires only the paths needed by the reviewed official additions:

> provenance, ABI, context lifetime, permitted differences; do not exhaustively decode unknown paths.

Existing confirmed evidence now covers:

- approved entry and fresh-root generation;
- original fallback, including the same numeric `00FF` after scope invalidation;
- original resolver forwarding ABI;
- overlay -> original child -> overlay parent ordinary return;
- the required one-level overlay -> overlay child -> overlay parent call;
- overlay -> original and overlay -> overlay direct jump;
- native excursion retention;
- whole-conversation abort invalidation;
- bounded load invalidation;
- NMI behavior at the actual helper write windows;
- countdown-expiry branches;
- selected real battle IRQ ownership without observed helper/event overlap.

The reviewed WSC target graph does not require arbitrary nesting or another multi-level unwind fixture. No current evidence connects the unobserved IRQ callers or failed-load live-overlay-caller case to a required official path in a way that changes the minimal contract.

## Do not restart

Do not repeat the completed Unit 6 matrices merely for coverage.

In particular, do not automatically:

- enumerate every old Issue #5 caller;
- add a hypothetical shared request token;
- test arbitrary nesting not present in the required graph;
- rerun the resolver/call/jump/NMI matrices without a concrete decision-changing reason;
- freeze `7F:FFxx` as production RAM;
- treat the historical five hook roles as mandatory production hooks.

Issue state is not a technical gate.

## Exact next boundary: Unit 7

Continue the approved plan at Unit 7:

**RAM / flags / save impact table**

The next decision is to separate persistent official event state from transient execution metadata, then test save/reload, initialization and revisit behavior in the required states **before final placement**.

Start from current main and these inputs:

- `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md`
- `research/confirmed/SFC_UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md`
- `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md`
- `research/confirmed/SFC_BATTLE_ORIGIN_HANDOFF_2026-09-15.md`
- `research/confirmed/SFC_UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.md`
- `research/confirmed/WSC_SHERYL_DIALOGUE_STATE_MAPPING_2026-09-09.md`
- `research/confirmed/WSC_SHERYL_POSTBATTLE_REVISIT_2026-09-09.md`
- `research/confirmed/WSC_MAGIC_ISLAND_DIALOGUE_STATE_MAPPING_2026-09-09.md`
- `research/confirmed/WSC_MAGIC_ISLAND_COMPLETION_FLAG_2026-09-09.md`

Required persistent semantics include at least the reviewed Sheryl completion/revisit state and Magic Island progression/completion state. WSC-side symbols such as C2/C3/C0/AD describe official behavior; they are not automatically SFC RAM addresses.

First determine the SFC-side persistence representation and the smallest required state model. Then determine which parts can be established statically and which need runtime save/reload/revisit evidence.

The existing transient `7F:FFxx` PoC ranges remain candidates only. Final placement waits for this Unit 7 work.

## Private inputs

No private handoff bundle or ROM is needed merely to begin the Unit 7 static/state-mapping analysis.

Use private state/ROM/runtime only when a concrete runtime save/reload or collision test is required. When that point is reached, use the recorded identities rather than treating any available ROM/state as equivalent.

Do not create a new handoff artifact unless the user explicitly requests one.

## Later boundaries

- Unit 8: measured placement/capacity and reproducible build.
- Unit 9: official conditions/reward/save behavior/full integration regression.
- Unit 10: still requires separate explicit user approval before final implementation.
