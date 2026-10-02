# Unit 9 — initial Sheryl gate connected to native dialogue

Execution UTC date: 2026-10-02. Baseline main: `b121dca1d7ac0f5e8bb673ff304c4e7201e25c01`.

**PASS for the bounded initial eligibility connection. Unit 9 remains in progress.** This continues the existing choice checkpoint; the date in the filename is the observed UTC execution date, not a replacement of its historical date.

## Confirmed result

The confirmed seven-stone/free-slot classifier is now called inside the existing guarded Sheryl wrapper, before opening its added dialogue scope. Its return01 alone enters the already tested official explanation/native two-choice continuation. Return00 and02 restore the caller and tail-delegate to original SFC conversation.

From the recorded map02 field position, all subsequent movement, conversation and choice are driven by controller input. CPU entry, event cursor, selected option and battle results are not injected. Initial inventory/equipment and B8/B9 are synthetic condition fixtures: this is not a claim that ordinary gameplay acquired those items.

Seventeen cases passed:

| Fixture | Observed result |
|---|---|
| Seven stones in common inventory, upper choice | Original battle initialization entry `02:8000`; B8/B9 and inventory unchanged |
| Same items, lower choice | Both windows close; return to field; transient scope cleared; no battle/reward/postbattle text |
| Seven equipped stones | Native choice count2; wait30 frames without a battle |
| Equipment/common inventory mixed | Same native choice/wait |
| All62 common records occupied except one count0, stones equipped | Eligible; native choice/wait |
| Each of `26/E0/E1/E2/E3/E6/E9` missing separately | Return00; original conversation then field; no added choice/battle |
| Common records0..61 full, physical62/63 empty, stones equipped | Return00; original conversation; unused physical records do not satisfy capacity |
| B8=1,2,3,15 with seven stones | Return02; original conversation; no initial choice or battle; progress unchanged |

In every case the128-byte physical inventory fixture,30-byte equipment fixture and B8/B9 byte remain unchanged. B9 was sentinelD. The gate restores its DP-relative scratch at caller DP1800 (`7E:182A/182B`); DP and DB also remain unchanged. DP/DB and scratch checks are actual entry/return comparisons, not a D=0 assumption inherited from the standalone fixture.

Three additional controls restore the original NPC conversation call at `01:C0D6`. Missing26, full62 and B8=1 enter original `00:980C` with identical PC,A,X,Y,P,DP,DB,SP in both control and patched runs: A0003,X00FF,Y0000,P20,DP1800,DB01,SP1F11. Both paths return to field with unchanged inventory/progress. This is a bounded entry ABI check, not an all-WRAM or all-interrupt equivalence claim.

## Official semantics and remaining dialogue

The authority is `WSC_SHERYL_DIALOGUE_STATE_MAPPING_2026-09-09.md`: seven stones precede both initial and revisit routes; initial free-slot failure goes to045A; revisit requires seven stones and has no repeat battle/reward.

The earlier helper's return02 is a **completed-state classification**, not permission to display official revisit text without the stones. This integration permits only return01 to enter the initial added sequence. Completed or denied cases currently use original SFC conversation. **Official045A full-bag text and041D/0415–0417 revisit text are not yet connected.** Consequently this PASS is initial gate/no-repeat-battle routing, not completion of the official dialogue state machine. Reserved B8=15 also blocks the initial route; the test does not redefine that value as a valid official progress stage.

## Implementation choices and preservation

- Existing map02/AA, event00FF and NPC48 comparison instructions are reused. A reconstruction without the new gate is checked byte-identically against the predecessor; the extended wrapper's relative branches are resolved by the builder.
- The outer wrapper already saves caller A/X/Y/P. It calls the classifier while those saves remain live; denied/completed paths restore them before tail-delegation.
- The existing gate assembler now accepts optional `org` and `callable_gate`. Defaults remain unchanged. The callable form replaces the three-byte gate stop loop with RTL plus padding and relocates local JSR/JMP targets. Item-search and free-slot semantics are reused.
- The259-byte form retains unreachable reward-helper bytes for compatibility/reuse. No reward entry is called in this task.
- Accepted-this-conversation markerFF11=04, choice source guards, official text slices, existing child0800, battle bridge and postbattle eligibility helper are unchanged.
- No new persistent/transient state field is allocated. Temporary scratch is restored. The inherited historical FF20..FF41 mechanism remains a PoC limitation, not Unit7 production layout.

