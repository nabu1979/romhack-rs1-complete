# SFC scoped ROM-side F5 spawn -> dedicated AI — 2026-09-16

Reviewed: 2026-09-27

## Source identity
- report: `SFC_scoped_spawn_2026-09-16.md`
- report size: 5,736 bytes
- report SHA-256: `b5f661719102ff180051aa60fac4837acc29307db4ebcb55717233dd6b1dc343`
- checkpoint ZIP size: 1,849,576 bytes
- checkpoint SHA-256: `157d519a7c7357c2ccfc71cfe97dbc7606551323332d6c51f5fd5dc319d2211d`
- ZIP entries: 85
- expanded total: 2,213,760 bytes
- ZIP CRC: pass

## Main conclusion
The previous one-time Lua enemy-ID override was removed. For the reviewed added-battle context, the formation-generation entry reads enemy ID F5 from expansion ROM and passes it into the original one-enemy creation path. The actor is already F5 when original initialization reaches the later definition-loader hook.

Integrated path:
`synthetic added-event entry -> ROM-side F5 spawn -> original actor init -> expansion-ROM action definition -> dedicated AI -> Whirlpool 81:07`

The event resolver entry remains artificial.

## Validation
- six fallback cases,
- A/X/Y/DP/DB/P/SP, 16-byte context, common RNG and `7F:8000..9FFF` formation area match the previous ROM,
- all 16 bytes `22:8100..810F` observed from ROM,
- no Lua enemy-ID write in the integrated run,
- HP40000/stat80/action/mana/learned state reaches the dedicated selector,
- selected action `81:07`,
- private RNG `23:0C -> 52:0F`,
- original enemy-data region unchanged.

## Important later correction
This checkpoint's spawn result remains valid, but its inherited definition-loader hook position was later found to overlap the original allocation-failure branch target.

That hook-placement defect is repaired by `research/confirmed/SFC_BASE_STATS_2026-09-16.md`.

Therefore this checkpoint is retained as the first ROM-side F5-generation proof, not as the current continuation build.

## Limits
- artificial event entry,
- stats other than the already written intelligence-equivalent value still reflected original F5 zeros,
- armor/resistance/name/graphics were not yet converted,
- full battle/end-to-field integration was not yet shown.
