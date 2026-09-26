# SFC normal dialogue progress checkpoint — 2026-09-11

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_normal_dialogue_progress_2026-09-11.zip`
- Size: `1,713,400 bytes`
- SHA-256: `44bf29619f60032faad98f32c96598ac4861ba179a252fa522188d88baca3627`
- Entries: `93`
- Expanded total: `9,120,645 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 92/92 listed files match

ZIP body is not stored in GitHub.

## Review result

Accepted as a progress checkpoint.

Confirmed:

- normal resolver route `1684 bit0=0` reached
- dynamic resolver IDs `0100 / 0278 / 0174`
- DP=1200 at those A01A entries
- original pointer-table/address mapping is consistent with subsequent contexts
- v12 autosave restored successfully by v13
- v14 state is the preferred castle-interior resume point

Not confirmed:

- normal-table opcode1B child call
- child completion
- parent return
- equivalence of normal-table call context with the already confirmed alternate-table nested route

## Main evidence identities

- report SHA-256: `f59a0f5b433a6e2ba5328e535062f67d78eb4fb77d1697a2356454f3426cb8cb`
- v11 trace: `652a82d74d3a1fcf0e82cdc7e29e89724263b57eceed52b034303fea81e68fac`
- v12 trace: `0dff4432d928840632113db769216f3f3fbb8e8aefcbbc3ee7953090d395a7ce`
- v15 result.json: `7d5625b44a2767941b38b96467c47433bc0c9fc6a0012045860565517c49b77f`
- corrected runner binary: `b0b03326d4d0ec203cddb4dc285e184e1c2d64fb0433e734ce739cd9067be64e`
- corrected runner source: `1e18dc38d006bcc0c7d02c6ccc461c980e83d5d5f71ae970bf5b32ebb95c2b00`

## Savestates

Preferred resume:

`analysis/work/sfc_call_v14/last.mss`

- size: `130,003 bytes`
- SHA-256: `6f65db1c521d86ee328d0cadd932e447243ea90b3c1bbac3169085c3fd9d2e64`

The binary savestate is not stored in GitHub. Its exact size/SHA-256 are retained here and in the savestate inventory so it can be matched if supplied again.

Do not use v15 as the default resume state because it is inside the item menu.

Other identities:

- v12 timeout autosave: `129,822 bytes`, SHA-256 `f27b40febb539d11b53a5b7338b8f891425696bd19625d4198621f79d64a2ca6`; v13 load succeeded
- v15 last: `124,206 bytes`, SHA-256 `b65a29a88038c93bb2beb982d3c5e1c967774cd65b0fa4b288e3dc6e2fc24da0`

## Next unit

First identify one reachable original normal-table event with a verified opcode1B instruction boundary.

Only then perform targeted observation of:

`B385 -> 9FF7 -> A01A -> child end -> A154 -> A168 -> A0A5`

Do not count literal `1B` scan hits as decoded subroutine calls without instruction-boundary evidence.
