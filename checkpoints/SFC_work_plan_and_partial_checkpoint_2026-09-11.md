# SFC work plan and partial root-lifecycle checkpoint

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_work_plan_and_partial_checkpoint.zip`
- Size: `495,727 bytes`
- SHA-256: `3cf2a94e981e105cce2b9fbf46fbb7b589f6e6c0d37d7c934a88bdd28b52eb1c`
- Entries: `14`
- Expanded total: `533,834 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 13/13 listed files match

ZIP body is not stored in GitHub.

## Review result

Two different statuses are retained.

### Approved plan

`deliverables/SFC_remaining_work_plan.md`

is adopted as the user-approved remaining research plan, with the approval boundary preserved.

Repository representation:

`docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md`

### Partial technical observation

`deliverables/SFC_root_lifecycle_partial_report.md`

is **not** promoted to a completed lifecycle confirmation because:

- periodic savestate creation was invoked from an invalid frame-callback context,
- the script raised Mesen exceptions,
- intended stop condition did not match the mode01 route entered after the root-end candidate,
- clean runner exit was not obtained,
- candidate savestates were not reloaded.

Repository representation:

`research/evidence/SFC_ROOT_LIFECYCLE_PARTIAL_2026-09-11.md`

## Useful source identities

- approved-plan source: `a64f10f63942512456adbf31bc0265416d934b206157812962a2061db53c74a8`
- partial-report source: `7a40cf9cad2350b908e98f9ce09e8a5e68e96b3fb46afccb4f43c7d0f589fbee`
- first lifecycle Lua: `7484731ba20193549e56a0dec7e81951de5dd43300e34b9c69490e8726d696da`
- part2 Lua: `66b1adeadf33c8067bbee15a64c11efabc2deedf7475c7582a47c4b21b31b07e`
- first trace: `915901a406f4349da5d8cbc6150cd1ab72e1696be0492480884c7493fff1adca`
- part2 trace: `989c0037d2b82d208989ef1fb12c52fa7fe690b327ececf54c10774c14f6d524`
- observation.json: `c86fa2afe854ef0b44b3c1647d2d1276d6b813d9d4cdbbbbc8047abc7eb519e7`
- runner.log: `6a2307991787b5cd68fec17098104027bdd1f1f1ca9234fb2bd4da9d4af80ea5`

## Observed state identities

- native-boundary source state:
  - 113,193 bytes
  - SHA-256 `a78aef5b8dca6ecc890300d35d13bd43e33ed62c895075da3f467c7853ac64a1`
- first lifecycle bounded-stop state:
  - 133,655 bytes
  - SHA-256 `9732b84f6d3bb682bedd89aa2ec8262378d69d377d14ead67edf6c2866a33778`
- root_end state:
  - 129,288 bytes
  - SHA-256 `145297fafb13eb5a152e3b361e97344e7cfc091fd4c084ad7cd05b8557189486`
  - reload unverified
- next_root_entry state:
  - 125,443 bytes
  - SHA-256 `f6cf9df5e10ed2963f9b37c6ff93f646ed6a0fc59d858f14cef3c6e993a9c08d`
  - reload unverified

Binary states are not stored in GitHub.

## Current next unit

Do **not** continue root-lifecycle generalization from this partial run.

Next:

1. find and identity-check the existing field start state,
2. pass the approved common test,
3. then verify one normal field conversation example.

Stop after the common test before continuing if any environment/save/reload/exit condition fails.
