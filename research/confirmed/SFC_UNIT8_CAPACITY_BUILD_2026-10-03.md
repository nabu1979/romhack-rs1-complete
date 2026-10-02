# SFC Unit 8 measured capacity / reproducible build — 2026-10-03

Status: **PASS for the approved Unit 8 exit condition.**

This is a capacity/reproducibility result, not a release ROM, final hook layout, full official event integration, or Unit 10 implementation approval.

## Inputs

The bounded specimen uses only identified private binaries plus public repository tooling.

- SFC Rev.1: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- reviewed 9/23 integrated PoC: `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`
- accepted Song30 SPC: `be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff`
- extracted Song30 sequence: `ca6dc9015cdeb2b1a45e3d0a1aa275e0d59c3da68d17ef44bea167d128bc25fe`

Public builder:

- `tools/unit8_capacity_build.py`

Machine-readable result:

- `research/evidence/UNIT8_CAPACITY_BUILD_2026-10-03.json`

The output ROM itself is private and is not committed.

## Why the old 9/23 ROM is used only as a capacity source

The 9/23 integration ROM is not promoted to final architecture. Its expansion payload contains older PoC mechanisms, including mechanisms later made unnecessary by Unit 6/7.

For Unit 8 this is useful as a **conservative superset**:

- do not compact old gaps away;
- do not delete old expansion code merely to improve the capacity number;
- copy only its expansion envelopes;
- do **not** inherit its original-1-MiB hooks;
- add later confirmed Unit 6 helper representations separately.

Therefore the measured reserved size is intentionally larger than a future compact final layout may be.

## Capacity specimen placement

The 2 MiB specimen reserves:

| Component | CPU range | Bytes |
| --- | --- | ---: |
| historical bank20 superset | `20:8000..8A0B` | 2,572 |
| historical bank21 superset | `21:8000..B81C` | 14,365 |
| historical bank22 superset | `22:8000..B177` | 12,664 |
| confirmed abort helper | `21:BA00..BA28` | 41 |
| confirmed direct-jump helper | `21:BC00..BC4B` | 76 |
| confirmed overlay-call helper | `21:BE00..BED9` | 218 |
| accepted Song30 sequence | `23:8000..8DEB` | 3,564 |

Total expansion reservation:

**33,500 bytes**

Available expansion in a 2 MiB ROM:

**1,048,576 bytes**

Remaining after the Unit 0–7 measured specimen:

**1,015,076 bytes**

Usage:

**3.1948%**

Free:

**96.8052%**

## Exact measured subpayloads inside the conservative envelopes

The specimen also confirms several exact payload sizes already established by earlier units:

- scoped Sheraha definition/stats/armor/spawn data: `22:8100..811D`, **30 bytes**;
- SFC planar 4bpp Sheraha image after transparent-column conversion: `22:9000..A4FF`, **5,376 bytes**;
- 16-color Sheraha palette: `22:A500..A51F`, **32 bytes**;
- new Sheraha name bytes: **0** in this capacity model; the reviewed display path reuses the existing SFC encoding/source;
- Song30 sequence/control: **3,564 bytes**;
- Unit 7 state storage itself: **0 expansion-ROM bytes**; B8 and `7F:FF00..FF11` are RAM/flag allocations.

The bank envelopes also include other reviewed integration/helper/event/test payloads and intentional gaps. They must not be interpreted as a compact production map.

## Later Unit 6 helper identities

The specimen includes exact confirmed helper representations:

- abort helper: 41 bytes, SHA-256 `0fece8390386e92635d99952e093309f2023ec840a91ea9b58570817af6939ff`;
- direct-jump helper: 76 bytes, SHA-256 `57aa0be28e3fd89a535b79a27fa22c6893c828ef575cbd8710dcc0e74de05ac8`;
- overlay-call helper: 218 bytes, SHA-256 `d96a74f85c44002cd0e2c9c259441f1e94acb5f4f49dbb016bc11c767c5c5e80`.

These addresses are measurement slots, not final hook approval.

## Original-byte protection

The capacity builder starts from the unmodified 1 MiB Rev.1 ROM and creates a 2 MiB image.

Within the original first 1 MiB, exactly five offsets differ:

- `007FD7` — ROM-size exponent `0A -> 0B`;
- `007FDC..007FDF` — checksum complement/checksum.

No other original byte changes.

The output header values are:

- checksum: `318A`;
- complement: `CE75`;
- XOR: `FFFF`;
- full-ROM additive 16-bit sum: `318A`.

Every expansion byte outside the declared specimen intervals remains `FF`.

Therefore the specimen demonstrates capacity without hiding unauthorized original modifications.

## Reproducibility

The builder was executed twice independently with the same identified inputs.

Both 2 MiB outputs were byte-identical:

`c494e5baac7ffe414de6b8a7bfc6db02c74de67bcda0c7063d6a82a84f75a311`

This satisfies the bounded reproducible-build requirement for the Unit 8 capacity artifact.

The builder requires the identified 9/23 PoC as a private high-cost intermediate. That is acceptable for this capacity specimen, but it is **not** a decision that final Unit 9/10 production tooling should depend on that PoC as an opaque source.

## 2 MiB decision

For all representations whose size is required by the approved Unit 8 dependency boundary (Units 2, 4, 5, 6 and 7), **2 MiB is sufficient**.

The project should therefore keep 2 MiB as the ROM-size target. Do not enlarge merely for convenience.

This statement does not pre-measure not-yet-integrated Unit 9 event wiring. Unit 9 receives a remaining expansion budget of **1,015,076 bytes**. If a later required implementation cannot fit inside that measured remainder, capacity must be explicitly reopened rather than silently increasing ROM size.

## Unit 8 exit evaluation

The approved Unit 8 exit requires:

- explicit placement for measured forms;
- measured sizes and margin;
- a reproducible build;
- detection of unauthorized original-byte modification;
- a 2 MiB decision.

All are satisfied within the bounded capacity-specimen scope.

**Unit 8: PASS / completed 2026-10-03.**

Next boundary: Unit 9 official integration / protection / regression. Unit 10 still requires separate explicit user approval.
