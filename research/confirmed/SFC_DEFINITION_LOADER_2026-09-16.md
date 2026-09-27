# SFC expansion-ROM definition loader -> dedicated AI — 2026-09-16

Reviewed: 2026-09-27

## Source identity

Report:
- file: `SFC_definition_loader_2026-09-16.md`
- size: `7,371 bytes`
- SHA-256: `6de01ec834c9b2411aaef4c244bb5ed78e87625076609f0ef0d3fca4b409be67`

Checkpoint ZIP:
- file: `SFC_definition_loader_checkpoint_2026-09-16.zip`
- size: `1,438,389 bytes`
- SHA-256: `26cd6c2364247be25c39073f57318b9bf082d373975c0e0d7d9e1b2f0c38da36`
- entries: `55`
- expanded total: `1,632,420 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 54/54 listed payload hashes match
- ZIP report equals separately supplied report byte-for-byte

ROM identities:
- SFC Rev.1: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- WSC: `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

Probe ROM:
- SHA-256: `9cac45fb5659c48b20bd6ee658dae0832adecb55c5ebef4a05451ead821ee2e6`

No finished Sheraha record, production formation, natural encounter or full WSC enemy conversion was created.

## Main conclusion

A scoped 15-byte definition in expansion ROM can initialize the action-relevant Sheraha fields after original SFC actor initialization and feed those fields into the already validated dedicated selector.

A single integrated PoC run reaches:

`synthetic added event -> original battle startup -> actor initialization -> expansion-ROM definition read -> AI input -> Whirlpool 81:07 selection`.

The test still changes the actor enemy ID from6D toF5 in RAM once at actor-initialization time.

Therefore this is **not yet a production enemy-formation/creation path**.

## Why a dedicated reader is used

The original SFC equipment/spell loader embeds data bank1E in its instructions.

A pointer-only redirect cannot make that original loader read expansion-bank definitions.

The PoC therefore changes the native actor-initialization tail at:

`09:F3B4`

to call a scoped reader at:

`21:9000`.

The reader runs after the active added-battle context has already been established and is intended to run once during initialization, not on each AI turn.

In the integrated run, the reader executes exactly once.

## Expansion-ROM definition

Definition location:

`22:8100..810E`

Payload:

`40 9C 50 64 09 A8 B1 A8 55 A8 41 A8 00 A8 48`

The payload is derived from WSC enemy F5 record at file offset `0x1F2648`, but it is a dedicated action-data format, not a transformed SFC16-byte enemy record.

Fields:

| bytes | meaning | value |
|---|---|---|
|00-01|HP|40000|
|02|intelligence-equivalent stat|80|
|03-04|only equipment action|64:09 / Drain|
|05-0E|five spell pairs|A8 B1 / A8 55 / A8 41 / A8 00 / A8 48|

The fourth spell pair applies the already validated cross-version conversion:

`28 00 -> A8 00`.

## Expanded SFC actor state

For a valid target, the reader initializes:

- current HP =40000,
- max HP =40000,
- base/current intelligence-equivalent locations =80,
- equipment action slots:
  - first `64 09`,
  - remaining seven pairs `FF FF`,
  - action count1,
- current mana10 bytes:
  `00 28 00 28 00 28 00 28 00 28`,
- max mana10 bytes:
  same,
- learned bits10 bytes:
  `00 B1 00 55 00 41 00 00 00 48`.

This covers only fields needed by the current selector/execution path.

Not loaded in this checkpoint:

- five WSC armor entries,
- remaining stats,
- resistances,
- image/graphics data,
- name/text data,
- complete WSC enemy record semantics.

Unspecified actor state remains whatever the original fixture initialization produced.

Therefore the initialized enemy is not claimed to be full WSC Sheraha.

## Target gate / original protection

The reader requires the reviewed added-battle identity plus current actor F5.

Checks include:

