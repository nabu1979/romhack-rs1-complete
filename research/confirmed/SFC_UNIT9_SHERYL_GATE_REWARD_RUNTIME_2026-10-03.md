# SFC Unit 9 Sheryl gate / reward runtime — 2026-10-03

Status: **PASS for the bounded gate/reward component. Unit 9 remains in progress.**

This record validates the SFC-side inventory and persistent-state semantics needed by the official Sheryl/Sheraha route. It does not complete the dialogue choice, battle wiring, Magic Island integration, Song30 in-game routing, menu-level save flow, or the full Unit 9 regression report.

## Item identity used by the official route

The reviewed WSC/SFC primary analysis already established that the SFC Rev.1 data contains:

- item `E4` — Diamond
- item `E8` — Emerald

and the official Sheryl prerequisite enumerates:

`26 / E0 / E1 / E2 / E3 / E6 / E9`

The Rev.1 equipment-performance table contains the compared stone records at the same `E0..E9` indices. Therefore the Unit 9 gate uses these original IDs rather than the duplicate display names exposed elsewhere by the save-viewer name table.

## Original SFC possession-search geometry

The original routine beginning at `00:B450` was rechecked directly in the Rev.1 ROM.

Its bounded search structure is:

- party count from `$119D`;
- 15 two-byte equipment records per party member;
- first party equipment base `$0045`;
- next party block separated by `$80`;
- after party equipment, common inventory from `$101D`;
- common inventory search count `$3E = 62` records.

The reviewed byte slice `00:B450...` has SHA-256:

`de307814d2f52bf25912d727177ec38fe306642dec1e0ae85d99af6f212506fa`

The bounded helper mirrors that geometry. It does not treat the two physical records after the original 62-record common search as valid free capacity for this gate.

## Public reproduction tools

- `tools/unit9_sheryl_gate_reward_fixture.py`
- `tools/unit9_sheryl_gate_reward_probe.lua`
- `tools/unit9_sheryl_gate_reward_replay.py`

Machine-readable result:

- `research/evidence/UNIT9_SHERYL_GATE_REWARD_RUNTIME_2026-10-03.json`

The generated fixture is only a validation ROM.

Fixture identities from the executed run:

- fixture ROM SHA-256: `45164e53e857fa170786acaa154e7097b4187cccd2c0d96a95ab2c2560d4548f`
- helper code SHA-256: `c244f87519ff69c43c0924b51706bdf3b3705e807dabbe0cb8d6557dfd132254`
- helper bytes: `259`

## Seven-stone gate runtime cases

B8 was initially zero and B9 was held at sentinel `D`.

PASS cases:

- all seven IDs in common inventory -> eligible;
- all seven IDs equipped across the current party member's equipment records -> eligible;
- inventory/equipment mixed -> eligible.

Each required ID was then removed independently:

- missing `26` -> ineligible;
- missing `E0` -> ineligible;
- missing `E1` -> ineligible;
- missing `E2` -> ineligible;
- missing `E3` -> ineligible;
- missing `E6` -> ineligible;
- missing `E9` -> ineligible.

A full-capacity boundary was also exercised:

- original common records 0..61 filled;
- physical records62/63 left `FF FF`;
- all seven stones placed in equipment;
- result -> **ineligible** because the original search/allocation boundary is 62 common records.

The helper's DP scratch bytes were seeded with `2A=A6`, `2B=5D` and restored to those values after the searches.

## Completion/revisit gate

With B8=1, the gate returns the completed/revisit classification without requiring the seven stones again.

This matches the Unit 7 progress contract:

- B8=0 — pre-Sheryl;
- B8>=1 — Sheryl reward/completion already established.

The exact revisit dialogue/event segment remains separate Unit 9 integration work.

## Diamond reward runtime cases

The bounded reward helper uses the first free original common inventory record.

### Stage0 + free slot

Result:

- insert item `E4`;
- count `01`;
- B8 high nibble `0 -> 1`;
- adjacent B9 low nibble remains `D`.

PASS.

### Stage0 + original62 records full

Result:

- no item write;
- B8 remains0.

PASS.

### Stage1 + free slot

Result:

- no duplicate reward;
- B8 remains1.

PASS.

## Current Unit 9 consequence

The Sheryl-side state/inventory contract can now be treated as fixed for the next integration step:

1. gate on B8 first;
2. if B8=0, require `26/E0/E1/E2/E3/E6/E9` across party equipment + original common inventory;
3. require one free original common record;
4. only the accepted/battle-victory route may award `E4,count1`;
5. award transition sets B8 to1 while preserving B9;
6. completed/revisit route must not award or battle again.

Still open:

- actual two-choice accept/cancel UI and control flow;
- exact placement of the gate in the existing Sheryl field-dialogue skeleton;
- victory-only reward wiring;
- defeat/abort behavior;
- official revisit text;
- Magic Island/Emerald flow;
- Song30 in-game transfer/selection;
- menu-level save and end-to-end regression/protection.

**Unit 9 remains in progress.**
