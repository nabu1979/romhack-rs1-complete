# SFC Aisha defeat / rescue checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_Aisha_defeat_rescue_checkpoint.zip`
- Size: `2,770,391 bytes`
- SHA-256: `b55633314a72d3d8214648c8817b7e3198dead5c03ba9ec164314e7b0c373067`
- Entries: `97`
- Expanded total: `2,892,533 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 96/96 match

## Review result

Accepted as **natural original defeat/rescue/rematch-transition evidence**.

Confirmed:

- normal-input battle loss,
- HP1 -> HP0 through real battle damage,
- VM zero path `C6DA -> C6F3 -> 9902 -> C6F4 -> CF8A -> D030`,
- status byte `00 -> 20`,
- battle end / grassland return,
- no-input rescue NPC approach/join,
- Aisha HP1/50,
- joined character HP100/100,
- forced two-enemy rematch screen by frame180.

Not confirmed:

- rematch party UI correctness after battle command UI appears,
- normal rematch input acceptance,
- rematch completion,
- enemy defeat/victory path,
- generic fixed-battle return behavior.

## Environment recovery

The previously expected core file was truncated and not usable.

Recovery environment identities:

- core `6c52fdaf7c3ed8ef7060c762d005ce32c03d25efde5a2c4c09ce9c24a327a6a3`
- runner `fc891899146c3c6fa436699d5f534c6c18b00abaf6121f3a53f476ca8d3bc7e0`

Old environment identity remains historical and is not overwritten.

The recovery environment's compatibility proof is limited to this tested path.

## Evidence identities

- report: `25726e0068c941be35c40ba22cf89c1603b6fa8ce5b1f48fc4e82cae787a4ad8`
- environment.json: `5ba8a233303e2ed3dc2603d21858ec01733015124c84cf92c391d6ce0389fb9b`
- diagnostic.json: `0cb1beff765c5041d190587f39ff25837a19299ddf7b8a8c1910384d0798ba36`
- defeat control.tsv: `d34f79db8bb68acfd5b63928bdc2d49459b78d2fd2fe608952f5fbc416bc46c4`
- rescue sequence.tsv: `054c28cd2708b21b208bcd099db74d4887f6eb33d79db0961cb11942e631a6ec`
- montage.png: `a96dde094cd316bf45374165fe74187e6e7bab1646197cceea4fe9ade31614c9`
- auto Lua: `02193a99d80a450f121eb582605ceef2d6b23df17e52b47575d89dbe6adfbf03`
- observer Lua: `c598c7d69936c0dce57514accbc741909b71f71f62ffb270977604fd6cac398d`
- no-input capture Lua: `30d14b49a96ad4ca02c701f3c31355abb7862240fd12232ec392299fccf9c56b`

## Defeat-repetition status

The original Aisha loss/rescue series is sufficiently observed for use as a baseline.

Do not repeat deliberate losses merely to reproduce this same baseline.

## Historical next-step text

The old Work proposal to check party display/input after the forced rematch is not a current user instruction.
