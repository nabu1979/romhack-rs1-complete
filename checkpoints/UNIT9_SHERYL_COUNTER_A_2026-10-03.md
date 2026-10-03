# Unit9 checkpoint — Sheryl counter A / victory return / walk — 2026-10-03

## Current verified boundary

Base main `d6dd3c79e42237e67c6b0a5b523bf27072f28b0b`. **Bounded map02 counter-A entry→choice→native victory/reward/postbattle→same-position field return→walk PASS.** Unit9 remains in progress.

User-fixed operation: Sheryl moves left/right inside the pub counter. The hero waits outside, next to Captain Hawk, faces up and presses A when Sheryl is directly ahead across the one intervening counter tile. Battle must return the hero to that outside conversation position, with walking possible. Ordinary ID7D escape/nonvictory/no reward/context end/field return remains adopted; do not investigate/connect WSC F7 suppression.

The old hero43:54 source was inside the counter and had no walking proof. New start fixture modifies only the actual native-menu SAVE's position/checksum, then uses console reset/title LOAD to instantiate hero42:56. Sheryl is native row54, Hawk43:56. Native input walks42:56→42:57→42:56 before the conversation. Subsequent position/CPU/cursor/choice/result/B8/E4 are not host-forced.

Predecessor's front-A test cannot reach Sheryl. New hook01:94CC..94CF JML21:D000 keeps original nearest-NPC lookup first and adds only map02/up/A/hero row56/current same-x active kind48/event00FF at row54. No actor relocation, query write or new RAM;249 expansion bytes.2MiB maintained. Additional original changes are hook4 bytes and checksum4 bytes only. Current fixture SHA-256:
`66aa8c57cec8dff7dd8662fa7a09db442d43a5f4aa95df4667ce9683622b76d9`.

18 processes exit0. Accept293 frames reaches02:8000 at42:56; cancel252 frames closes at42:56; idle90 frames keeps choice; off-front A and direction-only do not start dialogue. Missing-stone and Hawk pairs match original-dialogue-entry CPU/live stack/other WRAM, with explicit used-stack-only15/6-byte differences. These dialogue controls use the same counter helper atop original SFC; pure original is separately compared for LOAD/walking/identical field PNG.

Native victory1294 frames returns at42:56, adds one E4/count1 and B8=1/B9=D, ends context. Down input walks to42:57. New up/front-A revisit151 frames closes at42:56 with no duplicate reward/rebattle. Victory uses the existing approved nonzero current50/max40000 equipment/stats/RNG fixture; no natural40000-HP/balance claim.

Complete report/payload verify-only, Python syntax and evidence ZIP CRC/bytes/SHA checks PASS. Diagnostics: LOAD original/target16 each, original walk2769, target accept2805; other14 cases0. Root cause unresolved, logs preserved; bounded functional PASS is not diagnostic-free full regression.

## Canonical result

- `research/confirmed/SFC_UNIT9_SHERYL_COUNTER_A_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_COUNTER_A_2026-10-03.json`
- `tools/unit9_sheryl_counter_fixture.py`
- `tools/unit9_native_approach_probe.lua`
- `tools/unit9_sheryl_counter_replay.py`

Private evidence: `RS1_UNIT9_SHERYL_COUNTER_A_EVIDENCE_2026-10-03.zip`,16,348,032 bytes/421 entries/SHA-256`d01446de71be3d11164f81fbdd640fc4d2f602781b9aa89d572e4a885ea0d459`. Contains formal raw evidence, source SAVE/state/provenance and tools; excludes ROM/core/runner/home/exploratory runs.

## Reproduction

```sh
python repo/tools/unit9_sheryl_counter_replay.py \
  --poc inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/private/connection_probe_2026-09-23.sfc \
  --wsc inputs/original.wsc --sfc inputs/original.sfc \
  --state work/native_menu_save_runs/stage0_slot1_target/final.mss \
  --sram work/native_menu_save_runs/stage0_slot1_target/save_1_return.sram \
  --core inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/runtime/MesenCore.so \
  --runner runtime/mesen_sfc_input_runner --work work/native_counter_runs
```

For a new native execution use a new non-existing work directory. Evidence ZIP includes source state/SAVE and preceding native-menu-save report. Recreate exact source paths from `sources/source_state.mss` and `sources/source_saved.sram` when verifying the recorded job identities. Recreate remaining raw paths from `native_counter/`; provide/regenerate ROM/core/runner at recorded paths. Add `--verify-only` for complete report/payload verification. `--resume` accepts only matching completed jobs.

## Stop and next bounded work

This map02 counter-A task stops here. Next: verify the existing mapAA Sheryl pub placement/counter distance/A entry and return against the original native field, then implement only a demonstrated required mapAA extension if needed. Do not assume the row56 map02 helper already supports mapAA. Party/other-pub breadth remains unverified.

Recommended: **GPT-6.1 Sol / High**. Existing NPC lookup, counter-entry helper and comparison methods are established; another map's placement/native input path still requires tracing. Direct-path model selection remains the user's choice; no model setting is claimed.

Other interruption/protection, Magic Island/Emerald integration, Song30 in-game routing, production RAM/hook conversion and final regression remain open. Unit10 still needs separate explicit approval.

## Successor — 2026-10-03

The next mapAA placement/counter/A/return task above has completed bounded PASS. Original warp06CD builds5E:08; native walking reaches62:05/down, then A when Sheryl62:07 is ahead across counter62:06. Existing helper adds only that mapAA condition, preserving map02. Twenty-one exits0 and complete verify-only PASS include native victory return62:05, walking62:04 and nonduplicating revisit. Current checkpoint is `checkpoints/UNIT9_SHERYL_MAPAA_2026-10-03.md`; next is the reviewed Magic Island/Emerald required-path SFC connection. Original-side diagnostic root causes and other-pub/party breadth remain open. This map02 report remains the historical result.
