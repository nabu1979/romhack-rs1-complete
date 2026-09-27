# SFC battle dispatch checkpoint — 2026-09-15

Reviewed: 2026-09-27

## Source identity
- report size: `5,792 bytes`
- report SHA-256: `2b03974368e356519108a3e64b84d716375061f398f5def1d4db434daa2f943d`
- ZIP size: `782,271 bytes`
- ZIP SHA-256: `68611634a35f0fedce706715e0b3edfdea1fd8006ad0d8284529dd12bd7fdf35`
- entries: `45`
- expanded total: `818,380 bytes`
- ZIP CRC: pass
- file_hashes manifest: 44/44 match
- ZIP report equals separately supplied report

## Review result

Accepted as **context+enemy-ID action-dispatch boundary PoC**.

Confirmed:
- previous origin-handoff still reaches post-startup VM80E2,
- exact active-context fields plus enemy F5 enter dedicated branch,
- target branch uses fixed test spell81:07,
- other10 cases return through original AI,
- 10/10 fallback cases match original action/metadata/RNG/SP/VM-stack/data-bank/context,
- fallback `1300..13FF` 256-byte work area matches original,
- original enemy-data region is unchanged,
- original PRNG code is unchanged.

Not confirmed:
- WSC selector body,
- continuous battle-start -> action-selection execution,
- natural F5/Sheraha encounter,
- target/effect execution,
- final production RAM layout.

## Validation

`validation.json`:
- PASS within boundary fixtures
- original_cases12
- patched_cases12
- fallback_matches10
- selected_test_actions2
- full_startup_to_AI_continuous=false
- WSC_AI_implemented=false

Unit2C remains **in progress**.
