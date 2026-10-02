# Unit 9 — Sheryl native-input accept/decline connection

Date: 2026-10-03. Baseline main: `0fe8087f201c0192bbdab558450dbdcbca0ef733`.

**PASS for this bounded connection only. Unit 9 remains in progress.**

## Result and boundary

From a recorded map02 field position, ordinary controller input enters the guarded Sheryl conversation, displays the official ring response and explanation, and presents two native SFC choices. No choice value, event cursor, CPU entry, inventory, B8, or battle result is injected during these natural-input cases.

- Upper choice + A reaches original battle initialization entry `02:8000` through the existing child0800/selector09 connection.
- Down + A selects the lower choice, closes both windows, returns to the field, and clears the transient conversation scope. Inventory and B8/B9 are unchanged.
- Down, then Up, then A returns to the upper choice and reaches the same battle entry.
- No input after the choice opens leaves it waiting for90 frames, with no branch or battle start.

The accept runs stop **before executing battle initialization**. They do not prove combat, victory, reward, postbattle return, or defeat behavior for this modified fixture. The old connection skeleton's earlier victory evidence retains its own historical scope.

The start position was prepared in the historical PoC. Ordinary input here proves conversation entry and choice operation from that position, not world progression, natural walking/approach, other maps or parties.

## Inputs reused and corrections

The private Unit9 bundle matched baseline main; all27 manifest entries, all28 SHA256SUMS entries and ZIP CRC passed. Its connection ROM, return savestate, native samples/driver and historical field/battle skeleton were retained.

The exploratory direct-dispatch choice fixture was not treated as confirmed UI behavior. At that entry its player window was not initialized as a native choice window; selection count became0 and the branch could advance immediately. The corrected fixture uses the original conversation path and the native `11 / 17 / 18` window/choice operations, then waits with count2 before opcode19.

The bundle's runner `2a730528...` has no imported `SetSnesConfig` and produced no accepted controller input in the initial direct fixture. It remains a valid identity for the earlier routine-only tests. This Work built `tools/mesen_sfc_input_runner.cpp` from the public historical SFC-input runner, explicitly sets Port1 to `SnesController`, and sets emulation speed0. The core was not rebuilt.

## Official content and local implementation choices

WSC primary ROM identity: `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` (4,194,304 bytes).

The builder reads the following bounded slices directly from that ROM:

- 0402 upper choice: offsets688142..688148, 「かしてください」.
- 0402 lower choice: offsets688151..688156, 「またこんどで」.
- 0419 explanation: offsets759236..759268, including its original text/line commands.

The ring response is reused byte-identically from the reviewed connection ROM. Its original dialogue setup is retained. This is a minimal conversation connection, not the complete official position/actor choreography.

Opcode19's table keeps the WSC-shaped `00FF / 0403` branch shape. Upper selection skips the placeholder and reaches the registered0403 source; lower selection skips both and closes the windows inline. Neither numeric04xx nor00FF globally authorizes an overlay.

At `00:A172`, the bounded helper authorizes only all of:

- scope marker5A;
- conversation phase01;
- current depth0;
- source bank22 and exact source cursorBA4D.

It replaces the current slot with existing `22:B012..B015`, without incrementing depth. That existing segment calls child0800, whose original engine context creation increments depth to1.

The helper sets `7F:FF11=04` as a **local accepted-this-conversation marker**, not a user-approved permanent format. A20-byte helper at21:BD00 consults the old victory bit only for that marker. This prevents the historical wrapper from displaying postbattle text after decline when `$15F2=0001` remains from an earlier victory. Both PHP/PLP and the original LDA/AND flag behavior are retained at this eligibility boundary. The existing wrapper eventually clears FF10/FF11.

No persistent flag or extra transient allocation is added. B8 is untouched. The historical PoC still contains legacy FF20..FF41 mechanisms; retaining this private baseline as a bounded specimen does not adopt them as the Unit7/production design.

## Runtime checks

| Case | Selected value | Result | Frame |
|---|---|---|---:|
| Upper + A | 00 | original02:8000 reached | 256 |
| Down + A | 01 | field return; scope0000/depth0 | 222 |
| Down, Up, A | 00 | original02:8000 reached | 256 |
| No input at choice | none | still waiting; no battle | 250 |

