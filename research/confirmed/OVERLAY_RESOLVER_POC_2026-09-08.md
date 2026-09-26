# Overlay resolver PoC — confirmed results from 2026-09-08

Initial test date: 2026-09-08  
Reviewed: 2026-09-26

## Scope

This note extracts the verified portion of the former Work artifact `ロマサガ_overlay_PoC検証更新_2026-09-08.md` and its checkpoint.

This PoC validates a **resolver dispatch boundary and return path only**. It does not establish the full Sheraha event, event flags, battle integration, save compatibility, interrupt safety, or a release ROM.

Source report SHA-256:

`4aa6eb9f0237123119077aa0e39aeba76e9e3ff5beba30e137e9cd489cbbbc3c`

Checkpoint ZIP SHA-256:

`0f7781f892da414518171513a26359cda45bbd40a10a0900635452a254d0274d`

## Correction to the earlier PoC

The earlier cross-bank return method was wrong because an RTS executed in the expansion bank does not restore the original program bank.

The corrected PoC:

- enters the expansion resolver through a JML hook,
- preserves/restores the relevant X and P state,
- replays the overwritten original instructions on the original path,
- returns to the original resolver flow,
- returns from the expansion side by JML to the original-bank RTS path at `$00:A070`.

Therefore, the earlier statement that the first cross-bank PoC had already returned correctly is superseded by this corrected result.

## Original resolver compatibility matrix

The corrected overlay resolver was compared against a control image using the same harness.

Three input conditions were exercised, each across IDs 0–1023:

| Condition | DB | Y | `$1684 & 1` | Cases | Differences | Bad stacks |
|---|---:|---:|---:|---:|---:|---:|
| ROM table path 1 | 00 | 0000 | 0 | 1024 | 0 | 0 |
| ROM table path 2 | 7E | 0008 | 0 | 1024 | 0 | 0 |
| Alternate table path | 7E | 0010 | 1 | 1024 | 0 | 0 |

Total: **3072 compared cases, 0 observed differences, 0 stack failures**.

Compared state was limited to:

- 8-byte resolver context
- A low 8 bits
- X/Y
- P
- SP
- DP
- DB

Not compared:

- A high/B register
- all RAM
- timing
- interrupt interaction
- real in-game alternate-table state

The alternate RAM table was synthetic.

Therefore this result is evidence that the corrected hook preserved the observed resolver outputs under the tested inputs. It is **not** proof that every original event behavior is unchanged.

## Additional dispatch test

A separate two-case boot test observed:

- original test index `0x0000` resolving to `1A:8000`
- overlay test index `0x0800` resolving to `22:8000`
- return to the caller with SP restored to `$1DFF`

The overlay payload was an inert copy of original data, not an official added dialogue/event.

`0x0800` here is the test harness **index value**, not a final production event-ID assignment.

## Production boundary not decided

The PoC used a broad comparison equivalent to `index >= 0x0800` for the added path.

That condition is **not approved for production** because it could capture original out-of-range behavior. The final added-event discriminator remained unresolved at this checkpoint.

## Later phase-2 refinement

The 2026-09-11 phase-2 review in `research/confirmed/SFC_PHASE2_EVENT_ID_DISCRIMINATION_BOUNDARY_2026-09-11.md` keeps this PoC result but narrows its production interpretation.

- `index >= 0x0800` remains rejected as a production discriminator.
- The production candidate is to route to the added resolver only when the request is already identifiable as added-side context.
- Original-side normal and out-of-range values should continue to the original resolver.
- The concrete context marker / call entry / RAM representation remains unresolved at that checkpoint.

Thus the 3072-case compatibility result remains evidence for the hook/return mechanics, not for a numeric production namespace boundary.

## Original-ROM protection test

The PoC builder/verification chain constrained original-ROM changes through an allowlist.

For the normal resolver PoC, the original 1 MiB allowlist was limited to:

- `0x00201A–0x00201F` — resolver hook
- `0x007FD7–0x007FD8` — 2 MiB test-container size code
- `0x007FDC–0x007FE0` — checksum/complement

Additional reset/trampoline ranges existed only in dynamic-test images.

The saved checkpoint reports:

- clean allowlist verification passed
- deterministic rebuild passed
- checksum test passed
- one-byte unauthorized mutations in representative dialogue, pointer, graphics and music locations were rejected
- truncation was rejected

During 2026-09-26 review, `verify_original_protection.py` was independently exercised with an artificial 1 MiB fixture:
an allowlisted mutation passed, an additional unauthorized byte failed, and a truncated candidate failed.

The actual SFC ROM was not re-run during the 2026-09-26 review.

## Conservative F5 scan included in this checkpoint

The checkpoint contains a static SFC F5 audit.

For the SFC Rev 1 hash
`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`,
the saved scan found no literal F5 in the structured fixed-battle records, monster table, monster-party table, loadout areas, or graphic-class table.

The scan also recorded literal F5 bytes in event/status ranges, explicitly warning that literal bytes in variable bytecode/data are not references without decoder evidence.

Thus this is only a conservative structured/literal scan and does not establish full F5 safety.

## Song 0x30 checkpoint side result

The checkpoint also contains the then-current WSC song-0x30 decoder.

Its saved static test tokenized all four tracks and rebuilt the decoded bytes exactly, with no unknown command opcode in the parsed region. The fourth track left one byte at the declared upper bound unparsed.

This establishes byte-token roundtrip for the parsed sequence. It does **not** establish SFC synthesis equivalence, exact audible timing, instrument equivalence, or complete musical semantics.

## Still unresolved at this checkpoint

- official added dialogue display through the overlay
- battle launch and result return
- event flag manipulation
- event completion and post-event game progression
- save compatibility
- interrupt / hardware compatibility
- Sheryl event control flow
- HP 40000 behavior on SFC
- Sheraha image conversion
- final song conversion
- full F5 collision audit
- final ROM capacity
- final production event-ID/discriminator design


## 2026-09-11 SFC input-runner correction

A later SFC dynamic-test checkpoint found that the former headless runner had not configured a Port1 SFC controller. Therefore earlier opening-screen tests that relied on Lua input must not be cited as proof that controller input reached the game.

This does **not** invalidate the 3072-case resolver compatibility matrix recorded here, because that comparison did not depend on gameplay controller input. The matrix retains its previously stated limited scope.
