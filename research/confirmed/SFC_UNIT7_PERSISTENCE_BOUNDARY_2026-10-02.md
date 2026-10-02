# Unit 7 persistence boundary and state model — 2026-10-02

Status: **confirmed persistence boundary / partial Unit 7 progress.**

This document separates the official event state that must survive save/load from transient execution metadata. It does **not** allocate final SFC event-flag numbers or final high-WRAM addresses. Those require a Rev.1 collision/initialization audit and bounded runtime save/reload validation.

## 1. SFC native persistence envelope

The current validated save-viewer analysis of the original Rev.1 SAVE/LOAD routines establishes:

- one SRAM slot is `0x0A00` bytes;
- slot `+0x800..+0x9FB` stores WRAM `$1000..$11FB`;
- WRAM `$109D..$10FC` contains 192 4-bit event flags;
- one byte stores two event flags: even flag index in the high nibble, odd flag index in the low nibble;
- these bytes are already inside the original checksum-covered save slot.

Therefore a new persistent state represented by a safely unused original event-flag nibble can use the original SAVE/LOAD format without extending SRAM or adding a persistence hook.

This conclusion is about the storage mechanism only. It does not prove that any specific event-flag index is unused.

Source basis:

- `tools/rs1-save-viewer/REPOSITORY_STATUS.md`
- `tools/rs1-save-viewer/research/format.md`
- original SAVE/LOAD ranges documented there and in `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md`

## 2. Persistent official semantics required by the reviewed WSC graph

### A. Sheryl/Sheraha completion

A distinct persistent state is required.

WSC uses C2 as the acquisition/revisit state:

- initial route: C2=0;
- reward event0404 grants Diamond and sets C2=1;
- later Sheryl entry checks the seven-stone condition first and then branches on C2;
- C2 nonzero reaches the revisit response and does not offer the battle/reward path again.

C3 is **not** this persistent state. It is reset by the common conversation-start path and is used for conversation-end control.

The SFC port must therefore retain a Sheryl-completed state independently of transient conversation state.

Do not infer completion solely from current Diamond inventory. The reviewed official WSC graph has a separate C2 state in addition to the reward item.

Logical state:

- `SHERYL_DONE = 0`: initial/eligible branch;
- `SHERYL_DONE = 1`: reward already completed; revisit/rebattle suppression branch.

### B. Magic Island return phase

A state equivalent to the confirmed **C0=2 distinction** is required between the accepted-loss sequence and the return/recovery contact.

Reviewed behavior:

- refusal sets C0=1 and does not remove the stones;
- accepted route removes the eight stones;
- only after the wake-up dialogue and later presentation does C0 become2;
- the mapF4 return/contact logic and events0409/040A specifically test for C0=2 before the nine-stone restoration path.

The reviewed required graph contains no downstream branch that distinguishes C0=1 from ordinary non-2 state. Accordingly, no separate persistent “refused” state is currently required by the SFC port.

For a conservative SFC representation, keep an explicit boolean rather than compressing it into completion state yet:

- `MAGIC_RETURN_READY = 0`: not in the confirmed C0=2 return phase;
- `MAGIC_RETURN_READY = 1`: equivalent to the required C0=2 return phase.

Treat this as persistent until runtime validation proves save cannot occur in a meaningful required state or that preserving it is unnecessary. WSC stores this as event state and the SFC integration should not silently lose the phase across save/reload.

### C. Magic Island completion / normal re-travel suppression

A separate durable completion state is required.

WSC event0072 sets AD bit3/value08 after returning to map15. The regular travel NPC placement and travel dialogue both use AD 0..7 versus8..15 to suppress the normal travel request after completion.

Logical state:

- `MAGIC_DONE = 0`: normal pre-completion travel semantics;
- `MAGIC_DONE = 1`: event0072 completed; normal re-travel is suppressed.

This must not be inferred solely from Emerald possession. The official graph uses a separate completion/travel state.

On successful event0072 completion, the SFC representation should transition atomically at the logical level to:

- `MAGIC_RETURN_READY = 0`
- `MAGIC_DONE = 1`

Exact instruction placement is later integration work.

## 3. State that should remain transient

The following reviewed values are not separate persistent official completion state for Unit 7:

