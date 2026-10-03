# Unit 9 Diamond E4 — original equipment and effect control

Executed UTC2026-10-03. Baseline main: `da85c32fa0bff8295e5062fd3b7ba54b224ba6d1`.

**PASS within the bounded E4 definition/menu/transfer/effect scope. Unit9 remains in progress.**

Evidence: `research/evidence/UNIT9_DIAMOND_E4_2026-10-03.json`.
Restart: `checkpoints/UNIT9_DIAMOND_E4_2026-10-03.md`.

## Source facts and required correction

The identified SFC Rev1 and WSC ROMs agree with the existing primary-source identities:

| ROM | bytes | SHA-256 |
|---|---:|---|
| SFC Rev1 | 1,048,576 | `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` |
| WSC | 4,194,304 | `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` |

The five-byte equipment record is at SFC file`0xEE0F4` and WSC file`0x1D5084`:

| definition | first byte | remaining bytes |
|---|---|---|
| SFC original E4 | `0D` | `01 80 01 00` |
| WSC official E4 | `1D` | `01 80 01 00` |

The difference is bit`0x10`. This is **not** a weapon/armor address-format switch. Original armor records with class00 still add the last two definition bytes to character`+66/+67`. The original equipment VM then branches on first-byte`&0x30`: class00 exits at`1D:D61E`; class10 runs`1D:D60F` and ORs definition bytes1/2 into character`+68/+69`.

Static anchors: player equipment VM file`0xED54D..0xED625`; class tests at`0xED5CB..0xED5E5`; resistance OR at`0xED60F..0xED61D`. Native original writers are`00:E0E4/E0F3`. Hashes and bounded instruction checks are in the replay/evidence.

Consequently leaving0D permits the defense increment but omits the official`01 80` resistance word. Changing only E4 to1D is necessary for the demonstrated official resistance behavior. No other seven-stone definition is changed. The previously confirmed all-stone data differences remain data facts, not proof of all effects.

## Original-menu and transfer controls

Restore the recorded map02 one-member field state. Seed only the initial common inventory and B8/B9=`0D`; leave equipment and calculated fields alone. Subsequent menu selection, item movement, menu closure, NPC conversation, choice and battle entry use native controller input.

Original equipment flow: Y opens menu; select character; choose armor; select finger for E4 or head for D3; select the first bag item. E4 is stored at character equipment record5, WRAM`004F/0050`, count1. Original inventory removal produces`FF 00`, not`FF FF`. Other inventory/equipment records are preserved.

| paired case | character`+66..+6B` after menu | native battle actor`16066..1606B` |
|---|---|---|
| original E4 | `07 27 00 00 00 00` | same |
| corrected E4 | `07 27 01 80 00 00` | same |
| original D3 | `06 27 01 00 00 00` | same |
| corrected D3 | `06 27 01 00 00 00` | same |
| E4 held in bag only, either ROM | `06 00 00 00 00 00` | no battle requested |

The`+67` value is recorded without assigning a newly inferred semantic name. The visible defense is7 in both E4 cases and6 for D3. D3 is an existing native class10 defense/resistance control. Other character bytes, equipment, inventory and progress match between paired ROMs. B8/B9 remains0D. Native acceptance enters`02:8000`, reaches initialized scoped battle`5A05`, retains enemy maxHP40000, and copies the calculated player fields unchanged.

Results:6 menu/possession cases and4 battle transfers,10 clean exits. Directly seeding equipment records before battle had not run native recalculation; that exploratory method was not accepted as equipment-effect evidence.

## Limited original effect validation

Two original spell records,12 bytes each, are byte-identical between SFC and WSC:

| command / spell ID | SFC / WSC file | record attribute word | cost |
|---|---|---|---:|
| light-school`84:00`, ID20 | `0xEE300` / `0x1D5290` | `0002` | 1 |
| Dark Web`85:06`, ID2E | `0xEE3A8` / `0x1D5338` | `0001` | 9 |

The light-school case is the **nonmatching control**, not an expected E4 immunity. The Dark Web attribute overlaps E4's`8001` resistance word.

Each paired run restores the native battle obtained above. Controlled test inputs are heroHP/max10000, one enemy spell school with power/current mana40 and its learned bit, current intelligence80, and the existing selector's work/cache plus private PRNG0:0 at its first`21:8000` entry. The unchanged selector produces the action; there is no selected-action override. No post-selection resistance or HP-result write occurs in the observer.

| effect | original E4 HP | corrected E4 HP | damage | mana after, both |
|---|---:|---:|---|---:|
| Dark Web`85:06` | 10,000→9,261 | 10,000→10,000 | 739→0 | 31 |
| light-school`84:00` | 10,000→9,641 | 10,000→9,641 | 359→359 | 39 |

Native effect processing reads actor`+68/+69` at VM`1D:C976` through original`00:E477/E486`. Damaging controls use VM`1D:C6EE` and original HP writers`00:E0E4/E0F3`. The protected Dark Web case has no heroHP write. Both commands consume their original mana cost at VM`1D:D85C` through`00:E0E4`. Equipment, bag, B8/B9 and resistance fields remain unchanged. Enemy maxHP stays40000.

Four effect runs,4 clean exits; each contains exactly one selection and one mana consumption in a bounded720-frame observation window. This demonstrates one original resistance effect and one nonmatching control. The observed739/359 amounts belong to this fixture and do not establish WSC damage-magnitude equivalence or final battle balance.

## Implementation and preservation

`tools/unit9_diamond_definition_fixture.py` wraps the current Sheryl revisit builder. Only file`0xEE0F4` changes0D→1D, with checksum/complement refresh. Actual additional changed offsets are`007FDC`, `007FDE`, `0EE0F4`: one definition byte and two checksum bytes. All remaining2MiB bytes, common equipment/effect code, prior helpers, expansion payload, music/sample/image data and other equipment records are byte-identical to the predecessor.

Output:2,097,152 bytes, SHA-256`597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`. Parent SHA-256`2e73210d552270dbcb8600ab983dd4dd4ddd65905b62f3806cc61436b662f117`. Additional expansion allocation:0 bytes. Two independent builds match.

Public reproduction tools:

- `tools/unit9_diamond_definition_fixture.py`
- `tools/unit9_diamond_definition_probe.lua`
- `tools/unit9_diamond_definition_replay.py`
- `tools/unit9_diamond_effect_probe.lua`
- `tools/unit9_diamond_effect_replay.py`

Completed menu and effect `--verify-only` checks passed. Source identity, execution identities, raw-file hashes and runtime provenance are in the evidence JSON. Raw states/traces/captures remain in the private evidence ZIP; ROM/core/runner binaries are excluded.

## Limits

- One map02 position and one party member; initial possession/progress and isolated effect inputs are fixtures.
- No WSC live effect comparison, exhaustive resistance names/status/spells, or isolated proof of the`8000` bit's individual meaning.
- No new actual LOAD/escape/interruption, full battle lifecycle, normal world approach, other maps/party sizes, menu-save, production RAM/hook conversion or final regression proof.
- Historical parent-backup FF20..FF41 remains PoC-only. Unit0–8 and accepted fixed four-voice Song30 are preserved; no music adjustment or integration was performed.
- This does not complete Unit9 or authorize Unit10. The bounded task ends here.
