# SFC natural field conversation child -> parent return — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_gray_parent_return.zip`
- size: `307,137 bytes`
- SHA-256: `8c3b0acdcb04515ff6ffc2c8a31205cfca0ddc0b036fd67e70d321d179eb5c99`
- entries: `18`
- expanded total: `905,430 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 17/17 match

Source report:

- `deliverables/SFC_gray_parent_return.md`
- size: `4,182 bytes`
- SHA-256: `1277404fa50d62e08f01c9d1df0fa651aa503cd9bec231da3a849a9e5d97bbcb`

Base ROM:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

No ROM patch, artificial event-ID redirection, CPU injection, or RAM injection was used.

## Natural runtime sequence

This unit continues the already reviewed natural NPC conversation:

`parent 0130 -> child 0015`

The saved choice state was restored and the "のる" branch selected.

At restore:

- frame = 2637
- DP = `1200`
- mode1684 = `00`
- depth = 1
- parent context = `1A:E8A7..1A:EB00`
- child context = `1A:8B71..1A:8B87`

After the selected branch proceeds, the child reaches its end.

### A154 — child end

frame2658:

- PC = `00:A154`
- DP = `1200`
- depth = 1
- parent context unchanged: `1A:E8A7..1A:EB00`
- child current=end: `1A:8B87..1A:8B87`

### A168 — parent context selected again

same frame:

- PC = `00:A168`
- depth = 0
- X = `0000`
- parent context unchanged: `1A:E8A7..1A:EB00`
- child remains at end

### A0A5 — parent dispatcher resume point

same frame:

- PC = `00:A0A5`
- DP = `1200`
- mode1684 = `00`
- depth = 0
- X = `0000`
- parent current = `1A:E8A7`
- parent end = `1A:EB00`

The script asserts the parent context bytes and stops **before the first resumed parent opcode is executed**.

A `PARENT_RESUMED` marker is written and the runner exits normally.

## Checker result

The supplied checker verifies:

- DP=`1200` at RESTORED/A154/A168/PARENT_RESUMED,
- mode1684=`00`,
- parent context bytes remain `A7 E8 1A 00 EB 00 00 00`,
- restored depth begins at1,
- A154 child current=end at `1A:8B87`,
- A168 returns depth to0,
- A0A5 is reached with X=`0000`,
- frame is 2658,
- runner exit code is0,
- final savestate is nonempty.

`checked.json`:

- pass = true
- parent = `0130`
- child = `0015`
- parent resume = `1A:E8A7`
- child end = `1A:8B87`
- DP = `1200`

## Unit 1 conclusion

The approved Unit 1 exit condition was:

> enter a normal field conversation through normal input and correlate resolver table selection, DP, depth, parent/child cursors, and parent resume.

Across the already reviewed natural-call checkpoint plus this continuation, one complete example is now confirmed:

1. natural field NPC conversation resolves parent `0130`,
2. parent calls child `0015`,
3. depth changes `0 -> 1`,
4. parent cursor/end is retained while child executes,
5. the selected successful branch reaches child end,
6. depth changes `1 -> 0`,
7. parent context is selected again,
8. execution reaches parent dispatcher `00:A0A5` with parent cursor `1A:E8A7`.

Therefore **Unit 1 is complete** within its approved scope.

This does not prove every normal NPC conversation, every child call, or every choice branch.

## Relation to prior decline/static analysis

Prior work established:

- "のらない" -> event01FF -> `40 4B` -> B861 -> `STZ $9B; JMP A0DE`: whole-conversation termination,
- insufficient-funds event01C9 ends via the same whole-conversation termination path,
- successful "のる" path had only a conditional static route back to the parent.

This dynamic run closes that last conditional point for the tested successful state: child0015 actually reaches end and the original engine reselects parent0130.

Payment amount and deduction timing were not measured.

## Scope limits

Not established by this run:

- exact fare amount or money deduction timing,
- actual transport/map-transfer behavior after the parent resumes,
- parent0130 instructions after `1A:E8A7`,
- full conversation termination after boarding,
- overlay-enabled behavior,
- save/load interaction,
- interrupt safety,
- battle integration.

The stop point is intentionally just before the first resumed parent instruction.

## Savestate identities

Selected-board state:

- `analysis/work/gray_board_selected/last.mss`
- size: `131,741 bytes`
- SHA-256: `dd7e8891e4fbec0ba7c25fdf1e8a11bcfdc5fc7f96f288aa4bb7a23c100a142c`

Parent-resume stop:

- `analysis/work/gray_board_trace/last.mss`
- size: `130,833 bytes`
- SHA-256: `0517b76b7991ab5050c090c7482dd80a8fec296ed11e53f3e9c9d49191520363`

Parent RAM snapshot:

- `analysis/work/gray_board_trace/ram_parent.bin`
- size: `512 bytes`
- SHA-256: `9819b3f3d4716acf8b7c24f5ca037633744f2355143a940892d11149fa10c317`

Binary states are not stored in GitHub; identities are retained.

## Historical next-step text

The old Work response proposed reviewing the remaining-work ledger and prioritizing HP40000 / enemy format / battle return.

That is historical workflow text, not a current user request. It does not automatically start Unit 2.
