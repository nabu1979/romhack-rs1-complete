# Song30 representability checkpoint — 2026-09-27

Status: **bounded research results verified; Unit 5 incomplete**.

> **Resume guidance superseded (2026-09-27):** Keep this checkpoint as the verified structural predecessor. For current Unit 5 work, use `checkpoints/SONG30_SFC_UPCONVERSION_BASELINE_2026-09-27.md` and the approved design `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md`. Do not resume by mechanically mapping WSC waveform numbers to SFC instruments.


This is a reproducible research checkpoint, not a replacement integrated ROM or a playable music release. The existing 2026-09-23 field/battle integration remains the integrated reference.

## Inputs and environment

- Starting main: `09b30a345bf3e89f530412138d647a85f3f8b5c7`.
- Python: `3.12.14`.
- Unicorn: `2.1.4`, x86 16-bit, isolated original-parser execution.
- SFC ROM: 1,048,576 bytes; SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`.
- WSC ROM: 4,194,304 bytes; SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`.
- No savestate, Mesen binary or old ChatExport is needed for these probes.

## Saved files

| File | Bytes | SHA-256 |
|---|---:|---|
| `tools/song30_representability.py` | 22077 | `aa9916c92b23a992abd173fbe13f17f728ae37b318493c6833fb9b6cf6066a19` |
| `tools/check_song30_representability.py` | 2119 | `fb1aaea55be79d917c09b61c6f953e80c823adfa1ad359dc33a659f9cd94415a` |
| `research/evidence/SONG30_REPRESENTABILITY_2026-09-27.json` | 11836 | `5c0bf5aa3bb7773e4946508903ee33b14db55179410ca0145e82adc489f95f28` |
| `research/evidence/SONG30_NEGATIVE_CHECKS_2026-09-27.json` | 683 | `6ba24d839bd4d7c4896205c5703f0c33682de7e76aaceb3f07f0b55e06772641` |

Interpretation and reproduction commands:

`research/confirmed/SONG30_STRUCTURE_AND_SFC_CORE_2026-09-27.md`

The original ROMs, complete song IR and generated music bytes are deliberately absent from Git. The tool regenerates them from the identified local ROMs when an explicit private output directory outside the repository is supplied.

## Verified boundary

- All four original WSC parser traces match the model through an introduction and two loop-body traversals.
- 2,624 note/rest events; 199,129 CPU instructions; immediate fields and stack checks pass.
- SFC structural core: 3,487 bytes, SHA-256 `59283603569c409822bf9d1dd1eee30988cb41ed5abdb28956fa6f166688614d`.
- Source-derived note onsets and second-loop schedules match the structural decoder.
- 609-byte remaining gap applies only to this core and the observed original bootstrap boundary at SPC $3000.
- Normal case and five rejection cases pass.

## Resume

Continue Unit 5 with real timing, waveform/envelope/pitch controls and complete converted capacity. Read the report's limits before interpreting the core as a candidate playable stream.

The doubled logical tick unit and numeric pitch-index mapping are provisional measurement choices. They are not an approved production representation and do not prove audible equivalence.

Next recommendation: **GPT-6 Astra / High** for the remaining sound-driver analysis. Present the recommendation at each work stop and wait for the user's model choice before the next execution unit.
