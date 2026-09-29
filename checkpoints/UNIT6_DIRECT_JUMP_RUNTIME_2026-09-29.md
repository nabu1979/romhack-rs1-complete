# Unit 6 checkpoint: required direct jumps — 2026-09-29

## Current result

The reviewed official-addition control-flow set now has a bounded direct-jump proof.

- low original target `00FF` keeps original resolver behavior under active scope and does not increase depth;
- raw WSC-style `04 12` is demonstrably misclassified as SFC native command0412 without provenance handling;
- an exact source-authorized candidate redirects only that overlay jump to a registered overlay target at the same depth;
- the same patched ROM with scope inactive delegates to the original native boundary with matching CPU/slot state;
- reviewed Sheryl/Sheraha and normal Magic Island paths do not currently require another repeated/multi-level-unwind fixture.

Full report: `research/confirmed/SFC_UNIT6_DIRECT_JUMP_RUNTIME_2026-09-29.md`.
Machine evidence: `research/evidence/UNIT6_DIRECT_JUMP_RUNTIME_2026-09-29.json`.

## Private raw evidence

- `UNIT6_direct_jump_checkpoint_2026-09-29.zip`
- Library file ID `libfile_3e0ed82c0168819194d3ad2a2bc9483d`
- 513,744 bytes
- SHA-256 `bd7c0bfde0da69c0c8cbb8bf634a8f2430d732e89689cd8bb07a1489d390351a`
- 50 entries, CRC PASS

The checkpoint contains scripts, traces and controlled WRAM snapshots. ROMs, generated probe ROMs, savestates and MesenCore are excluded.

## Unit 6 control-flow coverage now established

Within recorded limits:

1. original resolver fallback / ABI;
2. native excursion and matching return while overlay scope survives;
3. whole-conversation abort and guarded scope invalidation;
4. overlay parent → original child → overlay parent ordinary return;
5. overlay direct jump to original low ID;
6. source-authorized overlay → overlay direct jump with unchanged depth.

Do not convert these bounded fixtures into a generic arbitrary-nesting claim.

## Safe restart point

The next Unit 6 task is to identify the **minimal surviving production hook roles** from the now-covered required control-flow set and test only the interrupt/reentry exposure those hooks actually introduce. In particular, determine whether a short-lived transition request can be interrupted or observed stale between source classification and resolver/dispatcher consumption.

After that, revisit failed-load return to a live outer overlay caller only if a reachable required call path exists; the prior synthetic load rejection alone is not proof that such a caller resumes in production.

Final RAM/flag placement remains Unit 7. Unit 10 implementation still requires separate explicit approval.

Do not add a repeated-unwind fixture unless a newly reviewed official target path actually requires one.

## Replay

```bash
python3 <repo>/tools/unit6_direct_jump_replay.py <private-workspace> \
  --runs <fresh-output-dir> \
  --output <result-json>
```

`--verify-only` is valid only when the recorded environment hashes still match.


## Later supplement — 2026-09-29

Current restart: `checkpoints/UNIT6_PATCHED_LOW_ID_RUNTIME_2026-09-29.md`.
The patched-ROM low-ID gap is closed by four supplemental 00FF/depth0 cases.
The original five-case evidence remains unchanged. Its raw evidence has now
been rechecked without emulation, and the GitHub builder is restored to the
exact archived execution hash. The current helper has no pending-transition
token; scope/slot read-write exposure is the concrete next boundary.
