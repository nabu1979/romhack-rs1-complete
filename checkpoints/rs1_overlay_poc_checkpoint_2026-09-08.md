# rs1_overlay_poc_checkpoint — 2026-09-08

Reviewed: 2026-09-26

## File identity

- File: `rs1_overlay_poc_checkpoint.zip`
- Size: `23,502 bytes`
- SHA-256: `0f7781f892da414518171513a26359cda45bbd40a10a0900635452a254d0274d`
- ZIP entries: `21`
- Expanded total: `44,320 bytes`
- ZIP CRC test: pass
- Included report SHA-256: `4aa6eb9f0237123119077aa0e39aeba76e9e3ff5beba30e137e9cd489cbbbc3c`
- Included report is byte-identical to the separately supplied Markdown.
- ZIP body is **not stored in GitHub**. This manifest records the reviewed identity and contents.

## Contents

The ZIP contains:

- overlay PoC builder
- original-ROM protection verifier
- resolver matrix runner
- checkpoint static-test runner
- dynamic boot capture Lua
- conservative F5 audit
- WSC song-0x30 bytecode decoder
- headless Mesen runner source
- saved static-test results
- saved two-case overlay boot result
- saved F5 audit result
- three 1024-case resolver matrix result sets and their baseline/overlay manifests
- the review report

No ROM image or compiled Mesen binary is included.

## Review status

Accepted as a reviewed technical checkpoint for the limited resolver-PoC scope.

The checkpoint must not be interpreted as:

- a completed event implementation
- proof of all original-event compatibility
- proof of F5 safety
- proof that 2 MiB is the final ROM size
- a release ROM or patch

Confirmed conclusions are extracted in:

`research/confirmed/OVERLAY_RESOLVER_POC_2026-09-08.md`


## Recovered source snapshots

The lightweight 2026-09-11 resume checkpoint preserved source copies of several PoC tools. These have now been stored under:

`checkpoints/RS1_resume_2026-09-11/`

Recovered snapshots:

- `analysis/tools/build_overlay_poc.py` — SHA-256 `eea4b9d199cb7e6d847525accc83827bd93eb72d891d4c5b7c65ccf0029e9281`
- `analysis/tools/verify_original_protection.py` — SHA-256 `dea1fab143003da752574ff00e22d028795994f946e06695c4e7f5a114719656`
- `analysis/tools/resolver_matrix.py` — SHA-256 `624be8822807de3a1ff8729901bfd72e3f55123b93e67a5114797b9eefd61409`
- `analysis/tools/rs1_f5_audit.py` — SHA-256 `c48329dd1d59508dcabe3c06659d500b6f090ffc03e487d641369786a149d109`
- `analysis_wsc/tools/wsc_music_decode.py` — SHA-256 `0ec4b3cde9870efc5910305b11ab8706fa9095c2d2992b7ea917776561243381`

The Python snapshots compile under the 2026-09-26 review environment.

They are **historical reproduction sources**, not the current production design. In particular, `build_overlay_poc.py` still contains the old `index >= 0x0800` PoC discriminator, which is explicitly rejected for production by the later phase-2 review. `resolver_matrix.py` also expects the historical external headless Mesen runtime, which is not stored in GitHub.
