# SFC Sheraha victory cleanup / artificial-return isolation — 2026-09-23

Reviewed: 2026-09-27

## Source identity
- report size: 4,298 bytes
- report SHA-256: `e492c3e50da8850577413f2e6a4297845adb2d18c3b851aef68a4a329319145d`
- checkpoint ZIP size: 609,477 bytes
- checkpoint SHA-256: `615abc9691543a94db70adcd9d82ffd0c27623dcea4f2df125d43bf1a2724e24`
- entries: 25
- expanded total: 690,591 bytes
- ZIP CRC: pass

## Main conclusion
A bounded Sheraha victory fixture reaches:
`dedicated battle -> multiple actions -> enemy HP0 -> enemy removal -> original battle cleanup -> added-context clear`.

The pale single-color screen after battle is not specific to Sheraha: original enemy6D defeated from the same artificial context reaches the same original VM termination point and same final screen. No evidence from this fixture justifies a Sheraha-specific victory-return repair.

## Sheraha victory fixture
One-time setup:
- enemy current HP50 / maxHP40000,
- hero HP999,
- boosted hero stats/proficiency,
- private seed `00:06`.

After setup only controller input is used.

Observed:
- Drain hero999->830, enemy50->219,
- sword enemy219->103,
- next-turn Blizzard hero830->363,
- sword enemy103->0,
- enemy removed and maxHP becomes0,
- original cleanup `02:C001`,
- added context clears,
- VM reaches `1D:807B`.

This is not a full40000-HP depletion run.

## Original-enemy control
A comparison ROM changes the added enemy-ID source F5 -> 6D, apart from checksum maintenance.

The 6D run also:
- reaches HP0/removal,
- executes cleanup,
- clears added identity,
- reaches `1D:807B`,
- settles on the same pale cyan frame.

Original `1D:807B` contains event opcode `1F`, which ends the script through the original event executor.

The strongest interpretation is that the artificial starting context has no normal field caller to resume. The next reviewed artifact directly supplies that caller context and confirms field return.

## Later resolution
See `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md`.

## Limits
Artificial late-battle fixture; no full40000 depletion, not all actions/statuses, and official conditions/reward were still unconnected here.
