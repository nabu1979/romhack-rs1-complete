# Unit 9 initial gate connection checkpoint

Execution UTC date: 2026-10-02. Baseline main: `b121dca1d7ac0f5e8bb673ff304c4e7201e25c01`.

**Historical gate-only checkpoint: bounded initial gate connection PASS.** The subsequent reward connection is recorded in `checkpoints/UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.md`, now README-designated current restart. The gate evidence and reproduction below remain valid; the next-task proposal below is historical and superseded.

## Preserve the current result

Do not restart Unit0–8, Song30, the gate/reward standalone component or the native-choice analysis. The existing choice fixture is extended by270 allocated bytes only. Seven stones + one free original common record + B8=0 enter the native two-choice sequence; other classifier results delegate to original SFC dialogue. The17-case/3-control matrix passed, with unchanged inventory/equipment/B8/B9 and restored caller DP scratch.

Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md`.
Machine-readable evidence: `research/evidence/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.json`.

Output ROM SHA-256: `0ddce952a92faa779c52980d3483caf0a29f936279380862b584ee0fd307533e` (2 MiB, regeneration only).

## Required private inputs and reproduction

- Historical connection PoC:2,097,152 bytes, SHA-256 `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`.
- WSC:4,194,304 bytes, SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`.
- Prepared field state:143,051 bytes, SHA-256 `7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37`, `prepare/final.mss` in prior `RS1_UNIT9_SHERYL_CHOICE_EVIDENCE_2026-10-03.zip`.
- SFC Rev1 to regenerate predecessors:1,048,576 bytes, SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`.
- Same core SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`; rebuild/use `tools/mesen_sfc_input_runner.cpp` with SnesController Port1. Details and runner hash are in evidence JSON and preceding choice checkpoint.

```bash
python3 tools/unit9_sheryl_gate_connection_replay.py \
  --poc "$rs1_private_poc" --wsc "$rs1_wsc_rom" \
  --state "$rs1_prepared_field_state" \
  --core "$rs1_core" --runner "$rs1_runner" --work "$rs1_gate_runs"
```

Use a fresh work directory. `--resume` checks identities and outcomes before reusing completed cases in the same directory; an incomplete case is rejected. `--verify-only` verifies a completed matrix without running the emulator. `--cases` is development-only and cannot report full PASS.

New private evidence: `RS1_UNIT9_SHERYL_GATE_CONNECTION_EVIDENCE_2026-10-02.zip`,13,685,441 bytes, SHA-256 `42878f76466bb826061eeafc5378941a7e9ccc1123f94e7c9aaa34699f3e8c66`;286 payload files, all size/hash/CRC checked. Library identity is in the public JSON. It contains new observations, not ROM/core binaries or a handoff-specific document.

## Exact next bounded task

Wire the confirmed Diamond reward routine **only after an accepted conversation and genuine victorious battle return**. Verify non-award for defeat/abort and preserve B9, full-inventory rejection and completed-state no-duplicate behavior. Reuse this gate/choice continuation and historical round-trip mechanism; no music adjustments or new major Unit.

Do not treat stale15F2 bit or classifier02 as enough authorization. Acceptance stops at02:8000 in this checkpoint. Reward storage-helper PASS does not prove its event placement or battle-result lifetime. Resolve any actual result/context contradiction before promoting reward wiring.

Separate remaining work: official045A full-bag text; seven-stone-conditioned official revisit text; normal approach/maps/party breadth; Diamond equipment/effect; Magic Island/Emerald; accepted Song30 transfer/selection; menu-save; interruption/regression; conversion of historical FF20..FF41 to approved Unit7 production architecture. None was completed implicitly here.

Recommended next model: **GPT-6.1 Sol / High**. Storage and native event mechanisms are known; the next task needs careful result-state lifetime and victory/defeat boundary checks. Unit10 remains separately approved only by explicit user instruction.
