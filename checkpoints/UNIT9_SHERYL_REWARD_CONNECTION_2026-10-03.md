# Unit 9 victory-only reward connection checkpoint

Execution UTC date:2026-10-03. Baseline main: `908378943ec7143cb61b0263082a425093a0ae45`.

**Historical reward connection checkpoint: bounded native victory-only Diamond connection PASS.** Current restart advances to `checkpoints/UNIT9_SHERYL_REVISIT_2026-10-03.md`; the evidence/reproduction below remains valid. The next-task proposal below is superseded. Its045A “failure text” wording was incorrect: primary-ROM confirmation shows silent cancellation, now connected without an invented sentence. Preserve Unit0–8, accepted four-voice Song30, native choice/gate/storage results and this new connection. Do not replay earlier analysis without a concrete contradiction.

Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.md`.
Machine-readable evidence: `research/evidence/UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.json`.

## State to preserve

- Actual accepted02:8000 state -> original init -> phase05 -> native victory -> C001 cleanup qualifier06 -> actual return -> one E4/count01, B8 0→1/B9 preserved -> existing postbattle dialogue -> field. No injected result or HP0.
- Actual defeat goes through original00:818A reset/title without cleanup or award; reset clears transient state and original inventory/progress.
- Native cancellation and eight isolated qualification/storage controls give no reward. Actual LOAD/escape/interruption remain untested.
- Added helpers21:C000/C100/C200 total283 bytes plus8 wrapper/trampoline growth =291 incremental allocated bytes. Original first1MiB additional changes only four checksum bytes. Historical FF20..FF41 is retained only in the PoC, not approved production RAM.
- ROM2MiB, output SHA-256 `bc35a2a7a31c22d2a131069c5f8c498e126ff725972caff65cf6d2e451261c15`; regenerate rather than commit it.

## Private inputs and reproduction

| Input | Size / SHA-256 | Retrieval / use |
| --- | --- | --- |
| Historical connection PoC | 2,097,152 / `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749` | Identified existing private connection probe; predecessor builders |
| WSC ROM | 4,194,304 / `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` | User supplies; existing official-text conversion |
| SFC Rev1 | 1,048,576 / `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` | User supplies; predecessor/original comparison, not a replay argument |
| Naturally accepted state | 131,487 / `d6d3ba0ef0ba5a2b71b73b5ae0a7b4e7effd7dcf4fb3f47dd97f15943ac844da` | `common_accept/final.mss` in previous gate evidence ZIP |
| Prepared field state | 143,051 / `7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37` | `prepare/final.mss` in previous choice evidence ZIP; native cancel |
| MesenCore.so | 146,887,344 / `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57` | Same verified runtime; API2.1.1, build date Sep8 2026 10:40:18 |
| Input runner | 23,544 / `2b22a5ebe970e7d520cde1bf13670bc647ef00b8c0641e698ca37aa2c5235b38` | `tools/mesen_sfc_input_runner.cpp`, source/build/runtime identities in JSON |

Core source commit137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1 is bundle provenance only, not independently verified. Runner uses Port1 SnesController, speed0, per-process home,45-second emulator and55-second outer limits. Reuse its documented build conditions; a newly rebuilt core/runner needs the approved common environment validation before new runtime claims.

```bash
python3 tools/unit9_sheryl_reward_connection_replay.py \
  --poc "$rs1_private_poc" --wsc "$rs1_wsc_rom" \
  --accepted "$rs1_accepted_state" --field "$rs1_prepared_field_state" \
  --core "$rs1_core" --runner "$rs1_runner" --work "$rs1_reward_runs"
```

Use a fresh work directory for reproduction. `--resume` reuses only jobs whose configuration, executable/observer/input identities, exit code and assertions match. `--verify-only` rechecks a completed work directory without invoking the emulator. The ZIP excludes regenerated `reward.sfc` and public `report.json`; recreate them from the builder/evidence before verifying an extracted archive. Paths in recorded jobs are absolute and must be reproduced or deliberately regenerated for a fresh environment; do not claim existing identity verification after silently rewriting them. `--stop-after-prepare` is explicitly development-only, not PASS.

This execution's private ZIP: `RS1_UNIT9_SHERYL_REWARD_CONNECTION_EVIDENCE_2026-10-03.zip`,6,719,503 bytes, SHA-256 `9da9d85888df8c921c033e7f6516c11934934e560567380e8165004e255161b5`,172 files plus manifest. Library id `libfile_ad33515b2da481918c3e92a6a6db890f`, file id `file_00000000b61c820b9433143e364ff8b5`. It contains no ROM/core/runner binary or handoff-specific document. Prior accepted/field input ZIP identities are retained in public JSON.

## Exact next bounded task

Connect **official045A full-bag failure and seven-stone-conditioned official revisit dialogue** to the current Sheryl branch. Use the existing confirmed WSC condition/text graph and native SFC event/window mechanisms. Classifier02 is completed-state classification, not unconditional permission for revisit text; do not infer a new permanent state or alter original dialogue without the official conditions. Preserve the current native choice/reward connection and original fallback. Determine a bounded fixture and verify conditional text/window return and absence of battle/reward/progress mutation. Stop after that result is documented; do not start Magic Island, song integration or Unit10.

Other remaining Unit9 work: actual LOAD/escape/interruption/protection, normal approach/party/map breadth, Diamond equipment/effect, Magic Island/Emerald, accepted Song30 transfer/selection, gameplay/menu save, approved production RAM/hook conversion and final regression. No full40000-HP depletion or balance validation was performed here.

Recommended next model: **GPT-6.1 Sol / High**. Event/text mechanisms and source conditions are known, but condition ordering, B8/B9 and dual-window lifetime require careful implementation and runtime checks. Unit10 continues to require separate explicit user approval.
