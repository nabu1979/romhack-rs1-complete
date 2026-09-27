# SFC WSC-AI selector checkpoint — 2026-09-15

Reviewed: 2026-09-27

## Source identity

- report size: `8,346 bytes`
- report SHA-256: `7436e1fda33464b282d3eb42dc99aeb05f58934649cff4b34e7a2ad65c8766ea`
- ZIP size: `1,152,064 bytes`
- ZIP SHA-256: `2f4eb3886ea81cf2c1e54916f0ef291ffadfe7462498349044a1cd6799e5b583`
- entries: `56`
- expanded total: `5,100,051 bytes`
- ZIP CRC: pass
- file_hashes: 55/55 match
- ZIP report equals separately supplied report

## Review result

Accepted as **local SFC execution of reconstructed WSC normal Sheraha selector**.

Confirmed:
- fixed test-action branch replaced by WSC-rule selector,
- 4138/4138 local selector cases match the model,
- 4096 canonical cases directly match prior WSC original-CPU action/final-RNG logs,
- every recorded RNG bound/result/update/call-count matches,
- isolated selector leaves common SFC RNG unchanged,
- 80/80 spell costs match WSC vs SFC tables,
- 10/10 non-target fallback cases retain original SFC action/RNG/major work state,
- startup PoC copies seed23:0C to private state without advancing common RNG.

Not confirmed:
- battle-wide RNG equivalence,
- production seed policy,
- global free-RAM status,
- real enemy-data/loadout integration,
- continuous startup->AI run,
- target selection/action execution,
- full battle equivalence.

## Important interpretation limit

The inherited labels `hp_1/hp_20000/hp_40000` do not alter HP in this selector replay.

They are not additional HP boundary tests.

## Key source hashes

- build_probe.py: `408cc10d3d47bf6d3762dd14f387d37d042ff22fde1381ac2af1f13068caac92`
- make_cases.py: `0b5ddf69da83c6b6ae6165ea42c0f377c35f9ab90b3f4b73a3fa4ec84afc30a8`
- replay.lua: `e0b38b83eb57f3519c466af33933566653c379cfba7ddaad6e43a4faf7a1dc2c`
- fallback.lua: `0e46dd61c67c16ade1ff3a53244f7ba51b6c94b565dd0aa768adf8ac16a404e8`
- integration.lua: `ccbd0307b24e61c5d4d48b0732365992b30590d19cff31ca5dc069534435879a`
- verify.py: `42ac65873e89fed2a52ef83e5e9e609f3e25bec4273d5d5807bd2cbc9e3720f5`
- validation.json: `19041d1fcc5cb59329326d6c7591fd968c993e84f3e01cfd1f26df551e059469`
- replay.tsv: `fb0acde87471f02d12f0cf2a40be8c9e7b6c46f66534b6660ab75d549713e12b`
- prior WSC seed_replay.tsv: `dcfd2bcd98a4b5b7bbceb8de73f7c126f9d5b0ac3c745000f90e898d937b5aec`
- original.tsv: `d46ab3be11c19eac71abbf4ae4090f1646075d4edda8a20ce69139702726aab1`
- patched.tsv: `b08e4575eea50a4b756381cc5933ed2a4a7041b6ee817a6b580d7fbc635a3b6e`
- manifest.json: `ae9f228efea8ddb78ac14bc531c66f528b78334c58669898a5e2a12b73dfec1d`

## Probe ROM

- size:2 MiB non-release extension,
- SHA-256: `120aa1cb60c4bc659f55e352f099d06113c7bfa3925f2a8e6d1a16187b3272d6`,
- probe ROM not stored in GitHub.

## Unit state

Unit2C remains **in progress**.

The WSC selector body itself is now locally implemented and validated. Integration remains incomplete.
