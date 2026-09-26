# SFC HP load candidates — bounded static analysis — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_HP_load_candidates.zip`
- size: `4,288 bytes`
- SHA-256: `b9deae218984d6a4a575ec555b21f408f45104a8ce866dcb3b57c125948ca173`
- entries: `4`
- expanded total: `7,026 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

Source report:

- `deliverables/SFC_HP_load_candidates.md`
- size: `3,125 bytes`
- SHA-256: `f232a463cbce40908d3588968428fcea642c663e0b66f15b44de0699c7bfb376`

No battle execution, ROM modification, gameplay operation, CPU/RAM injection, or implementation was performed.

Base ROM:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

## Direct ROM facts

Selected 16-byte enemy records were read directly.

| ID | file | first word LE | raw first bytes |
|---|---:|---:|---|
| 00 | `0F0A08` | 30 | `1E 00 ...` |
| 01 | `0F0A18` | 137 | `89 00 ...` |
| E8 | `0F1888` | 500 | `F4 01 ...` |
| F5 | `0F1958` | 0 | `00 00 ...` |
| FE | `0F19E8` | 65535 | `FF FF ...` |
| FF | `0F19F8` | 65535 | `FF FF ...` |

These are only raw first-word observations.

Do **not** infer from this alone that:

- the first word is always runtime HP,
- FE/FF have practical HP65535,
- F5 is unusable or empty in every relevant sense,
- 16-bit storage proves HP40000 is safe.

Special initialization, transforms, clamps, or alternate meaning can still exist downstream.

## Candidate common-bytecode path

A search for base value `08 8A` found a relevant occurrence inside common-processing bytecode around file `0EA3EE..0EA440`.

Notable sequence elements include:

- `04 1E`
- `C1 10 E3 08 8A`
- `1F 05 F3 D8`

The pattern is structurally compatible with:

- selecting a data bank,
- multiplying an enemy index by16,
- adding base `8A08`,
- reading fields from a 16-byte record.

A small called block at `0ED8F3` is:

`27 96 27 96 06`

There are also nearby calls related to block `0EC5AE`.

## Evidence level: strong candidate, not semantics

The following interpretations are **strong candidates only** and are not promoted to confirmed VM semantics in this unit:

- opcode04 selecting the relevant data bank,
- `C1 10` implementing the ×16 step,
- `E3 08 8A` adding base8A08,
- `27 96` reading a word and advancing a cursor,
- nearby `1F 05/06` common-processing calls handling the extracted values.

The bounded evidence is sufficient to retain this as a likely enemy-record load path, but not sufficient to label any destination as HP.

A separate native-code occurrence around file `0x015C84` also uses base8A08, but its following code appears connected to size/drawing-related processing. Numeric-base coincidence alone is not enough to classify it as the HP loader.

## Still unknown

Unit2A remains incomplete.

Not yet established:

- HP destination RAM,
- current HP vs maximum HP destination,
- any post-load transform/clamp,
- whether signed comparisons exist,
- 32767/32768 behavior,
- HP40000 behavior,
- damage subtraction path,
- healing/max-HP path,
- defeat/zero test,
- save interaction,
- relevant display path.

Therefore:

- HP40000 is **not** yet accepted as safe,
- HP40000 is **not** yet shown to require a patch,
- 32767 is **not** accepted as the SFC limit.

## Next bounded technical question

If Unit2A is resumed, decode only the VM operations needed to test this candidate path:

- opcode04,
- opcode20 where it participates in this block,
- opcode27,
- `C1`,
- `E3`,
- common calls `1F 05/06`.

Goal:

1. determine whether the `0EA3EE` path actually reads the first word of the enemy record,
2. trace the extracted value to its first RAM/storage destination,
3. classify whether that destination is current HP, maximum HP, another stat, or non-HP data,
4. identify the smallest later references needed for damage and defeat judgment.

Do not decode the entire VM.

If the candidate proves unrelated to HP, record the rejection reason and drop it.

Do not begin boundary-value runtime tests until the destination and relevant judgment points are identified.

## Historical next-step text

The old Work response proposed confirming that this candidate really reads HP and then connecting it to the destination.

That proposal is historical workflow text, not a current user request, and does not automatically authorize the next analysis unit.


## Later correction from copy-path analysis

A later bounded VM/native analysis supersedes one candidate interpretation in this file:

- `27 96` is **not** treated as the word-read operation in this path,
- it increments pointer variable1396.

The later analysis also confirms that the selected enemy-record first word is copied unchanged to both `7F:600E` and `7F:6010`.

See:

`research/confirmed/SFC_HP_COPY_PATH_2026-09-12.md`

The current/max HP role assignment remains a strong inference pending connection to damage/healing/defeat logic.
