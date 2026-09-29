# Unit 6: active overlay native return / whole-conversation abort runtime — 2026-09-29

## Result

**PASS within the bounded Unit 6 fixture.**

The reviewed 2026-09-23 connection PoC was rebuilt to the known SHA-256
`b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`, then the
postbattle active-overlay savestate `ui_fixed_return/state.mss` was used to test two
lifetime boundaries that were still open after the scope-load work.

No production ROM or final RAM layout is approved by this result.

## 1. Native -> event return while overlay scope is active

A controlled 3-byte mini-script (`08 00 15`) was selected at the existing `00:A0A5`
dispatch point while the reviewed postbattle scope was `7F:FF10/FF11 = 5A/03`.
The observed path was:

`00:A17F -> 00:A184 -> 01:BEB7 -> 00:A188 -> 00:A18D -> 00:A0D2`

Confirmed:

- scope remained `5A03` throughout the native excursion,
- event context `129B..12BB` at native begin and restored return was equal,
- X/Y/P/DP/DB/SP returned to the event-side values,
- DP moved `1200 -> 1800 -> 1200`,
- A was **not** blindly rewound (`0000 -> 8822` in this run), preserving the native side effect,
- the scope was cleared only after the root event exited and the existing wrapper cleanup ran.

This closes the specific question of whether temporary native execution should be treated as an
overlay-root lifetime end: for this tested path, it must not.

## 2. Whole-conversation abort exposed stale overlay provenance

A controlled overlay parent called the original event `01FF`. The original child contains
`40 4B`, reaching the existing termination handler:

`00:B861 -> STZ $9B -> 00:A0DE -> field`

Before any new fix:

- call depth was 1 at `B861`,
- `STZ $9B` reduced depth to 0,
- no ordinary `A154/A168` parent-return path ran,
- the overlay parent was not reselected,
- **but `7F:FF10/FF11 = 5A03` remained live after returning to field**.

Therefore the 9/23 PoC already avoided parent resurrection, but whole-conversation abort left a
stale overlay scope marker. This was a real Unit 6 gap, not merely an untested theoretical case.

## 3. Minimal guarded abort invalidation PoC

The bounded candidate leaves original `B861..B864` (`PLX; JSR A334`) untouched and replaces only
its existing tail at `00:B865`:

`STZ $9B; JMP $A0DE`

with a jump to a 41-byte extension helper. The helper:

1. preserves P and A,
2. checks only whether `7F:FF10 == 5A`,
3. when active, clears `7F:FF10`, `7F:FF11`, and backup-valid mark `7F:FF41`,
4. restores P and A,
5. executes the displaced `STZ $9B`,
6. jumps to the original `00:A0DE` exit.

The backup payload `7F:FF20..FF40` is deliberately left intact; clearing `FF41` invalidates it.

### Dynamic comparison

With an active overlay scope and synthetic pending-backup mark:

- `B861` entered at depth 1 with scope `5A03`, backup mark `5A`,
- `A0DE` was reached at depth 0 with scope `0000`, backup mark `00`,
- the parent overlay was not resurrected,
- field execution resumed,
- CPU/event-exit state at `A0DE` matched the unfixed abort run,
- the only full-WRAM differences between unfixed and fixed active runs were exactly:
  - `7F:FF10`,
  - `7F:FF11`,
  - `7F:FF41`.

For the scope-inactive control, patched and unpatched runs produced byte-identical final
131,072-byte WRAM images. This bounds the hook's tested effect to the active overlay scope.

## Fixture and provenance

Inputs:

- SFC Rev.1 SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`,
- WSC SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`,
- rebuilt 9/23 connection PoC SHA-256 `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`,
- active postbattle state SHA-256 `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839`,
- MesenCore SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`.

The private probe redirects the active slot at the reviewed `A0A5` dispatcher to expansion-ROM
mini-scripts. It does not claim that Sheryl naturally calls `01FF`; `01FF/B861` is used because the
whole-conversation termination semantics are already established in original data/runtime.

Machine-readable evidence:
`research/evidence/UNIT6_NATIVE_ABORT_RUNTIME_2026-09-29.json`.

Private raw evidence is stored as `UNIT6_native_abort_checkpoint_2026-09-29.zip` (Library ID `libfile_943e894303408191814c5dc7f7918654`, 510,752 bytes, SHA-256 `b7c19b8d4c6e6351f302a93abc7b4a908a3c90027f1bafd258336149eb294310`, 49 entries, CRC PASS). Probe ROMs/original ROMs/MesenCore are not committed to GitHub.

Reproducible observer/runner:

- `tools/unit6_native_abort_probe.lua`
- `tools/unit6_native_abort_replay.py`

## Limits

Not closed by this test:

- interrupt/reentry safety,
- overlay jump semantics,
- repeated/multi-level unwind,
- final production hook placement,
- final RAM/flag allocation (the `7F:FFxx` layout remains PoC-only),
- Magic Island-specific connection paths.

The B865 / 21:BA00 hook is therefore a **Unit 6 PoC candidate**, not an approved production patch.