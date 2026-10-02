# SFC overlay dispatch contract candidate — 2026-09-11

Source report:

`SFC第2工程_追加識別の接続箇所と原版通過条件.md`

Source SHA-256:

`61a22149d150cce5d789e539fc3e1ff75bd9cb284d0f80b501a941855b76e2e9`

Reviewed: 2026-09-27

## Status

This document is a **design contract candidate**, not a ROM implementation and not a confirmed RAM/ABI specification.

It integrates previously reviewed evidence from:

- original resolver / opcode1B / return-path static analysis,
- alternate-table call/return dynamic confirmation,
- normal-table resolver reachability,
- normal-table `0046 -> 002E -> 0046` limited fixture confirmation.

No new ROM analysis, CPU test, hook, or production patch was performed in this unit.

## Core preservation rule

**Requests of original provenance remain on the original path regardless of numeric ID value.**

Therefore:

- an original-origin out-of-range ID must still be handed to the original resolver,
- numeric threshold alone is not authorization for overlay dispatch,
- pointer/bank location alone is not authorization for overlay dispatch,
- WSC IDs remain provenance/spec references and do not become SFC global-ID reservations,
- original tables and original dialogue/event locations remain authoritative for original-origin execution.

This preserves the earlier rejection of the PoC rule `index >= 0x0800 => overlay` as a production discriminator.

## Logical context model

A useful logical model is:

- activation / execution generation,
- interpreter context,
- call depth.

Per logical context, candidate fields are:

- domain: `original` or `overlay`,
- segment identity,
- local event ID,
- parent context relationship.

This is a **logical ownership model only**.

It does not yet mean that all these fields must be stored literally in WRAM, nor that call depth alone is a safe array index.

A stale overlay marker at a reused depth would be unsafe if another original/native execution reuses the same underlying context.

## Transition request

An overlay control transition needs a short-lived logical request containing at least:

- source context,
- source instruction,
- operation: `call` or `jump`,
- target domain,
- target ID.

Candidate lifetime:

> one synchronous resolver dispatch only

Do not keep a stale global request token beyond that transition.

How this survives interrupt/modal execution is unresolved; an unprotected common-RAM token is not yet accepted.

## Candidate control metadata

For overlay-origin bytecode, a candidate representation is:

key:

- overlay segment identity,
- instruction offset.

value:

- operation,
- target domain,
- target ID.

This metadata would be consulted **only for overlay-origin instructions**.

Benefits:

- original bytecode keeps its original meaning,
- original 04xx native range is not commandeered,
- the same numeric ID may exist independently in original and overlay domains,
- an overlay parent can explicitly call an original child without misclassifying it as overlay.

This remains a representation candidate. No new opcode or reserved SFC ID range is allocated here.

## Candidate hook roles

These are roles, not a claim that exactly five hooks are required.

### 1. Authorized overlay entry

Purpose:

- check an approved content-specific gate,
- validate official conditions,
- create a new overlay activation/context,
- preserve the original fallback path when the gate does not match.

Exact Sheryl / Magic Island SFC entry addresses are still unresolved in this unit.

### 2. Resolver dispatch — around `00:A01A`

Rule:

- original-origin request: run the original resolver path, including out-of-range IDs,
- verified overlay request: resolve only a registered overlay segment/event,
- unknown overlay target: extension-side validation/fault; do not reinterpret arbitrary original memory as overlay data.

Exact patch span, ABI preservation, DB/DP/register behavior are unresolved.

### 3. Subroutine transition — around `00:B385..00:B39B`

Purpose:

- retain parent provenance,
- consume/resolve child target,
- explicitly classify child domain,
- associate child provenance with the child context actually created by the original engine.

Important constraint:

B399 is already after the depth increment. Do not assume B399 alone contains every value needed to classify the transition; preserve the B385 argument-consumption/context-creation ordering.

### 4. Direct jump transition — around `00:A172..00:A1A4`

Original-origin instruction semantics stay original.

For overlay-origin code, overlay metadata may determine target domain/ID.

A jump:

- does not add call depth,
- replaces the current logical event identity rather than stacking a child.

The original 04xx native namespace remains untouched.

### 5. Return reconciliation — `00:A154..00:A168`, resume around `00:A0A5`

Rule:

