# Song 30 SFC up-conversion evidence — 2026-09-27

Starting main: `ae97e4fb0ea894a29bdbf4074f2435ed0f1a163e`

Status: **confirmed comparative evidence plus a user-accepted preview baseline; Unit 5 remains incomplete until real SFC-driver encoding/playback and final capacity are verified.**

## Inputs

| Input | Size | SHA-256 |
|---|---:|---|
| SFC Rev.1 ROM | 1,048,576 | `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` |
| WSC ROM | 4,194,304 | `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` |
| Local SFC SPC reference ZIP | — | `62ee3d00ca9752303a3bf1187b795640af1fc40e23d3e6dcba8d8d4b4c9ca24c` |
| G&S 6.5 ZIP | — | `85e31cac20dc9cfa1dd81b3f02c8fb0319b973b28ba8aef0a8c80e1757a61dc3` |

The ROM hashes match the already recorded project identities. The SPC archive and audio outputs are local evidence and are not committed.

## Why shared-track comparison was necessary

The previous bounded Song 30 work correctly decoded the WSC note/control structure, but its next planned step could have been misread as a direct WSC-waveform-to-SFC-instrument conversion.

That inverse is not valid.

The WSC port reduces richer SFC arrangements into a smaller channel/waveform representation. Information is discarded. To determine what can be restored without arbitrary arrangement, three battle tracks that exist in both versions were compared.

## Battle 1

- WSC music ID: `0x02`
- SFC sequence: ROM `0x25F15`; 1,726 bytes match the SPC sequence image
- WSC sequence start: `0x303DEE`
- SFC channels: 8
- WSC channels: 4
- SFC program set: `06,20,21,22,23,24,25,26`
- WSC waveform set: `1,3`
- SFC tempo value: 145
- SFC logical cycle: 6,144 ticks
- WSC logical cycle: 3,680 ticks
- ratio: `115/192`
- SFC echo enabled on tracks 0,1,2,4,5

Major WSC voices line up closely with SFC voices after stable pitch offsets. The four-channel WSC result does not retain four of the independent SFC layers.

## Battle 2

- WSC music ID: `0x15`
- SFC sequence: ROM `0x2A4D2`; 2,860 bytes match the SPC sequence image
- WSC sequence start: `0x30230A`
- SFC channels: 8
- WSC channels: 4
- SFC program set: `06,20,21,22,23,24,25,26`
- WSC waveform set: `1,3`
- SFC tempo value: 148
- SFC loop start: 768 ticks
- WSC loop start: 452 ticks
- aligned ratio: `113/192`
- SFC total: 11,424 ticks
- WSC total: 6,723 ticks; exact `113/192` scaling is 6,723.5, consistent with integer-duration quantization
- SFC echo enabled on tracks 0,1,2,3,5

The main stable correspondences used for the Song 30 baseline are:

- WSC ch0 → SFC lead role / program `06` / +14 semitones
- WSC ch1 → SFC ostinato role / program `21` / +38 semitones
- WSC ch2/ch3 → SFC program-`20` harmonic roles / +2 semitones

The fourth WSC voice is not always a simple one-to-one copy of one SFC channel; some SFC harmony/secondary material has been compressed.

## 決戦！サルーイン / Coup de Grace

- WSC music ID: `0x25`
- SFC sequence: ROM `0x2F679`; 2,336 bytes match the SPC sequence image
- WSC sequence start: `0x330C3C`
- SFC channels: 8
- WSC channels: 4
- SFC program set: `06,20,21,22,23,24,25,26`
- WSC waveform set: `1,3`
- SFC tempo value: 148
- SFC logical cycle: 9,216 ticks
- WSC logical cycle: 5,424 ticks
- ratio: `113/192`
- SFC echo enabled on tracks 0,1,2,3,4,5

This track is especially useful because the SFC arrangement changes program inside a voice while the WSC version changes between the reduced waveform set at the aligned converted time. It directly demonstrates that the port preserves musical function while collapsing timbral detail.

## Confirmed conversion findings

### 1. WSC waveform number is not an SFC instrument identity

Waveform `1` is used for material that corresponds to more than one SFC program, including roles using program `06` and program `21`.

Therefore:

`WSC waveform 1 -> one fixed SFC instrument`

is false.

The same principle applies to interpreting waveform `3`.

### 2. The WSC port is an information-losing reduction

Across all three shared battle tracks:

