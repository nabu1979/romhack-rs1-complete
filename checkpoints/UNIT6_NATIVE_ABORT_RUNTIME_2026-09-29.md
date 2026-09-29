# Unit 6 checkpoint: native return / whole-conversation abort — 2026-09-29

## Current result

The active-overlay native-return and whole-conversation-abort bounded runtime unit is complete.

- Native `0800` returns to the same overlay event without clearing scope; DP and non-A caller state
  restore while the native A side effect remains.
- Original whole-conversation termination `01FF -> 40 4B -> B861 -> A0DE` does not resurrect the
  parent, but the 9/23 PoC leaves `FF10/FF11` stale after field return.
- A guarded abort-tail PoC that clears `FF10/FF11/FF41` only when owner `FF10=5A` removes the stale
  provenance. Active-run WRAM differs from the unfixed run at exactly those 3 bytes; scope-inactive
  patched/unpatched controls are full-WRAM identical.

Full result: `research/confirmed/SFC_UNIT6_NATIVE_ABORT_RUNTIME_2026-09-29.md`.
Evidence: `research/evidence/UNIT6_NATIVE_ABORT_RUNTIME_2026-09-29.json`.


## Private raw evidence

- `UNIT6_native_abort_checkpoint_2026-09-29.zip`
- Library file ID `libfile_943e894303408191814c5dc7f7918654`
- 510,752 bytes
- SHA-256 `b7c19b8d4c6e6351f302a93abc7b4a908a3c90027f1bafd258336149eb294310`
- 49 ZIP entries, CRC PASS
- contains the five run traces, full WRAM snapshots, jobs/logs, replay/observer scripts and hash manifest; probe ROMs, original ROMs, savestates and MesenCore are not stored in GitHub.

## Safe restart point

Next Unit 6 work should stay bounded to the remaining required control-flow cases:

1. overlay -> original child -> overlay parent ordinary return,
2. overlay direct jump semantics (only if required by the WSC target path),
3. repeated unwind / nested-return behavior required by the target event,
4. interrupt/reentry policy only at hooks that survive the above design.

Do not freeze final RAM placement or promote the B865 helper to production ASM before those
required paths and Unit 7 RAM/flag work are reconciled.

## Private replay requirements

The replay requires the reconstructed 9/23 private workspace with:

- `analysis/work/sheryl_event/connection_probe.sfc` hash `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`,
- `analysis/work/sheryl_event/ui_fixed_return/state.mss` hash `d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839`,
- MesenCore hash `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`,
- a locally rebuilt runner whose home path points at the current private workspace.

Run:

```bash
python3 <repo>/tools/unit6_native_abort_replay.py <private-workspace> \
  --runs <fresh-output-dir> \
  --output <result-json>
```

The run directory must be fresh. Probe ROMs, savestates and full WRAM dumps remain private and are
not committed to GitHub.

## 同日後続のoverlay→original→overlay通常return

次の通常return項目は `checkpoints/UNIT6_OVERLAY_ORIGINAL_RETURN_RUNTIME_2026-09-29.md` で実行済み。active overlay親から原版子002Eを呼び、depth `0→1→0`、原版子slot、bank22親slotの保持・再選択、scope保持、root終了時cleanupまで確認した。scope無効controlとの最終全WRAMも一致した。

現在の再開地点は後続checkpoint。direct jump／複数段unwindは、WSC対象経路に実際に必要かを先に確認してから試験する。
