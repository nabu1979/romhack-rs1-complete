# RS1 resume checkpoint — 2026-09-11

Reviewed/extracted: 2026-09-26

## Lightweight ZIP identity

- File: `RS1_resume_checkpoint_2026-09-11.zip`
- Size: `1,772,875 bytes`
- SHA-256: `7938f4230fd39ce8852c64f427a5723da04f730ec9ae7f6d476b3509281f5c19`
- ZIP entries: `336`
- Expanded total: `8,500,312 bytes`
- ZIP CRC test: pass (`ZipFile.testzip() == None`)

The ZIP was manually lightened after its original packaging by removing Mesen-related files.

## Important integrity limitation

The internal `FILELIST.tsv` / `SHA256SUMS` / `checkpoint/verify.py` still describe the pre-pruning package.

Running `checkpoint/verify.py` against this lightweight ZIP reports many removed Mesen/build-dependency files as `MISSING`.

Therefore:

- the ZIP container CRC is valid,
- individually extracted files listed below were hashed directly,
- but the **lightweight ZIP as a whole is not registered as manifest-verified**.

Do not use the stale internal manifest as proof that all originally listed files are present.

## Extracted files retained in GitHub

The following useful state has been extracted into repository-native files:

- `docs/operations/RESUME_2026-09-11.md` — stop point and next-step instructions
- `research/evidence/SFC_STAGE2_ID_BOUNDARY_2026-09-11.json` — raw static evidence for the event-ID boundary unit
- `research/evidence/SFC_STAGE2_EVENT_CONTEXT_2026-09-11.json` — raw static evidence for call-depth/context analysis
- `checkpoints/SAVESTATE_INVENTORY_2026-09-11.json` — WSC states plus SFC RecentGames recovery candidate identities
- `research/evidence/ROM_INVENTORY_CORE_2026-09-11.json` — core ROM identities needed to resume
- `tools/sfc_call_context_v2.lua` — unfinished dynamic observation script
- `tools/restore_sfc_recent.lua` — recovery candidate load-only test helper

## Source-file identities

- `checkpoint/RESUME.md`: 6,311 bytes, SHA-256 `9dbd065dec4ee965235b1112922fe6f84fe43aef733b40a00b360d8b7cbe214f`
- `checkpoint/rom_inventory.json`: 10,871 bytes, SHA-256 `05ec788a3f73c8ba7a1c84a248083a9f344215f6aac4aa62a8fa2ca4786fa716`
- `checkpoint/savestates.json`: 1,816 bytes, SHA-256 `70e65406cc1ce908c27fb4dd5b59dc77d42575bf608bdab3c5b6a4200ee2d4f8`
- `checkpoint/emulator_binaries.json`: 524 bytes, SHA-256 `9a981124c2ada170f1c72d812f0051a4801698fb5166c87c921939beca355f39`

## SFC RecentGames recovery candidate

The ZIP contains a candidate automatic save from immediately after the unfinished SFC call-context run:

- `checkpoint/sfc_recent_recovery/Savestate.mss`
  - size: `189,509 bytes`
  - SHA-256: `2b1b706179ba82cf265b04415eb1f7affa7156dc5c21b2acbffb7e4d8099c3e7`
- `checkpoint/sfc_recent_recovery/Screenshot.png`
  - size: `8,585 bytes`
  - SHA-256: `d5b2a0bc757f14d5626c5970a61fb931f29267a4dcb1c713177e32dbd1fd24aa`
- `checkpoint/sfc_recent_recovery/RomInfo.txt`
  - size: `112 bytes`
  - SHA-256: `f018759d8f6d41b55d7a1136b56b31919270bb8ee358feb26ae4c2991fac13a5`

Provenance recorded in the checkpoint:

- source: Mesen RecentGames automatic SaveState
- mtime: 2026-09-11 04:16:30.700667 UTC
- call-context log end: 2026-09-11 04:16:30.640668 UTC

Status: **strong recovery candidate, but restoration and CPU-frame identity are unverified**.

The binary state and screenshot are not promoted to a known-good checkpoint. Their identities are retained so the exact files can be matched if supplied again.

## Runtime identity retained for compatibility

The original checkpoint recorded:

- headless runner SHA-256: `2a73052887a03dd111a19f6561c2828ca6f4ee16c94f1e85200e0429d3d6a743`
- MesenCore.so SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`
- Mesen source commit: `b9fa69ddc6d0a331fb103fdb5eef6904305703c2`
- local source status at packaging time:
  - modified `Core/Shared/SettingTypes.h`
  - untracked `MesenCore.so`

These binaries are not stored in GitHub by this extraction.

## Current project meaning

This checkpoint does not supersede the reviewed technical conclusions already under `research/confirmed/`.

Its durable value is:

1. the exact 2026-09-11 stop point,
2. identities of saved WSC states,
3. identity/provenance of the unverified SFC recovery state,
4. raw stage-2 evidence JSON,
5. the unfinished dynamic observation scripts.

No new ROM analysis or emulation was performed during extraction.


## Later 2026-09-11 continuation reviewed on 2026-09-26

The previously unverified SFC RecentGames recovery state was subsequently loaded successfully in the call-return checkpoint sequence.

- recovery state SHA-256 remains `2b1b706179ba82cf265b04415eb1f7affa7156dc5c21b2acbffb7e4d8099c3e7`
- v3 load succeeded and logged frame=1602 / PC=00:8488 / DP=1200 / depth=0
- corrected-controller v5/v6 then reached a real original nested event call/return
- v6 observed depth `1 -> 2 -> 3 -> 2 -> 1` and parent dispatch resume at `00:A0A5`

The recovery file is therefore no longer "load unverified". Exact identity with the original v2 stop instant beyond the saved-state contents was not separately proven.

See:

- `research/confirmed/SFC_PHASE2_ORIGINAL_CALL_RETURN_DYNAMIC_2026-09-11.md`
- `checkpoints/SFC_call_return_checkpoint_2026-09-11.md`
