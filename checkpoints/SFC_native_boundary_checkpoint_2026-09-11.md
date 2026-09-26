# SFC native boundary checkpoint — 2026-09-11

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_native_boundary_checkpoint.zip`
- Size: `839,566 bytes`
- SHA-256: `d6a3c7c4123a611b65ff85d094127a8fcc547fe82a3fbd48dcc637c8e3822ffc`
- Entries: `24`
- Expanded total: `1,152,865 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 23/23 listed files match

ZIP body is not stored in GitHub.

## Review result

Accepted as a **single-path native boundary dynamic confirmation**.

Confirmed:

- event native command0800 enters native processing and returns to the same event
- matched round trip spans 83 frames
- DP changes 1200 -> 1800 -> 1200
- 33-byte event context at 129B..12BB matches before/after
- X/Y/DP/DBR/P are restored by original outer sequence under this observed mode
- A is **not** restored: 8000 -> 8802
- WRAM1200..13FF differs at 12F5 (DA -> 87), so broad RAM rollback is invalid

Design implication:

- do not destroy overlay provenance merely because execution leaves event DP/context temporarily
- do not restore the entire CPU/RAM snapshot on native return
- treat event provenance lifetime separately from native register/working-state effects

## Evidence identities

- report SHA-256: `68b64d0d6b246c7c2f322e2caed591b4ff28ced383f9d7ebc65a874f2dfbdf91`
- result.json SHA-256: `748c09087ae13b1bba3518695d5280dd21dec983ace6cf575b917a3204f3d182`
- trace.tsv SHA-256: `2380c706a797575d79111c3b5615480d544995827c9527b14bdee92df6ccd899`
- Lua SHA-256: `5eec41e9ea469f202cee805cef4c9929d55d7dc5cb694cd92a498b67245d1016`
- checker SHA-256: `06df8550d911307c1d419899f97bd770764d6cb6b06d31ac5903db677442bda7`

## Savestates

- source `sfc_call_v10/last.mss`
  - 160,993 bytes
  - SHA-256 `68a1daebca8908bb47138f00a94a1ffb72961fc5d1dbec4cedbebd5fe2112b62`
- entry
  - 158,362 bytes
  - SHA-256 `34ec29fd9132914f26a86ed9429d4c6f0d514f9e4e5245b95055b25f94583a46`
- return
  - 113,186 bytes
  - SHA-256 `db0f3a40f4f4e91da9d4dac995ea453a89fbb819c9fc9a6f0869882950b8edc6`
- final stop / A0D2 continuation
  - 113,193 bytes
  - SHA-256 `a78aef5b8dca6ecc890300d35d13bd43e33ed62c895075da3f467c7853ac64a1`

Binary states are not stored in GitHub; identity is retained for exact matching.

## Failed attempts

- attempt1 used incorrect instruction boundary and is not success evidence
- attempt2 full-step tracing timed out under heavy logging and is not the final success run
- final run limits detailed stepping and separately watches the matched return

## Repository-native evidence

Stored under:

`checkpoints/SFC_native_boundary_2026-09-11/`

- `result.json`
- `trace_key.tsv`
- `sfc_native_boundary.lua`
- `check_sfc_native_boundary.py`

## Next unit

From the final A0D2 continuation state, observe one root-event end and the next root-event start.

Goal:

- identify old-context invalidation,
- identify new-root creation,
- determine where overlay provenance generation should end/start.

Do not expand into a general native/menu audit.
