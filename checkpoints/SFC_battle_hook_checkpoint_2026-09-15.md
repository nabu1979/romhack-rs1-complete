# SFC battle-hook bridge checkpoint — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- size: `13,781 bytes`
- SHA-256: `f54d7303de270f5b40b61b7901add8fa3b7f3bdaf0807e99f0363c77a960e305`

ZIP:

- size: `692,160 bytes`
- SHA-256: `ce59ae4e0388fac350cc4bf2ff682c5e408702cc70687cfc5c9fb2aa2c1241f2`
- entries: `41`
- expanded total: `2,040,425 bytes`
- ZIP CRC: pass
- `checkpoint_files.json`: 40/40 listed payload hashes match
- ZIP report equals separately supplied report byte-for-byte

## Review result

Accepted as **local battle native-call / original-action reconnect PoC**.

Confirmed:

- original battle VM opcode03 can call a three-byte native destination,
- PoC replaces only action-entry VM bytes `1D:8451..8458` plus ROM header/checksum mechanics,
- added native code at `20:8000` can dispatch,
- non-target cases execute the overwritten original VM instruction in added space and return to `1D:8459`,
- six fallback cases match original selected action, metadata, RNG, reviewed action RAM, VM stack state, CPU SP and data bank,
- target spell case returns through `1D:853A`,
- target Drain case returns through `1D:8633`,
- both target cases reach `1D:864C` with expected original metadata,
- no callback-forced reconnect,
- startup native call returns before action AI begins.

Important limits:

- artificial context byte `7F:FF00` is not production RAM,
- dedicated WSC AI is not implemented,
- production context lifecycle is not implemented,
- full WRAM is not identical: 18 residual bytes per fallback case,
- interrupt/reentry/timing equivalence is not established,
- target/effect equivalence is not established,
- 2MiB PoC size is not final ROM-size approval.

## Validation

`validation.json`:

- original_cases = 6
- patched_cases = 8
- fallback_matches = 6
- selected_returns = 2
- fallback_ram_differences_each = 18
- startup_returns_before_ai = true
- production_context_allocated = false
- lifecycle_verified = false
- dedicated_ai_implemented = false
- status = `PASS within stated scope`

## Key source identities

- build_probe.py: `5662c91b1f7fc3c05850a4cbeae69985edd6a269333a953ace6b37fe24376a13`
- hook_probe.lua: `604ca90cba168fe0674e1bd3085f776107ce136770601cdaf868c06089751aa7`
- verify.py: `a655494fb5a0d7901f865ce50c05dbf836198afad916d33fb3d51a99c59c7080`
- context_trace.lua: `86c3f6a946454816da749b0b5cfe95d15b3de01ff124868e131aeb41472f9b57`
- original.tsv: `e1991b6a3ddf94d103466318bd02fac4215e2b9da6a6d4fad7911f7047be3646`
- patched.tsv: `57683f5128a7cf1a25113bba9ddfd022274b240c729396b7140e1d4c3e6dc40f`
- context_trace.tsv: `3c5180eddbcaaa4bd389cabdc7d30e6fb402623518f2c6cdeef07126b5cd7d83`
- evidence.json: `6705fb8fde29f6418ed256c5a80bf93e2313380421dc9eb7a82852ac1e52759b`
- validation.json: `3c76a6b5d2a75dd5262176c4bf80ae41e69188b17d2c57e52ae065ceeeed371c`
- probe_manifest.json: `cc33c35f3418e0e32a18731cf2f0f933c01c469a7034b78a595d24e70dffafad`

## Key savestate identity

`analysis/work/sfc_battle_hook_design/battle_native_entry.mss`

- size: `126,514 bytes`
- SHA-256: `820b52e7c7be5c98cd48c20b86e4e678ea835316e455ac070956eaaca6ffa9de`

Binary savestate is not stored in GitHub.

## Probe ROM identity

Generated non-release probe:

- size: `2,097,152 bytes`
- SHA-256: `259c6f47b055cfccf31f6e08832af02b5a159c64e51fbf2d3eb3eff86984a4cd`

The probe ROM itself is not stored in GitHub.

## Unit state

Unit2C remains **in progress**.

Next technical area from the source artifact is production context/RAM/lifecycle design. That historical next step is not automatically executed by this review.
