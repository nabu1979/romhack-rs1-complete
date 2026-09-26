# SFC call-return checkpoint — 2026-09-11

Reviewed: 2026-09-26

## ZIP identity

- File: `SFC_call_return_checkpoint_2026-09-11.zip`
- Size: `1,095,367 bytes`
- SHA-256: `da1e00bd29dbf0132d266ac9a9d3a0c5e2c05bfb7ade670e12160fe73136b52d`
- Entries: `34`
- Expanded total: `2,725,113 bytes`
- ZIP CRC test: pass
- `SHA256SUMS`: 33/33 listed files match

ZIP body is not stored in GitHub.

## Review result

Accepted as a reviewed technical checkpoint for the limited SFC original nested-call/return observation.

Main result:

- v6 depth: `1 -> 2 -> 3 -> 2 -> 1`
- DP: `1200`
- parent dispatch resume: `00:A0A5`
- scope: original bank00 alternate event table, `1684 bit0=1`

Do not generalize this result to the normal dialogue table path (`1684 bit0=0`).

## Important environment correction

The former headless runner did not configure SFC Port1.

The corrected runner sets:

`SnesConfig.Port1.Type = ControllerType::SnesController`

before LoadRom.

Relevant identities:

- runner source SHA-256: `1e18dc38d006bcc0c7d02c6ccc461c980e83d5d5f71ae970bf5b32ebb95c2b00`
- runner binary SHA-256: `b0b03326d4d0ec203cddb4dc285e184e1c2d64fb0433e734ce739cd9067be64e`
- MesenCore SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`
- base SFC SHA-256: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

The correction invalidates old opening-wait runs as controller-input success evidence. It does not by itself invalidate input-independent resolver comparison tests.

## Main evidence identities

- report: `5a4779c19d593de4d89f6b5be90d959782bf1d9926152bbe639a94f2423dd314`
- v6 Lua: `e68c3254f3d11c97992c7143274a6978e1443d3f6582b67e21eee8a42c6ad169`
- v6 trace: `cd41ab36a371238e27f3a8e955975bc5ad06067e76a94a59930d2023772c2272`
- v6 result.json: `071fd749710e13f058429b5ff58a80d5cc0383bca634f06fc04f71f852b918bb`
- runner patch: `757db26fe59a933d962e4f3a1b05f3d9acfc05a8706338c5b15381766ae75899`

## Saved-state identities

- previous resume recovery candidate: `analysis/work/resume_recovery/sfc_stop_candidate.mss`
  - size: `189,509`
  - SHA-256: `2b1b706179ba82cf265b04415eb1f7affa7156dc5c21b2acbffb7e4d8099c3e7`
  - v3 successfully loaded it
- v5 call-entry: `156,080 bytes`
  - SHA-256: `782cec5ac54d857027d1a8fd23946443f0c962736c1cc3aa04e611d370636fff`
- v5 last: `158,800 bytes`
  - SHA-256: `d188fa560dc5f76796b0169bccf23b7b397b488f79c610232e37a8665da922d5`
- v6 call-entry: `158,958 bytes`
  - SHA-256: `87f439c80b2a49feba63cebcc6c70b2951e5e9f3b599207296dd9587fe94d67e`
- v6 last: `158,264 bytes`
  - SHA-256: `6e4262cc9dc56252cb0f9ab87b22bff8`

Binary savestates are not stored in GitHub. Their identities are retained for exact matching if needed.

## Repository-native extracted evidence

Stored under:

`checkpoints/SFC_call_return_2026-09-11/`

- `result.json`
- `trace_key.tsv`
- `sfc_call_v6.lua`
- `runner_change.patch`
- `mesen_sfc_input_runner.cpp`

These are sufficient to preserve the reviewed control-flow evidence and the controller-setting correction without storing the compiled runner, screenshots, or savestate binaries.
