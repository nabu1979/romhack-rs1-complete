# SFC HP copy-path checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_HP_copy_path.zip`
- Size: `4,613 bytes`
- SHA-256: `4fd16c351bd8597d02e963e83ee937446d413cfc3c9a35719fc7481ec41e9354`
- Entries: `4`
- Expanded total: `8,324 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

## Review result

Accepted with evidence levels separated.

### Confirmed

- enemy record pointer = enemy index ×16 + base8A08 under bank1E,
- first record word is copied unchanged to `7F:600E`,
- the same source word is copied unchanged again to `7F:6010`,
- `27 96` is pointer1396 increment, correcting the previous read-operation hypothesis,
- no 32767 clamp/saturation is present in this bounded local copy sequence.

### Strong inference

- `600E` = current HP,
- `6010` = maximum HP.

### Still unknown

- current/max HP roles not yet semantically closed,
- damage subtraction,
- healing/max-HP behavior,
- defeat/zero judgment,
- signed/range handling downstream,
- HP40000 safety,
- SFC safe upper limit.

## Source identities

- report: `2d0420a4361a327348e88ac6fe5424e4f6e5d723ff361fc4a1c8e6692860ae06`
- script: `913e197ece4e8cf3cbcc4c3d57a59ff0fa7ffa5234ac9f00aace3d43eed8c4bc`
- JSON: `d3ecee053cf98862b14148e2ac5550fdab9236232359f3255c7c20d282cf7123`

## Repository-native evidence

- `research/confirmed/SFC_HP_COPY_PATH_2026-09-12.md`
- `research/evidence/SFC_HP_COPY_PATH_2026-09-12.json`
- `tools/sfc_hp_copy_evidence.py`

Unit2A remains in progress.

The old Work request to continue into damage/defeat tracing is not treated as a current user instruction.
