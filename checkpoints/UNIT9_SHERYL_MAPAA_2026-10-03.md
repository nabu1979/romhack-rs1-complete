# Unit9 checkpoint — mapAA Sheryl counter A / return / walk — 2026-10-03

## Verified boundary

Base main `65a1347c344c41091a22a7fc5053a98a08b245e9`. **Bounded mapAA native pub approach→counter A→choice→native victory/reward/postbattle→same-position field return→walk/revisit PASS.** Unit9 remains in progress.

One native warp06CD request builds original mapAA/hero5E:08. Native inputs walk5E:08→5E:07→5E:06→5E:05→5F:05→60:05→61:05→62:05, then face down. Sheryl is native NPC24/kind48/event00FF. Wait for current Sheryl62:07 and press A across counter62:06. Native NPC movement is retained; no actor/query/CPU/cursor/choice/result/B8/E4 relocation or forcing. Source native warp is an explicit setup, not full-world/story access proof.

Original and map02-only predecessor A controls miss at query62:06. Existing01:94CC hook/21:D000 helper now adds only mapAA/down/hero row05/queryrow06/current same-x active kind48/eventFF at row07, retaining map02/up/row56 entry and native nearest precedence. Helper249→311 bytes,62 incremental bytes,2MiB retained,new RAM0. Additional original-region changes from map02 predecessor are checksum4 only. Current fixture SHA-256:
`893aedc65da13209fe42df3b2289333d32dc5034245fa043b1e6a16f6b5c1608`.

21 processes exit0. Original/target native warp and walking PNGs are byte-equal. Accept388 frames reaches02:8000 at62:05; decline347 returns there without reward; idle90 preserves choice; off-front A/direction-only do not start Sheryl. Missing-stone/nearest-original-NPC delegation pairs match CPU/live stack/other WRAM, with explicit used-stack15/6-byte differences. Pure-original warp/A are distinguished from same-counter-helper dialogue controls. map02 accept293/off-front controls remain PASS.

Native current50/max40000 victory1294 frames returns62:05, inserts one E4/count1, B8=1/B9=D, context0. Up input walks62:04; down/front-A revisit158 frames returns62:05 without duplicate/rebattle. Approved combat seeds only; no natural40000 depletion/balance claim.

Final complete report/payload verify-only, deterministic2 builds, Python syntax and ZIP CRC/byte/hash verification PASS. Diagnostics remain: pure original warp3800, pure original A2440, other19 processes0. Root cause unresolved; not diagnostic-free global regression and not closure of prior map02 diagnostics.

Ordinary ID7D escape/nonvictory/no reward/context end/field return remains adopted. No escape-specification research or WSC F7 connection. When unclear placement/operation causes stagnation, show the current image/confirmed situation and consult early; this user instruction is recorded in WORKFLOW.

## Canonical evidence

- `research/confirmed/SFC_UNIT9_SHERYL_MAPAA_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_MAPAA_2026-10-03.json`
- `tools/unit9_sheryl_mapaa_fixture.py`
- `tools/unit9_native_pub_probe.lua`
- `tools/unit9_sheryl_mapaa_replay.py`

Private evidence: `RS1_UNIT9_SHERYL_MAPAA_EVIDENCE_2026-10-03.zip`,13,502,358 bytes/371 entries/SHA-256`38965f20c365290c912ffbe90e813edbaf0f058accdf66bb001d7c106c56ca08`. Raw report SHA-256`d5857d054c870b62bad36b9f5df66152b06359c43c66b507dee6a5fa16c8f38b`. Includes raw runs/source states/previous report/tools/verification; excludes ROM/core/runner/home/exploration.

## Reproduction

```sh
python repo/tools/unit9_sheryl_mapaa_replay.py \
  --poc inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/private/connection_probe_2026-09-23.sfc \
  --wsc inputs/original.wsc --sfc inputs/original.sfc \
  --state work/native_counter_runs/load_target/final.mss \
  --map02-walk work/native_counter_runs/walk_target/final.mss \
  --core inputs/RS1_PRIVATE_HANDOFF_UNIT9_2026-10-03/runtime/MesenCore.so \
  --runner runtime/mesen_sfc_input_runner --work work/native_mapaa_runs
```

Use a new work directory for a new native execution. For exact recorded job verification, reconstruct source paths from ZIP `sources/load_target/final.mss` and `sources/walk_target/final.mss`, reconstruct raw paths from `native_mapaa/`, and supply/regenerate identified ROM/core/runner. Add `--verify-only` to compare the complete report/payload; `--resume` accepts only matching completed jobs.

## Next bounded work

MapAA placement/counter/A/return is closed within this scope. Next: map the already reviewed official Magic Island/Emerald required path to the original SFC entry and B8=1→2→3 state consumers, then build/validate a bounded Unit9 connection fixture. Do not redo completed WSC research or adopted escape behavior. Other-pub/party breadth, other interruptions/protection, Song30 in-game routing, final RAM/hook conversion and full regression remain open.

Recommended: **GPT-6.1 Sol / High**. Official source ledgers, overlay contract and progress-state mapping already exist; the new SFC entry/return connection still needs native tracing and integration decisions. Direct-path model selection remains the user's choice; no model setting is claimed. Unit10 still requires separate explicit approval.
