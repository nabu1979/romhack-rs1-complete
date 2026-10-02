# Unit 6 checkpoint overlay call and surviving transitions

2026-10-02. **Issue4 Acceptance A completed; Unit6 in progress.** Self-validated under current WORKFLOW. Technical baseb70692a…; policy base2f6832c…. No required Chat/model review gate remains.

## Completed call boundary

Report: `research/confirmed/SFC_UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.md`.
Evidence: `research/evidence/UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.json` and matching static audit.
Public scripts: `tools/unit6_overlay_call_replay.py`, `tools/unit6_overlay_call_probe.lua`, `tools/mesen_windows_headless_runner.py`.

Ten cases confirm naturally created call context → A01A-only source authorization/child installation → original A154/A168 → one parent resume. Controls reject inactive/unregistered/original-bank high requests and preserve original002E. Full-WRAM differences at popped-stack bytes are retained in the report; not all intermediate snapshots are equal. Historical9/23 environment replay is a separate prerequisite, not Issue4 evidence.

| Responsibility | Current bounded result |
| --- | --- |
| Authorized entry | required; existing content/lifecycle premise preserved |
| Direct-jump transition | required; reviewed A172 candidate preserved |
| Call transition | required; A01A-side classification after original context creation sufficient for this one-level fixture |
| Resolver dispatch | required for registered overlay child here; original requests delegate |
| Ordinary return | original engine sufficient for confirmed one-level original child and overlay child; no independent return hook established |
| Lifecycle invalidation | required; earlier root/load/abort evidence preserved |

This table does not approve a final production hook layout or arbitrary context classification.

## Work already continued

`tools/unit6_transition_windows.py` decoded the actual call218-byte and direct-jump76-byte helpers, enumerated their five one-byte slot writes, and verified they contain no SEI/CLI or hypothetical request token. Saved evidence: `research/evidence/UNIT6_TRANSITION_WINDOWS_2026-10-02.json`.

| Candidate | helper bytes | first store CPU | after last store CPU | WRAM byte addresses |
| --- | --- | --- | --- | --- |
| direct_jump | 76 | 21BC21 | 21BC38 | 00129C, 00129D, 00129E, 00129F, 0012A0 |
| overlay_call | 218 | 21BEB6 | 21BECD | 0012A4, 0012A5, 0012A6, 0012A7, 0012A8 |

The call candidate reads original parent slot and scope before writing the child slot. The direct-jump candidate reads current source slot/scope before replacing that same slot. These are real sequential mutation windows; their existence is established statically, their interrupt/reentry exposure is not yet tested.

## Exact next work

Continue within Unit6 by identifying the actual NMI/IRQ or event reentry/lifecycle observer reachable between those stores or between authorization and installation. Trace its reads/writes of scope, depth, parent/child slots and the restored registers. First distinguish a hardware interrupt that merely preserves registers from one that reads or mutates event/provenance state. If no reachable relevant observer is found, record exactly the explored path and bound the negative conclusion; do not invent a token or claim global safety. If an observer is found, test only its real exposure points with valid before/after controls, then compare return/context behavior.

Do not redo Issue4, broaden into arbitrary nesting, rewrite accepted music, finalize RAM or begin production implementation. Failed-load live caller remains conditional on required path reachability. No remaining input/runtime blocker prevents the next bounded investigation in this Windows environment.

For reproduction, use the commands in the confirmed report and private source pair. Further self-validation and result promotion follow WORKFLOW; policy does not make static evidence a runtime PASS. Recommended next execution model: GPT-6 Astra / High for the reachable observer/context-lifetime decision; ordinary evidence replay can use GPT-6.1 Sol / Medium.


Private handoff: `RS1_UNIT6_ISSUE4_CONFIRMED_2026-10-02.zip`, SHA256 `ec232bdb763f4acc68f7e816bfa9d7c9e596864378a9f223c5cb60ca6b7f8522`, 6413601 bytes, 247 manifest payload files; CRC/hash checks PASS. Contains indispensable source probe/state and raw evidence; excludes original ROMs, generated ROMs, emulator binaries and bulk source. HANDOFF.md records restoration of generated ROMs before frozen verification.

## Continuation completed later on2026-10-02

The actual-window NMI continuation is now self-validated in `checkpoints/UNIT6_NMI_EXPOSURE_2026-10-02.md`:24 cases,512 returns,20 scheduled points. This supersedes the next-work paragraph above while preserving the completed Issue4 evidence and its private bundle. Unobserved handler paths/IRQ relevance remain open; Unit6 is not PASS.
