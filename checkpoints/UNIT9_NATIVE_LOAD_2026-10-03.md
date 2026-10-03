# Unit 9 native LOAD checkpoint

2026-10-03 UTC. **Bounded reset-to-title-LOAD PASS; Unit 9 continues.**

Baseline: `cd13bc82d01778a4798d49b728c57018c0e1cb2e`.
Confirmed result: [SFC_UNIT9_NATIVE_LOAD_2026-10-03.md](../research/confirmed/SFC_UNIT9_NATIVE_LOAD_2026-10-03.md).
Hashes, controls, exact used-stack differences and public tool identities: [evidence JSON](../research/evidence/UNIT9_NATIVE_LOAD_2026-10-03.json).

## Known normal state

The existing E4 fixture is unchanged (2 MiB, SHA-256 `597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`). Native choice wait and initialized battle were abandoned with console reset, then original title/file/Yes LOAD returned to field. B8=0..3/B9=D, common inventory, equipment and SRAM were preserved, with no old-context award/storage/reentry. Fresh initial cancel and official revisit use loaded progress and leave no duplicate reward or stale context.

Twenty formal runtime processes exited 0; final report/payload verification passed. Reset clears the context before LOAD, so this result does not isolate LOAD-only clear or failed LOAD returning to a surviving overlay caller. No new ROM allocation, production conversion or Unit-wide PASS is claimed.

## Inputs and source-state lineage

The original ROMs and historical private skeleton remain separately supplied inputs; do not publish them to GitHub. Use the exact input identities in the evidence JSON. Formal source states are in the private evidence ZIP:

| CLI argument | ZIP-relative path | SHA-256 |
|---|---|---|
| `--field` | `preparation/choice_prepare/final.mss` | `7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37` |
| `--choice` | `preparation/native_accept/choice_wait.mss` | `19c978212600e54e4c42990cd392385a17fd9733f753a0bab659b02e7ab18373` |
| `--battle` | `preparation/battle_prepare/final.mss` | `be90b8227582318da075596e15c616469d9050c02f30484be484a5b6a070756d` |

The source lineage is: supplied `ui_fixed_return_state.mss` -> public native field preparation (154 frames) -> native choice and acceptance (256 frames) -> original battle initialization (180 frames). Source observer jobs, traces, snapshots and input/execution hashes are retained in `preparation/`; `source_lineage.json` records their identities. These states were produced naturally after bounded fixture setup; battle preparation did not modify HP/stats/RNG/result.

Evidence ZIP: `RS1_UNIT9_NATIVE_LOAD_EVIDENCE_2026-10-03.zip`, SHA-256 `00ba0fe41e2df81f47e4340c99f7015855bf16b96027791994a5cc5d04295b87`, 20,004,593 bytes. Root directory has the same name without `.zip`. `runs/` contains the formal report and 541 payload files. `runtime_provenance.json` and `source_lineage.json` retain the build/preparation records. Original absolute job paths describe the executed environment; they are not rewritten for a new extraction location.

## Reproduction

Public tools added in this step:

- `tools/unit9_native_load_environment_probe.lua`: state reload/input-delivery/clean-stop gate.
- `tools/unit9_native_load_seed_probe.lua`: isolated original SAVE routine seed, not menu SAVE.
- `tools/unit9_native_load_probe.lua`: native console reset/title/file/Yes LOAD observer.
- `tools/unit9_native_load_reentry_probe.lua`: fresh native conversation after actual LOAD.
- `tools/unit9_native_load_replay.py`: deterministic fixture build, jobs, paired controls and complete evidence checker.

Build the input runner with the pinned Mesen2 headers and matching supplied core, using the recorded compiler/build provenance. Historical runner/core binaries are private inputs. The recorded successful command was:

```sh
python repo/tools/unit9_native_load_replay.py \
  --poc inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/private/connection_probe_2026-09-23.sfc \
  --sfc inputs/original.sfc --wsc inputs/original.wsc \
  --field work/choice_prepare/final.mss \
  --choice work/native_accept/choice_wait.mss \
  --battle work/battle_prepare/final.mss \
  --core inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/runtime/MesenCore.so \
  --runner runtime/mesen_sfc_input_runner --work work/native_load_runs_v2
```

For a new run, substitute actual paths and use a new non-existing work directory. For verification of the recorded run, keep the exact original job/input paths and add `--verify-only`; the checker intentionally rejects changed job identities. The regenerated `diamond.sfc` and supplied core/runner are not in the evidence ZIP and must be provided/generated at their recorded paths for verification. `--resume` only reuses jobs whose full execution identity matches. `--cases` is exploratory and never yields full PASS.

The final `--verify-only` checked the complete report and payload identities; Python syntax passed. Each main LOAD run had 16 uninitialized-read diagnostics matching its original control, with exit 0 and no Lua exception. See confirmed result for the specific legacy accesses and used-stack exceptions.

## Stop and next work

This LOAD task stops here. Next bounded task: determine whether escape is reachable through the native Sheryl battle menu. If reachable, verify non-award, context lifetime and original behavior with paired controls; if unreachable, record the native eligibility evidence without forcing a combat result.

Recommended model: **GPT-6.1 Sol**, reasoning **High**. Existing native fixtures and checker methods bound the work, while escape reachability and cleanup transitions require careful reverse engineering. On the direct path the user makes the final model choice before the next execution.

Other interruptions, gameplay-menu SAVE, broader world/party coverage, Magic Island, Song30 routing and production RAM/hook conversion remain open. Unit 10's separate approval boundary is unchanged. No handoff-specific document or bundle is required to continue from the canonical repo.
