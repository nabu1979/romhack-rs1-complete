# SFC Unit 7 persistence/runtime validation — 2026-10-03

Status: **PASS for the approved Unit 7 exit condition.**

This record completes bounded runtime validation for the Unit 7 RAM / flags / save-impact table. It does not perform full official event integration; that remains Unit 9. It does not authorize Unit 10 final implementation.

## Inputs and runtime identity

Original SFC Rev.1 ROM:

- bytes: 1,048,576
- SHA-256: c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b

Private Unit 6 PoC/state:

- PoC ROM SHA-256: b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749
- savestate SHA-256: d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839
- handoff manifest: 633/633 listed payload size/hash checks passed

Recovered historical Linux runtime:

- MesenCore.so SHA-256: 15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57
- headless runner SHA-256: 2a73052887a03dd111a19f6561c2828ca6f4ee16c94f1e85200e0429d3d6a743

These runtime identities match earlier project checkpoints.

Public replay tools:

- tools/unit7_persistence_runtime_replay.py
- tools/unit7_persistence_runtime_probe.lua
- tools/unit7_init_runtime_probe.lua
- tools/unit7_consumer_runtime_probe.lua

Machine-readable result:

- research/evidence/UNIT7_PERSISTENCE_RUNTIME_2026-10-03.json

## Final Unit 7 storage table

| Class | Selected storage | Meaning / lifetime |
| --- | --- | --- |
| persistent official progress | event flag B8, WRAM $10F9 high nibble | native SAVE/LOAD; values 0..3 |
| adjacent original/control nibble | event flag B9, WRAM $10F9 low nibble | preserved independently |
| transient battle / selector context | 7F:FF00..FF0F | never saved; cleared at lifecycle invalidation |
| transient overlay scope | 7F:FF10..FF11 | never saved; cleared at root end / abort / load / reset boundaries |

The former PoC parent backup 7F:FF20..FF40 plus valid mark FF41 is not part of the final Unit 7 allocation. Later Unit 6 evidence established that the required one-level parent survives in original execution slots and ordinary A154/A168 unwind is sufficient.

## B8 encoding

- 0 = PRE_SHERYL
- 1 = SHERYL_DONE
- 2 = MAGIC_RETURN_READY
- 3 = MAGIC_DONE
- 4..15 = reserved / invalid

The reviewed required path is ordered because Magic Island explicitly requires Diamond E4, which belongs to the Sheryl/Sheraha reward path before Magic Island return/completion. The refusal-side WSC C0=1 therefore does not require another SFC persistent milestone and leaves progress at1.

## Native SAVE / LOAD matrix

The bounded fixture reuses the original routine entries already used by Unit 6:

- SAVE entry: 00:8652
- LOAD entry: 00:8797
- synthetic RTS return: 00:8FFF

For B8 values0,1,2,3, both original ROM and the PoC were run: **8 persistence cases total**.

Before SAVE, B8 was stored in the high nibble of $10F9 and adjacent B9 was set to sentinel D.

After SAVE:

- SRAM slot +0x8F9 contained exactly 0D, 1D, 2D, or3D;
- recalculated native checksum matched the stored checksum;
- terminator remained CD CD.

Before LOAD, live $10F9 was deliberately changed to E4.

After LOAD, all8 cases restored the exact saved byte. B8 restored, B9 remained D, and the routine returned success with A low=FF.

Therefore B8 round-trips through the existing native save format without SRAM-format extension and without corrupting B9.

## Transient invalidation during LOAD

Before each LOAD, nonzero fixture data was placed in 7F:FF00..FF11 and adjacent FF12 was set to96.

Original-ROM controls retain the fixture values, as expected because original LOAD does not know the added state.

The PoC LOAD path clears the selected transient range while preserving FF12=96.

The historical PoC also clears legacy FF41. That does not make FF41 part of the final Unit 7 allocation.

## Initialization runtime check

A bounded direct call to original initialization routine 00:818A was run after setting $10F9=AD.

At the synthetic return boundary the original routine had changed it to00.

This dynamically confirms the selected event flag starts at B8=0 / PRE_SHERYL on the reviewed original initialization path.

## Consumer boundary fixture

A separate 52-byte bounded 65816 classifier was placed only in an expanded test ROM at 30:8000.

It emits:

- bit0: Sheryl completed (stage >=1)
- bit1: Magic return-ready (stage ==2)
- bit2: Magic completed (stage ==3)

Observed:

| B8 | mask |
| ---: | ---: |
| 0 | 00 |
| 1 | 01 |
| 2 | 03 |
| 3 | 05 |
| 4 | FF |
| 15 | FF |

Reserved values fail closed. B9 remained D.

Consumer fixture ROM SHA-256:

e46b3edf59add5e2c16629d5282a96b2879d3851f188f8ff0429a0aa86a739cf

This classifier is a verification fixture, not the production event implementation. Actual Sheryl/Magic Island event wiring remains Unit 9.

## Static evidence retained

This runtime result is combined with:

- research/confirmed/SFC_UNIT7_PERSISTENCE_BOUNDARY_2026-10-02.md
- research/confirmed/SFC_UNIT7_FLAG_ALLOCATION_STATIC_2026-10-03.md
- research/confirmed/SFC_UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.md

Those records retain the bounded original-use/collision evidence. This result does not claim every indirect dispatch in the whole game has been exhaustively enumerated.

## Reproduction result

The standalone checker was executed against a generated run tree and then again with --verify-only.

Result:

- persistence cases:8
- initialization cases:1
- consumer cases:6
- runner target exit codes: all0
- checker status: PASS Unit 7 bounded runtime persistence/init/consumer validation

Mesen emitted mz_zip_writer_add_file() failed! on process shutdown in this container. Target runs still returned zero, and the checker found no bad argument, Lua traceback, or assertion failure. The diagnostic is recorded rather than hidden.

## Unit 7 exit evaluation

The approved Unit 7 exit requires persistent official state and transient metadata to be separated, save/reload and initialization to be tested before final placement, and required revisit/return/completion semantics to be demonstrated within the unit boundary.

Those conditions are satisfied within the recorded bounded scope:

- B8 selected and runtime round-trip validated;
- B8 zero initialization dynamically validated;
- adjacent B9 preserved;
- transient 7F:FF00..FF11 selected and load invalidation demonstrated;
- obsolete parent-backup allocation removed;
- Sheryl / Magic return / Magic completion semantics bounded and reserved values fail closed.

**Unit 7: PASS / completed 2026-10-03.**

Full official event implementation, menu-level save-flow integration, end-to-end regression and protection remain Unit 9/10 concerns, not reasons to keep Unit 7 open.
