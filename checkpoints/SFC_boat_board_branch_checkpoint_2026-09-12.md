# SFC boat board-branch static checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_boat_board_branch.zip`
- Size: `5,395 bytes`
- SHA-256: `67f2cb37411e3a240fd4dc701aca612d2aafa9c649644efb4ac5394d7c055015`
- Entries: `4`
- Expanded total: `9,479 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

## Review result

Accepted as **bounded static branch analysis**.

Confirmed:

- event01FF raw `40 4B`,
- native handler B861 clears depth `$9B` and jumps A0DE,
- prior "decline closes whole conversation" interpretation is code-confirmed,
- event0015 has a distinct choice1/board sequence,
- insufficient-funds event01C9 contains the corresponding text and ends in the same `40 4B` whole-conversation termination path,
- generic1E normal return can feed A0D2 and therefore the ordinary parent-return machinery.

Conditional only:

- successful board path reaches child0015 end with depth1,
- common0B returns normally without changing event depth/flow,
- parent0130 resumes at A0A5/E8A7.

Not confirmed:

- actual payment,
- boarding,
- map transfer,
- successful parent resume.

## Source identities

- report: `3884ea5825e4735428d32cb6d82a91eb7af5d50c2bf216fa1aa427e6b51fd2bc`
- extraction script: `9f2453ad04053265a7869624b5598463475486689bcff333762c188b9b26a503`
- extraction JSON: `3c4351a16b4f2cfd4e2efa9f39ba48c2db3f1c84626445c6b2841015bbb40a1e`

## Repository-native evidence

- `research/confirmed/SFC_BOAT_BOARD_BRANCH_STATIC_2026-09-12.md`
- `tools/sfc_boat_branch_extract.py`
- `research/evidence/SFC_BOAT_BOARD_BRANCH_2026-09-12.json`

The old Work proposal to dynamically choose "のる" is not adopted as a current task by this checkpoint review.
