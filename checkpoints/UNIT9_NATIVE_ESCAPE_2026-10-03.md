# Unit 9 native escape checkpoint

2026-10-03 UTC. **Actual native escape non-award/context-lifetime bounded PASS; official F7 normal-escape restriction still pending.**

Baseline: `5ea14e0230ca677856e946a3948e9f0091f3bd1c`.
Confirmed result: [native escape](../research/confirmed/SFC_UNIT9_NATIVE_ESCAPE_2026-10-03.md).
Exact identities/controls: [evidence JSON](../research/evidence/UNIT9_NATIVE_ESCAPE_2026-10-03.json).

## Known normal state

The unchanged E4 fixture (2 MiB, SHA-256 `597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`) allows native right/down/A -> action7D -> state0800 -> cleanup -> field/NPC return. The ordinary authorization helper rejects nonvictory phase07; storage0, E4 absent, B8/B9 and inventory/equipment unchanged. A fresh initial-choice/cancel conversation also closes with no stale battle or reward storage.

Seven formal runtime exits0 and final saved-evidence verification passed. Original menu control matches all WRAM; original cleanup control differs only in13 designated transient bytes, with matching CPU/live stack and no used-stack differences. Original cleanup has36 retained uninitialized-read diagnostics, the other six runs0; no Lua exception. This is a historical PoC with legacy parent restoration, not final Unit7 RAM placement.

The ordinary flee path is the **user-adopted SFC specification** (2026-10-03): ID7D remains available, followed by nonvictory/no reward/context end/field return. WSC F7 normal-escape suppression is intentionally not connected to SFC.

## Inputs and source

Use separately supplied original SFC Rev1, WSC and historical9/23 integration PoC ROMs; their hashes are in the evidence JSON. Matching private MesenCore SHA-256 is `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`. The built input runner SHA-256 is `024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96`; its unchanged source, compiler and pinned official Mesen headers are recorded in `runtime_provenance.json`.

Source battle state: `preparation/battle_prepare/final.mss`, SHA-256 `be90b8227582318da075596e15c616469d9050c02f30484be484a5b6a070756d`. The preceding LOAD checkpoint's native field/choice/acceptance/battle preparation lineage is retained, without HP/stat/RNG/result changes in battle preparation.

Private evidence ZIP: `RS1_UNIT9_NATIVE_ESCAPE_EVIDENCE_2026-10-03.zip`,8,000,020 bytes, SHA-256 `1a7f6173e5def1711b725d7b19688ce2366d109d5421c4acba02b99291dab209`. Root has the same name without `.zip`;198 payload files plus manifest. `runs/` contains the report and155 formal payloads, including `escape/cleanup_call.mss` and the actual final field state. `preparation/` preserves three source preparations; source/build JSON records are retained. ROM/core/runner binaries are excluded. Original job paths describe actual execution identities and are not rewritten.

## Reproduction

New public tools:

- `tools/unit9_native_escape_probe.lua`: restore/ordinary input, native action and actor-state writes, cleanup/authorization/storage/context observations, original boundary controls and legacy accesses.
- `tools/unit9_native_escape_replay.py`: reproducible existing fixture build, seven jobs, paired original checks, complete report/payload verification.

The existing `tools/unit9_native_load_reentry_probe.lua` verifies fresh conversation cancellation. No new ROM patch is introduced.

Recorded successful command:

```sh
python repo/tools/unit9_native_escape_replay.py \
  --poc inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/private/connection_probe_2026-09-23.sfc \
  --sfc inputs/original.sfc --wsc inputs/original.wsc \
  --battle work/battle_prepare/final.mss \
  --core inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/runtime/MesenCore.so \
  --runner runtime/mesen_sfc_input_runner --work work/native_escape_runs_v2
```

For a new run, substitute actual paths and use a new non-existing work directory. Add `--verify-only` to verify a recorded run: retain its exact job/input paths and supply/generated ROM and matching core/runner at the recorded paths. The checker rejects changed execution/job identities. `--resume` accepts only identity-matching completed jobs.

Snapshots are taken at CPU execution boundaries. Stop controls save one state per callback; the cleanup original control starts at the unchanged `02:8004` JSR, then stops at `02:8007` before overlay continuation. Earlier incomplete/exploratory directories do not supply formal PASS evidence.

## Stop and next bounded work

The escape behavior is accepted by the user as the SFC specification. **Do not investigate or connect normal-escape suppression.** The former next-task instruction is superseded. Next bounded work: ordinary field-menu SAVE -> console reset -> native title/file/Yes LOAD, checking persistent B8/B9, inventory/equipment, non-award and closed context.

Recommended model: **GPT-6.1 Sol**, reasoning **High**. Existing input fixtures and original controls bound the work, but the menu SAVE/LOAD state transitions require native runtime tracing. On the direct path the user makes the final model choice before execution.

Unit9 remains in progress. Other interruptions, gameplay SAVE, broader party/map coverage, Magic Island, Song30 routing, production conversion and final regression remain open. Unit10's separate approval boundary is unchanged.

## Successor result

The menu-SAVE/title-LOAD task is bounded PASS; current continuation is `checkpoints/UNIT9_NATIVE_MENU_SAVE_2026-10-03.md`. Do not resume the cancelled suppression step.