- WSC C3 — conversation-end control; reset by common conversation start.
- 3D / 3F — local conversation/battle control and position/result staging.
- F0C0 / C000 and related fixed-battle post-event machinery — execution/post-event routing state.
- Unit 6 overlay provenance/scope and parent backup.
- added-battle request/active context and private selector state.

Transient SFC PoC state has been tested in high WRAM with explicit load/cleanup invalidation, but its exact final addresses remain unallocated.

## 4. Minimum persistent state model

The conservative minimum for the currently reviewed required official graph is therefore **three logical booleans**:

| Logical state | Meaning | Set | Cleared | Required reader |
| --- | --- | --- | --- | --- |
| `SHERYL_DONE` | Diamond reward / Sheryl completion established | reward-equivalent path | new game only | Sheryl initial/revisit branch |
| `MAGIC_RETURN_READY` | accepted Magic Island sequence reached C0=2-equivalent return phase | after wake-up/presentation point | event0072 completion; new game | mapF4 return/contact and 0409/040A-equivalent routing |
| `MAGIC_DONE` | event0072 completion; normal re-travel suppressed | event0072-equivalent completion | new game only | travel NPC placement/dialogue gate |

A later implementation may pack these into fewer nibbles if that is useful, but **packing is not a Unit 7 requirement** and must not obscure the official state transitions.

C0=1 refusal is deliberately not given a persistent SFC bit at this stage because no reviewed required-path consumer distinguishes it from other non-2 states. If later SFC integration uncovers a decision-changing required reader, this conclusion must be revised.

## 5. Why no final flag number is selected yet

SFC already persists 192 event-flag nibbles, so those are the preferred first allocation target.

However, this repository does not currently contain a completed Rev.1 occupancy/initialization proof for a specific unused flag index. The save viewer exposes known flag semantics, but absence from its UI is not proof that a flag is unused.

In particular, currently unnamed indices around existing Destiny Stone flags must not be claimed free merely because the viewer does not display a meaning.

Before final allocation, the Rev.1 ROM must be used to:

1. identify all original event-bytecode reads/writes of candidate flag indices;
2. identify relevant native-code references or indirect flag-reader use that could observe them;
3. confirm new-game/reset initialization value for the selected nibbles;
4. confirm native SAVE and LOAD round-trip the selected values unchanged;
5. confirm that modifying only the selected nibble(s) does not alter original control paths in negative controls.

Until then the persistent states above are logical names, not RAM addresses.

## 6. Transient versus persistent storage consequence

The existing high-WRAM `7F:FFxx` PoC family is appropriate only for transient metadata unless separately serialized. Original SAVE does not persist bank7F.

Therefore:

- persistent official event state must not be placed only in the current `7F:FFxx` transient candidate;
- transient overlay/battle metadata must not be moved into saved event flags merely to make allocation easier;
- the two classes should stay separate in the final layout.

This is the central Unit 7 separation required by the approved plan.

## 7. Runtime validation still required before Unit 7 PASS

No ROM/runtime execution was performed for this synthesis.

A bounded validation with the identified SFC Rev.1 ROM is still required before final placement:

### Persistent flags

For each selected SFC flag allocation:

- verify initial/new-game value;
- set the logical state through the candidate implementation or a bounded equivalent fixture;
- invoke original SAVE;
- clear/mutate live WRAM;
- invoke original LOAD;
- verify the exact logical value is restored;
- verify checksum/slot validity remains native;
- test the required consumer branch:
  - Sheryl initial vs revisit;
  - Magic return-ready vs non-ready;
  - Magic completed vs normal travel;
- include neighboring/original-state controls.

### Transient metadata

For the final chosen high-WRAM candidate:

- audit original Rev.1 references/collision risk for the full final range, not only the earlier16-byte subset;
- retain explicit invalidation on load and relevant lifecycle exits;
- verify persistent flags survive while transient state is cleared on load.

Only after those checks should final RAM/flag placement be promoted.

## 8. Unit 7 status

Completed in this step:

- native SFC persistence mechanism identified;
- persistent official semantics separated from transient metadata;
- three-state logical model reduced to three required booleans;
- C3 and other work state excluded from persistent allocation;
- exact reason final flag numbers cannot yet be selected recorded.

Still open:

- Rev.1 event-flag occupancy and initialization audit;
- exact persistent flag allocation;
- final transient high-WRAM range/collision audit;
- save/reload/new-game/revisit runtime checks;
- final RAM/flag placement.

**Unit 7 remains in progress.**
