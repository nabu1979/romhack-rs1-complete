# Song30 SFC up-conversion baseline checkpoint — 2026-09-27

Status at this historical checkpoint: **conversion policy approved; four-voice listening baseline accepted; native manufacture then pending.**

**Successor (2026-09-28):** Native SPC/WAV manufacture and bounded playback checks are complete; user listening is pending. Use `checkpoints/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md` for current state. Unit5 is not final PASS. The predecessor structural rest/tie inversion is corrected there; retain only its unaffected WSC evidence and revalidated size measurement.

Starting main before this update:

`ae97e4fb0ea894a29bdbf4074f2435ed0f1a163e`

## Current authoritative Song 30 state

Read in this order:

1. `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md`
2. `research/confirmed/SONG30_SFC_UPCONVERSION_EVIDENCE_2026-09-27.md`
3. predecessor structural checkpoint: `research/confirmed/SONG30_STRUCTURE_AND_SFC_CORE_2026-09-27.md`

The predecessor size measurement is still 3,487 bytes after correction, but its original rest/tie encoding and old output hash are obsolete; see the successor report. Its old resume instruction to directly map WSC waveform/envelope behavior into SFC sound should not be used as the current conversion strategy.

## Approved baseline

The fidelity target is the WSC composition, not WSC hardware degradation.

Current no-embellishment four-voice mapping:

- WSC ch0 → SFC program `06`, pitch +14
- WSC ch1 → SFC program `21`, pitch +38
- WSC ch2 → SFC program `20`, pitch +2
- WSC ch3 → SFC program `20`, pitch +2

No new melody/counter-melody/section is part of this baseline.

## Historical listening preview

The accepted v4 preview is a local listening artifact used to validate the conversion direction. It is not committed and is not a canonical binary artifact.

Its WAV/MP3 hashes and exact encoded bytes are intentionally **not** part of this checkpoint. Regenerating a byte-identical preview is not a requirement.

The local renderer used actual SFC RS1 BRR samples for programs `06/20/21`, WSC Song 30 note/timing data and simplified SFC-style pan/echo.

It is **not** an SPC700/DSP-accurate final render. The normative baseline is the conversion policy and four-voice mapping, not this preview file.

## Preview articulation fix

User-identified rough note boundaries were caused by the preview renderer releasing and re-attacking contiguous identical notes.

The accepted v4 only merges selected same-pitch/same-volume contiguous segments. Loop-body corrections are keyed to loop-relative position so the same correction appears in both traversals.

This is not a composition edit.

## Evidence files

- `research/evidence/SONG30_SFC_UPCONVERSION_EVIDENCE_2026-09-27.json`
- `research/confirmed/SONG30_SFC_UPCONVERSION_EVIDENCE_2026-09-27.md`

## Resume boundary

Next work should **not** restart SFC/WSC shared-track comparison unless a specific implementation ambiguity requires it.

Next Unit 5 task:

1. encode the approved four-voice mapping in the real SFC RS1 sequence/control format,
2. convert WSC real timing into SFC driver timing,
3. use original-driver program/tuning/volume/pan/echo controls,
4. measure final bytes and SPC transfer placement,
5. produce isolated real-driver playback,
6. verify existing songs are unchanged.

Do not add inferred missing SFC layers as part of the baseline implementation.

A separate thicker 8-channel reconstruction may be explored later, but it is not required for Unit 5 completion and must remain distinguishable from the accepted no-embellishment baseline.

Recommended next model for the implementation step: **GPT-6 Sol / High**. The conversion policy and role mapping are now constrained; the remaining work is implementation, timing conversion, size measurement and debugging rather than open-ended musical inference.
