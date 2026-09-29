# Unit 6 checkpoint: overlay -> original child -> overlay parent — 2026-09-29

## Current result

The required one-level ordinary return across the overlay/original domain boundary is dynamically confirmed.

- controlled overlay parent: `22:B900..B904`,
- opcode1B target: original event `002E`,
- original child slot: `1A:90B8..90E1`,
- depth: `0 -> 1 -> 0`,
- parent resumes at `22:B903` with scope `5A03`,
- parent root ends at `22:B904`, then the existing wrapper clears scope,
- no whole-conversation abort path is used,
- scope-active and scope-inactive control runs finish with byte-identical full 131,072-byte WRAM images.

Full result: `research/confirmed/SFC_UNIT6_OVERLAY_ORIGINAL_RETURN_RUNTIME_2026-09-29.md`.
Evidence: `research/evidence/UNIT6_OVERLAY_ORIGINAL_RETURN_RUNTIME_2026-09-29.json`.

## Private raw evidence

- `UNIT6_overlay_original_return_checkpoint_2026-09-29.zip`
- Library file ID `libfile_c043d44a14b48191934ba6aa2d36f625`
- 212,548 bytes
- SHA-256 `a5f9434d3ecb76ff2d38c08a081119b3306eb52da445548d03ea077405a04b33`
- 25 ZIP entries, CRC PASS

## Safe restart point

The next Unit 6 step is **not** to invent more generic control-flow tests. First inspect the actual WSC Sheryl/Sheraha and Magic Island target event transitions and determine whether the required port contains:

1. overlay direct jumps that cross original/overlay domains,
2. repeated or multi-level unwind beyond the already confirmed one-child return and whole-conversation abort.

Only paths actually required by the official additions should receive another dynamic fixture. After the required control-flow set is closed, decide which surviving hooks need interrupt/reentry analysis before freezing the minimal Unit 6 contract.

Final RAM placement remains Unit 7 work, and Unit 10 still requires separate explicit approval.

## Replay

```bash
python3 <repo>/tools/unit6_overlay_original_return_replay.py <private-workspace> \
  --runs <fresh-output-dir> \
  --output <result-json>
```

Use `--verify-only` only with a run directory whose recorded environment hashes still match. Raw ROM/state/WRAM evidence remains private.