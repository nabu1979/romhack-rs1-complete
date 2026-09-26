# SFC overlay dispatch contract checkpoint — 2026-09-11

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_overlay_dispatch_contract_checkpoint.zip`
- Size: `11,065 bytes`
- SHA-256: `5f70f568dfe8827412b207ec8a9e1693be3a10f23fcc750697963118e203bc1e`
- Entries: `7`
- Expanded total: `29,924 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 6/6 listed files match

ZIP body is not stored in GitHub.

## Review result

Accepted as a **design-contract candidate grounded in already reviewed evidence**.

This unit performed no new ROM analysis, emulation, hook, or ROM generation.

Main durable rule:

> Original-origin execution stays on original semantics regardless of numeric ID value. Overlay dispatch requires explicit overlay provenance.

Candidate provenance lifecycle is organized around:

1. authorized overlay entry,
2. resolver dispatch,
3. call/jump transition,
4. return reconciliation.

The current model explicitly supports:

- overlay parent -> original child -> overlay parent return,
- overlay parent -> overlay child,
- jumps that replace current identity without increasing call depth.

It does not yet choose:

- WRAM address,
- storage layout,
- final added-ID encoding,
- exact hook spans,
- interrupt/native/modal ownership policy.

## Source identities

- report:
  - size `9,153 bytes`
  - SHA-256 `61a22149d150cce5d789e539fc3e1ff75bd9cb284d0f80b501a941855b76e2e9`
- machine-readable design:
  - size `4,937 bytes`
  - SHA-256 `042c8fcde9d4186904167aeedb298b794e1e77c86b5093a5a50b0418c2c021e8`
- restored normal-call result:
  - SHA-256 `eedc360d5931605d6d5c7356d064d2a36bf3db434e909ae2dca9cbfdc82f4233`
- restored normal-call trace:
  - SHA-256 `18185dfdf57473a62796cd97ad205d5e6327659711c08c8ddaf6324001080b9a`
- restored stage2 event-context evidence:
  - SHA-256 `ea45380d1823f6f7de3134ea39f3dec35813c2b3439bfcf2349d441c7c338789`
- restored stage2 ID-boundary evidence:
  - SHA-256 `2638f951ece0e8dafa851dd622d85c722e1f3958182b1edeeedc100304464137`

## Repository representation

- `docs/design/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.md`
- `research/evidence/SFC_OVERLAY_DISPATCH_CONTRACT_SOURCE_2026-09-11.json` — source machine-readable design snapshot
- `research/evidence/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.json` — repository-normalized summary

The restored prior evidence files are already represented by reviewed repository material and are not duplicated again.

## Next unit

Trace one bounded overlay-relevant transition into native/modal processing.

Determine:

- who owns event provenance during the transition,
- whether provenance survives, is suspended, or must be invalidated,
- which lifecycle points must be observed before RAM placement.

Do not start a complete native/menu/interrupt audit.

Do not allocate final RAM or implement production hooks yet.
