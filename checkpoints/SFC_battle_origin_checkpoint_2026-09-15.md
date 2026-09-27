# SFC battle-origin handoff checkpoint — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- size: `7,590 bytes`
- SHA-256: `4d360127e60eb58e6f9ae810f3e46b8ee053877673642b20289ea79a683337e6`

ZIP:

- size: `647,144 bytes`
- SHA-256: `67e4346952b9d8a4c3cb5c4a39d35844f82ef661623de53d407adb33c481bb1b`
- entries: `22`
- expanded total: `679,829 bytes`
- ZIP CRC: pass
- ZIP report equals separately supplied report byte-for-byte

## Review result

Accepted as **Unit2C added-event -> battle-origin handoff PoC**.

Confirmed:

- synthetic added event0800 is recognized only on exact resolver match,
- pending request is armed only when event-slot/bank/cursor/end/command checks match,
- original field native handling still executes,
- unrelated internal `01:8005` call does not consume the request,
- battle-start wrapper revalidates origin and consumes request once,
- valid request becomes active context before original `02:8000`,
- active context remains at VM80E2 after original startup return,
- mismatch/reuse conditions fail closed in the tested cases,
- cleanup/load/alternate start clear the full candidate block,
- 22/22 guard/cleanup cases pass,
- 20 delegate-entry register checks pass,
- 22/22 neighbor checks pass.

Not confirmed:

- natural intended Sheraha event path,
- dedicated Sheraha AI integration,
- final RAM reservation,
- final event/context IDs,
- all battle exits/aborts,
- multiple/nested added-event support,
- full RAM/timing equivalence.

## Validation

`validation.json`:

- integration: PASS
- guard_cases: 22
- register_entry_checks: 20
- neighbor_checks: 22
- production_implementation: false
- global_ram_availability_proven: false

## Key source hashes

- build_probe.py: `ba5096874a11e9d9b407471ff3de2408cebfeff2a3b56864ecd97689bba1bcd0`
- integration.lua: `cac803e92f0cb6c0577707b06cb33957cf560a1fa14037bcb2231ee592bec127`
- integration.tsv: `f18ed4428a7689682012080983aae72b92b06685ff0d2230c063a144c809e69d`
- guards.lua: `ec2f4a5c75a7c4ca303cdd5998e85947df8e5b4abed81c6294b2782bbaa8021d`
- guards.tsv: `9f2945151fe21a506eafdaeaf5bf08e62e01ac8e395a17477c9499f132c0eec3`
- verify.py: `9c34844eed4e50409fe7687f53a8dc0c6b08ed725d13e22c7298236bd0601446`
- validation.json: `1626516bcf2df19d54b356bdc850b90d1e57cf579a0eb692d8b6478bdb9aa0a6`
- manifest.json: `d878cd0196ac906dac6de9861a671b4320f864d7302f7b11fe428008233b5f2c`

## State identities

- `field_bridge_entry.mss`
  - 158,329 bytes
  - SHA-256 `362a0ed0286618c4e57032caa31b7a61233d09eda59e34fa96faa92154e2271b`
- `battle_bridge_entry.mss`
  - 157,370 bytes
  - SHA-256 `524ca0732c70d3d51130e615f2aeff9c0bca479898216a74720c17111f39bafd`
- `after_startup.mss`
  - 166,396 bytes
  - SHA-256 `fb07c149d66ef4d533bd3b3da458f5e5ea8f7d612fa54595fb61087e8522682f`

Binary states are not stored in GitHub.

## Probe ROM identity

Generated non-release origin handoff probe:

- SHA-256 `5c5df023a01bd7f90b4e46eaf9928c79afa4ae24e91a528fe5d4abfbd6d85fc8`
- size: 2 MiB experimental extension.

Probe ROM is not stored in GitHub.

## Reconstruction note

The source unit had to reconstruct missing unsaved work from the prior handoff/resume record.

The checkpoint's rerun logs are the evidence reviewed here.

This reconstruction history is retained so a later reader does not mistake the current files for uninterrupted preservation of the original transient work directory.

## Unit state

Unit2C remains **in progress**.

The source's next-step proposal to integrate the dedicated Sheraha AI is historical workflow text and is not automatically executed.
