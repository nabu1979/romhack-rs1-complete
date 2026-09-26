# SFC normal-table call-return checkpoint — 2026-09-11

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_normal_call_verified_checkpoint_2026-09-11.zip`
- Size: `647,635 bytes`
- SHA-256: `7d8ab5ff9b622fa4196222fac2c7852261e6beb35c8ad67151d1e73b039160ae`
- Entries: `15`
- Expanded total: `869,939 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 14/14 listed files match

ZIP body is not stored in GitHub.

## Review result

Accepted as a **limited dynamic mechanism confirmation**.

Confirmed under one explicit entry-ID redirection fixture:

- normal table: `1684 bit0=0`
- parent: event `0046`
- child: event `002E`
- depth: `0 -> 1 -> 0`
- parent cursor/end preserved while child uses a separate slot
- child end returns through A154/A168
- parent dispatch resumes at A0A5 with parent cursor `1A:97D0`

Not confirmed:

- natural-play reachability of 0046
- full parent completion / field return after the final two bytes
- arbitrary events/depth
- added-event provenance implementation

## Fixture mutation

At first normal A01A entry only:

- X `0100 -> 0046`
- WRAM121F `00 -> 8C`
- WRAM1220 `02 -> 00`

No artificial writes were made to child ID, depth, parent/child pointers, return target, or mode1684 after that.

## Evidence identities

- report SHA-256: `41ada8f789737f93e6c9c2c7ec0a92b865ab4179d0cc37167ce7f6265fd7561a`
- trace SHA-256: `18185dfdf57473a62796cd97ad205d5e6327659711c08c8ddaf6324001080b9a`
- result.json SHA-256: `eedc360d5931605d6d5c7356d064d2a36bf3db434e909ae2dca9cbfdc82f4233`
- Lua SHA-256: `de9312528407e882c8ccd8238e61a9130356386e1ce227754f65bf0278dd582e`
- checker SHA-256: `74fb966477a279025ae3a362b16f3da9b913935a20e0484d8ab42698b274f603`
- runner binary SHA-256: `b0b03326d4d0ec203cddb4dc285e184e1c2d64fb0433e734ce739cd9067be64e`
- runner source SHA-256: `1e18dc38d006bcc0c7d02c6ccc461c980e83d5d5f71ae970bf5b32ebb95c2b00`

## Savestate identities

Start:

- `analysis/work/sfc_call_v10/last.mss`
- size `160,993 bytes`
- SHA-256 `68a1daebca8908bb47138f00a94a1ffb72961fc5d1dbec4cedbebd5fe2112b62`

Fixture:

- before_redirect: 158,318 bytes / `2764ad3fa0c17c205591996a258482cab51a242b66c078b710eefaee72a732c8`
- call_entry: 158,299 bytes / `799596f4dd8e2e14e2877fc2d1e54959c923892fede3a79c00f8a36b40e0f558`
- last: 158,922 bytes / `2f67d86d264f73f0c19aa73869c055b94279c96999c0fb1c9a02dbea2bf56165`

`after_redirect.mss` is a zero-byte artifact and is **not** a valid savestate:

- size 0
- SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

Binary states are not stored in GitHub; identities are retained for exact matching.

## Repository-native evidence

Stored under:

`checkpoints/SFC_normal_call_verified_2026-09-11/`

- `result.json`
- `trace_key.tsv`
- `sfc_normal_call_fixture.lua`
- `check_sfc_normal_call_fixture.py`

These preserve the reviewed mechanism evidence without storing ROM, compiled runner, screenshots, or savestate binaries.

## Next unit

Use the confirmed alternate-table and normal-table call/return observations to narrow the provenance-handling boundary.

Analyze only the necessary code paths around:

1. original/external -> added event entry,
2. opcode1B child call,
3. event end -> parent context restoration.

Determine where provenance could be set, inherited/overridden, and restored without hijacking original out-of-range IDs or changing original call semantics.

Do not implement final RAM allocation or production hooks yet.
