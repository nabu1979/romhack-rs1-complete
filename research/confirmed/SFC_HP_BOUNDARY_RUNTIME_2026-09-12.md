# SFC HP boundary runtime test — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_HP_boundary_test.zip`
- size: `7,900,223 bytes`
- SHA-256: `d6f1a7f1c50f1af5d00f95e1717a068e0ffdcaede1f5f0850754f6f216db06e9`
- entries: `88`
- expanded total: `8,328,862 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: present and internally verified by the source artifact

Source report:

- `deliverables/SFC_HP_boundary_test.md`
- size: `7,709 bytes`
- SHA-256: `4a8f906ac6b900e478454a5d0516dd0aa76907bf478b7f968b6abbc0811dd848`

No ROM patch or completed-game implementation was created.

This is an **artificial CPU/WRAM fixture executing original ROM VM/native paths**, not a natural battle.

## Environment

Base ROM:

- size: `1,048,576 bytes`
- SHA-256: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

MesenCore:

- version: `2.1.1`
- commit: `b9fa69ddc6d0a331fb103fdb5eef6904305703c2`
- SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`

Runner:

- SHA-256: `b0b03326d4d0ec203cddb4dc285e184e1c2d64fb0433e734ce739cd9067be64e`

Source state:

- `analysis/work/gray_verified_field_ready/last.mss`
- size: `130,328 bytes`
- SHA-256: `29bc28951140de11c1e739ed453e2c3f04c058980f34c80c352a2290e0c8ca2f`

## Fixture scope

The fixture:

- restores the known source state,
- performs a preflight input/readback check,
- verifies savestate create/reload,
- disables interrupt/DMA sources for unit isolation,
- directly sets CPU/VM state to the already mapped original VM paths,
- directly initializes current HP, maximum HP, and amount in WRAM,
- runs the original ROM arithmetic path,
- records resulting HP/max/result/branch/step count,
- saves before/after states for each case.

This does **not** prove natural enemy initialization, normal damage generation, interrupt safety, display, complete defeat, or battle return.

## 26-case boundary matrix

The supplied checker validates all 26 observations.

Summary:

- damage cases: `17`
- heal cases: `9`
- boundary families:
  - `32767`
  - `32768`
  - `40000`

Representative observed results:

| case | observed result |
|---|---|
| 32767 - 1 | 32766 |
| 32768 - 0 | 32768 |
| 32768 - 1 | 32767 |
| 40000 - 0 | 40000 |
| 40000 - 1 | 39999 |
| 40000 - 40000 | 0 / zero branch |
| 40000 - 40001 | 0 / zero branch |
| 40000 - 7232 | 32768 |
| 40000 - 7233 | 32767 |
| heal 39999 + 2 with max40000 | 40000, effective heal amount1 |

The complete result table is retained in the source ZIP and normalized below.

## Direct runtime conclusion for the reviewed arithmetic path

For the tested original ROM path:

- values `32767`, `32768`, and `40000` are retained as expected,
- nonlethal subtraction is correct,
- lethal/overkill subtraction floors at zero,
- zero vs positive branch selection matches expectation,
- healing caps at maximum HP,
- maximum HP40000 is preserved,
- crossing the 32767/32768 boundary behaves as unsigned arithmetic,
- no HP40000-specific correction is required in this tested arithmetic path.

Therefore the project decision is:

> **Do not add an HP40000 arithmetic patch for this reviewed original path.**

There is no evidence from this test that Shelah HP must be reduced to32767.

## Important scope limit

This result does **not** mean:

- SFC-wide safe HP maximum is40000,
- SFC-wide safe HP maximum is65535,
- every battle HP path is verified,
- full enemy defeat is verified,
- victory/result processing is verified,
- battle return is verified,
- display is verified,
- F5 is safe.

The correct wording is:

> HP40000 requires no change in the reviewed original subtraction/heal-cap/zero-branch path.

## Full-suite timeout vs replay success

The final 26-case harness produced all 26 observations and all expected values.

However, the outer process exceeded its 20-second runner limit:

- full suite exit code: `124`

The report explicitly does **not** re-label that process as a normal exit.

A saved checkpoint for case26 was then reloaded in a separate bounded replay:

- case: `40000 - 7233`
- expected/observed result: `32767`
- max HP: `40000`
- branch: positive
- VM stack: expected
- CPU SP: expected
- replay exit code: `0`

Replay trace:

`RESTORED case26 hp=40000 max=40000 amount=7233`

`PASS case26 hp=32767 max=40000 branch=positive steps=1079`

This establishes that the saved artificial-case state can be reloaded and the same path completes normally.

It does not retroactively change the full-suite process exit code124.

## Failed-attempt history

The source artifact preserves two earlier invalid attempts.

### attempt1

A savestate reload was attempted from the same callback context after saving.

Mesen rejected the call.

The script did not stop immediately after the error, so later output is not used as success evidence.

Runner exit: `124`.

### attempt2

The script was changed to stop on the error and recorded the actual callback restriction.

Runner exit0 does not make the analysis successful; the attempt is retained only as failure diagnosis.

### final harness

Next-case restore was deferred to a later CPU exec callback.

All26 observations completed.

Outer runner timed out after observations were already written.

## Checker

`check_sfc_hp_boundary.py` validates actual Mesen output against expected arithmetic.

It checks:

- 26 rows present,
- input case identity,
- observed current HP,
- observed maximum HP,
- work value138D,
- effective amount,
- positive/zero/writeback branch,
- preflight save/reload/input markers,
- checkpoint replay PASS,
- replay exit0,
- environment file hashes.

The checker does not substitute Python-only arithmetic for ROM execution; Python is used as the expected-value oracle.

Checker source:

- size: `1,798 bytes`
- SHA-256: `6a69db6691aeafc62192f9979e612098b5637d1a750282eb609552123eccf805`

## Unit 2B conclusion

The approved Unit2B scope was to test the relevant boundary values and evaluate whether HP40000 needs a local correction.

That scope is satisfied.

**Unit 2B is PASS / complete.**

Current HP policy for the reviewed arithmetic path:

- retain HP40000,
- add no HP arithmetic patch,
- do not copy a G&S HP correction,
- keep real-battle integration as a separate unresolved check.

## Remaining integration gap

Still unconfirmed in a real battle:

- HP reaches zero through normal battle damage generation,
- enemy defeat/removal completes,
- victory/battle-end processing completes,
- battle returns normally,
- event/battle integration remains intact.

This is an integration question, not evidence that the arithmetic path itself needs correction.

## Historical next-step text

The old Work response proposed next observing one real battle from HP zero through defeat and battle end.

That is historical workflow text, not a current user request, and does not automatically start that battle test.


## Later integration note

A later natural battle confirms the mapped HP-zero branch on the **player-defeat** side and continues through field return/rescue/rematch.

That result strengthens confidence that the zero branch is operational in normal battle flow, but it does not convert this artificial Unit2B fixture into natural HP40000 proof.

The Unit2B decision remains:

- no HP40000 arithmetic patch for the reviewed path,
- natural enemy HP40000 / enemy defeat / victory still separate integration questions.
