# SFC enemy variable-length loadout capacity / natural read path — 2026-09-12

Reviewed: 2026-09-27

## Source checkpoint

- file: `SFC_loadout_capacity_checkpoint.zip`
- size: `293,215 bytes`
- SHA-256: `02a1b20883f565a9a5b134f4a424300f32f49c4399f399960aae52283489d74b`
- entries: `23`
- expanded total: `586,970 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 21/21 listed files match

Source report:

- `deliverables/SFC_loadout_capacity_and_next.md`
- size: `5,253 bytes`
- SHA-256: `cda3a6679bc1e45c31393b0391f18435c4c2580fa770c4a0933364261fe3a5b2`

No playable ROM, patch, enemy payload, or final implementation was generated.

## Confirmed SFC format capacity

The original SFC enemy record is 16 bytes.

For the reviewed loadout format:

- record +0C/+0D: 16-bit loadout pointer, referenced in bank `1E`,
- record +0F upper 3 bits: equipment-like pair count,
- record +0F lower 5 bits: presence mask for up to five spell/school pairs,
- each pair occupies 2 bytes,
- record +0E bit7 selects an optional-prefix path before the equipment list.

### Equipment-like pairs

The native reader shifts the upper three bits down and derives the copy length.

Representable count:

`0..7 pairs`

Therefore the SFC original format has capacity for **7 equipment-like pairs**.

### Spell/school presence pairs

The native spell-side loop consumes the lower five presence bits and advances in 2-byte units.

Representable count:

`0..5 present pairs`

Therefore the SFC original format has capacity for **5 spell/school pairs**.

This is a format-capacity statement. It does not yet establish that WSC spell-learning semantics map one-to-one onto these SFC pairs.

## Natural original read path

The first VM-only observer produced no relevant event-VM entries. That did not mean the loadout was unused.

A later ROM-read callback identified the actual native reader around:

- `09:F085`
- `09:F0CE`
- `09:F128`
- `09:F15C`

Natural encounter observation:

- encountered enemy ID: `7D`
- enemy record file offset: `0F11D8`
- observed record HP first word: 81
- loadout pointer: `1E:9D9B`
- equipment count: 4
- spell/school presence count: 0
- loadout bytes read: `31 02 38 02 34 02 C7 00`

At frame3038 the native code reads the loadout bytes directly from bank1E.

The dynamic run:

- restored a naturally obtained state,
- used ordinary Up input during the bounded run,
- did not write ROM, CPU registers, HP, or flags,
- stopped normally at frame3184,
- runner exit code0.

Do not interpret the observer's mechanically printed `vm=...` values during native execution as event-VM instruction addresses. The ROM read address, PC and frame are the evidence.

## Shelah capacity comparison

This unit did **not** re-read the WSC ROM.

It inherits the already reviewed 2026-09-08 WSC extraction:

equipment/loadout region:

- `64 09`
- `BE 00`
- `CE 00`
- `D1 00`
- `D3 00`
- `C1 00`
- `FF FF`
- `FF FF`

Non-FF pairs: **6**

WSC spell-side pairs:

- `A8 B1`
- `A8 55`
- `A8 41`
- `28 00`
- `A8 48`

Pairs: **5**

Thus, **by item count only**:

- WSC Shelah loadout6 <= SFC capacity7,
- WSC Shelah spell-side5 <= SFC capacity5.

This is sufficient to reject "the counts alone force conversion of all original enemies to a new fixed-length format."

It is **not** sufficient to prove Shelah is fully representable yet.

Still unconfirmed:

- WSC spell-acquisition byte semantics vs SFC pair semantics,
- exact SFC spell candidate generation for the five target pairs,
- action candidates,
- action-selection probabilities,
- optional-prefix translation if needed,
- final data placement/bank resolution.

A 22-byte body is only a candidate size if all six loadout pairs and five spell pairs translate directly and no optional prefix is required.

## F5 correction / risk

Original enemy ID `F5` is not globally blank.

Its 16-byte record includes:

- loadout pointer: `1E:A05A`
- equipment count: 5
- spell/school presence count: 0
- body size excluding optional prefix: 10 bytes

Thus "ability/name fields look empty" must not be used as proof that F5 is a collision-free unused enemy slot.

F5 safety remains undecided and requires structural-reference/special-route audit.

## Aisha / generic-loss research ordering update

The source checkpoint explicitly closes the extra Aisha-rescue follow-up for now:

- do not continue the rematch merely to prove party UI/input after the already captured rescue baseline,
- do not add a generic "normal loss -> title" test as a prerequisite,
- when loss behavior matters for the target fixed battle, test the WSC-confirmed target specification rather than assuming a generic SFC title-return rule.

Previously recorded Aisha observations remain valid; only the old next-step proposal is withdrawn.

## Unit 2C status

This checkpoint starts Unit2C and establishes:

- original SFC variable-length loadout capacity,
- natural native read path for one original enemy,
- item-count fit for the inherited WSC Shelah extraction.

Unit2C is **in progress**, not complete.

Remaining Unit2C questions include:

1. map the five WSC spell-side entries to the SFC spell-candidate mechanism,
2. determine whether acquisition/action semantics are equivalent enough for the official behavior,
3. inspect action candidate/probability representation as needed,
4. complete bounded F5 structural/special-route collision audit.

The old Work proposal to proceed immediately into the five-spell semantic comparison is historical workflow text. It is not a current user request.

## Source identities

- layout extractor: `9e0907aa09750dc84fa64a12a9ac70e2948c99a2f2acbee84388ba142bc4a45f`
- dynamic launcher: `7f0610fc6ec0249c7f183f54d6404547369a123dce299cb0f7e48ad3363caa80`
- observer Lua: `52ad2f252df9ba872f46f552255b8d3d819d48180913eb9fb949a2e006dde8d2`
- full layout evidence JSON: `a565a9173d908c7284704ff5f19734e6a1e67fe77384f2ae486ed6b13a03f753`
- ROM read trace: `cf5d8c48a70d42f37a23ce3680cdb43275b089756076a92f241a467f5066c199`
- run trace: `b184521faf3a44284eaabe71895bc1f3646dc3c75c92afff0a6141478784b7b6`
- exit.json: `124fd50cb6d223cdd18fedc166d00af7254199b6e6dedf9be82f71db87af6d01`


## Later 2026-09-14 spell-storage mapping update

A later reviewed checkpoint advances the previously unresolved WSC/SFC spell-storage question.

Confirmed there:

- WSC five spell pairs: `A8 B1 / A8 55 / A8 41 / 28 00 / A8 48`,
- direct SFC use of those bytes misplaces the fourth pair's power value,
- translating only `28 00 -> A8 00` makes the original SFC loader produce the same observed power and learned-bit arrays as WSC,
- 12 learned-bit-derived spell IDs/names can be enumerated.

Still unresolved after that later checkpoint:

- SFC learned-bit consumer / candidate generation,
- actual battle selection of all 12,
- probability / turn / HP conditions,
- Drain representation,
- F5 collision safety.

See:

`research/confirmed/SHERAHA_SPELL_STORAGE_MAPPING_2026-09-14.md`
