# SFC Rev.1 vs WSC Sheraha action selection — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- file: `SFC_WSC_Sheraha_action_comparison_2026-09-15.md`
- size: `12,695 bytes`
- SHA-256: `440059520f45a8a0c40ac880d52483e78e8595f9e3ac38513927c32e0a2ebb83`

Checkpoint ZIP:

- file: `SFC_WSC_Sheraha_action_comparison_checkpoint_2026-09-15.zip`
- size: `502,800 bytes`
- SHA-256: `a5f3ebbc33e35b940c2d6dfb79d5d3f14c30879698a171a9ef70f26b6f4c458b`
- entries: `43`
- expanded total: `1,613,608 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 42/42 payload entries match
- ZIP report equals the separately retained report byte-for-byte

ROM identities:

- SFC Rev.1 SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- WSC SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

No production patch or finished ROM was created.

## Main conclusion

The existing variable-length SFC storage format and the previously confirmed five-pair storage translation remain usable.

However:

> **The unmodified SFC Rev.1 enemy AI does not reproduce the WSC Sheraha normal action-selection behavior.**

The mismatch is not just the F5 enemy-specific magic-use value.

It also includes:

- school-start random range,
- per-spell adoption threshold,
- comparison boundary,
- PRNG output range/update cycle,
- candidate-rescan behavior after an unaffordable or rejected spell.

Therefore:

- "the data fit the SFC variable-length format" remains true,
- "putting the translated data into that format lets the original SFC AI reproduce WSC behavior unchanged" is false,
- this is not a reason to globally convert all enemies to a fixed-length format.

## Common structure

For the reviewed SFC path:

- battle VM `1D:843D–8450` copies enemy `+22..+65` into RAM `1324..1367`,
- enemy ID is obtained separately through `1D:C99A` into `130C`,
- action selection is `1D:8451–864B`,
- target selection begins at `1D:864C`.

Relevant copied data:

| enemy offset | SFC RAM | role |
|---|---|---|
| +22 | 1324 | intelligence-corresponding stat |
| +26..+2F | 1328..1331 | current mana for 10 schools |
| +3A..+43 | 133C..1345 | learned-bit masks |
| +53..+62 | 1355..1364 | equipment-action slots |
| +65 | 1367 | valid equipment-action count |
| — | 1373,1374 | selected action / sub-index |

After the already confirmed storage translation:

- current mana: `00 28 00 28 00 28 00 28 00 28`
- learned bits: `00 B1 00 55 00 41 00 00 00 48`

The initial spell-ID relation remains shared:

`spell ID = school*8 + bit index`

The 12 WSC-identified spell IDs have matching SFC spell IDs and mana costs.

Shared high-level flow:

1. search from a random start for a school with positive mana,
2. decide whether to try magic using enemy-specific value + common rank correction,
3. search candidates from high learned bits,
4. if no spell is selected, fall back to equipment action,
5. do not choose a different spell school after that failure.

With WSC-equivalent action slot `64 09` as the only equipment action, SFC also reaches `64:00` on the reviewed fallback path.

## Material behavioral differences

Let `r` be the compared rank/correction index and `I` the intelligence-corresponding stat.

| behavior | WSC | SFC Rev.1 |
|---|---|---|
| school start draw | 0..8 | 0..9 |
| original F5 magic-use value | 128 | 0 |
| common magic-use add | `8r` | `8r` |
| per-spell threshold | `min(255,2I+64+8r)` | `min(255,2I+128+4r)` |
| spell acceptance | random `< p` | random `<= p` |
| RNG at bound255 | 0..254 | 0..255 |
| RNG y cycle | 0..15 | 0..14 |
| after first candidate rejection/insufficient mana | continue using retained learned mask | pointer remains on spell-data first byte and is reused for later bit tests |

The SFC magic-use sum is not saturated at255 in the same way as WSC, but under the tested 0..255 random comparison that distinction did not change the observed gate result.

## Initial-state consequence

For the Shelah-like state with:

- mana40,
- intelligence80,

the SFC per-spell threshold reaches255 throughout the tested rank range.

Therefore, after passing the SFC magic gate, the first affordable high-bit learned spell is accepted immediately.

Examples:

- water -> Whirlpool,
- wind -> Blizzard,
- dark -> Dark Web,
- illusion -> Thunder Illusion.

In the WSC observed rank0 path, `p=224`, so a high-priority spell may be rejected and lower learned spells can be reached.

Changing only F5's enemy-specific magic-use value from0 to128 is therefore insufficient.

## SFC candidate-rescan pointer behavior

The most important structural mismatch is the SFC rescan pointer.

Observed sequence:

- `84D3`: RAM1396 points to the selected school's learned-bit byte,
- `84DE`: learned bits are shifted/tested,
- `8513`: RAM1396 is replaced with the candidate spell-definition pointer,
- on insufficient mana `852A -> 84EA`,
- on random rejection `8537 -> 84EA`,
- no instruction restores1396 to the learned-mask pointer before the next `84DE`.

Water test:

- learned mask at `133D = B1`,
- current water mana =3,
- Whirlpool is found first but costs9,
- RAM1396 becomes spell0F definition `1D:E234`,
- first spell-definition byte is `89`,
- next scan tests bits of89 instead ofB1,
- the reviewed local test selects spell ID `0B`, which is not set in the original B1 learned mask.

The learned RAM byte itself remains B1; the behavior is not caused by overwriting the learned mask.

Other observed examples:

- wind mana1 -> equipment fallback,
- dark mana2 -> non-learned spell ID29 selected.

These observations stop at action decision. They do not prove that every such non-learned selected ID later executes successfully as a spell.

## SFC local validation

The test starts from a saved SFC battle state at VM `8451`.

Artificial setup:

- Shelah-like copied mana/masks/stat values,
- copied enemy ID set toF5,
- equipment action set to one WSC-equivalent `64 09` slot,
- only cases that need it override the F5 gate ROM read `0 -> 128`,
- ROM file remains unchanged.

Validation:

- total cases: `31`,
- controlled RNG-return cases: `26`,
- original RNG-return cases: `5`,
- mismatches: `0`.

Checked per case:

- selected action,
- PRNG state before target selection,
- every RNG call,
- computed `p`,
- effective gate override,
- learned-mask/spell-data pointer fallback behavior,
- ROM identities and table anchors.

The five original-RNG cases directly cover SFC-specific PRNG behavior including:

- school9 as a direct start result,
- y transition `14 -> 0`.

The 26 controlled-output cases still execute and verify the internal RNG state update; only the returned branch-driving value is controlled.

## Failure-history handling

Excluded from success evidence:

- initial attempt with an input-disabled runner,
- savestate created from an invalid read-callback context,
- initial model that treated the skill-selection table as a whole word instead of the actual low-byte test,
- replay wrapper version that discarded read-callback return values and therefore failed to apply ROM-read overrides,
- `replay_invalid_*` logs.

Final evidence uses the corrected `replay.tsv`, `pointer_trace.tsv`, model and checker.

## What this establishes for implementation planning

Confirmed:

- SFC variable-length storage capacity remains usable,
- the five-pair WSC->SFC storage translation remains valid,
- the initial learned-bit/spell-ID mapping and the 12 relevant mana costs match,
- unmodified SFC AI is not behaviorally equivalent to WSC Sheraha.

A narrow Sheraha-specific action-selection path is a reasonable **technical proposal** because changing global SFC AI/PRNG behavior would affect all enemies.

That is not yet an approved architecture or implemented feature.

Still unresolved:

- SFC rank/correction-index source and target battle value,
- target-selection equivalence,
- actual spell execution/effect equivalence,
- F5 structural/special-route collision safety,
- exact call/hook point for a Sheraha-specific selector,
- exact return contract,
- final SFC data placement.

No additional full-random enumeration is required merely to establish that the original SFC AI differs.

## Unit 2C status

This materially advances Unit2C.

The storage side is viable, but the AI side requires a Shelah-specific behavioral treatment or another equally bounded method.

Unit2C remains **in progress**, because F5 collision safety and the SFC-side selector/hook/return design are not yet closed.


## Later 2026-09-15 F5 dispatch-audit update

A later reviewed checkpoint narrows the F5/hook question.

Confirmed there:

- enemy F5 appears in none of the reviewed normal/fixed formation-table cells,
- this is not a global-unused proof because a direct enemy-ID path exists,
- original F5 data should therefore remain preserved unless added-battle provenance explicitly selects Sheraha data,
- a dedicated selector can locally reconnect to original metadata-generation at `1D:853A` for spells or `1D:8633` for Drain/basic equipment action, then reach common target-selection entry `1D:864C`,
- three local reconnect cases pass.

See:

`research/confirmed/SFC_F5_DISPATCH_AUDIT_2026-09-15.md`

This strengthens a context-gated Sheraha-specific selector as a design direction, but still does not approve a production hook or final F5 replacement.
