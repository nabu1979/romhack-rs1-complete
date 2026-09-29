# Unit 6: overlay -> original child -> overlay parent ordinary return — 2026-09-29

## Result

**PASS within the bounded Unit 6 fixture.**

Starting from the reviewed 9/23 postbattle active-overlay state, a private four-byte overlay parent at CPU `22:B900` executed the original SFC opcode1B call `1B 00 2E`, then ended with opcode `15`. Original event `002E` was selected because its ordinary child-return behavior is already independently reviewed on the normal SFC table; this fixture does not claim that Sheryl naturally calls `002E`.

No production ROM, final event encoding, or final RAM layout is approved by this result.

## Observed transition

The bounded path was:

`22:B900 overlay parent -> 00:B385 -> original 002E -> 00:A154 -> 00:A168 -> 22:B903 overlay parent -> 22:B904 root end`

Observed depth:

`0 -> 1 -> 0`

At the call boundary:

- `B385`: depth0, active parent slot `22:B900..B904`, scope `5A03`.
- `B399`: depth1; the parent cursor had advanced to `22:B903` while its end remained `B904`.
- `9FF7`: child ID `002E`.
- `A01A`: depth1 / Y=`0008`; scope remained `5A03`.
- the original resolver selected child slot1 at `1A:90B8..90E1`.

At child completion and return:

- `A154`: depth1, child current=end=`1A:90E1`.
- `A168`: depth0 and parent slot selected again at `22:B903..B904`.
- the next `A0A5` dispatch resumed the overlay parent at `22:B903` with scope still `5A03`.
- after parent opcode15 ended at `22:B904`, existing root-wrapper cleanup cleared the scope to `0000`.

The whole-conversation abort handler `B861` was not used.

## Scope-inactive control

The same private parent/child ROM and the same periodic A-input sequence were run again with `FF10/FF11` cleared immediately before parent execution.

For corresponding call/resolver/return/exit points, CPU registers, depth, current slot and table mode matched the active-scope run. After the active run reached its normal wrapper cleanup, the final 131,072-byte WRAM image was **byte-identical** to the scope-inactive control.

Therefore, within this fixture, keeping the overlay provenance alive while an original child owns the current execution slot does not alter the original child's resulting machine state, and the surviving overlay parent is correctly reselected on ordinary return.

## Fixture and provenance

Inputs:

- rebuilt 9/23 connection PoC SHA-256 `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`,
- active postbattle state SHA-256 `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839`,
- MesenCore SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`,
- observer SHA-256 `60e407d1a8c73d5e6c675ddb0c98cbc3a05c97607fa2c28711c3bd024a911f6d`,
- replay SHA-256 `8eb58a3e93382733714675387a2cd660f10ba78b9aeb0ed14b52d881f7128120`.

Machine-readable evidence:
`research/evidence/UNIT6_OVERLAY_ORIGINAL_RETURN_RUNTIME_2026-09-29.json`.

Private raw evidence is stored as `UNIT6_overlay_original_return_checkpoint_2026-09-29.zip` (Library ID `libfile_c043d44a14b48191934ba6aa2d36f625`, 212,548 bytes, SHA-256 `a5f9434d3ecb76ff2d38c08a081119b3306eb52da445548d03ea077405a04b33`, 25 entries, CRC PASS). Probe ROMs, original ROMs, savestates and MesenCore are not committed to GitHub.

Reproducible observer/replay:

- `tools/unit6_overlay_original_return_probe.lua`
- `tools/unit6_overlay_original_return_replay.py`

## Limits

Not closed by this test:

- whether any WSC target path actually requires an overlay direct jump crossing a domain boundary,
- repeated/multi-level unwind beyond the one-child ordinary return tested here,
- interrupt/reentry safety,
- failed-load return to a live outer overlay caller,
- final production hook placement,
- final RAM/flag allocation,
- Magic Island-specific connection paths.

This result confirms the required one-level **overlay parent -> original child -> same overlay parent** contract only. It does not authorize arbitrary nesting or final production implementation.