- follow the engine's actual unwind result,
- select the provenance record matching the surviving parent context,
- invalidate provenance belonging to discarded child contexts.

Do not implement this as an independent "depth minus one" shortcut. The original engine may unwind repeatedly if a parent is already at its end.

## Transition contract

| From | To | Operation | Candidate rule |
|---|---|---|---|
| original | original | call/jump | original semantics; no numerical overlay capture |
| original | overlay | approved entry | only an explicit approved gate may create overlay activation |
| overlay | overlay | call | create child overlay identity; retain parent |
| overlay | original | call | child uses original resolver; retain overlay parent identity |
| either | either | jump | replace current logical identity; do not add call depth |
| child | parent | return | use actual engine unwind and restore the matching surviving parent identity |

This is why a single global `overlay_running` boolean is not sufficient.

An overlay parent may call an original child; that child must execute as original while the parent's overlay identity survives for the later return.

## Evidence supporting this model

Reviewed call/return evidence currently shows:

- alternate-table route: depth `1 -> 2 -> 3 -> 2 -> 1`,
- normal-table limited fixture: `0046 -> 002E -> 0046`, depth `0 -> 1 -> 0`,
- both routes use depth-related 8-byte execution contexts,
- child execution uses a separate slot,
- parent cursor/end remains preserved,
- return reselects the parent context and resumes at the original dispatcher.

The normal-table evidence used a one-time entry redirect `0100 -> 0046`; natural-play reachability of 0046 is not implied.

## Unresolved before production ASM

The following remain explicitly unresolved:

- context ownership across native calls, menus, modal processing, and interruptions,
- root creation and activation generation,
- abort / load / reset / repeated-unwind invalidation,
- safe volatile RAM or an alternative transport mechanism,
- capacity,
- save-state / save-file policy,
- restoration of table-selection state such as `1684` without blindly restoring an entire byte and erasing legitimate changes,
- exact hook instruction lengths,
- register / flag / DB / DP preservation,
- content-specific SFC entry gates and their official predicates.

Observed zero bytes in an execution slot are **not** accepted as proof of free RAM.

## Native-boundary observation

A later limited dynamic test observed one original event -> native -> same event round trip for native command0800.

Observed:

- event-side native begin: `00:A17F`
- JSL entry: `00:A184`
- matched return: `00:A188`
- restored outer state: `00:A18D`
- event continuation: `00:A0D2`
- frame span: 83
- DP: `1200 -> 1800 -> 1200`
- event context bytes `129B..12BB`: equal before/after
- A register: `8000 -> 8802` and intentionally not restored by the observed original outer sequence
- WRAM `1200..13FF`: not bit-identical; `12F5 DA -> 87`

Design consequence for this observed path:

- leaving event DP/context temporarily is **not** an event-lifetime end,
- current event provenance must survive this native excursion,
- provenance retention must not be implemented as whole-CPU or whole-WRAM snapshot restoration,
- A must not be blindly rewound to its pre-native value,
- candidate lifecycle observation points for this path are around `A184` entry and `A188..A18D` return.

This does not prove all native/menu/modal paths behave the same.

## Partial root-lifecycle observation

A later attempt produced useful observations but did **not** complete cleanly.

Observed:

- normal-side depth0 event reaches `00:A0DE` with current=end `1A:FA5F`,
- then returns through `00:9FB0`,
- later `00:9FF7 -> 00:A01A` resolves ID0007 with the same DP=1200/depth0 but `1684=01`,
- at that first later entry, old `1A:FA5F` bytes are still present in the observed context area,
- subsequent mode01 processing overwrites/reuses those context slots.

This is **not** a completed root-generation confirmation because the test had a savestate-callback exception, a mismatched stop condition, no clean exit, and no reload verification for the candidate states.

Design warning strengthened by this partial observation:

- ID change alone is not a root-generation boundary,
- DP=1200/depth0 alone is not a root-generation boundary,
- stale/current bytes still present in the slot area do not prove the old event is still the active logical root,
- `9FF7` cannot globally mean "new root" because it is also used by child resolution.

Therefore provenance invalidation/creation must remain tied to confirmed control-flow/lifecycle transitions rather than inferred state patterns.

## Execution status after common-test gate

The user-approved common-test gate is now **PASS**.

Confirmed environment evidence is in:

`research/confirmed/SFC_PHASE2_COMMON_TEST_GATE_2026-09-11.md`

