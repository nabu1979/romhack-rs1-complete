# SFC enemy-record first-word copy path — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_HP_copy_path.zip`
- size: `4,613 bytes`
- SHA-256: `4fd16c351bd8597d02e963e83ee937446d413cfc3c9a35719fc7481ec41e9354`
- entries: `4`
- expanded total: `8,324 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

Source report:

- `deliverables/SFC_HP_copy_path.md`
- SHA-256: `2d0420a4361a327348e88ac6fe5424e4f6e5d723ff361fc4a1c8e6692860ae06`

No battle execution, gameplay operation, ROM modification, CPU/RAM injection, or savestate change was performed.

Base ROM:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

## Corrected VM interpretation

This unit narrows several VM operations used in the candidate enemy-record path.

Confirmed for the scoped handlers:

- `04 1E` sets VM data-reference bank state to `1E`,
- `20 98` selects word variable `1398` as the arithmetic/result destination,
- `C1 10` performs multiplication by immediate `0x10`,
- `E3 08 8A` adds immediate word `0x8A08`,
- `27 96` increments word variable `1396`,
- `8A 96` writes a word through pointer1396 into bank7F,
- `8C 98` reads a word through pointer1398 from the selected data bank.

Important correction from the previous candidate note:

> `27 96` is not retained as a word-read operation. In this path it increments pointer variable1396.

The small block:

`0ED8F3 = 27 96 27 96 06`

therefore increments1396 twice and returns.

## Enemy-record address calculation

The record pointer is constructed from the enemy-ID-equivalent source at variable13B6:

1. multiply by `0x10`,
2. add base `0x8A08`,
3. use data bank `0x1E`.

This is structurally consistent with the already observed 16-byte enemy-record layout.

For example, the address calculation corresponds to the raw record base used for IDs00..FF, including the later E8..FF region.

## Confirmed static copy destinations

The path initializes1396 through a prior common block and advances it until the relevant target pointer reaches:

- `7F:600E`

At `0EA413`:

`8A 96 8C 98 ...`

copies the first word of the selected 16-byte enemy record to:

`7F:600E`

The path then advances1396 by2.

A second identical copy follows without advancing1398 between the two reads, so the **same source first word** is written again to:

`7F:6010`

Thus the following is confirmed statically:

> the selected enemy-record first 2 bytes are copied unchanged into both 7F:600E and 7F:6010.

## No 32767 clamp in this local copy path

The operand-read path zeroes the temporary upper byte and fetches two bytes. The writeback stores the resulting 2-byte value directly.

Within this local copy sequence there is no confirmed:

- signed 32767 clamp,
- saturation,
- sign-bit rejection,
- 40000-specific rejection.

This is a **local copy-path statement only**.

It does not establish that HP40000 is safe through:

- later arithmetic,
- damage subtraction,
- healing,
- comparison,
- defeat judgment,
- display,
- persistence.

## Strong inference: current/max HP pair

The duplicated first-word initialization into adjacent 16-bit locations is strongly consistent with a current-HP / maximum-HP pair.

Further bounded references support that interpretation:

- around `0EC55A`, one path reads the `6010` side into work variable1312,
- around `0EC569`, another path reads the `600E` side into work variable1310.

Current best interpretation:

- `7F:600E` = current HP
- `7F:6010` = maximum HP

This remains **strong inference**, not yet confirmed semantics.

The roles must be established by connecting these locations to damage/heal/defeat behavior.

## Useful bounded xref candidates

Literal operand occurrences retained as candidates, not all semantically decoded xrefs:

For `0E 60`:

- `0E8806`
- `0E9C77`
- `0E9FCA`
- `0EAEC6`
- `0EC56C`
- `0EC58A`
- `0EC6E4`
- `0ECA65`
- `0ECAEA`
- `0ED017`

For `10 60`:

- `0E9C85`
- `0EC55D`
- `0EC57B`

Do not treat this literal list as a fully resolved semantic cross-reference graph.

## Unit 2A status

Unit2A has advanced materially but is still incomplete.

Confirmed now:

- source enemy first word reaches two concrete RAM locations,
- local copy path preserves the full 16-bit word,
- no 32767 clamp is present in this local initialization copy.

Still required before Unit2A exit:

- establish roles of 600E and6010,
- connect current-HP candidate to damage subtraction,
- connect to defeat/zero judgment,
- identify relevant max-HP/healing path,
- identify the minimal Unit2B observation points.

Therefore:

- HP40000 is not yet accepted as safe,
- HP40000 is not yet shown to require a patch,
- the SFC safe upper limit is still unknown.

## Historical next-step text

The old Work response proposed next confirming the two RAM roles and following damage/defeat processing.

That is historical workflow text, not a current user request, and does not automatically start the next analysis.


## Later semantic closure

A later arithmetic-path analysis upgrades the role assignment for the reviewed path:

- `7F:600E + slot*0x100` = current HP
- `7F:6010 + slot*0x100` = maximum HP

The basis is the connected subtract-and-floor-zero path for600E and heal-and-cap-at-max path using6010.

See:

`research/confirmed/SFC_HP_ARITHMETIC_PATH_2026-09-12.md`

The earlier "strong inference" wording is preserved above as historical state at the time of this checkpoint, but it is superseded by the later reviewed result.
