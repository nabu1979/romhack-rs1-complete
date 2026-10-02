# Unit 6 overlay call resolution and ordinary return

2026-10-02 JST. **PASS within the bounded fixture; Issue 4 Acceptance A.**

After original opcode1B argument consumption, parent cursor advance and depth/slot selection, an extension at **A01A alone** authorizes and resolves the registered overlay child. Original **A154/A168** then reselects the same overlay parent exactly once. No new B385-side hook or independent ordinary-return hook is used. No source token is injected at A01A.

This result does not make Unit 6 PASS or approve production hook/RAM placement. It closes the one-level `0407 → 041F`-equivalent mechanism question from [Issue 4](https://github.com/nabu1979/rs1-complete/issues/4).

## Basis and self validation

Technical input main was `b70692a1d351dc9c41c54a6772d3092b7d31e260`. Continuation uses `2f6832c44dee53b9734a8e1348c9351b31581a99`; its only change since the technical base is the WORKFLOW self-validation policy. The existing handoff inputs and original SFC/WSC ROMs were hash-verified. Historical Windows/WSL limitations were checked against the actual current environment, then resolved using the official Windows core and a new ctypes host.

The already-confirmed overlay-parent → original002E → parent fixture was first reproduced. Its active/control traces and final WRAM matched the historical saved evidence. That was environment validation, not new Issue4 evidence.

The new fixture has10 cases, all with exit0, expected explicit stop and no observer exception. Public-source execution was rerun after portable-path/ABI checks were added; all traces and all WRAM snapshots matched the first local execution. Frozen `--verify-only` checks every recorded file hash/length before evaluating the boundary conditions. Machine evidence: `research/evidence/UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.json`. The execution model confirms Issue4 Acceptance A under WORKFLOW; separate Chat/model review is not a gate.

## Fixture and source authorization

The controlled parent is `22:BA80..BA84`, bytes `1B 04 1F 15`; the child is `22:BB80..BB81`, byte `15`. They represent the required call/context/resolution/return only, not the complete041F presentation or its0420/0421 jumps.

The known9/23 state already carries scope `5A03`. One initialization at A0A5 redirects only the five parent-slot bytes to the fixture. Inactive controls also clear the two scope bytes there. After initialization the Lua observer is read-only with respect to CPU/RAM; it records boundaries, RAM snapshots, ROM source bytes and CPU slot writes. Periodic A input is shared by controls. All child installation is real ROM machine code.

The218-byte helper at `21:BE00` replaces the existing PoC's A01A JML destination. It checks saved P M8/X16, DP1200, DB00, existing scope5A03, depth1, Y8, X041F, saved parent `22:BA83..BA84`, and the registered ROM instruction `22:BA80=1B041F`. It then installs `80 BB 22 81 BB` into child slot `12A4..12A8`, performs TYX and returns through original resolver RTS `00:A070`. Fallback restores P/full A and delegates to existing `21:B200`.

The registration binds source position, parent extent and opcode/operand. Numeric041F, all04xx, or bank22 alone is insufficient. WSC IDs remain specification references, not an SFC global namespace. This bounded source check assumes the authorized-entry lifecycle represented by the known state; forged/stale contexts and arbitrary entry paths are not proven.

## Measured boundaries

| Boundary | PC | depth | parent current end | child current end | X/Y |
| --- | --- | --- | --- | --- | --- |
| CALL_BEGIN | 00:B385 | 00 | 22:BA80-BA84 | 22:8002-8002 | 0016/0000 |
| CALL_CHILD_CREATED | 00:B399 | 01 | 22:BA83-BA84 | 22:8002-8002 | 0000/0000 |
| RESOLVE_ENTRY | 00:9FF7 | 01 | 22:BA83-BA84 | 22:8002-8002 | 041F/0000 |
| A01A | 00:A01A | 01 | 22:BA83-BA84 | 22:8002-8002 | 041F/0008 |
| RESOLVE_DONE | 00:A070 | 01 | 22:BA83-BA84 | 22:BB80-BB81 | 0008/0008 |
| RETURN_UNWIND | 00:A154 | 01 | 22:BA83-BA84 | 22:BB81-BB81 | 0008/0000 |
| RETURN_PARENT | 00:A168 | 00 | 22:BA83-BA84 | 22:BB81-BB81 | 0000/0000 |
| PARENT_RESUMED | 00:A0A5 | 00 | 22:BA83-BA84 | 22:BB81-BB81 | 0000/0000 |

At B385 the observed source is22:BA80 and bytes1B041F. B38E is after both argument reads, with parent cursorBA82. Original A3D3 advances it toBA83 before B392; endBA84 is retained. B397 is observed **before** INC depth, B399 after it. Resolver-before child pointer22:8002..8002 is inherited state, not an already-initialized new pointer.

At A01A targetX041F, DP1F083E, Y8, depth1, parentBA83/endBA84 and scope5A03 naturally remain. DP1C has been overwritten by9FF7 from target to depth×8, but target survives in X/DP1F. Saved parent cursor−3 plus ROM registration identifies the call instruction; independently recorded B385/A01A source files agree. No B385-side retention or injected request metadata is needed for this fixture.

Resolution completes at frame1. Child end reaches A154 at frame5, A168 reduces depth to0, and A0A5 resumes parentBA83 once. Parent endBA84 reaches root exit at frame9. Call, resolver entry, child install, unwind and parent resume each occur once. The parent8-byte slot is unchanged from CALL_CHILD_CREATED through PARENT_RESUMED. Scope is5A03 through child/parent return and0000 after existing root cleanup. B861 abort is not used.

## Controls and permitted differences

| Control pair | Result | Limit |
| --- | --- | --- |
| active registered fixed/baseline | only fixed installs overlay child | baseline stops at21:B200; downstream failure is not asserted |
| inactive fixed/baseline | no overlay capture; CPU/context and live stack equal | same high target041F |
| unregistered22:BA90 fixed/baseline | no overlay capture; CPU/context and live stack equal | active scope and identical opcode/target |
| original-bank1E:A92C fixed/baseline | no overlay capture; CPU/context and live stack equal | synthetic original-bank source in a16-byte FF run, not natural original041F reachability |
| overlay→original002E fixed/baseline | original resolver/child1A:90B8..90E1 and parent return retained | sampled CPU/context/live stack equal; final131072-byte WRAM equal |

Negative high-target pairs stop at21:B200 before unsafe original table dereference. This proves delegation/boundary behavior, not downstream unknown-ID safety. At that boundary fixed/baseline differ only at popped-stack bytes7E:1F02 and1F03; SP1F03 and live stack1F04..1FFF agree. They are **not** whole-WRAM-equal at that intermediate boundary. Original002E also has those two residue bytes there; subsequent sampled boundaries and final WRAM are equal. Exact values are in the evidence JSON.

Runner logs contain only the accepted uninitialized-read diagnostic plus normal load lines, with1940–6007 diagnostic lines per case. Counts and raw-log hashes are recorded, other diagnostic lines are rejected. Their cause remains unresolved; this is not general memory/interrupt safety evidence.

## Identity and reproduction

| Input or script | bytes | SHA256 |
| --- | --- | --- |
| poc_rom | 2097152 | `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749` |
| state | 143876 | `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839` |
| core | 7143424 | `65f69a7bdb25c35fdca77c9c73e71ef3e8ec233380204d94cfc0179933048c74` |
| setting_types | 22247 | `1306e63ae83878228a05de780bda0a935c61d96e8d48023be1c558a6a9ac2c15` |
| runner | 4996 | `37b00ba4afd0f4c04d9d9e36314cf3012bc0768e7959e59cd59933b6ff750028` |
| observer | 5429 | `a1aedc75fc79c44aa46ee8a5d2455f66b188af94e4ee46ace9e8f63b3cb3d5e4` |
| replay | 17032 | `54785b2fc9651cb28adea5ebda84518c45d35e0b79ab98b5af657cfdc6ce98fe` |

Candidate ROM SHA256 `eda9ff8f05a86ffcd91a15dae660abd0956730f5b2de8255c7a4874facb5ec22`; baseline fixture `252b1b1bccbc79deb7eaefbac39ac02eedfcde8da62b8892db803790143f2127`. SFC Rev1 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`; WSC `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`. Actual runtime is official Mesen2 2.1.1 Windows x64, embedded BuildSha `137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1`, package SHA256 `23ccc2bc060b663c68dad3a8c5d6da7d23a50f872d04f135bafa2b04ff7d5cbe`. It is distinct from historical Linux core15df6e… and runnerb95722…; no binary-identical claim is made.

Supply private workspace `handoff/private/probe/connection_probe.sfc` and `handoff/private/state/ui_fixed_return_state.mss`. The source state/probe pair is indispensable private input; original ROMs, state, generated ROMs, raw trace/RAM, official binaries and bulk emulator source are excluded from git.

Download the pinned official Windows ZIP from `https://github.com/SourMesen/Mesen2/releases/download/2.1.1/Mesen_2.1.1_Windows.zip`. With the recorded Mesen2 source checkout at workspace/runtime/mesen_2.1.1_source, run:

```text
python tools/extract_mesen_windows_core.py <official-zip> --output <workspace>/runtime/official
python tools/unit6_overlay_call_replay.py <workspace> --runs <fresh-private-runs>
python tools/unit6_overlay_call_replay.py <workspace> --runs <saved-private-runs> --verify-only
```

The source checkout is tag2.1.1/commit137ae7c…; SettingTypes.h must match the recorded hash. Options `--core`, `--runner`, `--setting-types` allow explicit private paths. Execution is validated on Windows; saved checker logic is portable with matching identity inputs. Windows host validates DLL/header hash and sizes SnesConfig10024, DebugConfig56, EmulationConfig16; Lua I/O is enabled for evidence files, network disabled. It uses private workspace/runtime/home rather than a historical absolute home.

The original call/context/ordinary-return/fetch/cursor/end byte ranges remain identical across SFC Rev1, connection probe, baseline and candidate. Exact modification inventory and raw ranges are in `UNIT6_OVERLAY_CALL_STATIC_2026-10-02.json`. Only A01A dispatch, private helper/data and checksum are added by the candidate; B385 and A154/A168 are unchanged.

## Result boundary and next work

The bounded required one-level call does not justify an independent B385 extension hook or ordinary-return hook. A01A naturally retains enough registered-source information here. The earlier original-child-only result is extended by a new overlay-child result; its historical limitations are preserved.

Unit6 remains in progress. Arbitrary depth, multi-bank data, full041F content, forged/stale provenance, generic interrupt/reentry, failed-load live caller, final RAM and production implementation are unconfirmed. Unit7/9/10 scope and separate Unit10 approval are unchanged.

The next investigation uses the **actual surviving write windows**, already inventoried in `UNIT6_TRANSITION_WINDOWS_2026-10-02.json`: direct jump writes parent slot five times; A01A helper writes child slot five times. Neither helper introduces a shared token or masks interrupts. The inventory is static evidence only, not a new interrupt PASS. Follow `checkpoints/UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.md`; do not repeat the completed call proof or route it through mandatory model review.


Private handoff: `RS1_UNIT6_ISSUE4_CONFIRMED_2026-10-02.zip`, SHA256 `ec232bdb763f4acc68f7e816bfa9d7c9e596864378a9f223c5cb60ca6b7f8522`, 6413601 bytes, 247 manifest payload files; CRC/hash checks PASS. Contains indispensable source probe/state and raw evidence; excludes original ROMs, generated ROMs, emulator binaries and bulk source. HANDOFF.md records restoration of generated ROMs before frozen verification.
