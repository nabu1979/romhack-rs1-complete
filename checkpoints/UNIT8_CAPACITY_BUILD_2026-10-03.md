# Unit 8 completion checkpoint — 2026-10-03

Status: **Unit 8 PASS / completed.**

Confirmed result:

- `research/confirmed/SFC_UNIT8_CAPACITY_BUILD_2026-10-03.md`
- `research/evidence/UNIT8_CAPACITY_BUILD_2026-10-03.json`
- `tools/unit8_capacity_build.py`

## Capacity result

2 MiB capacity specimen:

- output bytes: 2,097,152
- reproducible output SHA-256: `c494e5baac7ffe414de6b8a7bfc6db02c74de67bcda0c7063d6a82a84f75a311`
- independent builds:2
- byte-identical: yes

Expansion reservation for all Unit 0–7 measured representations:

- reserved: **33,500 bytes**
- remaining: **1,015,076 bytes**
- reserved: **3.1948%**
- free: **96.8052%**

Keep **2 MiB** as the ROM-size target.

## Original protection

The specimen changes only:

- `007FD7` ROM-size exponent;
- `007FDC..007FDF` checksum/complement.

Unauthorized original-byte changes: **0**.

No undeclared non-`FF` expansion bytes exist outside the recorded intervals.

## Important boundary

This is not the release ROM.

The historical expansion envelopes are conservative upper-bound sources and contain obsolete PoC mechanisms. The latest Unit 6 helper bytes are included separately as measured representations. The addresses used here are capacity slots, not final hook approval.

The capacity builder currently uses the identified private 9/23 integration ROM as a high-cost intermediate. Final production tooling should not inherit that dependency merely because Unit 8 uses it for a bounded reproducibility specimen.

## Do not restart

Do not reopen Unit 8 merely to:

- compact the historical envelopes and improve an already-large margin;
- move Song30 to a different free bank without a functional reason;
- turn capacity slots into final hook placement;
- perform full official event integration here;
- increase ROM beyond2 MiB for convenience.

Reopen capacity only if a later required Unit 9 implementation demonstrably exceeds the remaining 1,015,076-byte expansion budget or introduces a new format/alignment constraint that changes the calculation.

## Exact next boundary: Unit 9

Continue the approved plan at:

**Unit 9 — integration PoC / protection / regression report**

Current known skeleton already connects:

Sheryl field dialogue -> Sheraha battle -> victory -> field redraw -> post-battle dialogue -> conversation end.

Unit 9 must now integrate and verify the official behavior that remains outside that skeleton, including as required:

- individual seven-stone condition;
- initial free-slot condition;
- accept/cancel branch;
- Diamond reward;
- B8 completion/revisit/rebattle semantics;
- normal approach/conversation route;
- Diamond item definition/effect where still unresolved;
- Magic Island / Emerald path;
- Song30 in-game transfer/selection/Sheraha battle connection;
- save behavior at gameplay/menu level as part of end-to-end integration;
- required interruption/protection checks;
- original-game regression/protection.

Use the Unit 6 contract, Unit 7 allocation and Unit 8 2 MiB budget as fixed inputs unless concrete required-path evidence forces a bounded reopen.

Unit 10 still requires separate explicit user approval before final implementation.
