# Unit 9 Sheryl rejection/revisit checkpoint

Execution UTC date:2026-10-03. Baseline main: `1a5000bf8cf9975b92139c001e6833a31d2fce5e`.

**Current restart: official silent full-bag rejection and seven-stone-conditioned revisit bounded PASS. Unit9 remains in progress.** Preserve Unit0–8, fixed accepted four-voice Song30, gate/choice/storage and native victory-only reward results.

Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_REVISIT_2026-10-03.md`.
Evidence: `research/evidence/UNIT9_SHERYL_REVISIT_2026-10-03.json`.

## Result and correction to preserve

- WSC045A is5-byte `29 3F 01 00 FF`, with **no text**. Prior “full-bag failure text” wording was incorrect. Implemented seven stones+B8=0+full original62 records as silent NPC return, not an invented sentence.
- B8=1..3 plus all seven stones displays unchanged official `おきをつけて‥‥` through native SFC text/wait/close; bag space is unnecessary for revisit.
- Missing stones and reserved4..15 use original SFC fallback; no battle, duplicate reward or B8/B9 mutation.
- Initial choice and decline remain functional. Decline invokes the existing qualification check, which rejects; helper invocation is not successful reward.
-22 condition/input cases,3 original-entry controls,25 exit0; final verify-only, Python compilation and Markdown checks PASS. One checker assumption about the decline helper-call count was corrected; existing identity-matching raw runs were maintained.
-400 additional allocated expansion bytes;2MiB ROM, SHA-256 `2e73210d552270dbcb8600ab983dd4dd4ddd65905b62f3806cc61436b662f117`. Original-region additional changes only four checksum bytes. Existing victory helpers/storage/choice data and all other bytes are unchanged.

## Reproduction

Use current GitHub tools with the same verified inputs:

- Historical connection PoC2,097,152 bytes, SHA-256 `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`.
- WSC4,194,304 bytes, SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`.
- SFC Rev1 for original/predecessor comparison:1,048,576 bytes, SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`.
- Prepared field state143,051 bytes, SHA-256 `7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37`, `prepare/final.mss` in prior choice evidence ZIP.
- MesenCore.so146,887,344 bytes, SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`; API2.1.1, build date Sep8 2026 10:40:18.
- Native-input runner23,544 bytes, SHA-256 `2b22a5ebe970e7d520cde1bf13670bc647ef00b8c0641e698ca37aa2c5235b38`. Build source `tools/mesen_sfc_input_runner.cpp`; conditions in evidence JSON.

```bash
python3 tools/unit9_sheryl_revisit_replay.py \
  --poc "$rs1_private_poc" --wsc "$rs1_wsc_rom" \
  --state "$rs1_prepared_field_state" \
  --core "$rs1_core" --runner "$rs1_runner" --work "$rs1_revisit_runs"
```

Use a fresh work directory. `--resume` requires matching configuration, observer/runner/core/ROM/state identity, exit0 and result assertions. `--verify-only` checks a completed directory without runtime. `--cases` is development-only and cannot report full PASS. The ZIP excludes regenerable ROMs and public report; regenerate them before verifying extracted evidence. Recorded jobs have absolute paths; fresh-environment reproduction must regenerate jobs intentionally, not silently rewrite old identities. A rebuilt runtime needs the approved common environment check before new claims.

This execution's private evidence ZIP: `RS1_UNIT9_SHERYL_REVISIT_EVIDENCE_2026-10-03.zip`,18,051,960 bytes, SHA-256 `5b0e0041d383f536b318a0724dacd12ea81e610e752252ecdd3465531e1981ea`;378 files plus manifest. Library id `libfile_ac11c27f0a508191bba53f81a2fbae29`, file id `file_000000008cfc820ba0417f9422c249a4`. No ROM/core/runner binary, runtime home or handoff-specific document is included.

## Exact next bounded task

Validate the **official Diamond E4 equipment-definition difference and relevant original effect path**. Use current `WSC_PRIMARY_FACTS_2026-09-08.md`, the identified ROMs and existing equipment/resistance evidence. Determine what the E4 first-byte difference actually controls, whether applying it is required for the official addition, and a minimal native equipment/effect control. Record static facts separately from runtime results; do not treat the known8-byte all-stone table difference as proof of all effects. Keep any justified fixture change limited to the required E4 behavior. Do not start Magic Island, music adjustment/integration or Unit10 in that task.

Other open Unit9 work: actual LOAD/escape/interruption and protection; normal approach/other maps/party sizes/positional actor presentation; Magic Island/Emerald; accepted Song30 transfer/selection; gameplay/menu saves; conversion away from legacy FF20..FF41; final regression. No new combat/balance validation was performed in this task.

Recommended next model: **GPT-6.1 Sol / High**. Data anchors are known, but interpreting the equipment bit and effect/control behavior needs careful original-ROM analysis and bounded runtime checks. Unit10 still requires separate explicit user approval.