The root-event invalidation/generation question remains unresolved, but it is no longer the immediate next unit.

Current execution order:

1. reload-verify the latest corridor state,
2. identify the position/facing/movement/contact/conversation-acceptance condition that prevents the already-delivered A press from starting a natural conversation,
3. complete one natural normal-field conversation example if reachable,
4. then continue the approved remaining-work plan.

The artificial `0046 -> 002E` fixture remains useful for mechanism evidence but does not satisfy natural field reachability.

Do not allocate final RAM or write production hooks yet.


## Whole-conversation termination path

A later static analysis of the naturally reached boat conversation identified a distinct original control-flow outcome:

- child branch event `01FF` is raw `40 4B`,
- native handler `00:B861` executes `STZ $9B; JMP A0DE`.

This is not an ordinary child-return path.

For provenance design, the candidate contract must therefore distinguish:

1. **ordinary child return** — restore the surviving parent provenance after the engine selects the parent context,
2. **whole-conversation termination** — the original engine explicitly clears call depth and exits; do not resurrect the former parent provenance.

The insufficient-funds branch event `01C9` ends through the same `40 4B` termination path.

This strengthens the rule that provenance reconciliation must follow the engine's actual control-flow outcome rather than blindly mapping every child end to the former parent.

Successful boarding parent-resume remains unconfirmed and no production hook/RAM layout is selected.


## Natural ordinary child-return confirmation

A later natural-input field conversation has now confirmed the ordinary return side directly:

`0130 -> 0015 -> 0130`

Observed:

- child0015 reaches current=end at `1A:8B87`,
- A154 sees depth1,
- A168 returns depth to0,
- parent context `1A:E8A7..1A:EB00` survives unchanged,
- A0A5 is reached with the parent cursor selected again.

This closes the earlier gap where normal-table parent return was known only from an artificial entry-ID fixture.

For provenance design, both relevant outcomes are now grounded in original runtime behavior:

1. **ordinary child return** — parent context survives and is reselected; parent provenance must be restored,
2. **whole-conversation termination** — `40 4B -> B861 -> STZ $9B -> A0DE`; former parent provenance must not be resurrected.

This still does not finalize RAM layout, hook placement, abnormal-unwind handling, interrupt policy, or added-event encoding.


## Active-overlay native/abort runtime follow-up — 2026-09-29

A bounded runtime fixture starting from the reviewed 9/23 postbattle overlay state tested two distinct lifetime boundaries.

For native command `0800`, the observed path `A17F -> A184 -> native -> A188 -> A18D -> A0D2` retained `FF10/FF11=5A03` and the event context across the excursion. X/Y/P/DP/DB/SP returned to their event-side values while A kept the native side effect. Therefore this native excursion is **not** a provenance invalidation boundary.

For whole-conversation termination, a controlled overlay parent called original event `01FF`, which reaches `B861 -> STZ $9B -> A0DE`. The engine did not take `A154/A168` and did not resurrect the parent, but the 9/23 PoC left `FF10/FF11=5A03` live after field return. The original abort is therefore a real provenance invalidation boundary that the PoC had not handled.

A bounded candidate leaves `B861..B864` untouched and hooks only the `B865` tail. When `FF10=5A`, the helper clears `FF10/FF11/FF41`, preserves the backup payload, executes the displaced `STZ $9B`, and continues at the original `A0DE`. In the active-scope comparison the only full-WRAM differences from the stale run were those three flag bytes; with scope inactive, patched and unpatched final 131,072-byte WRAM images were identical.

Design consequence:

1. ordinary native excursion — retain current provenance,
2. ordinary child return — restore the surviving parent provenance,
3. whole-conversation abort — invalidate the active conversation provenance and do not restore discarded parents.

The `B865 / 21:BA00` helper and `7F:FFxx` addresses remain **PoC candidates**, not production hook/RAM allocation. Overlay→original child→overlay parent return, required direct-jump/repeated-unwind behavior and interrupt/reentry remain to be closed before the minimal Unit 6 contract can be frozen.

Evidence: `research/confirmed/SFC_UNIT6_NATIVE_ABORT_RUNTIME_2026-09-29.md`.


## Overlay parent -> original child -> overlay parent runtime follow-up — 2026-09-29

