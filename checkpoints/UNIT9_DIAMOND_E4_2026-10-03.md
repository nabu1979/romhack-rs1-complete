# Unit 9 Diamond E4 checkpoint

Executed UTC2026-10-03. Baseline main:`da85c32fa0bff8295e5062fd3b7ba54b224ba6d1`.

**Current restart: official E4 definition/menu/transfer and limited original effect validation bounded PASS. Unit9 remains in progress.** Preserve Unit0–8, accepted fixed four-voice Song30, gate/choice/reward/revisit and this E4 result.

Confirmed:`research/confirmed/SFC_UNIT9_DIAMOND_E4_2026-10-03.md`.
Evidence:`research/evidence/UNIT9_DIAMOND_E4_2026-10-03.json`.

## Result to preserve

- E4 source difference is SFC`0D 01 80 01 00` versus WSC`1D 01 80 01 00`. Bit10 enables original class10 resistance OR; class00 already adds defense and skips that OR.
- Native finger equipment: original/corrected defense7; field/battle resistance0000 versus8001. Existing D3 and bag-only paired controls are unchanged.
- Native Dark Web85:06:739 damage without the correction,0 with it. Nonmatching light-school84:00:359 in both. Native mana costs9/1 are consumed. This is a bounded SFC fixture effect test, not all-spell or WSC magnitude equivalence.
-14 runtime exits0:6 menu/possession cases,4 original battle transfers,4 original effects. Both final verify-only checks PASS.
- New integrated bounded fixture SHA-256`597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`,2MiB. Additional byte changes versus revisit: E4 at`0EE0F4` and checksum bytes`007FDC/007FDE` only. Additional expansion allocation0. All common code/other records/expansion bytes remain equal.
- Do not restore the old0D E4 as the current integrated definition. Historical replay tools remain unchanged for their original hashes; use the new E4 wrapper for the current integration specimen.

## Inputs and reproducible execution

- SFC Rev1:1,048,576 bytes, SHA-256`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`.
- WSC:4,194,304 bytes, SHA-256`82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`.
- Historical connection PoC:2,097,152 bytes, SHA-256`b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`.
- Prepared field:143,051 bytes, SHA-256`7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37`, ZIP`inputs/prepared_field.mss`.
- Core:146,887,344 bytes, SHA-256`15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`. Exported API2.1.1, build date Sep8 2026 10:40:18. Source commit`137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1` is bundle provenance, not independently verified source-to-binary proof.
- Runner:23,544 bytes, SHA-256`2b22a5ebe970e7d520cde1bf13670bc647ef00b8c0641e698ca37aa2c5235b38`. `tools/mesen_sfc_input_runner.cpp`; g++13.3.0, C++17/O2, original SnesController, speed0, per-process home. Evidence preserves header hash and remaining build provenance. Runtime limit55s; outer65s.

```bash
python3 tools/unit9_diamond_definition_replay.py \
  --poc "$rs1_private_poc" --sfc "$rs1_sfc_rom" --wsc "$rs1_wsc_rom" \
  --state "$rs1_prepared_field_state" --core "$rs1_core" \
  --runner "$rs1_runner" --work "$rs1_diamond_menu_runs"

python3 tools/unit9_diamond_effect_replay.py \
  --poc "$rs1_private_poc" --sfc "$rs1_sfc_rom" --wsc "$rs1_wsc_rom" \
  --core "$rs1_core" --runner "$rs1_runner" \
  --menu-work "$rs1_diamond_menu_runs" --work "$rs1_diamond_effect_runs"
```

Use fresh work directories. `--resume` requires matching job/observer/runner/core/ROM/state identities plus completed successful results. `--verify-only` verifies completed runs without emulator execution. A menu`--cases` subset cannot report full PASS. Changed runtimes require the approved common environment check before new claims; do not silently replace pinned identity.

Private ZIP:`RS1_UNIT9_DIAMOND_E4_EVIDENCE_2026-10-03.zip`,5,531,451 bytes, SHA-256`6299fb7a1532459146f227ba788de8ce766a16f026e7c9e4cd7b7cf9d73e529a`;151 payload files plus manifest, CRC/size/SHA verified. Library id`libfile_f1bee080fad081918039a452ac703287`, file id`file_000000003d14820b8d63bdb8cdce10ce`.

The archive holds menu/transfer/effect states, RAM, traces, captures and execution/job identities, plus the prepared field input and bounded exploration correction records. It excludes ROM/core/runner binaries, public source/documents and regenerable build/report JSON. Regenerate ROMs/build metadata and reports with the tools for a fresh reproduction. Recorded absolute job paths must not be silently rewritten to make old execution identities appear current. No separate handoff document is created.

## Exact next bounded task

Validate **actual native LOAD abandonment of the added battle/event context and non-award**, using current Unit7 persistence evidence and this integration fixture. Identify a native game/menu/reset-to-LOAD path, preserve B8/B9 loaded progress, and compare an original-game control. Confirm that the abandoned added context cannot award E4 or later resume an invalid overlay. Keep the scope to that LOAD path; do not automatically add escape, every interruption, Magic Island, music routing or production conversion. Record whether any required path exposes a legacy FF20..FF41 dependency; do not turn that PoC allocation into the approved production layout.

Other open work: actual escape/other interruption/protection, normal approach/maps/party/actor presentation, Magic Island/Emerald, accepted Song30 transfer/selection, gameplay/menu saves, production RAM/hook conversion and final regression. Individual high resistance-bit meaning and unexercised effects remain unconfirmed; the official five-byte E4 data is preserved rather than redefined.

Recommended next model:**GPT-6 Sol / High**. Original LOAD and persistence anchors, verified runtime and reusable states are available; the remaining work is bounded native input/lifetime validation with careful controls. Unit10 still requires separate explicit user approval.
