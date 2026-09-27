# WSC-style Sheraha action selector running on SFC — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:
- `SFC_WSC_AI_selector_2026-09-15.md`
- size: `8,346 bytes`
- SHA-256: `7436e1fda33464b282d3eb42dc99aeb05f58934649cff4b34e7a2ad65c8766ea`

Checkpoint ZIP:
- `SFC_WSC_AI_selector_checkpoint_2026-09-15.zip`
- size: `1,152,064 bytes`
- SHA-256: `2f4eb3886ea81cf2c1e54916f0ef291ffadfe7462498349044a1cd6799e5b583`
- entries: `56`
- expanded total: `5,100,051 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 55/55 listed payload hashes match
- ZIP report equals separately supplied report byte-for-byte

ROM identities:
- SFC Rev.1: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- WSC: `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

No integrated Sheraha battle or final production PRNG policy was created.

## Main conclusion

The fixed-action branch from the preceding dispatch PoC was replaced by 65816 code implementing the previously reconstructed WSC normal Sheraha action-selection rules.

For the bounded selector inputs:

- SFC test code reproduces the model action,
- every RNG call's bound/result/state update matches,
- final private RNG state matches,
- the canonical 4096 states also match the earlier WSC original-CPU logs directly.

Thus the project has moved from "dispatch boundary with a fixed test action" to "the reconstructed WSC selector itself executes on SFC."

This is still a selector-level implementation, not full battle equivalence.

## Dispatch boundary retained

The selector runs only when all previous added-battle context checks and current enemy F5 match.

Non-target cases still return to original SFC action selection.

Original data that remains untouched in the probe:

- original F5 record,
- original encounter/formation tables,
- common SFC AI body,
- common SFC PRNG code.

The selector is added in expansion ROM.

## Implemented WSC selection rules

The SFC probe implements:

### Private WSC PRNG

`x=(3*x+y)&255`

`y=(y+1)&15`

`R(n)=x%n`

The local routine uses only n=9 or255.

### School selection

- start at `R(9)` -> 0..8,
- walk schools cyclically until finding positive current mana.

### Magic-use gate

For correction/rank input r:

`q=min(255,128+8*min(r,15))`

Try spells if:

`R(255) <= q`.

### Spell adoption

For the SFC actor-work stat at `1324`:

`p=min(255,2*stat+64+8*min(r,15))`

Scan the current learned-mask bit7 -> bit0.

For each learned candidate:

- if current mana < spell cost: skip without consuming the adoption RNG,
- otherwise accept if `R(255)<p`,
- on rejection continue scanning the same learned mask.

### Fallback

If no spell is chosen:

- consume the WSC equipment-slot draw `R(255)`,
- select Drain `64:00`.

The implementation is Sheraha-specific. It assumes the known F5 one-slot Drain fallback and is not a general replacement AI for arbitrary enemies.

## SFC input / continuation

Inputs used by the selector:

- stat: `1324`,
- current mana: `1328..1331`,
- learned masks: `133C..1345`,
- correction/rank input: `13B1`.

Selected spell:
- reconnects to original SFC spell preparation at `1D:853A`.

Drain:
- reconnects at `1D:8633`.

Comparison stops at target-selection entry:
- `1D:864C`.

Therefore target choice and actual action/effect execution are outside this checkpoint.

## Spell-cost table

The added ROM contains 80 spell-cost bytes extracted from the WSC spell definitions.

The supplied verifier checks all80 against the SFC spell-cost table.

Result:
- 80/80 equal.

This supports reusing the shared SFC spell IDs/cost semantics for the selector input set.

It does not prove full effect equivalence.

## Provisional private state

Candidate context:
`7F:FF00..FF0F`.

Previous lifecycle/context fields:
- FF00..FF07.

Selector-local private state:
- FF08 = private RNG x,
- FF09 = private RNG y,
- FF0A = current school,
- FF0B = learned-mask scan byte,
- FF0C = candidate bit index,
- FF0D = adoption threshold p,
- FF0E = magic-use threshold q,
- FF0F = temporary spell cost / RNG bound.

This is still a candidate layout.

Global free-RAM status for the entire range remains unproven.

## Provisional seed policy

On accepted added-battle startup only:

- copy SFC RNG `1210` into private x,
- copy low4 bits of SFC RNG `1211` into private y,
- do not advance the original SFC RNG,
- subsequent dedicated selection updates only FF08/FF09.

Observed integrated startup seed:

`23:0C`

At VM80E2, active battle context and that private seed remain present.

This seeding rule is a Work-side provisional choice.

It is **not an approved production policy**.

