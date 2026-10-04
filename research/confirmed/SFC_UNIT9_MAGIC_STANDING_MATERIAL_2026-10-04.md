# Unit9 Magic standing material and zero-transient initialization

Status: bounded native proof, not a complete scene implementation. The stable 2 MiB fixture remains SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`.

## Decision

Use the already-resident original SFC asset referenced by descriptor `06B5` as the source-backed standing material candidate. A native menu close loads it correctly after the F9 group18/type0A descriptor changes from `0000` to `06B5`. It is possible to turn existing actors07..0C into six upright figures in place under the observed zero-transient conditions. No WSC actor IDs are copied into the unrelated SFC slots0D..12.

This is not pixel-identity proof against WSC, a general actor initializer, a production selection, or a decision about wake timing, procession, completion, or map persistence.

## Safe existing reload

Native Y at frames30..31 followed by B100..101 takes:

- `01:872A JSR8210` for the menu input
- `01:8210..8237`, calling native event0400 and returning
- `01:8238 BRL C164`
- `01:C170 JSR D18E` to populate existing sprite staging RAM
- `01:D169..D18D` to copy staging RAM to VRAM with the original engine

The group loader resolves descriptor `06B5` to the existing512-byte source at file06EA00, via the original MVN instruction at01:D1C0. The native loader entry and transfer calls were observed; direct MVN-instruction callback evidence was not collected. The original asset hash is `037b6e919a54841d27fe0685e033a5844459c72aae651f168a3f74e0d48bd85d`.

Two same-input runs, current ROM vs descriptor-only material ROM, each have one group reload and one VRAM transfer, exit0 and diagnostics0. Final full WRAM differs in409 bytes, all in type0A staging `7F:C000..C1FF`. The candidate staging block is byte-identical to the original source asset. All remaining WRAM and final PNG are identical. No warp, forced CPU entry, actor injection, or observer graphics write was used.

## Source-backed initialization

The four proposed field groups alone are insufficient. Sleeping actors have inactive settings00 but still carry native default queue `01/F1`. The original zero-payload map-record branch at01:D148..D168 creates that default. Enabling08 without replacing it would activate an unintended command.

Native4A at00:B2BA..B2F8 writes a count and payload into `7E:A400 + actor*16`; it does not write `1165+actor`. The loader's01:CF21..CF39 preserves relevant upper cursor bits while zeroing the command-position nibble; the scheduler01:C3C4..C3D3 ordinarily converts zero to1. A general initializer must not blindly clear its full byte.

For this bounded probe only, all six cursor bytes are already00, all `1400+i` terrain/movement flags are00, both interpolator words at `14BA+2i` and `14F8+2i` are0000, the old definitions are00/68/event02A8, coordinates match the official sleepers, and every queue starts01/F1. These conditions are asserted immediately before the native test implementation and checked again from the saved full RAM.

For each actor, in the source replacement order0A,09,0C,08,0B,07, the test event performs:

1. Native4A: count1, payload00.
2. Native47: cursor00, event lowFF/high00, kind0A, and settings08 last.

The paired control executes the same24-byte shape per actor, keeping old event02A8/kind68/settings00. Six blocks add144 bytes to the existing acceptance event before its unchanged wake text. Both probes have the same source-backed material descriptor. Only the minimum event-end operands are adjusted to fit that test event. Original map records, conditions, native handlers, music, stone/boat logic, and slots0D..12 remain unchanged.

## Actual result

Both same-input runs finish at frame1165, holding the unchanged wake text for180 frames, exit0/diagnostics0. All six figures are visibly upright in the candidate PNG, with readable original text. Control retains the fallen visual.

- Standing: `run/stand_v2_standing/final.png`
- Control: `run/stand_v2_control/final.png`

Full WRAM immediately before conversion is byte-identical. Thirty native47 writes per run are recorded at00:AF78 in the exact expected order. The original native4A dispatches and the resulting count/payload are also recorded/checked; individual queue stores were not separately callback-traced.

Final full WRAM differs in exactly78 bytes:

-24 intended settings/kind/event bytes
-48 tile/attribute bytes in the original OAM staging records for actors07..0C
-2 renderer scratch bytes at18FA..18FB
-4 NMI-entry stack bytes at1EF3..1EF6 (different snapshot phases, not an inactive-stack claim)

All actor coordinates, cursor/queue state, movement flags/interpolators, unrelated actor records including0D..12, and every WRAM byte outside these enumerated differences match. A short read-only continuation captures the standing state at original00:8488, the same PC as the original control snapshot. CPU A/X/Y/P/D/DB/SP are then identical. These normalized states differ in75 bytes:24 definitions +48 target OAM +2 renderer scratch +one saved-return-PC byte at1EF4. That byte is3E versus3B, precisely the two instructions of the original `00:893B AD0612 / 00:893E D0FB` vblank spin loop. The live stack otherwise matches. A second same-PC control resume crossed one extra frame and is retained only as a diagnostic observation; its frame-counter differences are not folded into the strict comparison.

The dialogue holds the NPC scheduler, so cursor remains00 in this observation. Activation after closing it belongs with the pending scheduler investigation.

The standing probe SHA-256 is `65cab9ea76bf7521c47efe488fc326bed913e7500fa1fc2b1cf591989b6ffe38`; its control is `8b78b5d65a9ddebd78950a7702653bbd0a0f6943982ba428f766a5fb7c03ff9f`. Both are temporary test ROMs. Additional original-ROM differences are exactly descriptor2 bytes and checksum4 bytes; expansion changes are144 inserted event bytes plus relocated existing tail and4 event-end operand bytes. No RAM or actor slots are allocated.

The starting state remains the existing prepared endpoint, with the approved130 initial setup writes/9 changed for AA/B8/B9, eight stones and the parked boat. No observer actor/VRAM writes follow setup. A native menu close precedes approach and native dialogue input; this is not a new world-traversal proof.

## Verification and files

`tools/check.py` validates hash-pinned inputs, original source anchors, saved process identities, original code preservation, reproducible probe bytes, exact initial state, ordered native47 writes, paired WRAM/OAM differences, graphics staging content,130/9 setup, and10 negative initial-state mutations. Normal andPython-O output is identical. `evidence.json` contains sanitized findings and artifact hashes, not ROM or asset bytes.

`tools/fixture.py`, `tools/menu_probe.lua`, `tools/stand_probe.lua`, `tools/boundary_probe.lua`, and `tools/replay.py` provide the bounded reproduction. The final portable replay wrapper was syntax-checked and assembled from the exact observers/configurations of the four actual principal runs; those runs used the earlier local orchestration wrappers. The saved checker was executed against all four principal runs and the read-only boundary observations. The portable wrapper itself was not rerun as an extra four-process campaign.

One initial control exploration incorrectly counted a menu choice as a quest choice, so it returned through decline without performing a transformation. A matching exploration was interrupted. They were excluded; the fixed observer only counts choices after native NPC entry. No failing or interrupted exploration is called PASS.

## Boundaries and next step

No wake staggering, walking route, departure synchronization, mapB8 condition, map-reload persistence, new common opcode, hook, or actor/RAM allocation was implemented here. The complete required six-NPC scene remains open. Converge this material/zero-transient finding with the parallel native scheduler/wait investigation before a full-scene implementation decision.

Recommended continuation: GPT-6.1 Sol / High for the bounded convergence and native event translation, because the material and existing loader path are now verified while synchronization still controls the safe design boundary. Escalate a new hook/architecture requirement to the parent rather than assuming it.

## Repository evidence

Base main d9eaab50281dfe682c7e22c774ec91cb5994f2b7. Publishable tools are the six files under `tools/unit9_magic_standing/`; old local menu_run/stand_run wrappers are exploratory and are not promoted. Aggregate: `research/evidence/UNIT9_MAGIC_STANDING_MATERIAL_2026-10-04.json`, SHA256532445621486469d0e282f4a8508cd170488675f49fa459caa83277e856481db. Use the explicit argument interfaces of replay/check with the pinned current/original/state/park/runtime inputs; saved verification is also run with `python -O`. The temporary probe is not the stable quest candidate and must not be mistaken for six-NPC timing/exit/persistence completion.