- 8 SFC channels become 4 WSC channels,
- eight recurring SFC battle programs (`06,20–26`) collapse to waveform `1/3`,
- extra harmony/rhythm/effect layers are removed or compressed,
- SFC pan/echo information is reduced or lost,
- major musical voices are preferentially retained.

Thus literal reproduction of the WSC timbre would reproduce the degradation, not restore the SFC sound.

### 3. Timing is re-quantized

The shared tracks show that SFC tempo is not copied as a same-form WSC tempo command. Duration values are rescaled.

- tempo 145 example: `115/192`
- tempo 148 examples: `113/192` at aligned boundaries

The final SFC implementation must recover real-time behavior rather than copy WSC tick counts directly.

## Song 30 no-embellishment baseline

The user-approved baseline keeps only the four official WSC musical voices and restores them into the recurring SFC battle roles:

| WSC ch | SFC program | Pitch correction | Role |
|---|---:|---:|---|
| 0 | `06` | +14 | lead |
| 1 | `21` | +38 | ostinato |
| 2 | `20` | +2 | harmony L |
| 3 | `20` | +2 | harmony R |

The preview uses actual SFC RS1 BRR samples taken from the local Battle 2 SPC reference and retains WSC relative dynamics/timing changes. Pan and simplified echo are restored from the matched SFC battle-role style.

No new melody, counter-melody, chord progression or new section is added.

### Accepted v4 listening preview

A local listening preview was produced as an implementation aid using the approved four-voice mapping, actual RS1 BRR samples and simplified SFC-style spatial processing.

The user judged this result to be a strong SFC conversion without musical embellishment and approved the **conversion direction**, not the preview file bytes, as the baseline.

The preview audio is not committed and its exact WAV/MP3 encoding, duration details and file hashes are intentionally not normative. A later real-driver render may differ while remaining conformant to the approved conversion policy.

This listening judgment is a design acceptance, not proof of final SPC700 accuracy.

### Articulation correction

The early preview renderer released and re-attacked consecutive identical notes, producing audible gaps near user-identified positions.

The accepted v4 merges only contiguous same-pitch/same-volume segments at those selected boundaries. For loop-body locations, the same relative tick boundaries are applied to the later traversal as well.

This changes preview articulation only. Pitch, rhythm, harmony, structure and tempo remain unchanged.

## G&S 6.5 check

The G&S 6.5 patch was applied using its correct headered-ROM convention and compared with the SFC Rev.1 base.

The following original RS1 music regions are byte-identical:

| Region | Range | Bytes | Diff bytes | SHA-256 in both |
|---|---|---:|---:|---|
| music pointer table | `[0x24800,0x24886)` | 134 | 0 | `769d13ed090301b1d726eba2b131d07d751675e6f72af6f574b9ff645eeb93fe` |
| waveform assignment | `[0x24980,0x24F20)` | 1,440 | 0 | `6b4f3b602b765ed59a6791a02cc1a355c479113b622ad24d71b4a3a3843743c2` |
| sequence region | `[0x252C0,0x31CA9)` | 51,689 | 0 | `7bb0d270ab9b53a3c25ace692894bd56d94787a6dd98e9f8378f55ae5440b78f` |

The G&S readme documents a North Estamir BGM change to an existing unused track, but the checked original music-data regions do not contain a Song 30 conversion.

This does not prove every G&S runtime BGM-selection path. It is sufficient to conclude that G&S does not provide a reusable Song 30 sequence in the checked original RS1 music regions.

## What is confirmed vs not confirmed

Confirmed:

- the shared-track 8ch→4ch / rich-sample→waveform-reduction pattern,
- the timing ratios described above,
- invalidity of a one-to-one WSC-waveform→SFC-instrument inverse,
- the four-voice Song 30 role mapping as an approved baseline direction,
- the accepted v4 listening result as support for the conversion direction,
- the checked G&S music regions are unchanged.

Not yet confirmed:

- final SFC sequence bytes for Song 30,
- exact original-driver ADSR/vibrato/FIR behavior for the new song,
- final SPC transfer size and placement,
- in-game playback,
- battle entry/exit BGM switching,
- any inferred reconstruction of the four SFC layers that were lost in WSC.

## Next engineering step

Keep the musical conversion policy fixed and implement the accepted four-voice baseline in the real SFC RS1 music format/driver.

Measure the final sequence/control size and transfer boundary, then perform isolated playback and regression checks.

Do not block this baseline on speculative restoration of the four discarded SFC channels. Any thicker 8-channel reconstruction is a separate optional research variant.
