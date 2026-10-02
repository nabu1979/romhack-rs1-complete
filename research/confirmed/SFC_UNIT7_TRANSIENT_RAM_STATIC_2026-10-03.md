# SFC Unit 7 transient RAM static allocation — 2026-10-03

Status: **PASS for the bounded static candidate decision. Runtime/global-proof limits remain.**

This document narrows the old PoC high-WRAM footprint to the transient storage still required by the confirmed Unit 6 contract. It does not claim Unit 7 PASS or universal whole-game free-RAM proof.

Machine-readable review:

- `research/evidence/UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.json`

## 1. Selected transient candidate

Preferred production candidate for the reviewed required paths:

`7F:FF00..FF11` — 18 bytes

Split:

- `7F:FF00..FF0F` — added-battle request/active context and Sheraha selector-private state
- `7F:FF10..FF11` — overlay scope / lifetime state

The former `7F:FF20..FF41` parent-backup payload and valid mark are **not retained in the current candidate**.

## 2. Why the old backup is no longer required

The 9/23 field-battle PoC used `FF20..FF40` plus `FF41` to back up parent state.

Later Unit 6 evidence changed the minimum contract:

- original opcode1B creates the child execution context;
- the original parent slot survives naturally;
- original `A154/A168` unwind reselects that parent exactly once;
- the required overlay->overlay child call works through A01A source authorization without a B385 pending token;
- required direct jumps replace logical identity at the same depth;
- reviewed Sheryl/Magic Island paths do not require arbitrary-depth overlay backup.

Therefore the old33-byte payload plus valid mark was a PoC mechanism, not a required production responsibility.

The final candidate should not reserve obsolete RAM merely because an earlier proof used it.

## 3. Original Rev.1 direct-control-flow audit

Input ROM:

- bytes: `1,048,576`
- SHA-256: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

The bounded audit starts from the original vectors:

- reset: `00:811B`
- NMI: `00:8488`
- IRQ: `00:898F`

It follows direct branches, calls and jumps while tracking M/X-width variants, and explores PLP ambiguity.

Observed inventory:

- decoded CPU-state/instruction states:18,506
- unique instruction starts:12,691
- instruction starts with multiple possible lengths:69

This is intentionally a **direct-control-flow** audit. Indirect-dispatch targets are not claimed exhaustively enumerated.

### Bank7F long accesses

Among the decoded direct-control-flow instruction starts:

- reachable long-address operands in bank7F with base `>= $F000`: **0**

### Apparent absolute `$FF00` access

One decoded absolute access uses low address `$FF00`:

`01:EF40  BD 00 FF  LDA $FF00,X`

But the same routine immediately establishes:

`01:EF27..EF2B = PHB; LDA #$7E; PHA; PLB`

Therefore that instruction addresses bank7E, not bank7F.

It is not a collision with `7F:FF00..FF11`.

## 4. Original block moves involving bank7F

The reviewed reachable block moves to/within bank7F remain below the candidate range except reset initialization.

Important destination bounds:

| CPU | Original destination | Candidate effect |
| --- | --- | --- |
| `00:81AD` | `7F:0002..FFFF` | intended reset zero propagation |
| `00:8206` | `7F:0708..0927` | none |
| `00:8214` | `7F:0928..0B47` | none |
| `00:8CAB` | `7F:0209..0587` | none |
| `00:9AA2` | `7F:0012..01CF` | none |
| `00:9F86` | `7F:0B4A..2B47` | none |
| `00:C73D` | bounded by callers to at most `7F:2B47` | none |
| `01:D1C0/D1DC` | `7F:AC00..DDFF` | none |
| `01:D213/D22D` | `7F:DE00..DFFF` | none |
| `01:D26E/D28A` | `7F:A000..A7FF` | none |
| `03:8BE2` | `7F:2B50..2B78` | none |

The reset move is desirable: the original reset/init path starts the transient candidate at zero.

No other reviewed block-move destination reaches `FF00..FF11`.

## 5. Existing dynamic evidence that complements the static audit

This static result does not stand alone.

Existing confirmed evidence already establishes, within its stated scopes:

- no access to `7F:F000..FFFF` in the reviewed251-frame field/contact/start window;
- original reset clears the candidate area;
- normal save does not serialize bank7F;
- added-battle request/active context clear paths were exercised;
- Unit 6 load tests clear `FF00..FF11` before load validity/checksum completion in the PoC;
- NMI matrices around real overlay call/jump helper write windows show no NMI access to `7F:FF00..FF41`;
- the completed interrupt-branch supplement shows no observed protected-range NMI access or event/lifecycle reentry.

Relevant records:

- `checkpoints/SFC_context_memory_checkpoint_2026-09-15.md`
- `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md`
- `research/confirmed/SFC_BATTLE_ORIGIN_HANDOFF_2026-09-15.md`
- `research/confirmed/SFC_WSC_AI_SELECTOR_2026-09-15.md`
- `research/confirmed/SFC_UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.md`
- `research/confirmed/SFC_UNIT6_NMI_EXPOSURE_2026-10-02.md`
- `research/confirmed/SFC_UNIT6_INTERRUPT_BRANCHES_2026-10-02.md`

## 6. Lifetime responsibilities

### `FF00..FF0F`

This remains battle-transient.

Required behavior from existing evidence:

- exact added-event origin may arm a request;
- matching battle startup consumes it once and promotes active context;
- mismatches fail closed;
- active context survives the startup return where required;
- alternate start / load / battle cleanup clear the context;
- normal save does not persist it.

Selector-private bytes `FF08..FF0F` remain transient. The final production RNG/seed policy is a separate implementation decision and is not approved by this RAM allocation result.

### `FF10..FF11`

This remains overlay-transient.

Required behavior:

- approved entry creates a fresh scope;
- ordinary child/native excursions retain scope where required;
- ordinary root completion clears it;
- whole-conversation abort clears it;
- load invalidates it before load success/failure is known;
- reset clears it naturally.

No final `FF41` backup-valid byte is required after removal of the legacy backup mechanism.

## 7. Evidence boundary

The current evidence supports:

> `7F:FF00..FF11` is the preferred final transient candidate for the reviewed official-addition paths.

It does **not** claim:

- every possible indirect native dispatch in the full game was statically enumerated;
- arbitrary unreviewed engine paths can never access this range;
- the Sheraha selector's production seed policy is settled;
- Unit 7 is complete without persistent SAVE/LOAD and consumer validation.

The allocation should therefore be treated as selected for bounded final validation rather than universally proven free memory.

## 8. Unit 7 consequence

The RAM/flag table is now reduced to two storage classes:

| Class | Selected candidate | Persistence |
| --- | --- | --- |
| official progression | event flag B8 / WRAM `$10F9` high nibble | native SAVE/LOAD |
| transient execution metadata | `7F:FF00..FF11` | never saved; explicit lifecycle invalidation |

No `FF20..FF41` final reservation is currently justified.

**Transient allocation status: `7F:FF00..FF11` selected for bounded final runtime validation.**
