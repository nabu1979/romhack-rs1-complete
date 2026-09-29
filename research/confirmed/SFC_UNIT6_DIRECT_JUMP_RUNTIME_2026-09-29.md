# Unit 6: required direct-jump provenance — 2026-09-29

## Result

**PASS within the bounded Unit 6 fixture.**

The reviewed WSC Sheryl/Sheraha and normal Magic Island target graph requires both overlay→original and overlay→overlay direct jumps. The current SFC engine can already carry low original targets such as `00FF` through its normal event-jump resolver, but WSC-style `04xx` overlay targets collide with the SFC native-command range before the resolver is reached.

This unit proves the minimum required distinction without assigning WSC event IDs globally in SFC and without selecting final RAM or production hook layout.

## Required target graph

Reviewed official-addition paths include:

- overlay→original: `0406→03FA`, `040E/041E→0072`, and several exits to `00FF`;
- overlay→overlay: `0405→0412/0413/0414`, `0406→0407`, `040B→040C`.

The reviewed graph does not require another repeated/multi-level-unwind fixture. `0407` has one child call to `041F`; `041F→0420→0421` continues by jumps. Existing `0072` calls `0194` and `0174` sequentially, and the reviewed targets do not create a required nested unwind beyond the one-child return already confirmed in Unit 6. This conclusion is limited to the reviewed official-addition paths.

## Existing low-ID direct jump

A private two-byte source `00 FF` was executed at depth0 from the reviewed postbattle active-overlay state.

Both scope-active and scope-inactive cases followed:

`A172 → A190 → A1A4 → A01A → B200 → A070`

`A01A` received X=`00FF`; the resolver selected original SFC event `00FF` at `1A:E04E..E04F`; depth remained0. After normal wrapper cleanup the two cases finished with byte-identical 131,072-byte WRAM images.

Therefore an overlay activation does not by itself require capturing low original direct-jump targets.

## Why `04xx` still needs provenance

A private WSC-style source `04 12` was then executed without a new jump hook. The unmodified 9/23 PoC followed:

`A172 (A=04) → A176 native branch → A184 JSL boundary (A=12)`

with depth0 and scope `5A03`. It never entered the event-jump resolver. This is the expected SFC behavior and demonstrates the concrete collision: a WSC `0412` direct jump cannot be represented by copying the WSC numeric target into SFC bytecode.

## Source-authorized candidate

The bounded candidate replaces the four original bytes `C9 04 90 1A` at `00:A172` with a JML to a private helper. The helper preserves P/A and accepts only the controlled source context:

- active scope marker;
- current slot bank `22`;
- exact private source cursor `BA20`.

That source metadata maps to registered overlay target `22:BD00..BD01`. The helper replaces the current logical identity in-place and returns to `A0A5`; call depth remains0. The target reaches its end and the existing root wrapper clears scope from `5A03` to `0000`.

When scope is inactive, the same patched ROM delegates back to the original `CMP #04` decision. At `A184`, PC/A/X/Y/P/DP/DB/SP/depth/current slot/table mode match the unpatched native-classification case. The downstream native command itself is deliberately not executed in this control.

## Contract implication

The required direct-jump rule is therefore:

- original low-ID target: keep original SFC jump/resolver semantics;
- authorized overlay target: classify by source context/metadata and replace current overlay identity without incrementing call depth;
- original/native source or scope-inactive execution: preserve original SFC `04+` native semantics.

A numeric rule such as `04xx = overlay` is not accepted. WSC IDs remain provenance/spec references rather than global SFC ID reservations.

## Inputs and evidence

- SFC Rev.1 SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`;
- WSC SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`;
- rebuilt 9/23 connection PoC `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`;
- source state `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839`;
- MesenCore `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`.

Machine-readable evidence: `research/evidence/UNIT6_DIRECT_JUMP_RUNTIME_2026-09-29.json`.

Private raw evidence: `UNIT6_direct_jump_checkpoint_2026-09-29.zip`, Library ID `libfile_3e0ed82c0168819194d3ad2a2bc9483d`, 513,744 bytes, SHA-256 `bd7c0bfde0da69c0c8cbb8bf634a8f2430d732e89689cd8bb07a1489d390351a`, 50 entries, CRC PASS.

Reproducible scripts:

- `tools/unit6_direct_jump_probe.lua`
- `tools/unit6_direct_jump_replay.py`

## Limits

- The private source-offset metadata fixture does not allocate WSC0412 as an SFC global event ID.
- `A172` and the temporary expansion addresses are bounded proof locations, not final production hook/layout decisions.
- The scope-inactive control stops at `A184`; it proves delegation and boundary ABI, not the downstream native command effect.
- Interrupt/reentry remains untested.
- Failed-load return to a live outer overlay caller remains unclosed.
- Final RAM/flag allocation remains Unit 7 work.


## Later supplement and source-identity repair — 2026-09-29

`SFC_UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.md` adds the previously missing
patched-ROM low-ID control and records explicit intermediate stack differences.
It also reviews this report's private raw evidence: ZIP identity/CRC, all35
recorded file hashes and saved-trace checker PASS. No original five-case
emulator rerun was performed.

The GitHub replay script initially differed textually from its recorded
execution hash. It is now restored byte-for-byte from the private checkpoint
to SHA-256 `f0d984c10d66bf1812bfeaa8360fd62379b9ddc2f28096f9c93f2846f88abea5`.
Builder/helper output is unchanged. Historical evidence hashes are retained.