- active mark A5,
- definition01,
- actual battle selector09,
- request-time selector09,
- pending request00,
- handoff-live00,
- actor enemy ID F5,
- actor work area in enemy bank7F:7000..7FFF,
- actor work pointer aligned on a 0x100 boundary.

If any gate fails, no action-data definition is expanded.

The only new edit in original1MiB semantics for this unit is the4-byte actor-init tail hook at `09:F3B4`; checksum/header build changes are mechanical.

Original enemy-data region:

`0xF0000..0xFFFFF`

remains byte-identical to the prior selector probe.

Original F5 is therefore not globally replaced.

## Eight loader-boundary cases

The suite compares the previous selector ROM against the definition-loader ROM from the same actor-init endpoint.

Cases:

1. valid target F5,
2. original enemy6D,
3. F5 without active added context,
4. wrong definition,
5. wrong actual battle selector,
6. pending request still present,
7. handoff still live,
8. wrong request-time selector.

Result:

- valid case: action-relevant fields are replaced by the expansion-ROM definition,
- seven fallback cases: full256-byte actor work area is byte-identical to the previous ROM,
- all eight cases: return A/X/Y/DP/DB/P/SP and16-byte battle-context region match the previous ROM,
- valid-case actor changes stay within the field ranges explicitly written by the reader.

This is a local init-tail comparison, not whole-RAM/timing equivalence.

## ROM-loaded state -> AI

From the valid loader result, the run continues without rewriting HP/action/mana/masks from Lua.

At AI entry after150 frames:

- actor/work ID F5,
- HP40000/40000,
- stat80,
- current mana `00280028002800280028`,
- learned bits `00B10055004100000048`,
- actions `6409FFFFFFFFFFFFFFFFFFFFFFFFFFFF`,
- action count1.

The reader does not run again.

The selector chooses:

`81:07` — Whirlpool.

## Single integrated run

The combined run begins at an artificially positioned event0800 resolver entry and then runs without further CPU-position changes.

Timeline:

- frame0: synthetic event0800 resolver entry,
- frame106:
  - actor work area is known as7000,
  - Lua changes only that actor's enemy ID `6D -> F5`,
  - definition reader runs once,
  - all15 bytes at `22:8100..810E` are observed being read,
- frame142:
  - return from original battle startup,
  - HP40000 and active context retained,
- frame270:
  - AI entry/selection,
  - ROM-expanded mana/masks/action data used,
  - Whirlpool `81:07` selected.

After the one ID override, Lua does not write:

- HP,
- intelligence,
- mana,
- learned bits,
- equipment action,
- selector RNG result.

Private RNG changes from startup `23:0C` to `52:0F`.

For rank0/stat80/initial mana, action and final private RNG match the reviewed WSC model.

The run stops before Whirlpool target/effect execution.

## Validation result

`validation.json`:

- status: `PASS within scoped action-data definition`,
- valid loader cases:1,
- unchanged fallback cases:7,
- register/context matches:8,
- ROM definition bytes observed:15,
- combined event-to-selection:true,
- combined frames:270,
- selected action:`81:07`,
- private RNG end:`52:0F`,
- native loads in combined run:1,
- original enemy data unchanged:true,
- fixture enemy-ID override:true,
- complete WSC enemy conversion:false.

## Remaining work

This checkpoint closes the local question:

> can action-relevant Sheraha inputs be supplied from expansion ROM at actor initialization and then consumed by the dedicated selector without per-turn Lua field injection?

Answer: yes, within the scoped definition.

Still unresolved:

- replace the RAM ID override with a real added formation/enemy-generation route,
- full Sheraha stat/armor/resistance conversion,
- final image/name/graphics data,
- natural intended event route,
- execution of the selected Whirlpool in the integrated run,
- broader action/effect/WSC equivalence,
- victory/loss/post-battle flow,
- final RAM allocation and PRNG policy.

Unit2C remains **in progress**.
