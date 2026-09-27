# SFC loadout capacity checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- file: `SFC_loadout_capacity_checkpoint.zip`
- size: `293,215 bytes`
- SHA-256: `02a1b20883f565a9a5b134f4a424300f32f49c4399f399960aae52283489d74b`
- entries: `23`
- expanded total: `586,970 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 21/21 match

## Review result

Accepted as **Unit2C partial evidence**.

Confirmed:

- SFC loadout/equipment-like capacity = 7 pairs,
- SFC spell/school presence capacity = 5 pairs,
- natural ID7D encounter reaches the original native loadout reader,
- natural ID7D loadout bytes are read from `1E:9D9B`,
- item counts alone do not require globally fixed-length enemy conversion.

Inherited WSC extraction, not re-read this unit:

- Shelah non-FF loadout pairs = 6,
- spell-side pairs = 5.

Not confirmed:

- WSC/SFC spell semantics equivalence,
- action candidate equivalence,
- action probability equivalence,
- optional-prefix translation,
- F5 collision safety.

Important F5 fact:

- F5 has an existing loadout pointer `1E:A05A`,
- equipment count5,
- existing 10-byte loadout body,
- therefore F5 is not globally blank merely because other visible fields are empty.

## Dynamic run

Source state:

- `analysis/work/aisha_battle/rescue_new_contact/last.mss`
- size: `130,248 bytes`
- SHA-256: `aff467be0a63ab4cc4a2701093ca1271c49878badf2507ebd4de37a79568f4a8`

Run:

- normal Up input frames2..34,
- total480 frames,
- no artificial ROM/CPU/HP/flag writes,
- target load at frame3038,
- normal stop frame3184,
- exit code0.

## Historical-plan correction

The old Aisha follow-up "verify rematch party UI/input" is withdrawn as a required next unit.

A generic normal-loss/title test is also not inserted as a prerequisite for Shelah. Target-loss behavior should later be tested against the WSC-confirmed fixed-battle specification.

## Repository-native evidence

- `research/confirmed/SFC_LOADOUT_CAPACITY_2026-09-12.md`
- `research/evidence/SFC_LOADOUT_CAPACITY_2026-09-12.json`
- `tools/sfc_loadout_layout_evidence.py`
- `tools/sfc_loadout_trace.py`
- `tools/sfc_loadout_observer.lua`
- `checkpoints/SFC_loadout_capacity_2026-09-12/rom_reads.tsv`

Unit2C remains **in progress**.

The old Work proposal to continue into the five WSC spell pairs is not automatically executed.
