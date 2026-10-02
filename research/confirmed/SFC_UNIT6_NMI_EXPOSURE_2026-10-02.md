# Unit 6 bounded NMI exposure at helper transitions

2026-10-02. **PASS for the recorded field-state NMI paths and twenty scheduled helper interruption points. Unit6 remains in progress.**

The existing NMI handler restores the interrupted CPU state and does not read or write the overlay scope, call depth, or parent/child slots in these cases. This includes partial five-byte slot updates in both the 218-byte A01A call helper and 76-byte direct-jump helper. No independent reentry into observed event dispatch/call/return/lifecycle hooks occurred. The result supplies bounded evidence about these actual helpers; it does not establish generic interrupt safety or production placement.

## Observation and acceptance

Technical base is main `fefb1e4685e8f848b3c9db77430cc2f2efcced81`. This continues the [overlay-call checkpoint](../../checkpoints/UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.md) after explicit user instruction. It does not redo Issue4's mechanism finding. Self-validation follows WORKFLOW; an external review is not required.

The same private probe/state and public call/direct-jump builders are used. At the first normal A0A5, the observer selects the existing fixture by initializing only its five parent-slot bytes. There is no later source/context/register repair. The call fixture uses 22:BA80..BA84 and child22:BB80..BB81; the jump fixture uses 22:BA20..BA22 and target22:BD00..BD01.

