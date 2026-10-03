# Unit9 checkpoint — Native menu SAVE / title LOAD — 2026-10-03

## Current verified boundary

Base main: `d80d8e45e181fa0a983ff03a62c462ec35028f35`. Bounded gameplay-menu SAVE/title LOAD PASS; Unit9 is still in progress.

The user's adopted SFC escape behavior is fixed: ordinary ID7D permitted, nonvictory/no reward/context end/field return. The old escape-suppression investigation/WSC F7 connection step is cancelled and must not be resumed.

Four main combinations (escape-derived B8=0 slots1/2/3; native-reward B8=1 slot1), each paired with original SFC, preserve B8/B9, common inventory, equipment, position and saved SRAM. All selected-slot checksum/terminator checks pass. Eight main processes invoke SAVE once, ten preview/actual LOAD calls, zero extra award/storage; final field/context closed. Four pairs match CPU/live stack and other WRAM at44 return boundaries, with only documented used-stack differences. Two save-cancellation controls and two post-LOAD fresh conversations pass. Native victory preparation uses approved current50/max40000 fixture and no forced victory/progress/reward.

Fourteen formal processes exit0/no Lua exception. Complete report/payload `--verify-only`, Python syntax and ZIP CRC/size/SHA checks pass. Original slots2/3 report25,709 uninitialized-read diagnostics each versus target16; the asymmetry is unresolved and retained. Main slot1 pairs report16 each, other preparations/cancel/reentry0. Exact stack exceptions remain in evidence; the functional PASS does not claim diagnostic-free full regression.

## Canonical result and tools

- `research/confirmed/SFC_UNIT9_NATIVE_MENU_SAVE_2026-10-03.md`
- `research/evidence/UNIT9_NATIVE_MENU_SAVE_2026-10-03.json`
- `tools/unit9_native_menu_save_probe.lua` — restore then normal input/console reset and read-only observers
- `tools/unit9_native_menu_save_replay.py` — deterministic fixture, native victory preparation, paired cases and full checker
- Existing reward preparation and LOAD reentry observers remain byte-identical.

Fixture SHA-256 `597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`,2 MiB; ROM changes/allocation0. Inputs are pinned in machine evidence. Private evidence `RS1_UNIT9_NATIVE_MENU_SAVE_EVIDENCE_2026-10-03.zip` SHA-256 `2496cae9970194b75ae3e5f7378ba6030103315389b7ea438e199f7c1218f40b` (44,771,658 bytes).

## Reproduction

```sh
python repo/tools/unit9_native_menu_save_replay.py \
  --poc inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/private/connection_probe_2026-09-23.sfc \
  --sfc inputs/original.sfc --wsc inputs/original.wsc \
  --escape work/native_escape_runs_v2/escape/final.mss \
  --accepted work/native_accept/final.mss \
  --core inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/runtime/MesenCore.so \
  --runner runtime/mesen_sfc_input_runner --work work/native_menu_save_runs
```

New execution uses a new non-existing work directory. The escaped and accepted states come from the preceding verified native paths, not synthetic progress seeds. For verification of this recorded run, preserve exact original paths and add `--verify-only`. ROM/core/runner are excluded from private evidence and must be supplied/regenerated at their recorded paths. `--resume` reuses only exact matching completed jobs. Independent controls run in separate processes/homes.

## Stop and next bounded work

The menu-SAVE task stops here. Next bounded work: verify the normal field approach/contact/A route into Sheryl at map02, distinguish fixture-prepositioned interaction from actual approach, and check denied/accepted/cancel/revisit context lifetime and original delegation as applicable. Start with the known map02 source; do not reopen escape suppression.

Recommended model: **GPT-6.1 Sol**, reasoning **High**. Native input/source fixtures and comparison methods are established, but movement/contact/event entry and their state transitions need runtime tracing. The user chooses the model on the direct path; no model setting is claimed here.

Other interruption/protection, broader world/party coverage, native Magic-event persistence, Magic Island/Emerald integration, Song30 in-game routing, production RAM/hook conversion and final regression remain open. Unit10's separate explicit approval boundary is unchanged.

## Later successor (2026-10-03)

The map02 counter-A approach task above has since completed its bounded PASS. The old43:54 placement was inside the counter; user-fixed operation is outside next to Hawk/up-facing/A when moving Sheryl is ahead across the counter. New one-time saved-position fixture/native LOAD and native approach/victory return/walking are confirmed, with a map02-only counter NPC lookup hook. Current checkpoint is `checkpoints/UNIT9_SHERYL_COUNTER_A_2026-10-03.md`; next bounded work is mapAA placement/counter/A/return. This SAVE report remains the historical SAVE/LOAD result, not a normal-walking claim for its original43:54 position.
