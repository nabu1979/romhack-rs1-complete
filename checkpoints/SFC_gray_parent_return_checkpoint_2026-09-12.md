# SFC natural field parent-return checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_gray_parent_return.zip`
- Size: `307,137 bytes`
- SHA-256: `8c3b0acdcb04515ff6ffc2c8a31205cfca0ddc0b036fd67e70d321d179eb5c99`
- Entries: `18`
- Expanded total: `905,430 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 17/17 match

## Review result

Accepted as **natural normal-field child-end -> parent-resume confirmation**.

Confirmed:

- child0015 reaches current=end `1A:8B87` at A154,
- depth changes `1 -> 0`,
- parent0130 context `1A:E8A7..1A:EB00` remains intact,
- A168 reselects parent depth,
- A0A5 is reached with X=`0000`,
- DP=`1200` and mode1684=`00`,
- checker passes,
- runner exit code0,
- stop occurs before first resumed parent opcode.

Combined with the earlier natural call checkpoint, this completes the approved Unit1 example.

## Evidence identities

- report: `1277404fa50d62e08f01c9d1df0fa651aa503cd9bec231da3a849a9e5d97bbcb`
- Lua: `a9ce3d60207a8be6ac0809dc3fd190a4a7d2d54eacc7ab89f3ace1be2f429c01`
- checker: `e1d45f07bcb567db5ca164bf537b749f24dd40c89431567d7f4d3565d3fe75eb`
- trace: `74a123951e6fdb08e89056c96273b2cd3715ca116c291f47e4fb56cfe1865bf6`
- checked.json: `51080d935b9d884837f5877f7d35f8a222b5a745540587ba2d1281c919909429`

## Repository-native evidence

Stored under:

`checkpoints/SFC_gray_parent_return_2026-09-12/`

- `trace_key.tsv`
- `checked.json`
- `gray_board_trace.lua`
- `check_gray_board_return.py`

## Historical next-step text

The old Work proposal to move next to HP40000/enemy-format prioritization is preserved only as historical context and is not executed automatically.
