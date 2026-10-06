# Frozen Unit10 Sheryl interrupt verification

These source files were used for the completed finite observations and offline checks. They retain the original workspace/private input layout. Restore the hash-identified private ROM, runtime and run evidence before using the checkers. No private binaries are included.

`analyze_windows.py`, `check_runtime.py` and `summarize_runtime.py` verify saved evidence (the first/last regenerate derived JSON). `prepare_plan.py` and `run_observation.py` describe the historical preparation and launch flow; their inclusion is not an instruction to repeat it. The only simulated mutation is the explicitly declared pending-NMI flag in isolated tests.

`ASSESSMENT.md` and `finite-plan.json` preserve their pre-runtime state. The authoritative completed result is `research/confirmed/SFC_UNIT10_SHERYL_INTERRUPTS_2026-10-06.md`; aggregate and provenance are under `research/evidence/`. The local filenames in that report correspond to these source snapshots or the renamed repository evidence files.

The latest `observer.lua` and four additional immutable versions in `observer_versions/` cover all 22 launches. The evidence maps each hash to its exact run. Three versions belong to the 18 completed observations. Do not replace old per-run observers with the current source before replay checking.

No automatic rerun, whole-game IRQ/HDMA proof, release runner or binary distribution is provided.
