# Unit 6 checkpoint: patched low-ID supplement — 2026-09-29

## Current result

The missing patched-ROM `00FF` control is closed for the existing depth0
fixture. Four cases cover base/fixed × active/inactive scope. The original
resolver target, CPU/slot state and live stack match; intermediate popped
stack differences are explicitly recorded. All four final 128 KiB WRAM
images are identical. Unit 6 remains **in progress**.

The existing five-case direct-jump result is preserved. Its private trace
and snapshot hashes were checked without rerunning emulation. Its builder
was restored to the exact archived executed source because the GitHub copy's
hash had drifted during textual editing.

Report: `research/confirmed/SFC_UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.md`.
Evidence: `research/evidence/UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.json`.
This checkpoint supersedes the restart pointer in
`UNIT6_DIRECT_JUMP_RUNTIME_2026-09-29.md`, preserving its bounded results.

## Safe restart point

1. Reduce the confirmed required paths to the surviving hook roles; keep
   ordinary native/child return on the original engine where the evidence
   already supports that bounded behavior.
2. Identify the actual interrupt/reentry observer for each surviving
   transition. The present direct-jump helper has no shared request token;
   it does update the slot in five separate writes. Inspect that real window
   before introducing or testing a hypothetical token design.
3. Test only reachable exposure of the chosen mechanism. Do not infer
   general interrupt safety from the successful low-ID control.
4. Revisit failed-load live-caller lifetime only if the required content has
   a reachable path that resumes such a caller.

Final RAM placement stays in Unit 7. Unit 10 production implementation still
needs separate explicit approval. No additional repeated-unwind fixture is
required unless a newly reviewed official path justifies it.

Next recommended model: **GPT-6 Astra / High**, for the interacting 65816
interrupt, slot ownership and context-lifetime judgments. User selection
remains required before a new Work execution unit.

## Replay

```bash
python3 <repo>/tools/unit6_direct_jump_low_id_replay.py <private-workspace> \
  --runs <fresh-directory> --output <result-json>
```

Use `--verify-only` on the matching saved environment to recheck evidence
without emulation. ROMs/core/source state are private inputs identified by
hash; they are not included in git or the new raw-evidence ZIP.


## Private raw evidence

- `UNIT6_patched_low_id_checkpoint_2026-09-29.zip`
- Library ID: `libfile_7fd9e9d22280819194cf3224897b6803`
- 1,196,845 bytes; 68 entries; ZIP CRC and file manifest PASS
- SHA-256: `57f49abbe8aa719a177df55ce9e443880aa61868cb159b3c453caccf53b93f30`
- Includes final traces, boundary/WRAM snapshots, scripts, identities,
  saved-evidence review and the preliminary native diagnostic example.
- Excludes ROMs, generated probe ROMs, savestates and core/runner binaries.
