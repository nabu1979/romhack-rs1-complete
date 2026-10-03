# Unit9 — Native gameplay-menu SAVE and title LOAD — 2026-10-03

## Adopted specification and scope

The user's 2026-10-03 decision is authoritative: retain ordinary ID7D escape in the SFC Sheraha fixture, then nonvictory/no reward/context end/field return. No escape-suppression research or WSC F7 connection is performed. WSC static facts and the earlier raw escape evidence remain unchanged.

The next pending task, gameplay/menu SAVE, is now **bounded PASS**. Ordinary input opens Y -> Save -> file -> Yes, returns to field, requests an actual console reset, selects title LOAD/file/Yes and resumes field. No CPU/VM/choice/progress/inventory/SRAM/result write occurs in this menu observer after source-state restore. No ROM edit or additional allocation is introduced.

## Native sources and cases

| Source | Origin | Saved slot(s) | Persistent result |
|---|---|---|---|
| B8=0 / B9=D | Previously verified actual escape field state, SHA-256 `9fc62a4452bed274e645358e310c46a1933385f7038b7b0f7a994b83672b8aca` | 1, 2, 3 | no E4; B8 remains0 |
| B8=1 / B9=D | Native acceptance/init/combat/victory/one reward/postbattle/field, regenerated here | 1 | exactly one E4/count01; B8 remains1 |

Each of the four case combinations is run on both unchanged E4 integration fixture and original SFC Rev1: **eight full SAVE/reset/LOAD runs**. Both start from the same field savestate and its existing SRAM; no synthetic SAVE seed or progress-byte edit is used.

Victory-source preparation restores the pinned native acceptance state (`f48ed798e7813502dd0d690865695612fd1c5b305c0c07e71a33eb720688ebf7`), installs the already approved equipment fixture before original battle initialization, then uses the earlier bounded nonzero combat seed (hero HP999/stats; enemy current50/max40000; RNG83/9). Native combat reaches enemy HP0 and victory cleanup, invokes award once, adds one E4/count01 and changes B8 from0 to1. The postbattle conversation naturally ends at frame1384. No HP0/result/B8/E4 is directly injected. This is preparation for persistence testing, not full40000-HP depletion/balance proof.

## SAVE/LOAD evidence

Each main case enters original SAVE `00:8652` once through the UI and returns at `00:C8A6`. The selected slot byte matches the normal input. Native SRAM writes stay in the selected0xA00 slot and original SRAM save metadata; other slots are preserved. Selected slot checksum and `CDCD` terminator pass. Saved slot B8/B9, common inventory and actual loaded WRAM agree with the source.

The original menu makes six preview LOAD calls (three before saving and three after dismissing the saved message). After reset, title LOAD makes another three previews and one actual read: **ten `00:8797` entries total**, four after reset. For these pinned sources, title LOAD initially selects the unique valid slot; no extra Right pulse is needed. The actual entry's low A byte matches the selected slot. These calls are not mistaken for ten resumed games. Actual return is `00:C8B4`, followed by95 frames to the closed field state.

Common inventory128 bytes, equipment30 bytes, B8/B9 and field position survive SAVE/reset/LOAD. Escape-derived cases retain no E4 and B8=0; reward-derived cases retain exactly one E4/count01 and B8=1. No additional award helper or reward storage is called during any main SAVE/LOAD run. The full SRAM after LOAD equals the bytes produced by native SAVE. Final depth/mode are0; FF00..FF41 is zero after original reset. This does not isolate a LOAD-only context clear.

## Original controls and cancellation

Four paired original controls compare SAVE return and all ten LOAD returns: **44 return boundaries**. At every boundary CPU registers and live stack match; all other WRAM matches. The only recorded differences are used-stack bytes, with counts `[1, 2, 3, 4, 5, 7, 8, 12, 14, 15, 18]` per boundary. Exact addresses/values are in the machine evidence. Paired native SAVE SRAM images are byte-identical. This compares original menu/SAVE/LOAD on common prepared field sources, not original Sheryl event or E4 effects.

Two target cancellation controls exercise B at the file list and Down/A for No at the save confirmation. Neither enters SAVE or writes SRAM; progress, inventory/equipment, context and field return remain correct. They use the escape-derived B8=0 source. File-list B cancellation is captured at frame500 after field return; confirmation No at frame620. Longer idle/new NPC interactions are outside these cancellation boundaries.

Two fresh conversations after actual menu-SAVE/title-LOAD start from new scope0000. Loaded B8=0 opens a fresh initial choice which is cancelled; loaded B8=1 opens the official revisit response. No battle or storage is invoked; inventory/equipment/progress remain unchanged and context/windows close.

## Reproducibility and limits

**Fourteen formal native processes** exit0: two victory preparations, eight paired main cases, two cancellation controls and two fresh conversations. No Lua exceptions occurred. Final `--verify-only` recomputes the complete report and checks all1113 raw payload identities plus job/observer/ROM/state/core/runner identities. Python syntax passes. Uninitialized-read diagnostics: all four slot1 main runs and target slots2/3 report16 each; original slots2/3 report25,709 each, whereas preparation/cancel/reentry report0. This diagnostic asymmetry is unresolved. All44 return-boundary CPU/live-stack/WRAM comparisons and paired saved-SRAM equality still pass. Counts and raw address logs are retained; PASS is limited to those explicit functional comparisons, not absence of emulator diagnostics.

The fixture remains2 MiB, SHA-256 `597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`, changed bytes0, additional allocation0. Runtime/header/runner provenance and source lineage are inherited from the preceding verified LOAD/escape work. The supplied historical core was identified, not independently rebuilt.

Private raw evidence: `RS1_UNIT9_NATIVE_MENU_SAVE_EVIDENCE_2026-10-03.zip`, 44,771,658 bytes, SHA-256 `2496cae9970194b75ae3e5f7378ba6030103315389b7ea438e199f7c1218f40b`; 1132 payload files plus manifest, CRC/size/SHA verified. No ROM/core/runner is included. Earlier exploratory menu/victory attempts are excluded.

Coverage is one recorded map02 position/one-member party. Slots2/3 are checked at B8=0; native B8=1 is checked at slot1. B8=2/3 natural Magic-event production integration, failed/corrupt LOAD, power-cut/save interruption, other interruption paths, normal approach/map/party breadth, Magic Island/Emerald, Song30 transfer/selection, production RAM/hook conversion and final regression remain open. Historical FF20..FF41 parent backup remains PoC-only; Unit7 production allocation is not reinstated. Unit9 remains in progress; Unit10 still requires separate approval.