Because real WSC combat shares its global PRNG with other battle processing, a private selector stream initialized this way does not establish battle-wide RNG-sequence equivalence.

## 4138 local selector cases

Case set:

- 4096 canonical incoming PRNG states:
  - x=0..255,
  - y=0..15,
  - normal rank0/stat80/initial mana/masks.
- 42 additional cases:
  - the previously retained WSC condition cases,
  - stat values 0/40/95/96/255,
  - rank values 0/15/255.

All4138 cases match the reconstructed model for:

- selected action,
- each RNG call bound,
- each RNG returned value,
- each updated x/y state,
- RNG call count,
- final private RNG state.

All cases preserve the SFC common RNG at:

`37:05`

for the isolated selector test.

Adjacent monitored bytes around the candidate context are also preserved.

## Direct WSC CPU comparison

The canonical4096 cases are directly compared to the previously reviewed WSC original-CPU log:

`analysis/work/sheraha_action/seed_replay.tsv`

Results:
- WSC CPU cases:4096,
- direct action/final-RNG comparisons:4096,
- mismatches:0.

This is stronger than model-only agreement for those canonical conditions.

It still remains a conditional state enumeration, not observed battle-frequency measurement.

## HP-labelled cases are not new HP tests

The inherited WSC case list includes labels:

- `hp_1`,
- `hp_20000`,
- `hp_40000`.

In this SFC selector run, HP was not changed.

Those labels are duplicate selection-input cases retained from the source list.

Do not use this checkpoint as new evidence for HP boundary behavior.

HP40000 remains supported by the separate HP verification work.

## Original fallback preservation

The original-vs-probe comparison uses12 action-entry inputs.

Non-target fallback cases:10.

For all10:

- selected action matches original,
- metadata matches,
- common RNG state matches,
- SP matches,
- VM stack position matches,
- data bank matches,
- context matches,
- `1300..13FF` work RAM matches byte-for-byte.

Therefore the added selector remains gated away from the tested non-target conditions.

This is bounded preservation, not whole-game noninterference proof.

## Startup integration boundary

The combined selector ROM reruns the artificial added-event origin through original battle startup.

Observed:
- seed input before original startup: `23:0C`,
- private seed copied without advancing original RNG,
- VM80E2 reached after142 frames,
- active context + private seed remain valid.

However:

> startup -> selector execution is still not one continuous game-state run.

The selector replay uses the existing SFC action-AI entry fixture with explicitly prepared inputs.

Thus event/start integration and selector correctness are individually tested but not yet continuously joined through natural enemy loading/action timing.

## Validation result

`validation.json`:

- status: `PASS within local selector scope`,
- native selector cases:4138,
- direct original WSC seed comparisons:4096,
- every RNG draw checked:true,
- global SFC RNG unchanged in selector:true,
- original fallback cases:10,
- startup seed:`23:0C; copied without advancing global RNG`,
- all80 spell costs equal:true,
- full battle equivalence:false,
- normal entry/enemy loadout integration:false,
- production seed policy approved:false.

## Remaining work

This checkpoint closes the local question:

> can the reconstructed WSC normal Sheraha selector itself run correctly as SFC 65816 code behind the added-context/F5 dispatch?

Answer: yes, within the tested selector scope.

Still unresolved:

- connect actual added Sheraha enemy data and formation,
- natural Sheryl/Sheraha gameplay entry,
- continuously run battle startup -> enemy loading -> selector,
- feed changing mana/state from real battle over repeated turns,
- execute and verify target selection,
- execute and verify spells/Drain/effects,
- battle-wide PRNG policy,
- final RAM allocation,
- complete battle-state lifetime/exit coverage.

Unit2C remains **in progress**.


## Later 2026-09-16 action-execution update

A later reviewed checkpoint closes part of the selector-to-battle-processing gap.

Using the same selector ROM and artificial battle inputs, three selector-chosen actions were allowed to continue through original SFC processing to the next AI entry:

- Healing Water `81:00`,
- Drain `64:00`,
- Water Gun `81:04`.

Observed:

- Healing Water: enemy HP 20000 -> 29245, water mana40 ->39,
- Drain: player HP10000 ->9599, enemy HP20000 ->20401,
- Water Gun: player HP10000 ->9001, water mana40 ->37,
- all three return to the next `1D:8451`,
- updated mana and learned masks are present in the next AI work area.

See:

`research/confirmed/SFC_ACTION_EXECUTION_RETURN_TO_AI_2026-09-16.md`

This does not establish WSC effect magnitudes, natural battle startup, or full-battle equivalence.
