# WSC Sheraha normal-state action selection — 2026-09-14

Reviewed: 2026-09-27

## Source

Report:

- file: `WSC_Sheraha_action_analysis_2026-09-14.md`
- size: `14,709 bytes`
- SHA-256: `d21e54432e68a70e43b5e91d06f16751869ec9192286e88268b441593810a431`

Checkpoint:

- file: `WSC_Sheraha_action_checkpoint_2026-09-14.zip`
- size: `259,717 bytes`
- SHA-256: `038bb99211a202c0c58fc09c76e05d1b470141816057192359ce6bb9dc3b0fc7`
- entries: `54`
- expanded total: `1,166,718 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 53/53 payload entries match
- ZIP report bytes are identical to the separately supplied report file

WSC ROM:

- size: `4,194,304 bytes`
- SHA-256: `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

No SFC implementation or patch was created in this unit.

## Scope

This unit reconstructs the **tracked normal-state WSC Sheraha action-selection path**.

It explains the selected action from:

- F5 enemy data,
- current mana,
- learned bits,
- enemy-specific AI value,
- common rank-dependent tables,
- intelligence,
- PRNG internal state,
- equipment-action fallback.

It does not claim complete recovery of all status-condition branches, targeting/range semantics, spell effects, animation, or SFC equivalence.

## Main selection model

### 1. Select a school with remaining mana

At `39:DC82–DCA7`:

1. evaluate `R(9)`, producing a start index 0..8,
2. inspect current mana for that school,
3. if zero, advance to the next school and wrap after9,
4. stop at the first school with positive mana,
5. at this stage, learned bits are not checked.

Initial F5 mana:

- water 40,
- wind 40,
- dark 40,
- qi 40,
- illusion 40,
- all other schools 0.

The qi school has mana but no learned bits. If qi is selected, the path does not reselect another learned school; it eventually falls back to the equipment action.

If all school mana is zero, the path also falls back to equipment action.

### 2. Decide whether to try magic

At `39:DCB1–DCF6`:

`q = min(255, enemy_ai + common_ai_bonus[min(rank,15)])`

For F5:

- enemy-specific AI value = `0x80 = 128`,
- common bonus table = 0,8,...,120,
- with rank0: `q=128`.

If:

`R(255) <= q`

the selected school's learned spells are scanned.

Otherwise the path falls back to the equipment action.

Do not convert this local test into a simple "about 50% magic" claim. School selection, empty learned masks, per-spell rejection, mana constraints and correlated PRNG consumption all change the final distribution.

### 3. Scan learned spells from high bit to low bit

At `39:DCF7–DDA4`, learned bits are scanned:

`bit7 -> bit0`

For each learned candidate:

- if current mana is below spell cost, skip it without consuming the per-spell adoption RNG,
- otherwise accept if `R(255) < p`,
- if rejected, continue to the next learned bit,
- if no spell is accepted, fall back to equipment action,
- do not reselect another school.

The adoption threshold is:

`p = min(255, 2*intelligence + spell_bonus[min(rank,15)])`

For the reviewed state:

- intelligence = 80,
- rank0 bonus = 64,
- `p=224`,
- at rank>=4 with intelligence80, `p=255`.

Because `R(255)` produces 0..254, `p=255` guarantees acceptance of the first learned spell whose mana cost can be paid.

## Sheraha learned spell order

IDs are hexadecimal; mana costs are decimal.

| school | scan order | ID | WSC name | mana |
|---|---:|---|---|---:|
| water | 1 | 0F | うずしお | 9 |
| water | 2 | 0D | あぶらじごく | 5 |
| water | 3 | 0C | ウォーターガン | 3 |
| water | 4 | 08 | いやしの水 | 1 |
| wind | 1 | 1E | ふぶき | 10 |
| wind | 2 | 1C | ライトニング | 8 |
| wind | 3 | 1A | ウインドバリア | 4 |
| wind | 4 | 18 | アイスジャベリン | 1 |
| dark | 1 | 2E | ダークウェブ | 9 |
| dark | 2 | 28 | 影しばり | 2 |
| qi | — | — | learned mask empty | — |
| illusion | 1 | 4E | 雷幻術 | 8 |
| illusion | 2 | 4B | 幻霧術 | 5 |

These are candidate/scan semantics, not proof of equal or unconditional battle use.

## Equipment fallback = Drain

The F5 loadout contains six data pairs, but only the first pair is used as an action slot in this path.

Observed action area:

- first action: `64 09`,
- remaining seven action slots: `FFFF`,
- valid equipment-action count: 1.

Action `64` resolves to `ドレイン`.

The one-slot selection table guarantees that slot.

The value associated with `09` is **not** interpreted here as a 9% chance or 9-turn cycle.

For this action, the later test uses the low byte of a word whose value is `0100`; low byte zero bypasses the additional skill-selection RNG and the chosen action becomes:

`64:00`

## PRNG

Tracked PRNG state:

- RAM `0528=x`
- RAM `0529=y`

For nonzero limit `n`:

`x = (3*x + y) mod 256`

`y = (y + 1) mod 16`

`R(n) = x mod n`

The draws are stateful and correlated.

If a learned spell is skipped for insufficient mana, one RNG call is avoided, so later results can change even with the same earlier state.

## Mana consumption persists

A normal action execution of Healing Water was traced through `39:DB24–DB78`.

Observed:

