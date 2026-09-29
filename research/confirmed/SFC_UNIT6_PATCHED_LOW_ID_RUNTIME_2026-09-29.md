# Unit 6: patched-ROM low-ID delegation supplement — 2026-09-29

## Result and scope

**PASS for the bounded 00FF / depth0 control. Unit 6 remains in progress.**

This supplements `SFC_UNIT6_DIRECT_JUMP_RUNTIME_2026-09-29.md`. Its original
five cases tested low IDs on the base PoC and high-ID delegation on the patched
PoC, leaving patched low-ID execution untested. The existing builder, 76-byte
helper, source script and main observer are reused unchanged.

Four supplemental cases now compare base/fixed ROM × active/inactive scope.
The base is the reviewed 9/23 connection PoC, **not** the stock SFC ROM. No
original five-case emulator rerun was needed; their saved evidence was reviewed
separately below.

All four cases:

- restore the same identified postbattle state and inject only the existing
  private depth0 source `22:BA00..BA02` (`00 FF`);
- reach `A190 → A1A4 → A01A → A070`, with X=`00FF` at the original resolver;
- select original event `1A:E04E..E04F` at unchanged depth0;
- retain the selected scope state through resolution;
- reach wrapper cleanup at frame30 and finish with scope `0000`;
- have identical final 131,072-byte WRAM, SHA-256
  `2d59b6da610c5ecdc712dc21ebf1dcba49dcc55e6c4df53e962ad3ca6048ede1`.

Only fixed-ROM cases enter `21:BC00`. Neither enters the native branch.

## Boundary comparison and permitted observations

For each active/inactive pair, PC/A/X/Y/P/DP/DB/SP, depth, current slot, table
mode and scope match at all four sampled boundaries. The live CPU stack from
SP+1 through `1FFF` also matches byte-for-byte. This is not a claim of equal
cycle timing or equal whole-machine state.

| Boundary | Scope active: base vs fixed WRAM | Scope inactive: base vs fixed WRAM |
|---|---|---|
| `A172`, before classification | identical | identical |
| `A190`, original low-ID branch | two popped stack bytes differ | same two popped stack bytes differ |
| `A070`, resolver completion | identical | one popped stack byte differs |
| `21:B096`, wrapper cleanup | identical | identical |

At `A190`, SP=`1F09`. Offsets `1F08` / `1F09` change from `A7 / 00` to
`00 / A0`, matching the added helper's PHA/PHP saved A/P bytes after they have
been popped. They are outside the live stack.

At inactive `A070`, SP=`1F05`, and offset `1EEF` is `3B` in base versus `3E`
in fixed. Adjacent bytes are `89 00`, consistent with saved addresses
`00:893B` / `00:893E`, both in the original wait loop. An interrupt timing
explanation is an **inference**, not a traced write-provenance result. This
intermediate difference is explicitly retained; it is gone at final cleanup.

These observations do not approve arbitrary stack differences in production.
The supplement checker accepts only the recorded boundary differences and
requires exact final WRAM equality.

## Reproduction and validation

```bash
python3 tools/unit6_direct_jump_low_id_replay.py <private-workspace> \
  --runs <fresh-directory> --output <result-json>
```

The same command with `--verify-only` checks already collected data without
starting Mesen. The environment and source hashes must still match.

- Supplemental collector: `tools/unit6_direct_jump_low_id_probe.lua`. It adds
  read-only snapshots, then executes the unchanged original observer.
- Supplemental runner/checker: `tools/unit6_direct_jump_low_id_replay.py`.
- Final collection: four processes, exit0, explicit FINISH, no timeout,
  empty runner logs and no Lua exceptions. Saved-data verification also PASS.
- Base/fixed probe ROM hashes are exactly those in the preceding five-case
  evidence (`c7328ad8…` / `9c4bca9e…`). No new ROM-side change was made.
