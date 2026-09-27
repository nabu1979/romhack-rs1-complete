# SFC WSC base-stat initialization + repaired loader hook — 2026-09-16

Reviewed: 2026-09-27

## Source identity
- report size: 8,072 bytes
- report SHA-256: `3f1e4d02b4d8f4286765f712cbd6167bba7c18ba6f4da655b68aa1101930a7b6`
- checkpoint ZIP size: 2,505,633 bytes
- checkpoint SHA-256: `3da6cccab1401ec881073e699fbfa3bdb1241cab423d396aac8d43519043e007`
- entries: 138
- expanded total: 3,124,148 bytes
- ZIP CRC: pass

## Main conclusion
The WSC F5 eight-byte stat sequence is mapped into the SFC actor base/current stat regions and carried from ROM-side F5 creation to dedicated AI selection.

WSC values in storage order: `30, 63, 97, 53, 80, 57, 40, 120`.
ROM payload: `1E 3F 61 35 50 39 28 78`.

The same eight bytes are written to actor base `+16..+1D` and current `+1E..+25`.

## Loader-hook defect found and repaired
The previous hook replaced `09:F3B4..F3B7`. Original `09:F35E` branches to `09:F3B6` when enemy work-area allocation fails with X=0, so the previous JML placement overlapped the original failure target.

The repaired version:
- restores original `09:F3B4` LDX,
- restores original `09:F3B6` STA,
- moves the hook to `09:F3B8..F3BC`,
- skips expansion when X=0,
- reproduces the displaced original tail before returning at `09:F3BD`.

This repaired build is the continuation baseline after the earlier definition-loader/scoped-spawn prototypes.

## Validation
- target1 + fallback7 + allocation-failure1 = 9 local cases,
- target loads HP40000, all eight stats, mana, learned bits and Drain action,
- fallback actor area is unchanged,
- allocation-failure case preserves actor data and expected zero result,
- all nine match return registers, context and used stack window,
- integrated run observes all 24 definition bytes and reaches Whirlpool `81:07`,
- no Lua write to enemy ID/stats/HP/mana/action result.

Observed AI preparation copies only the latter four current-stat bytes `50 39 28 78` into `1324..1327`; a prior all-16-byte work-RAM expectation was a verifier error, not a game defect.

## Limits
This confirms storage/init connection, not complete battle semantics for all eight fields. Armor/resistance/name/graphics and natural official event conditions were still pending here.
