# Song 30 SFC up-conversion policy — approved 2026-09-27

Status: **user-approved conversion policy and baseline direction**.

This document defines how WSC music ID `0x30` (the Sheraha battle track, later known as 「呼び醒まされた記憶」) is to be converted for the SFC-based complete-version project.

It is not approval for final ROM integration, and it does not make a preview renderer equivalent to the original SPC700 driver.

## Purpose

The target is not a literal reproduction of the WSC sound hardware.

The project uses the SFC version as the base game. The WSC release is the official source for the added composition, but its internal sound hardware is materially more limited than the SFC sound environment. Therefore the conversion target is:

> Preserve the official musical content added by WSC, while restoring it into the sound vocabulary of the original SFC Romancing SaGa.

The fidelity target is the **composition**, not the WSC hardware degradation.

## Preserve from WSC

Preserve, where confirmed from the primary WSC ROM:

- melody and note order,
- rhythm and note durations after real-time conversion,
- form and loop structure,
- the four surviving musical voices and their relative roles,
- explicit relative dynamics and timing changes that belong to the composition.

Do not treat WSC waveform numbers, reduced channel count, or simplified spatial sound as musical content that must be reproduced literally.

## Restore from SFC RS1

Use the original SFC Romancing SaGa sound environment as the restoration reference:

- existing RS1 BRR sample palette,
- battle-music role/instrument assignments,
- RS1 pitch/tuning behavior,
- pan and echo behavior where supported by shared-track evidence,
- the original RS1 driver and command vocabulary for the final implementation.

A WSC waveform number must **not** be mapped mechanically to one SFC instrument. Shared SFC/WSC battle tracks prove that the same WSC waveform can represent different original SFC programs.

## No embellishment boundary

The baseline conversion must not invent:

- a new melody,
- a new counter-melody,
- new chord changes,
- new sections,
- an independent arrangement that cannot be supported by the shared-track comparisons.

The current approved baseline is the **four surviving WSC voices restored to SFC RS1 roles**, with no invented missing voices.

The original SFC battle tracks contain additional layers that were discarded by the WSC conversion. Those layers may be researched separately, but restoration of a lost layer is an inference and must not silently replace the no-embellishment baseline. If a thicker inferred version is produced, it remains a separate comparison variant until explicitly accepted.

## Evidence basis

Three tracks present in both versions were compared directly:

1. Battle 1 / The Conflict
2. Battle 2 / Beat Them Up!
3. 決戦！サルーイン / Coup de Grace

All three show the same broad degradation pattern:

- SFC: 8 channels
- WSC: 4 channels
- SFC battle instrument set: program `06` and `20–26`
- WSC: waveform `1` and `3`
- SFC pan/echo and extra orchestration are reduced or lost
- major musical voices are preferentially retained
- SFC timing is converted into WSC duration values rather than preserving the SFC tempo command directly

At SFC tempo 148, Battle 2 and Coup de Grace show a `113/192` time-scale relation at aligned points. Battle 1, at SFC tempo 145, shows `115/192`.

Detailed evidence:

- `research/confirmed/SONG30_SFC_UPCONVERSION_EVIDENCE_2026-09-27.md`
- `research/evidence/SONG30_SFC_UPCONVERSION_EVIDENCE_2026-09-27.json`

## Approved four-voice baseline

For the first no-embellishment preview, the surviving Song 30 voices are restored as follows:

| WSC Song 30 channel | SFC RS1 role | Program | Pitch correction |
|---|---|---:|---:|
| ch0 / waveform 1 | lead | `06` | +14 semitones |
| ch1 / waveform 1 | ostinato | `21` | +38 semitones |
| ch2 / waveform 3 | harmony L | `20` | +2 semitones |
| ch3 / waveform 3 | harmony R | `20` | +2 semitones |

The pitch/role correspondence is based on repeated shared-track mappings, not on waveform-number equivalence.

Preview-specific volume, pan and simplified echo values are implementation choices for the listening baseline. They are not universal conversion rules and do not freeze final SPC700 parameters.

## Preview articulation correction

The listening preview initially exposed artificial gaps caused by the preview renderer releasing and re-attacking consecutive identical notes.

The accepted v4 preview fixes only the identified contiguous same-pitch/same-volume boundaries. Loop-body corrections are stored by relative loop position and therefore apply equally to later loop traversals.

This is a preview-renderer articulation fix. It does not change the official note sequence, pitch, rhythm, harmony, form or tempo.

## G&S 6.5

G&S 6.5 remains a technical reference, not a specification source.

A direct patched-ROM comparison found no changes in the checked original RS1 music pointer table, waveform assignment area or original sequence region. Therefore it does not provide a Song 30 SFC conversion in those regions.

Do not copy G&S music data as an answer to Song 30 conversion.

## Current baseline and next implementation boundary

The user accepted the v4 listening preview as evidence that this no-embellishment conversion direction is appropriate.

The preview file itself is **not a normative artifact**. Its exact encoded bytes, container/codec output and file hash are not part of the approved specification. What is fixed is the conversion policy and four-voice role mapping above.

The next engineering task is not to redesign the musical conversion. It is to encode this approved baseline into the real SFC RS1 sequence/driver environment, measure final size/transfer requirements, and validate playback without changing existing songs.

Any inferred 8-channel thickening is a separate optional research branch and must not block or silently alter the approved four-voice baseline.