- Base-to-fixed changes are restricted to the existing four-byte hook,
  checksum, 76-byte helper and one-byte private target. No other code/data
  bytes differ between these two probe ROMs.
- SFC input SHA-256 remains
  `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`.

The ROM, state and MesenCore match the preceding evidence. This Work's runner
is SHA-256 `9f35e5637858df451bd2115144faa1facf9c1332596c0860c292fbd72d325aed`;
the earlier Chat runner was `ab8e33fc…`. Do not describe them as identical
executables. Full identities and per-file hashes are in the JSON evidence.

Two preliminary collections exposed overly strict checker expectations, not
changed ROM behavior: an intermediate stack byte, and in one process 6,055
native Mesen uninitialized-read tracker messages. Every recorded trace and
WRAM snapshot in those attempts is byte-identical to the corresponding final
case. Their diagnostic log is retained privately. The intermittent tracker
diagnostic cause is not established; it is not a Lua exception. The checker
records this exact diagnostic category and rejects other nonempty log lines;
it does not silently claim all future logs are empty.

## Repair of the prior source identity

At base commit `e0359042de07e0302cdc5d1462552e1f055aa019`, GitHub's
`tools/unit6_direct_jump_replay.py` hashed to
`99f9f0e1b16be6be1589adb6e12009be4422b6baf9adaea5ed588fcf57228714`,
while its execution evidence recorded
`f0d984c10d66bf1812bfeaa8360fd62379b9ddc2f28096f9c93f2846f88abea5`.

The saved private checkpoint contains the latter exact executed file. The
GitHub copy had shortened comments, an equivalent bytearray assignment and
a removed check for an unused trace tag. Restore the checkpoint copy
byte-for-byte, so the existing source identity is reproducible. Generated
ROM hashes are unchanged; no helper redesign is involved.

The prior ZIP was directly checked:

- SHA-256 `bd7c0bfde0da69c0c8cbb8bf634a8f2430d732e89689cd8bb07a1489d390351a`;
- 50 entries, CRC PASS;
- all 35 file hashes/sizes referenced by its raw result match;
- raw result hash matches the public evidence;
- original checker `verify()` passes on the stored five traces/snapshots.

That is a saved-evidence review, not a repeat of the original emulation and
not a claim that the older runner is present locally.

## Next boundary, not a frozen implementation

The tested direct-jump helper reads the scope marker and source slot, then
writes five slot bytes individually. It uses **no shared pending-transition
token**. Testing a hypothetical token is unnecessary unless the subsequent
call/resolver design actually selects one. The remaining questions concern
what can observe or re-enter during the chosen hook's real read/write window.

Existing native return and ordinary overlay→original child return fixtures
show the original engine can perform those bounded returns. They do not by
themselves require additional generic return hooks. This reduces the next
design review to required entry/transition routing and lifetime exits, with
interrupt/reentry tests tied to the surviving mechanism.

Still unconfirmed: arbitrary target/depth coverage; interrupt/reentry at the
candidate hook; final hook/RAM placement; failed-load return to a reachable
live overlay caller; full event integration. The temporary helper still uses
the depth0 slot and is not production implementation. Unit 7 placement and
Unit 10 approval boundaries are unchanged.

Machine evidence: `research/evidence/UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.json`.
Current restart: `checkpoints/UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.md`.


## Private raw evidence

- `UNIT6_patched_low_id_checkpoint_2026-09-29.zip`
- Library ID: `libfile_7fd9e9d22280819194cf3224897b6803`
- 1,196,845 bytes; 68 entries; ZIP CRC and file manifest PASS
- SHA-256: `57f49abbe8aa719a177df55ce9e443880aa61868cb159b3c453caccf53b93f30`
- Includes final traces, boundary/WRAM snapshots, scripts, identities,
  saved-evidence review and the preliminary native diagnostic example.
- Excludes ROMs, generated probe ROMs, savestates and core/runner binaries.
