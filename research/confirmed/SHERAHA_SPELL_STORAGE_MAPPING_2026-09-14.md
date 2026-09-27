# Sheraha spell storage mapping — WSC -> SFC — 2026-09-14

Reviewed: 2026-09-27

## Source checkpoint

- file: `Sheraha_spell_storage_checkpoint_2026-09-14.zip`
- size: `535,450 bytes`
- SHA-256: `688680be79004007eaa0b5a9e34bdf603921f9a97f781028bd95783464039d8f`
- entries: `29`
- expanded total: `681,590 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 28/28 payload entries match

Source report:

- `deliverables/Sheraha_spell_storage_mapping_2026-09-14.md`
- size: `6,480 bytes`
- SHA-256: `41ff43fc8d61eaad790cb315c99c4ddd378daa5489c0c9ba2a41b1c94d60ba85`

No finished ROM or patch was generated.

## Scope

This unit answers one bounded question:

> Can the five WSC Shelah spell-storage pairs be transformed so the original SFC loader expands them into the same spell-power / learned-bit work values observed on WSC?

Answer:

**Yes, with one pair translation: `28 00 -> A8 00`.**

This does not establish action-selection equivalence.

## WSC F5 spell pairs

WSC enemy F5 record:

- file offset `0x1F2648`
- total record length in this extraction: 40 bytes

Final five pairs:

1. `A8 B1`
2. `A8 55`
3. `A8 41`
4. `28 00`
5. `A8 48`

Observed WSC enemy work-area result at actor base `0000:145F`:

power region `+26..+2F`:

`00 28 00 28 00 28 00 28 00 28`

learned-bit region `+3A..+43`:

`00 B1 00 55 00 41 00 00 00 48`

Thus the five pair values are not all directly storage-compatible with the SFC loader.

## Required translation

Directly feeding the WSC five pairs to the original SFC loop gives:

power:

`00 28 00 28 00 28 28 00 00 28`

learned:

`00 B1 00 55 00 41 00 00 00 48`

The fourth pair places power on the opposite side.

Changing only:

`28 00 -> A8 00`

produces:

power:

`00 28 00 28 00 28 00 28 00 28`

learned:

`00 B1 00 55 00 41 00 00 00 48`

which matches the observed WSC work-area values.

Therefore the current translation is:

| pair | WSC raw | SFC storage raw |
|---|---|---|
| fire/water | `A8 B1` | `A8 B1` |
| earth/wind | `A8 55` | `A8 55` |
| light/dark | `A8 41` | `A8 41` |
| evil/ki | `28 00` | `A8 00` |
| magic/illusion | `A8 48` | `A8 48` |

The relevant difference is the pair-selection bit in the first byte of the fourth pair.

Do not generalize this into a claim that the second byte uses a different coding system between versions. That broader claim is not established here.

## SFC probe method and limits

The SFC probe executes the unmodified original CPU instructions from:

- entry: `09:F19C`
- stop before: `09:F1CA`

Two cases were run.

The fixture:

- restores a known SFC savestate,
- sets CPU registers / DP / work RAM artificially,
- disables NMI/IRQ/DMA for isolation,
- overrides ten ROM read return values through the emulator callback,
- does not modify the ROM file.

Case1: original WSC pair bytes.

Case2: fourth pair translated to `A8 00`.

Each case:

- 75 exec callbacks,
- 10 overridden data reads.

Success marker:

`SUCCESS TWO_CASES`

This is a loader-loop storage test, not an integrated enemy-load or battle-AI test.

Not covered:

- native loader entry / enemy pointer resolver,
- copy from the work values to every later battle counterpart,
- interrupt-integrated behavior,
- SFC AI interpretation,
- spell effects,
- actual battle selection.

## WSC observation method and limits

WSC observation reused an existing artificial Sheryl/F7 positioning fixture.

At restore:

- state `02`
- map `0002`
- mode `04`

The run applies the documented fixture writes needed to reach the target battle.

Observed:

- frame187: battle start
- frames274–275: F5 record reads
- 25 read callbacks
- frame306: F5-loaded state save / success

Success marker:

`SUCCESS F5_READS=25`

This is not a proof that the same setup was reached using only natural game progression.

An earlier attempt failed because savestate creation was requested from endFrame. The corrected version defers save work to a CPU exec callback. The earlier partial log is retained only as failure history.

## Learned-bit candidates

From the observed learned-bit bytes, 12 spell IDs are present.

| school index | bit | spell ID | WSC name | SFC existing name relation |
|---:|---:|---:|---|---|
| 1 | 0 | 08 | いやしの水 | same raw name bytes |
| 1 | 4 | 0C | ウォーターガン | SFC name uses ウオーターガン |
| 1 | 5 | 0D | あぶらじごく | same |
| 1 | 7 | 0F | うずしお | same |
| 3 | 0 | 18 | アイスジャベリン | same |
| 3 | 2 | 1A | ウインドバリア | same |
| 3 | 4 | 1C | ライトニング | same |
| 3 | 6 | 1E | ふぶき | same |
| 5 | 0 | 28 | 影しばり | same |
| 5 | 6 | 2E | ダークウェブ | same |
| 9 | 3 | 4B | 幻霧術 | same |
| 9 | 6 | 4E | 雷幻術 | same |

These are **learned-bit-derived candidates**.

They are not evidence that:

- all 12 were observed being selected in battle,
- all are selectable in every state,
- selection probabilities match WSC,
- turn/HP conditions match WSC,
- spell effects are identical.

Drain is outside this five-pair storage block and is not included in the 12.

## Checker result

The supplied checker verifies:

- both ROM identities,
- relevant instruction anchors in both ROMs,
- WSC F5 record bytes,
- WSC observed power / learned arrays,
- SFC case1 mismatch in power placement,
- SFC case2 exact match to WSC power + learned arrays,
- exactly 12 learned-bit-derived spell candidates,
- decoded name-table connections.

Evidence JSON scope explicitly states:

`WSC learned spell storage and SFC loader loop mapping, not SFC action selection equivalence`.

## Unit 2C implication

This advances Unit2C.

Confirmed now:

- five WSC spell-storage pairs fit the SFC five-pair capacity,
- one pair requires a bounded data translation,
- after translation the original SFC loader produces the same observed power/learned arrays,
- 12 learned-bit-derived spell candidates can be enumerated by ID/name.

Still unresolved before Unit2C completion:

- how SFC battle logic consumes `actor+3A..43`,
- whether the same 12 candidates are actually generated/selectable,
- action-selection conditions/probabilities,
- Drain representation,
- F5 collision safety,
- integrated battle behavior.

Therefore Unit2C remains **in progress**.

## Historical next-step text

The old Work response proposed next tracing one SFC consumer of the learned-bit region.

That is historical workflow text, not a current user request, and is not automatically executed by this review.


## Later WSC action-selection closure

A later reviewed checkpoint reconstructs how the WSC normal-state AI consumes the learned bits and mana state.

Confirmed there:

- school search from current mana,
- magic-attempt threshold from enemy AI + rank table,
- learned-bit scan high-to-low within the selected school,
- mana-cost filtering,
- per-spell adoption threshold from intelligence + rank table,
- Drain fallback,
- PRNG recurrence,
- persistent mana consumption,
- 4096 PRNG-state and 27 state-variant CPU/model equality.

This closes the WSC-side consumer semantics for the stored learned bits.

It does **not** establish SFC-side equivalence.

See:

`research/confirmed/WSC_SHERAHA_ACTION_SELECTION_2026-09-14.md`
