# SFC HP boundary-test checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_HP_boundary_test.zip`
- Size: `7,900,223 bytes`
- SHA-256: `d6f1a7f1c50f1af5d00f95e1717a068e0ffdcaede1f5f0850754f6f216db06e9`
- Entries: `88`
- Expanded total: `8,328,862 bytes`
- ZIP CRC: pass

## Review result

Accepted as **Unit2B completion evidence**.

Direct runtime evidence:

- 26/26 artificial boundary cases match expected values,
- 17 damage cases,
- 9 heal cases,
- tested boundary families32767 / 32768 / 40000,
- nonlethal/lethal/overkill subtraction,
- heal-to-max capping,
- zero/positive branch,
- explicit 40000->32768 and 40000->32767 crossings.

Decision:

- no HP40000 arithmetic correction for this reviewed original path,
- no evidence requiring fallback to32767.

Limit:

- artificial CPU/WRAM fixture,
- no natural battle defeat/removal/victory/return proof,
- full 26-case runner process exit124 due outer timeout,
- separate checkpoint replay exit0.

## Source identities

- report: `4a8f906ac6b900e478454a5d0516dd0aa76907bf478b7f968b6abbc0811dd848`
- main Lua: `1aca418082e3287737753180731edb2cf9a9e3dc11e5bafdf76e3f5977f07a2c`
- replay Lua: `ebb759763581788f63fcae378c377a31530499dfa9c92ad13c3902441790b83e`
- checker: `6a69db6691aeafc62192f9979e612098b5637d1a750282eb609552123eccf805`
- results.tsv: `687a40aa302943c96e921d0d42771a7a41a03ee0fd57422e97ce1f809747f47b`
- checked.json: `27ec199c1e8a19226fd3f191ff68cd4d6d1772e5a95c59418370bc7bd57363b6`
- replay.tsv: `6d69eb7818c759c064313f458c5a91d20b9d4d8eb5e0e10cbfdd3d280dad1a5b`

## Key replay state identities

- `case_26_start.mss`
  - 130,392 bytes
  - SHA-256 `f5a38f38aab835e5988f9d50ba97ea28e31edfbbc3bcbfb2b0c20bc20599f5e9`
- `case_26_end.mss`
  - 130,421 bytes
  - SHA-256 `70032ecfa8081da0012c4fc4aa91fb3223eb50bec6ec8adb30853d7240d3d44c`
- `replay_end.mss`
  - 124,987 bytes
  - SHA-256 `f43eb233e420bf36990fa5dddcfdef9eeced5b929e7fc4bd038b4f56dafd723d`

Binary states are not stored in GitHub.

## Failed attempts retained

- attempt1: callback misuse + non-immediate stop; invalid as success evidence
- attempt2: callback restriction isolated; invalid as success evidence
- final harness: observations complete, outer exit124
- replay: bounded successful re-execution, exit0

## Repository-native evidence

- `research/confirmed/SFC_HP_BOUNDARY_RUNTIME_2026-09-12.md`
- `research/evidence/SFC_HP_BOUNDARY_RUNTIME_2026-09-12.json`
- `tools/sfc_hp_boundary.lua`
- `tools/sfc_hp_boundary_replay.lua`
- `tools/check_sfc_hp_boundary.py`

The old Work proposal for a real-battle defeat/end test is not automatically adopted as the current task.
