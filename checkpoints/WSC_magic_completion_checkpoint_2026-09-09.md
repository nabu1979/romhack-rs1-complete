# WSC_magic_completion_checkpoint — 2026-09-09

Reviewed: 2026-09-26

## File identity

- File: `WSC_magic_completion_checkpoint.zip`
- Size: `3,855 bytes`
- SHA-256: `76d94f79423d0c372f4af618aa5ab59b671eca3fed5cbd362b192f7df5d1dde9`
- ZIP entries: `4`
- Expanded total: `6,729 bytes`
- ZIP CRC test: pass
- ZIP body is not stored in GitHub.

## Contents

- `deliverables/WSC第1工程_魔の島終了フラグ参照_2026-09-09.md`
- `analysis_wsc/tools/magic_completion_trace.lua`
- `analysis_wsc/work/magic_completion_trace.tsv`
- `analysis_wsc/work/magic_completion_evidence.json`

Included report:

- size: `2,550 bytes`
- SHA-256: `7d7d37cf6d85db4a467585ca37c4bb6b3b8654b0b85455e257d7e1425a2b314b`
- byte-identical to the separately supplied Markdown

## Internal consistency checks

During the 2026-09-26 review:

- ZIP CRC passed.
- evidence JSON identifies WSC ROM SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`.
- event 0072 raw ends in `3B AD 88`.
- event 03F7 raw begins `28 AD 07 02 A8`.
- trace TSV contains 16 cases: 12 pass / 4 fail, failures at AD 9, 11, 13, 15.

The actual WSC ROM and Mesen execution were not re-run during this review.

## Review status

Accepted as a reviewed checkpoint for the static completion-state investigation.

The saved 12/4 dynamic trace is retained only as historical evidence of that test run. It is not accepted as current behavioral specification because the test method was explicitly unresolved here and was later superseded by a correction artifact.

Confirmed current conclusions are extracted in:

`research/confirmed/WSC_MAGIC_ISLAND_COMPLETION_FLAG_2026-09-09.md`