Choice wait begins at frame160 and committed selection occurs at182. The observer only restores a savestate and supplies controller buttons in these cases. Inventory `$101D..$1098` and B8/B9 match the restored state in all four cases.

Six negative delegation cases were paired against the unchanged connection PoC: scope inactive, wrong phase, wrong depth, wrong source cursor, wrong bank, and original low-command source. These are artificial classification-boundary controls, separate from the natural-input cases.

All6 pairs match PC/A/X/Y/P/DP/DB/SP and live stack at original continuation `00:A176` or `00:A190`. Full WRAM equality is **not** claimed. Exactly5 bytes `$1EEC..$1EF0` differ, all at/below restored SP1EF0. The recorded NMI entry at00:8488 has SP1EEC: base returns to00:A174, patched returns to21:BC00. The subsequent helper PHP/PHA also overwrites popped stack bytes. Those recorded NMI return addresses and helper push/pop explain this bounded used-stack residue; all other WRAM and live stack `$1EF1..$1FFF` match. This is not a new general interrupt-safety proof.

One preparation run, four natural-input runs and twelve paired-control runs finished with exit0 and no Lua exception. Successful recorded executions were assembled and verified without repeating the already-completed natural-input cases after checker corrections. Per-run execution identities were recorded afterward from this Work's observed invocations; this timing is explicit in private `execution.json` files.

## Bytes, protection and environment

- Reproducible fixture: 2,097,152 bytes; two independent builder calls byte-identical.
- Fixture SHA-256: `2477d50c5239764ac211514beb05c1ce26d6896ad30c773f78bcdf13399d588c`.
- New script:83 bytes at22:BA00..BA52 (exclusive endBA53).
- Jump helper:97 bytes at21:BC00.
- Post eligibility helper:20 bytes at21:BD00.
- New payload:200 bytes. Existing expansion code is changed locally by5-byte postcheck and31-byte root-slot representation; the manifest records every interval.
- Relative to the identified9/23 PoC, original1MiB differences are only four classifier-hook bytes002172..002175 and four checksum bytes007FDC..007FDF. No other original byte changes.
- Original maps/event bodies/pointers and other existing expansion content are unchanged relative to that baseline. Original music/driver/sample bytes and accepted four-voice Song30 are not changed. Song30 is not integrated here.
- This is not the Unit8 capacity specimen or final placement approval;2MiB remains the target.

MesenCore binary SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`. Its exported API reports version2.1.1 and build date `Sep 8 2026, 10:40:18`. Bundle provenance records commit137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1; that source commit was not independently reconstructed here.

New runner SHA-256: `2b22a5ebe970e7d520cde1bf13670bc647ef00b8c0641e698ca37aa2c5235b38`. Runner source SHA-256: `3420835e38227a2895327f0ae29e75e0cf7ea7c44b5fc675abea1be5f87dcaf3`. Build: Linux x86_64, g++13.3.0, C++17, `-O2`, headers from the previously restored Mesen source, linked to the unchanged core. `Core/Shared/SettingTypes.h` SHA-256 is `7427baa2051459d0e7d9bb13bd9ddfd5406b72c2010c82536b8dfdd09fa4ac04`.

Runner initializes software rendering, disables host audio/video/input, explicitly installs the SFC controller for Lua input, and uses a distinct `RS1_MESEN_HOME` for each run. API input is applied with `emu.setInput(...,0,0)`. Each process has45-second emulator deadline and55-second outer timeout.

## Reproduction and remaining work

Public sources: `tools/unit9_sheryl_choice_fixture.py`, `tools/unit9_sheryl_choice_probe.lua`, `tools/unit9_sheryl_choice_guards_probe.lua`, `tools/unit9_sheryl_choice_replay.py`, `tools/mesen_sfc_input_runner.cpp`.

Machine-readable evidence: `research/evidence/UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.json`. Private raw traces, RAM captures, screenshots and states are preserved separately; ROMs and runtime binaries are excluded from that evidence archive.

Reproduction commands and the next boundary are in `checkpoints/UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.md`.

Remaining: confirmed seven-stone/free-slot gate into the conversation; B8/revisit/normal approach; victory-only reward and defeat/abort non-award; Diamond definitions/effects; Magic Island/Emerald; Song30 game routing; menu save/load and required integration/protection regression. B-button semantics, mapAA, other NPCs/party sizes and the postbattle behavior of this changed fixture are not covered. Unit10 still requires separate explicit approval.
