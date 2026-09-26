# SFC common-test / field-probe checkpoint

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_common_probe_field_checkpoint.zip`
- Size: `1,211,255 bytes`
- SHA-256: `800bb228a562fd29ed415eb51691edd6af9a62d4b3c265141ac43748d153659f`
- Entries: `78`
- Expanded total: `4,594,773 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 77/77 listed files match

ZIP body is not stored in GitHub.

## Review result

Two statuses are retained.

### Common test

**PASS**

Evidence:

- existing v14 field state physically restored and SHA-256 matched,
- ROM/core/corrected input runner identities match the reviewed environment,
- controller API readback matches sent input,
- save performed from legal main-CPU exec callback,
- exact saved CPU + WRAM snapshot reloads in a separate run,
- save and reload runs both return code 0,
- explicit PASS/RELOAD_MATCH stop markers present,
- later bounded diagnostic confirms right/A at SNES JOY1 and sampled game RAM,
- diagnostic run return code 0.

### Normal field conversation example

**NOT COMPLETE**

The work reached a corridor and confirmed input delivery, but no natural conversation resolver/call-return was observed.

The next investigation is the game-side reject/accept condition, not more waiting or repeated A input.

## Main identities

- source report: `c70d9bbf80db6807d52097731a586ba16f21b4e84897f80c1802213d69124f09`
- checker: `138177b0417a27266d74858002e7d68e1e3d12928dffd4fac1f93aa8262aabe0`
- environment.json: `14ee085276298bf137b0bc74d652f3764a07b9b740f338389e323b8685ac21ec`
- common save trace: `63507baee2300135091978602322d6f8c2c290e81478f879c96e718fa8cfa56d`
- common reload trace: `8c16fa3a5eff20ffe69eb9e6dc6bdb56b314c8b18bde36f5a182f8f4afa177a7`
- field input diagnostic trace: `b1698e05f8e51d386c12a756cbf69490bac96580b08d2dd14306f0545a7a91c1`
- field diagnostic result: `ea943621927d430033780ab6f1002fd0d91dc673d500a6b9fd222ae435429704`

## State identities

Original reused field start:

- v14 `last.mss`
- 130,003 bytes
- `6f65db1c521d86ee328d0cadd932e447243ea90b3c1bbac3169085c3fd9d2e64`

Common-test reload-verified state:

- `analysis/work/sfc_common_probe/after_input.mss`
- 130,225 bytes
- `f115509894bcd78ef347e4ace8da0ca68cb203ee556381e9a43deded36e30b41`
- reload verified

Latest corridor diagnostic state:

- `analysis/work/sfc_field_input_diagnostic/last.mss`
- 128,225 bytes
- `0cbff606861db826cdffc2aa06e93a973abdcf05d3f5312dbc6c1c537e471f72`
- reload unverified

Binary savestates are not stored in GitHub; identities are retained.

## Repository-native evidence

Stored under:

`checkpoints/SFC_common_probe_field_2026-09-11/`

- `environment.json`
- `common_trace_key.tsv`
- `field_input_trace_key.tsv`
- `result.json`
- `check_sfc_common_and_input.py`
- `sfc_common_probe.lua`
- `sfc_common_reload.lua`
- `sfc_field_input_diagnostic.lua`

## Next unit

Reload-verify the latest corridor state first.

Then inspect:

- position,
- facing,
- movement state,
- contact/collision,
- conversation acceptance gate

only to the point needed to explain the non-response.

No periodic A resend and no unbounded waiting.