- water mana: `40 -> 39`,
- next AI invocation still sees 39.

Therefore the action distribution is stateful over a long battle:

- expensive spells can become unavailable,
- different candidates can be reached,
- schools can eventually be skipped,
- fallback to Drain can become more common.

The unit does not claim that every depletion state was naturally reached in play.

## HP / turn dependence

In the tracked normal action-selection main path, no direct comparison of Sheraha's own current HP or elapsed turn count was found as a selector for the spell choice.

For the same selected PRNG state, explicit tests with:

- HP1,
- HP20000,
- HP40000

produced the same action and same resulting PRNG state.

The initial observed path also selected Healing Water while Sheraha was at HP40000.

Correct scope:

> the tracked normal main path does not support a simple "low HP makes Sheraha switch to healing" rule.

This is not a whole-ROM proof that no external or status-related path can depend on HP.

## Target selection

Target selection occurs after action selection in `39:DEAA–E126`.

Confirmed partial behavior:

- Healing Water and Wind Barrier follow same-side target logic; in the one-enemy fixture the target was self,
- many attack spells use target policy1,
- that policy compares the low 8 bits of `floor(currentHP/5)` among target candidates,
- actions with other policy values can use random choice among a candidate list,
- Drain's target-policy value is0.

Do not simplify policy1 to "always target the highest-HP target" without retaining the 8-bit truncation.

Full target/range/status exclusion semantics are not reconstructed in this unit.

## 4096-state conditional enumeration

Fixed conditions:

- rank0,
- intelligence80,
- initial mana/masks,
- normal state,
- all incoming PRNG states `x=0..255, y=0..15` enumerated once.

Original CPU and reconstructed model matched for:

- selected action,
- PRNG internal state immediately before target selection.

Cases:

- `4096 / 4096`
- mismatches: `0`

Conditional counts:

| action | count |
|---|---:|
| Drain | 2485 |
| うずしお | 456 |
| あぶらじごく | 17 |
| ウォーターガン | 5 |
| いやしの水 | 3 |
| ふぶき | 446 |
| ライトニング | 28 |
| ウインドバリア | 9 |
| アイスジャベリン | 0 |
| ダークウェブ | 412 |
| 影しばり | 23 |
| 雷幻術 | 200 |
| 幻霧術 | 12 |

These are **conditional counts over equally enumerated incoming PRNG states**.

They are not measured battle frequencies.

In this fixed condition, Ice Javelin has count0. A separate condition with water mana exhausted produced Ice Javelin for seed `5E,01`, so "learned but never used" is also incorrect.

## 27 representative / state-variant tests

The supplied model also generates 27 representative / altered-state cases including:

- representative actions,
- the naturally observed seed,
- rank changes,
- HP1 / 20000 / 40000,
- all-mana-zero,
- qi-only mana,
- low water-mana cases,
- water exhausted.

Original CPU vs model:

- cases: `27`
- action/RNG mismatches: `0`

## Validation result

`validation.json`:

- `normal_ai_observed = true`
- `native_seed_cases = 4096`
- `state_variant_cases = 27`
- `action_and_rng_mismatches = 0`
- `mana_consumption_40_to_39_observed = true`

The success criteria require explicit SUCCESS markers, expected row counts, selected action equality, PRNG-state equality and evidence-window hashes. Runner exit0 alone is not treated as sufficient proof.

## Failure history

The first observer used an unavailable RAM-save function.

It produced useful path output but did not meet the clean-success condition.

`observe.tsv` is retained as failure/reference history only.

The corrected observer stores RAM as byte sequences and produced the success evidence in:

`observe_corrected.tsv`

## Unit 2C implication

This closes the **WSC target behavior** side of the normal-action-selection question.

Confirmed WSC target specification:

- school search from current mana,
- magic-attempt threshold,
- per-school learned-bit scan order,
- mana-cost filtering,
- per-spell adoption threshold,
- Drain fallback,
- PRNG recurrence,
- persistent mana consumption,
- absence of direct own-HP / turn branching on the tracked normal path,
- partial target-selection rules.

Still unresolved for Unit2C:

- SFC-side reproduction/equivalence of this WSC action-selection model,
- full status-condition handling,
- all target/range/status-exclusion semantics,
- effect/animation equivalence,
- F5 collision safety,
- final SFC data placement.

Therefore Unit2C remains **in progress**.

## Historical-workflow note

The source report completed the WSC normal-action analysis only.

No SFC migration or implementation is authorized by this checkpoint.


## Later SFC comparison result — 2026-09-15

A later reviewed SFC/WSC comparison closes the previously unresolved "can SFC original AI reproduce this model unchanged?" question.

Answer:

**No.**

The five-pair storage translation remains valid, but unmodified SFC Rev.1 action selection differs materially in:

- school-start random range,
- original F5 magic-use value,
- per-spell threshold formula,
- comparison boundary,
- PRNG range/update cycle,
- post-rejection / insufficient-mana candidate rescan behavior.

Most importantly, the SFC rescan pointer can remain on a spell-definition byte instead of returning to the learned mask, allowing non-learned IDs into later candidate selection in local tests.

See:

`research/confirmed/SFC_WSC_SHERAHA_ACTION_COMPARISON_2026-09-15.md`

This does not invalidate the WSC target model above. It changes the SFC migration conclusion: the model cannot be reproduced merely by storing translated data and leaving the original SFC AI untouched.
