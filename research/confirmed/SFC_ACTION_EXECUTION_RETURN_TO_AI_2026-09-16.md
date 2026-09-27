# SFC dedicated selector -> original action execution -> next AI entry — 2026-09-16

Reviewed: 2026-09-27

## Source identity

Report:
- file: `SFC_action_execution_2026-09-16.md`
- size: `6,463 bytes`
- SHA-256: `36d5f9ecfb71713dbfb034ba5fd12b5dd5ed7db69cee92b048dbc97b5b4f21e6`

Checkpoint ZIP:
- file: `SFC_action_execution_checkpoint_2026-09-16.zip`
- size: `1,060,273 bytes`
- SHA-256: `0e8b26ba95d341cda190308e5b11a43cfbef94be934107bfb4e70ab0bd429759`
- entries: `41`
- expanded total: `1,860,389 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 40/40 listed payload hashes match
- ZIP report equals the separately supplied report byte-for-byte

Base SFC Rev.1 SHA-256:
`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

The probe ROM is the same selector ROM as the preceding checkpoint; no selector/effect code change was introduced for this unit.

## Main conclusion

For three artificially prepared battle states, the dedicated WSC-style selector can choose an action, hand that action to original SFC battle processing, apply HP/mana effects, and return to the next action-selection entry at `1D:8451`.

The three exercised actions are:

- Healing Water `81:00`,
- Drain `64:00`,
- Water Gun `81:04`.

This closes a local execution-connection question.

It does **not** establish full WSC effect equivalence or natural Sheraha-battle integration.

## Observed outcomes

| action | player HP | enemy HP | water mana | next AI |
|---|---:|---:|---:|---|
| Healing Water `81:00` | 10000 -> 10000 | 20000 -> 29245 | 40 -> 39 | frame449 |
| Drain `64:00` | 10000 -> 9599 | 20000 -> 20401 | 40 -> 40 | frame510 |
| Water Gun `81:04` | 10000 -> 9001 | 20000 -> 20000 | 40 -> 37 | frame449 |

Observed local effects:

- Healing Water heals the enemy actor itself.
- Drain removes401 HP from the player and restores401 HP to the enemy.
- Water Gun removes999 HP from the player.
- Healing Water consumes1 water mana.
- Water Gun consumes3 water mana.
- Drain consumes no spell mana.

These are measured SFC values under this artificial fixture.

They are **not** evidence that the corresponding WSC effect magnitudes are identical.

## Artificial fixture

Each case restores the same ordinary-battle AI-entry state, then prepares:

- action-work enemy ID F5,
- enemy actor ID F5,
- valid added-battle context,
- stat80,
- correction/rank0,
- WSC Sheraha mana and learned masks,
- one equipment action `64:09`,
- player HP/max =10000/10000,
- enemy HP/max =20000/40000.

Private selector entry seeds:

- Healing Water: decimal x=66, y=0,
- Drain: x=0, y=6,
- Water Gun: x=9, y=0.

After this setup, Lua does not overwrite:

- selected action,
- HP,
- mana,
- RNG result.

Normal A-button input advances original battle processing.

Thus the selected action is produced by the dedicated selector from the prepared seed; it is not directly forced after selection.

## Connection points observed

- action selected / before target processing: VM `1D:864C`,
- Healing Water enemy-HP update: VM `1D:9EAC`, RAM `7F:700E/700F`,
- Drain/Water Gun player-HP subtraction: VM `1D:C6EE`, RAM `7F:600E/600F`,
- Drain enemy-HP restoration: VM `1D:8F91`, RAM `7F:700E/700F`,
- spell-mana consumption: VM `1D:D85C`, RAM `7F:7027`,
- next action-selection entry: VM `1D:8451`.

The HP/mana writes were observed through original native writers at `00:E0E4/E0F3`.

Because 16-bit HP is written low/high byte separately, transient mixed values in write callbacks are not treated as final HP. Final values come from the saved post-action state.

## State carried into the next AI entry

For all three cases:

- active added-battle identity remains present,
- private selector state remains present,
- the next-AI current-mana work array matches the enemy actor's current-mana array,
- the next-AI learned-mask array matches the enemy actor's learned masks,
- actor ID remains F5.

Snapshot comparison:

- Healing Water water mana: 40 ->39 in actor and next-AI work,
- Drain water mana:40 ->40,
- Water Gun water mana:40 ->37.

The test stops on arrival at the second `1D:8451` entry.

It does not execute the next selector choice.

## Validation result

`validation.json` reports:

- status: `PASS: selection through original effect processing to next AI entry`,
- cases:3,
- selector ROM changed since prior selector checkpoint:false,
- artificial battle inputs:true,
- natural battle start included:false,
- all spells verified:false,
- WSC effect equivalence verified:false.

The verifier also checks:

- selected actions,
- expected mana-cost change,
- context preservation,
- next-AI actor/work mana equality,
- learned-mask equality,
- actor/work enemy ID F5,
- enemy max HP40000,
- player max HP10000.

## Observer correction history

The first exploratory Healing Water run is not success evidence.

Issues corrected:

1. the restored initial AI-entry callback was not counted as the first entry, so the observer ran one action too far;
2. timeout handling attempted to create a savestate from a frame callback, which the emulator API rejected;
3. WRAM write callback addresses required conversion before reading the pre-write value.

Corrected runs:

- count the restored state as AI entry1,
- save timeout state only from a CPU execution callback,
- normalize callback addresses to WRAM offsets.

The corrected three runs reach the next AI entry before the budget and exit cleanly.

Historical artifacts such as `observe_initial.lua` / `healing_initial.tsv` are retained as failure/exploration history, not completion evidence.

## Scope limits

Still not established:

- execution of all12 spells,
- all-target / status-effect behavior,
- WSC target-selection equivalence,
- WSC effect-magnitude equivalence,
- natural Sheryl -> Sheraha battle startup,
- actual added enemy data/loadout/formation,
- repeated selector choices in a natural multi-turn battle,
- victory/loss/post-battle integration,
- final RAM allocation,
- final dedicated-PRNG policy.

## Unit 2C status

This materially advances Unit2C.

Locally confirmed now:

> dedicated selector output -> original SFC target/effect processing -> HP/mana update -> next AI input.

Unit2C remains **in progress** because the test uses an artificial battle state and does not yet provide full natural-battle integration or WSC effect equivalence.


## Later 2026-09-16 expansion-ROM definition-loader update

A later reviewed checkpoint replaces the artificial per-run HP/stat/action/mana/mask injection with a scoped definition loaded from expansion ROM during actor initialization.

Confirmed there:

- 15 bytes at `22:8100..810E` initialize HP40000, stat80, Drain64:09, five spell pairs, mana and learned masks,
- the definition reader runs once at actor initialization,
- seven non-target cases preserve the previous256-byte actor work area and return registers/context,
- a single synthetic event->startup->definition read->AI-selection run reaches frame270 and selects Whirlpool81:07.

The actor enemy ID is still changed6D->F5 once in RAM by the fixture, so production formation/enemy generation is not yet connected.

See:

`research/confirmed/SFC_DEFINITION_LOADER_2026-09-16.md`
