# SFC root lifecycle partial observation — 2026-09-11

Source report:

`SFC_root_lifecycle_partial_report.md`

Source SHA-256:

`7a40cf9cad2350b908e98f9ce09e8a5e68e96b3fb46afccb4f43c7d0f589fbee`

Reviewed: 2026-09-27

## Status

**Partial observation only. The test did not complete normally.**

No ROM modification or CPU/RAM injection was performed.

Inputs used after restore:

- A while progressing the existing route,
- Y after the observed root-end candidate.

The result does not satisfy the common-test acceptance criteria adopted after this run.

## Observable trace facts

From the saved native-boundary continuation:

- frame4476: normal-side resolver `00:A01A` resolves ID `0278`, DP=1200, depth=0, mode1684=00
- frame5465: normal-side resolver resolves ID `0174`, DP=1200, depth=0, mode1684=00
- frame5502: `00:A0DE`, DP=1200, depth=0, current/end both `1A:FA5F`
- frame5503: reaches `00:9FB0`
- frame5582: reaches `00:9FF7 -> 00:A01A` with X=`0007`, DP=1200, depth=0, mode1684=01
- at that next entry, the previous `1A:FA5F` end values are still present in the observed `129B..12BB` snapshot
- subsequent mode01 execution overwrites/uses bank00 `F3xx/FE/F6/F7` contexts

Thus this run demonstrates only that:

> after a normal-route depth0 end candidate, another table-side root-like resolution can begin with the same DP/depth while old slot bytes are still present at the first observed entry point.

This supports the design warning that none of the following alone is a sufficient root-generation discriminator:

- event ID change,
- DP=1200,
- depth=0,
- stale/current bytes still present in the slot area.

The lifecycle must be tied to confirmed control-flow boundaries rather than inferred from those values alone.

## Candidate boundaries, not confirmed hooks

Observed candidates:

- `00:A0DE`: root-end candidate for this route
- `00:9FB0`: post-end return point observed
- `00:9FF7 / 00:A01A`: later root-like resolution with mode1684=01

However:

- `9FF7` is also used for child resolution,
- the next mode01 route is not a verified normal field conversation,
- the run did not meet its intended stop condition.

Therefore none of these addresses is promoted here to a final provenance invalidation/creation hook.

## Test defects

The part2 script had two material control defects.

### Invalid savestate call

A periodic save was called directly from a frame callback:

`createSavestate`

Mesen reported:

> This function must be called inside an exec memory operation callback for the main CPU

The generated `periodic.mss` was zero bytes and is excluded.

### Stop condition mismatch

The script expected a later normal-side A070 condition, but after the root-end candidate the run entered mode1684=01.

As a result:

- intended clean stop did not occur,
- `NEXT_ROOT_RESOLVED` was not recorded,
- clean runner exit code was not obtained,
- final log extends to frame5672.

## Savestate status

Nonempty states were created from exec callbacks:

- `root_end.mss`
  - size: `129,288 bytes`
  - SHA-256: `145297fafb13eb5a152e3b361e97344e7cfc091fd4c084ad7cd05b8557189486`
- `next_root_entry.mss`
  - size: `125,443 bytes`
  - SHA-256: `f6cf9df5e10ed2963f9b37c6ff93f646ed6a0fc59d858f14cef3c6e993a9c08d`

They were **not reloaded and verified** in this unit.

Do not call them verified resume checkpoints.

## Effect on the work plan

This failed-completion run is the concrete reason to insert the common-test unit before further gameplay conclusions.

The root-lifecycle question remains unresolved.

Execution order now follows:

1. pass the common environment/save/reload/stop test,
2. verify one normal field conversation from a known field state,
3. continue the approved remaining-work plan.

Do not rerun the flawed scripts unchanged.
