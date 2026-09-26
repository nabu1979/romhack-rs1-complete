# SFC 第2工程：共通試験gate合格 — 2026-09-11 work sequence

Reviewed: 2026-09-27

## Source

Source report:

`SFC_common_probe_and_field_status.md`

- size: `6,224 bytes`
- SHA-256: `c70d9bbf80db6807d52097731a586ba16f21b4e84897f80c1802213d69124f09`

Checkpoint ZIP:

- file: `SFC_common_probe_field_checkpoint.zip`
- size: `1,211,255 bytes`
- SHA-256: `800bb228a562fd29ed415eb51691edd6af9a62d4b3c265141ac43748d153659f`
- entries: `78`
- expanded total: `4,594,773 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 77/77 listed files match

## Status

**Common test gate: PASS.**

**Normal field conversation parent/child call-return example: NOT YET CONFIRMED.**

The user explicitly accepted this checkpoint as passing the common test gate.

The gate was demonstrated using two bounded save/reload processes plus a later short field-input diagnostic in the same checkpoint. This differs operationally from the earlier wording "all in one bounded round trip", but preserves the intended evidence:

- environment identity,
- legal restore/save callback use,
- controller configuration,
- API input readback,
- game-side input arrival,
- logging,
- savestate creation,
- exact reload comparison,
- explicit stop,
- clean exit without Lua exception.

## Environment identity

Base ROM:

- `Romancing Sa-Ga (Japan) (Rev 1).sfc`
- size: `1,048,576 bytes`
- SHA-256: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- CRC32: `9684526D`
- no 512-byte copier header

MesenCore:

- version: 2.1.1
- source commit: `b9fa69ddc6d0a331fb103fdb5eef6904305703c2`
- SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`

Input-capable runner:

- size: `23,456 bytes`
- SHA-256: `b0b03326d4d0ec203cddb4dc285e184e1c2d64fb0433e734ce739cd9067be64e`
- Port1 configured as `SnesController`

Reused field start state:

- `field_restored/analysis/work/sfc_call_v14/last.mss`
- size: `130,003 bytes`
- SHA-256: `6f65db1c521d86ee328d0cadd932e447243ea90b3c1bbac3169085c3fd9d2e64`

The state was physically present in the checkpoint, matched the recorded SHA-256, restored successfully, and displayed the expected interior-field state.

## Save / reload test

The final accepted common-test form deliberately separated save and reload into two processes.

### Save process

`sfc_common_probe.lua`:

- restores the v14 state from a main-CPU exec callback,
- sends a short right-input sequence,
- confirms `getInput().right` matches the requested state,
- schedules savestate creation to a legal main-CPU exec callback,
- records CPU state plus WRAM `1200..13FF`,
- writes `after_input.mss`,
- records `PASS_STOP`,
- exits with return code 0.

Saved state:

- `analysis/work/sfc_common_probe/after_input.mss`
- size: `130,225 bytes`
- SHA-256: `f115509894bcd78ef347e4ace8da0ca68cb203ee556381e9a43deded36e30b41`

### Reload process

`sfc_common_reload.lua`:

- loads the exact `after_input.mss` from a main-CPU exec callback,
- reconstructs the CPU + WRAM snapshot,
- compares it byte-for-byte/text-for-text against the saved expected state,
- records `RELOAD_MATCH_PASS_STOP`,
- exits with return code 0.

Confirmed equal fields include:

- K / PC / DP / DBR
- A / X / Y / SP / PS
- WRAM `1200..13FF`

The first attempt that tried to combine save and immediate reload in one callback did not retain a successful completion record and is not the pass evidence.

## Game-side input delivery

A later short diagnostic from the reached corridor state verified controller input beyond API readback.

Observed:

### Right

frames 3–5:

- SNES JOY1 = `0100`
- sampled game RAM at DP/WRAM starts with the corresponding right-input state

frames 6–7:

- JOY1 returns to `0000`
- sampled game RAM input state returns to zero

### A

frames 9–11:

- SNES JOY1 = `0080`
- sampled game RAM reflects the A-input bit

frames 12–14:

- JOY1 returns to `0000`
- sampled game RAM input state returns to zero

Thus the current "A does not start conversation" behavior is no longer attributed to:

- missing Port1 configuration,
- Lua `setInput` failure,
- API readback only,
- input never reaching SNES/game-side RAM.

The unresolved cause is downstream in game-side movement/contact/conversation acceptance.

## Common-test checker

`check_sfc_common_and_input.py` verifies:

- ROM/core/runner hashes against the recorded environment,
- save-run return code = 0,
- reload-run return code = 0,
- `PASS_STOP`,
- `RELOAD_MATCH_PASS_STOP`,
- exact saved/reloaded expected-state equality,
- diagnostic run return code = 0,
- right-input JOY1/game-RAM frames,
- A-input JOY1/game-RAM frames,
- input release back to zero.

Checker source SHA-256:

`138177b0417a27266d74858002e7d68e1e3d12928dffd4fac1f93aa8262aabe0`

## Scope

This PASS applies to the tested:

- base ROM,
- core,
- corrected runner,
- v14-derived field state,
- short input path,
- save/reload mechanism,
- logging/clean-stop path.

It is not proof of every Mesen feature, every savestate, every game state, or every future test script.

## Next unit

Continue from the latest corridor state, but first restore and verify that state.

Then inspect only the minimum game-side conditions needed to explain why conversation does not begin:

- protagonist position,
- facing,
- movement/contact constraints,
- conversation/contact acceptance entry,
- relevant state/gate around A press.

Do not extend waits or periodically resend A.

If a natural conversation begins, record one normal-field example through resolver / child call / parent resume.

If it does not, stop when the rejecting condition has been identified.

Do not broaden into all SFC event/contact logic.