A bounded active-overlay parent at `22:B900..B904` executed original opcode1B call target `002E`. The engine advanced the bank22 parent cursor to `B903`, increased depth `0 -> 1`, resolved original child slot1 at `1A:90B8..90E1`, and kept `FF10/FF11=5A03` active while the original child executed.

At child end, `A154` observed child current=end `1A:90E1`; `A168` reduced depth to0 and reselected the preserved bank22 parent slot `22:B903..B904`. The next `A0A5` resumed the overlay parent at `B903` with the same scope. Parent opcode15 then reached `B904`, and only the existing root-wrapper cleanup invalidated the scope.

A scope-inactive control used the same probe ROM and input sequence. Corresponding call/resolver/return CPU state matched, and after normal root cleanup the final 131,072-byte WRAM images were byte-identical.

This dynamically closes the required one-level contract:

> overlay parent provenance survives while an original child owns the current execution slot, and the same overlay parent provenance is selected again when the original engine performs an ordinary child return.

It does not establish arbitrary nesting. Before adding direct-jump or multi-level-unwind mechanisms, inspect the actual WSC target transitions and test only the paths required by the official additions.

Evidence: `research/confirmed/SFC_UNIT6_OVERLAY_ORIGINAL_RETURN_RUNTIME_2026-09-29.md`.

## 2026-09-29 required direct-jump runtime update

Review of the actual WSC Sheryl/Sheraha and normal Magic Island target graph showed that direct jump is a required operation, while another repeated/multi-level-unwind fixture is not currently required by those paths.

Required examples include overlay→original `0406→03FA`, `040E/041E→0072` and exits to `00FF`, plus overlay→overlay `0405→0412/0413/0414`, `0406→0407` and `040B→040C`.

A bounded runtime fixture then confirmed:

- active-scope low-ID `00FF` continues through the original event-jump resolver at unchanged depth;
- raw `04 12` follows the original SFC native-command branch and reaches `A184`, so WSC0412 cannot be copied as a global SFC event ID;
- an exact source-context candidate at `A172` can replace the current logical identity with a registered overlay target without adding call depth;
- when scope is inactive, the same candidate delegates to the original native branch with matching CPU/slot state at `A184`.

This supports the existing segment+instruction-offset metadata candidate. It does **not** freeze `A172` as the production hook, allocate final RAM, or reserve WSC IDs globally. See `research/confirmed/SFC_UNIT6_DIRECT_JUMP_RUNTIME_2026-09-29.md`.


## 2026-09-29 patched low-ID supplement and next exposure boundary

The four-case base/fixed × active/inactive 00FF/depth0 supplement closes the
patched low-ID delegation gap. Original resolver target and sampled
PC/A/X/Y/P/DP/DB/SP, slot/depth/table/scope and live stack match. All final
128 KiB WRAM images are identical. Popped-stack differences at intermediate
boundaries are recorded; this is not continuous whole-WRAM equality.

The present 76-byte direct-jump helper checks scope/source metadata and writes
five current-slot bytes individually. It creates no shared pending-transition
token. Therefore the next interrupt/reentry review must inspect observers of
that real read/write window and the surviving entry/transition/lifetime hook
roles. A token's exposure is relevant only if a later candidate actually uses
one. This is a narrowing of the next investigation, not a frozen hook layout
or an interrupt-safety conclusion.

The helper still addresses the private depth0 slot. Do not promote it to
arbitrary-depth production code. Ordinary native and original-child returns
remain covered only by their existing bounded fixtures.

Evidence: `research/confirmed/SFC_UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.md`.
Restart: `checkpoints/UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.md`.

## 2026 10 02 overlay call and ordinary return update

New Issue4 Acceptance A evidence is confirmed in `research/confirmed/SFC_UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.md`. A registered one-level overlay parent0407-equivalent calls overlay child041F-equivalent after original context creation, using A01A-only source authorization/installation; original A154/A168 selects the preserved parent once. This extends the original-child-only result without approving arbitrary provenance classification, nesting, reentry, RAM or production layout. Source context is naturally reconstructed from the advanced parent slot and ROM registration; no B385-retained request token or independent return hook is needed in that fixture. Next, use the actual direct-jump/call five-store windows and identify reachable observers as specified by the new checkpoint. Historical unresolved statements above are scoped to their dates; current WORKFLOW removes mandatory external review as a promotion gate.
