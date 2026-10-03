# Unit 9: native reset-to-LOAD abandonment

2026-10-03 UTC — **bounded PASS; Unit 9 remains in progress.**

Baseline main: `cd13bc82d01778a4798d49b728c57018c0e1cb2e`.
Machine-readable results: [UNIT9_NATIVE_LOAD_2026-10-03.json](../evidence/UNIT9_NATIVE_LOAD_2026-10-03.json).
Reproduction and next boundary: [checkpoint](../../checkpoints/UNIT9_NATIVE_LOAD_2026-10-03.md).

## Confirmed path

The existing E4 integration fixture was used unchanged. A recorded native choice wait (scope `5A01`) or initialized native Sheryl battle (scope `5A05`, active context `A50109`, legacy `FF41=5A`) was restored. Console reset was requested at frame 10 using Mesen's `emu.reset()` API. Subsequent ordinary controller input selected title LOAD, file 1 and Yes. No CPU, VM cursor, selected choice, progress, inventory or combat-result mutation occurred after the setup state/SRAM restoration.

This is an actual console-reset/title-LOAD path, not proof of an in-game soft-reset shortcut. The original CPU reset clear `00:818A..81CA` executed twice: console reset and title LOAD menu initialization. It cleared the tested `7F:FF00..FF41` before LOAD. Therefore the result confirms abandonment through reset followed by successful LOAD, not independent LOAD-only invalidation while an overlay caller survives.

The native routine's first three calls preview save slots (`A=0000,0001,0002`). The fourth call is the confirmed gameplay LOAD: entry frame 427 with `A=0E00`, return frame 428 at `00:C8B4` with `A=FFFF`. The resumed field was recorded at frame 523, 95 frames later; depth, mode, scope and transient context were zero. Preview calls are not counted as three additional successful gameplay LOADs.

## Results and controls

| Source | Saved B8/B9 | Target / original | Result |
|---|---|---|---|
| Native choice wait | `0/D` | Both | Field return, no abandoned-context award |
| Native initialized battle | `0/D` | Both | Same |
| Native initialized battle | `1/D` | Both | Same; loaded E4 retained |
| Native initialized battle | `2/D` | Both | Same; loaded E4 retained |
| Native initialized battle | `3/D` | Both | Same; loaded E4 retained |

All ten executions restored common inventory, party equipment and saved progress, preserved B9 and left SRAM bytes unchanged. Stage 0 has the seven required stones and no E4; stages 1..3 additionally have one `E4,count01`. No award authorization helper, reward storage, Sheryl wrapper or new battle entry executed in the reset-to-LOAD interval.

The patched clear callback after `20:8604` preserved entry A/X/Y/P/DP/DB/SP on all four calls. Original controls have no patched-clear callbacks. At the first preview return and actual fourth LOAD return, CPU registers, live stack above return SP `1F17`, and WRAM outside used stack matched each paired original control. Used stack did differ: 18 bytes in `7E:1EF5..1F06` at the first preview and 14 bytes within `7E:1EF8..1F06` at actual LOAD. Exact bytes and holes are recorded in `original_comparisons`; full WRAM equality is not claimed.

Each main target and original execution reported 16 `Uninitialized memory read` diagnostics, exited 0 and had no Lua exception. The diagnostic cause is not newly resolved by this task. Twenty formal runtime processes passed in total: common environment save/reload (2), native SAVE seeds (4), paired LOAD cases (10), and fresh reentry (4). Final saved-evidence `--verify-only` and Python syntax checks passed. The checker regenerates the report and compares the entire report, job/execution identities and private payload hashes.

## Legacy parent-backup observations

Original controls made 136 accesses to `FF20..FF41` (68 reads and 68 writes); target cases made 140, adding four zero writes to FF41 from `21:B818`. All reads were zero reads in the original overlapping reset clear. The memory callback reported `00:81B0`; the actual MVN instruction is at `00:81AD`. No non-reset read of that range occurred in the tested abandonment path.

The inherited battle-arm helper at `21:C000` still tests FF41 before the abandoned battle. This result does not make the historical PoC independent of legacy state. It confirms that this reset-to-LOAD path does not restore a legacy parent context. It does not reinstate `FF20..FF41` in the approved Unit 7 production RAM layout.

## Fresh conversation after LOAD

Four target final LOAD states were reloaded and driven with native conversation input. Every fresh wrapper entered with scope `0000` and used loaded progress.

- B8=0 registered a new `22:BA` root; native lower/cancel choice `01` closed the conversation. The ordinary award authorization helper ran once under the **new** scope `5A01`, returned 0 and performed no reward storage. Inventory and progress were unchanged.
- B8=1..3 registered the official `22:BC` revisit root and closed normally, with no award helper, storage or battle. No duplicate E4 was produced.

All four final states had zero context/scope/depth/mode. These fresh helper observations are separate from the zero-helper count for the abandoned context.

## Identity and evidence

The ROM remains 2 MiB with SHA-256 `597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`. This LOAD task changed no ROM bytes and allocated no additional ROM space. Existing public builders reproduce the fixture twice identically.

The input-capable runner was built from unchanged `tools/mesen_sfc_input_runner.cpp` with official Mesen2 headers at commit `137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1`. Compiler, header/source/runner/core hashes and original compile command are in the evidence JSON. Core SHA-256 is `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`; historical core source lineage is not independent source-to-binary verification.

Private runtime evidence: `RS1_UNIT9_NATIVE_LOAD_EVIDENCE_2026-10-03.zip`, 20,004,593 bytes, SHA-256 `00ba0fe41e2df81f47e4340c99f7015855bf16b96027791994a5cc5d04295b87`. Its 584 payload files and manifest were checked for CRC, size and SHA-256. It contains formal raw traces, states, RAM/SRAM snapshots, screenshots, execution/job identities and native preparation provenance; it excludes ROMs, core and runner binaries. Original recorded absolute job paths are retained. Earlier exploratory/incomplete runs are excluded from this PASS.

## Remaining boundary

This used one recorded map02 position and one-member party. SAVE seeds directly entered original `00:8652` with a synthetic RTS return; B8/inventory seed setup is synthetic. This is not gameplay-menu SAVE evidence. The initialized battle had original current/max enemy HP 40000; no combat outcome was forced or tested here.

Failed LOAD returning to a live overlay caller, LOAD without reset, native escape, other interruptions, broad map/party coverage, Magic Island, Song30 event routing, final RAM/hook conversion and full regression remain outside this result. Unit 9 is not complete; Unit 10 still requires separate approval.
