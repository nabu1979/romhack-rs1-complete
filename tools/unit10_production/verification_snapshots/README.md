# Unit10 saved verification source snapshots

These are the exact source files used for the bounded matched SAVE/reset and separate render observations. Reports and private input hashes are linked from the Unit10 checkpoint.

The scripts retain their original project-relative layout and recorded private paths. ROM/core/SRAM/RAM/MSS and raw captures are deliberately not included. Restore the required private artifacts to the recorded layout before using the offline checkers. Checkers regenerate derived JSON reports; they do not run an emulator. `prepare.py`/`run.py` describe the completed launch-once observations and are not automatic rerun instructions.

The matched continuous route has no savestate restoration. The render followups restore their matching endpoints and have separate diagnostic histories. Preserve the documented observer failure, correction, comparison limits and missing warning PCs. This is not a release runner, a new CI service, or a binary distribution.

The Sheryl interrupt subdirectory additionally preserves the finite 13 simulated / 4 natural / 1 no-op observations and exact observer revisions. Its README explains source-only historical statuses, private layout requirements and limits.
