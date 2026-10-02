# Unit 9 choice connection checkpoint — 2026-10-03

Status: **native-input accept/decline component PASS; Unit 9 in progress.**

Continued by the bounded initial gate connection. Current restart: `checkpoints/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md`, as designated by README; this choice evidence/reproduction remains valid.

Start from current main, README and WORKFLOW. The confirmed result is `research/confirmed/SFC_UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.md`; machine-readable identities/results are in `research/evidence/UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.json`.

## Do not restart

Preserve Unit0–8, accepted four-voice Song30, gate/reward semantics and this bounded native-choice result. Do not repeat the choice matrix merely for coverage. The private exploratory forced-selection files are predecessors, not superior evidence.

## Reproduction

Identify inputs before use:

- SFC Rev1 base:1,048,576 bytes, SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` (required to regenerate predecessors; not directly consumed by this incremental builder).
- WSC:4,194,304 bytes, SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`.
- Private connection PoC:2,097,152 bytes, SHA-256 `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`.
- Private return state SHA-256 `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839`.
- Core SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`.

The supplied `RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03.zip` supplies the private PoC/state. Use its manifest. Its bundled runner is not sufficient for controller tests; build the public input-capable runner against compatible Mesen headers/core:

```bash
g++ -std=c++17 -O2 \
  -I "$rs1_mesen_src" -I "$rs1_mesen_src/Core" -I "$rs1_mesen_src/Utilities" \
  tools/mesen_sfc_input_runner.cpp "$rs1_core" -o "$rs1_runner"

python3 tools/unit9_sheryl_choice_replay.py \
  --poc "$rs1_private/private/connection_probe_2026-09-23.sfc" \
  --wsc "$rs1_wsc_rom" \
  --state "$rs1_private/private/ui_fixed_return_state.mss" \
  --core "$rs1_core" --runner "$rs1_runner" --work "$rs1_choice_runs"
```

Use a fresh work directory. The script verifies input identities, builds twice, prepares a field state through native input, executes four choice cases and six base/patched delegation pairs, then checks the outcomes. It sets each runner's environment/home. `--verify-only` checks a complete existing recorded run, with matching job/input/observer identities, without emulator execution.

Private evidence archive identity and per-file hashes are recorded in the JSON evidence. It contains138 validated files; no ROM or runtime binary. The build ROM can be regenerated. The prepared field state and choice-wait snapshots are also retained there. No new handoff-specific document or bundle was created.

## Exact next bounded task

Connect the confirmed seven-stone/free-slot gate to the real guarded Sheryl conversation, using the new choice segment as an existing tested continuation. Preserve the official dialogue conditions and distinguish a completed-state classification from permission to show revisit text. Use the current WSC dialogue-state mapping and Unit7 persistence contract for that ordering.

Gate/reward helper PASS does not by itself prove whole-event wiring. Victory-only reward, defeat/abort non-award and B8 revisit integration remain later required connections. The current choice fixture stops at original02:8000, before initialization/combat, and still inherits historical FF20..FF41 mechanisms; do not adopt them as production layout.

Recommended next model: **GPT-6.1 Sol / High**. The gate and choice mechanisms are known; the remaining work needs careful event-state/ABI integration and runtime boundary checks. Unit10 remains separately approved only when the user explicitly authorizes it.
