# SFC/WSC Sheraha action-comparison checkpoint — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- size: `12,695 bytes`
- SHA-256: `440059520f45a8a0c40ac880d52483e78e8595f9e3ac38513927c32e0a2ebb83`

ZIP:

- size: `502,800 bytes`
- SHA-256: `a5f3ebbc33e35b940c2d6dfb79d5d3f14c30879698a171a9ef70f26b6f4c458b`
- entries: `43`
- expanded total: `1,613,608 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 42/42 match
- ZIP report is byte-identical to the separately retained report

## Review result

Accepted as **Unit2C SFC/WSC action-selection comparison evidence**.

Confirmed:

- translated five-pair storage remains valid,
- initial spell IDs and mana costs match,
- SFC original AI differs materially from WSC,
- original SFC F5 gate value0 vs WSC128,
- school-start range differs,
- per-spell threshold equation differs,
- comparison boundary differs,
- PRNG output/update rule differs,
- SFC rescan pointer after insufficient/rejected spell can leave the learned mask and use spell-definition bytes,
- non-learned action IDs can therefore enter the SFC candidate result in local tests,
- 31/31 local cases match the SFC ROM-derived model.

Validation split:

- 26 controlled RNG-return cases,
- 5 original RNG-return cases.

Not confirmed:

- integrated F5 battle,
- target equivalence,
- actual spell execution/effect equivalence,
- natural frequency,
- F5 collision safety,
- production selector hook/return contract.

## Key source hashes

- `analysis/work/sfc_action_compare/model.py`
  - 3,664 bytes
  - SHA-256 `8b992ee2192b11391bbb91deb367dba4c78fb06033b1b69c678c2645c34d5e81`
- `analysis/work/sfc_action_compare/verify.py`
  - 3,944 bytes
  - SHA-256 `c2dadd4498232971c0d5a2f64d9dd04777880fec82a29f8356c7b67af0148400`
- `analysis/work/sfc_action_compare/validation.json`
  - 472 bytes
  - SHA-256 `f82527a9bafb55c7d69a41cdb0e5e17e123d110cfbabee656c8b2af6889a611f`
- `analysis/work/sfc_action_compare/evidence.json`
  - source retained in ZIP; key table/anchor values normalized in repository evidence
- `analysis/work/sfc_action_compare/replay.tsv`
  - 6,362 bytes
  - SHA-256 `c55369e4714f06222a8a0adaa763a29d93072732c92964a026c7a6c7f68af902`
- `analysis/work/sfc_action_compare/pointer_trace.tsv`
  - 4,488 bytes
  - SHA-256 `907aee9c0b9272f160bb141249875a414515f4330cf51393fcada82f1ef5b634`
- `analysis/work/sfc_action_compare/dependencies.json`
  - 742 bytes
  - SHA-256 `a9f03a354243da6fbaf0a24b6d82031c59fda3e133f9a539201404c88f6d87e0`

## Repository-native evidence

- `research/confirmed/SFC_WSC_SHERAHA_ACTION_COMPARISON_2026-09-15.md`
- `research/evidence/SFC_WSC_SHERAHA_ACTION_COMPARISON_2026-09-15.json`
- `checkpoints/SFC_WSC_Sheraha_action_comparison_2026-09-15/validation.json`
- `checkpoints/SFC_WSC_Sheraha_action_comparison_2026-09-15/pointer_trace_excerpt.tsv`

Unit2C remains **in progress**.

The source report's narrow Sheraha-specific selector is a technical proposal, not an approved implementation.