| Data | CPU placement | File offset | Bytes |
|---|---|---:|---:|
| Rebuilt guarded wrapper | `21:B000..B0AB` | `10B000` |172 |
| Callable gate/shared helpers | `21:BE00..BF02` | `10BE00` |259 |
| Existing native choice | `22:BA00..BA52` | `113A00` |83, unchanged |

The old wrapper was161 bytes; new incremental allocation is **270 bytes** (11 wrapper growth +259 helper). ROM remains2 MiB. These are fixture allocations, not a revised Unit8 production budget.

Output SHA-256: `0ddce952a92faa779c52980d3483caf0a29f936279380862b584ee0fd307533e`.

Callable helper SHA-256: `a2b96c1bb8df4ac84b8c789be65fe4d4c3e1993576cc44db54750e07a9e9915b`.

Relative to the confirmed choice fixture, changes are limited to the wrapper, previouslyFF helper region and checksum/complement `007FDC..007FDF`. No further original code, event, song, driver or sample bytes change. This does not mean the inherited historical PoC has no original hooks.

The default standalone gate/reward fixture was regenerated and remains byte-compatible, SHA-256 `45164e53e857fa170786acaa154e7097b4187cccd2c0d96a95ab2c2560d4548f`. Two builds of the new fixture match exactly.

## Reproduction and retained evidence

- Builder: `tools/unit9_sheryl_gate_connection_fixture.py`
- Observer: `tools/unit9_sheryl_gate_connection_probe.lua`
- Replay/checker: `tools/unit9_sheryl_gate_connection_replay.py`
- Existing reused assembler: `tools/unit9_sheryl_gate_reward_fixture.py`
- Result/identities: `research/evidence/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.json`
- Resume: `checkpoints/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md`

Use the identified prepared field state (`prepare/final.mss`) from the preceding private choice evidence, SHA-256 `7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37`. No previous analysis or native-choice matrix needs to be restarted. The public replay regenerates fixture/control ROMs from the identified private historical PoC and WSC ROM. The original SFC ROM is needed to regenerate predecessors, not directly consumed by this incremental build.

Same MesenCore2.1.1 and input-capable runner binary identities were used as the preceding choice task. Version/build/source provenance, header/compiler/settings and all input hashes are retained in JSON; the source commit remains bundle-provenance only, not independently verified. Port1 is SnesController; per-process writable home; emulator timeout45 seconds, outer55 seconds. All20 recorded invocations exit0 and contain no checked Lua failure markers.

A development observer initially used return bank00 instead of01; its run showed field return but failed the timeout condition. It is excluded from PASS evidence. The final checker also distinguishes native00:BADA wait from the final CHOICE_WAIT log tag. Three already completed positive cases were reused with exact input/observer identities, then the full17+3 matrix passed `--verify-only`. No false claim of one uninterrupted fresh run is made.

Private evidence archive contains286 validated files (trace, RAM/state snapshots, captures, jobs, exit metadata and build manifest), plus a manifest. ZIP CRC and every payload size/SHA-256 passed. It contains no ROM, runtime binary or public source/document copies. Identity/location is in the public JSON. Raw traces/states are not committed.

## Not yet confirmed

Accept stops before `02:8000` executes: combat, victory/defeat, reward and postbattle round trip are not revalidated here. Full-bag/revisit dialogue, completed states with other possession fixtures, other maps/NPCs/party sizes, world approach, B-button, menu-save, interruption/end-to-end protection and production hook/RAM layout remain open. The prior choice/component evidence retains its own scope.

The next bounded task is victory-only Diamond reward wiring, with defeat/abort non-award checks. Preserve this gate and the accepted four-voice Song30. Unit10 still requires separate explicit approval.