Natural cases retain hardware scheduling. Scheduled cases set only `cpu.needNmi=true` before one original helper instruction. Two no-op controls set that already-false flag to false at the same early helper point. The pinned [Mesen CPU implementation](https://github.com/SourMesen/Mesen2/blob/137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1/Core/SNES/SnesCpu.cpp) executes the instruction and then checks pending interrupts. Actual vector reads and stacked return addresses confirm the requested post-instruction point. These are deliberate pending-NMI tests, not evidence that the hardware naturally generates a second NMI at that time.

The observer watches native vectors 00:FFEA/FFEE, saves the stacked P/PC/bank/SP, traces every interrupt instruction and all CPU-associated WRAM callbacks, then checks RTI return. IRQ instruction PCs in access.tsv are cached instruction-start PCs; non-IRQ access PCs are callback CPU state. This avoids repeated emulator-state serialization on frequent scratch accesses. Debug reads used for snapshots are not CPU accesses. Positive controls are actual handler reads/writes and actual helper protected-window accesses.

The 140-byte snapshot covers1200..1227,129B..12BB,1684 and7F:FF00..FF41. The first 40 bytes are scratch and may change; the remaining 100 bytes must remain identical across NMI. All observed handler instruction bytes also match original SFC Rev1, not just the candidate ROM. Every case must exit0 at FINISH with no observer exception/timeout, preserve its natural-control semantic boundaries, pair every vector/RTI return, and account for final WRAM differences. Machine evidence and source identities are in [UNIT6_NMI_EXPOSURE_2026-10-02.json](../evidence/UNIT6_NMI_EXPOSURE_2026-10-02.json).

## Results

| Cases | count | NMI count per case | result |
| --- | ---: | ---: | --- |
| natural call / no-op call | 2 | 10 | semantic boundaries and final full WRAM identical |
| scheduled call | 10 | 11 | preserved call/child/one parent return and cleanup |
| natural jump / no-op jump | 2 | 31 | semantic boundaries and final full WRAM identical |
| scheduled jump | 10 | 32 | preserved target replacement at unchanged depth and cleanup |

All 24 cases passed, with 512 matched vector/RTI returns. All observed NMIs enter 00:8488 and return through 00:84AB. Their 124 distinct instruction PCs match original ROM bytes. Natural return PCs are only 00:893B/893E in the original wait loop; no natural helper interruption occurred in these two fixture timings. NMI is enabled and both horizontal/vertical IRQ are disabled at every recorded boundary. The IRQ vector 00:FFEE points to 00:898F, whose original JML targets 02:800C; that handler was not executed.

The twenty scheduled points are:

| Helper | authorization/register-save points (interrupt after instruction) | five slot stores (interrupt after each) |
| --- | --- | --- |
| call | 21:BE03,BE27,BE58,BEA5,BEAB | 21:BEB6,BEBB,BEC0,BEC5,BECA |
| jump | 21:BC01,BC02,BC0A,BC18,BC1D | 21:BC21,BC26,BC2B,BC30,BC35 |

BE03 tests the call helper while M=16 and its full accumulator is stacked. BEAB is a taken branch, so the verified return is 21:BEB0. Each store case has exactly the expected 1..5 installed bytes at vector entry. Partial slot identity remains unchanged throughout its NMI. A/X/Y/DP/DB and stacked P/PC/bank/SP restore exactly in all 512 returns. No NMI access reaches 129B..12BB or7F:FF00..FF41; actual interrupt WRAM reads/writes and non-interrupt protected accesses confirm the callbacks are active. The 124 executed PCs contain no event dispatcher, call, return, abort or scope-clear hook.

Call resumes the same parent once after the child; the separate child dispatch is not counted as a second parent resume. Jump executes its registered target at unchanged depth. Both reach existing root scope cleanup. Semantic CPU/context fields at the recorded call/resolver/return/jump/exit boundaries match their natural controls.

## Accounted differences and limits

The handler legitimately modifies scratch 1200/1202/1204/1205/1206/1215/1217 in parts of this run; scratch is not asserted invariant. The final scheduled/control WRAM difference is exactly byte7E:12F5 in each of the 20 scheduled cases. The original handler at 00:8562 executes `LDX $F5; DEX; STX $F5` with DP 1200 and X16. Actual read/write callbacks confirm one decrement of word 12F5/12F6 per NMI. One deliberately added NMI therefore changes call's final countdown 0D99→0D98 and jump's 0D84→0D83. This is a measured original-handler effect, not full-WRAM equality. Both no-op controls are 131072-byte equal to their natural controls.

The countdown never reaches zero. The original expiry branch 00:8569..857D reloads 0E10 and updates 119E/119F; it was not executed. Other unobserved handler branches, IRQ-enabled states, required native/battle transitions, arbitrary entry/depth, forged/stale provenance and general event/lifecycle reentry are not proven. The recorded pending-NMI tests do not establish natural interrupt timing at those points. No new shared token, interrupt mask, return hook or final RAM reservation is justified solely by this bounded result.

Uninitialized-read diagnostics remain 1962–6061 lines/case. They are counted and their logs hashed; unexpected diagnostics fail the checker. Their cause remains unresolved. Earlier observer parse/host-timeout attempts are excluded, with corrections recorded in the private FAILURE_LOG; the final 24-case execution and frozen verification are the evidence.

## Reproduction and identities

Public code: `tools/unit6_interrupt_replay.py` and `tools/unit6_interrupt_probe.lua`, with the unchanged existing builders and Windows host. Execution uses official Mesen2 Windows 2.1.1 core, source commit 137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1. The verified core/header ABI and extraction procedure are documented in the [call report](SFC_UNIT6_OVERLAY_CALL_RUNTIME_2026-10-02.md). It is distinct from the historical Linux core.

| Input/source | bytes | SHA256 | hash basis |
| --- | ---: | --- | --- |
| probe | 2097152 | `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749` | raw bytes |
| state | 143876 | `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839` | raw bytes |
| original | 1048576 | `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` | raw bytes |
| core | 7143424 | `65f69a7bdb25c35fdca77c9c73e71ef3e8ec233380204d94cfc0179933048c74` | raw bytes |
| header | 22247 | `1306e63ae83878228a05de780bda0a935c61d96e8d48023be1c558a6a9ac2c15` | raw bytes |
| runner | 4996 | `37b00ba4afd0f4c04d9d9e36314cf3012bc0768e7959e59cd59933b6ff750028` | raw bytes |
| observer | 6939 | `8ab4bac7a27aae08b1dc770b892f1891bd95a5659f7d08bdea563caa5361093c` | raw bytes |
| replay | 15630 | `893732524c5295c29c4eae77efd79944bf35e153fa16a470a17ae21eb29bc14d` | raw bytes |
| call_builder | 17032 | `54785b2fc9651cb28adea5ebda84518c45d35e0b79ab98b5af657cfdc6ce98fe` | LF normalized |
| jump_builder | 9895 | `f0d984c10d66bf1812bfeaa8360fd62379b9ddc2f28096f9c93f2846f88abea5` | LF normalized |
| window_inventory | 4382 | `92a5f2106d933c39e3b623d9033b11b2de96001abb8af244a797932dfe6cc2d0` | LF normalized |

```text
python tools/unit6_interrupt_replay.py <private-workspace> --runs <fresh-runs-directory>
python tools/unit6_interrupt_replay.py <private-workspace> --runs <saved-runs-directory> --verify-only
```

The private workspace supplies handoff/private/probe/connection_probe.sfc, handoff/private/state/ui_fixed_return_state.mss, inputs/sfc_rev1.sfc and the pinned runtime/header paths. The checker freezes 1266 files, validates their bytes/hashes before recomputing the result, and rejects a changed input/script identity. Native Windows execution is required; frozen checking is portable when matching identity inputs are supplied.

Private bundle `RS1_UNIT6_NMI_EXPOSURE_CONFIRMED_2026-10-02.zip`: 5888604 bytes, SHA256 `ef6a1cf560a6134ef8a1eb9cabe3e238d4944ec9c1ab58bcfe2c178634126b57`, 1270 payload files. CRC, manifest and SHA256SUMS checks passed. The documented ROM-regeneration recipe and frozen24-case checker also passed using the extracted bundle with separately supplied original/core/header inputs. It contains required private probe/state and raw evidence; original ROMs, the two generated ROMs, emulator binaries and bulk source are excluded. HANDOFF.md explains regeneration of call.sfc/jump.sfc before frozen verification. GitHub remains authoritative for scripts, results and the next checkpoint.

## Next bounded question

Use [UNIT6_NMI_EXPOSURE_2026-10-02.md](../../checkpoints/UNIT6_NMI_EXPOSURE_2026-10-02.md). Establish whether unobserved NMI branches or IRQ activation actually occur at required overlay entry/native transitions. Start with the identifiable nonzero-countdown limitation and actual 4200/IRQ-state paths, then add controls only for reachable relevant behavior. Do not relabel this result as all-interrupt safety or Unit6 completion.
