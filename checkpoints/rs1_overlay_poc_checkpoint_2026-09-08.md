# rs1_overlay_poc_checkpoint — 2026-09-08

Reviewed: 2026-09-26

## File identity

- File: `rs1_overlay_poc_checkpoint.zip`
- Size: `23,502 bytes`
- SHA-256: `0f7781f892da414518171513a26359cda45bbd40a10a0900635452a254d0274d`
- ZIP entries: `21`
- Expanded total: `44,320 bytes`
- ZIP CRC test: pass
- Included report SHA-256: `4aa6eb9f0237123119077aa0e39aeba76e9e3ff5beba30e137e9cd489cbbbc3c`
- Included report is byte-identical to the separately supplied Markdown.
- ZIP body is **not stored in GitHub**. This manifest records the reviewed identity and contents.

## Contents

The ZIP contains:

- overlay PoC builder
- original-ROM protection verifier
- resolver matrix runner
- checkpoint static-test runner
- dynamic boot capture Lua
- conservative F5 audit
- WSC song-0x30 bytecode decoder
- headless Mesen runner source
- saved static-test results
- saved two-case overlay boot result
- saved F5 audit result
- three 1024-case resolver matrix result sets and their baseline/overlay manifests
- the review report

No ROM image or compiled Mesen binary is included.

## Review status

Accepted as a reviewed technical checkpoint for the limited resolver-PoC scope.

The checkpoint must not be interpreted as:

- a completed event implementation
- proof of all original-event compatibility
- proof of F5 safety
- proof that 2 MiB is the final ROM size
- a release ROM or patch

Confirmed conclusions are extracted in:

`research/confirmed/OVERLAY_RESOLVER_POC_2026-09-08.md`
