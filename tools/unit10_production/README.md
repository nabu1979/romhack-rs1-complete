# Unit10 source-built candidate

This is a reproducible candidate with bounded Sheryl evidence and the
2026-10-06 approved Sheraha artwork. Whole-ROM release adoption remains separate. See
`checkpoints/UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md` for scope and remaining work.
No ROM, SPC, savestate, raw RAM or emulator binary is stored here.

## Build

```sh
python tools/unit10_production/unit10_production_build.py \
  --sfc /private/original.sfc --wsc /private/original.wsc \
  --spc /private/song30-accepted-4voice.spc --out /private/new-candidate
```

Only the exact hash-identified original SFC/WSC and accepted SPC are binary
inputs. `candidate.sfc` and `build.json` are emitted into a new directory.
Historical PoC ROMs are not inputs. The final code/data blocks are emitted once,
each with an owner and expected original bytes or FF reservation. Existing
`tools/unit9_*` modules supply pure source functions only.

## Static checks

```sh
python tools/unit10_production/test_opcodes.py
python -O tools/unit10_production/test_opcodes.py
python tools/unit10_production/check_sources.py \
  --original /private/original.sfc --wsc /private/original.wsc \
  --spc /private/song30-accepted-4voice.spc
python tools/unit10_production/check_native_battle_graph.py --help
```

The opcode model is native-E=0, limited instruction semantics. It does not
simulate a full core, interrupts or accepted native callees. The graph checker
models a bounded original VM route and explicitly lists opaque-call limits.
`check_sources.py --compare` is a historical pinned4a77 comparison. After the
approved artwork replacement it is expected to reject the changed display
ranges; it is not the current artwork regression check. It remains read-only
and never supplies emission bytes. Use the focused checker below for this art.

## Bounded runtime

```sh
python tools/unit10_production/run.py accept accept \
  --work /private/unit10-work --rom /private/new-candidate/candidate.sfc \
  --manifest /private/new-candidate/build.json \
  --core /private/runtime/MesenCore.so \
  --runner /private/runtime/mesen_sfc_input_runner \
  --sram /private/pre-sheryl-test.sram --frames 1700
```

Runtime/core and the original-format pre-Sheryl test SRAM have pinned hashes.
The SRAM is an existing test fixture, not proof of natural full-story progress.
The run starts a fresh private home, copies SRAM to its ordinary save path,
and uses title/file/Yes input. LOAD previews and actual LOAD are distinguished.
No CPU/result/progress injection is performed on ordinary modes.

Explicit `--fixture legacy_victory` or `--fixture legacy_escape` reuses the
recorded Unit9 equipment/HP/stats/RNG recipe. Victory alone sets enemy current
HP50; maximum HP40000 remains. These are fixture-assisted lifecycle tests,
not natural full-strength victories. Writes are logged and snapshots retained.
Immediate after-equipment capture was missing in the recorded runs; do not
assume that missing observation passed. One run's runner exit0 is not a test PASS.

`--resume-case NAME` accepts only a completed same-ROM case with verified saved
state hash. It preserves that explicit lineage; it is not a new cold-LOAD test.
Cases never overwrite an existing directory. The observer is copied into every
new case before execution. Finite frame and wall-time bounds are required.

`check_evidence.py WORKROOT` audits the recorded evidence tree without running
the builder or emulator. The published JSON distinguishes complete, incomplete,
missing and synthetic evidence. It checks the named v4 tree, including archived
recipe provenance under its verification directory; it is not a generic claim
that any future run has passed. Its output is constrained to WORKROOT/verification.

The historical Unit10 build identity is
`ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b`.
The current approved-art build identity is
`13d3e2f1d580733841381f5da7112f814d9e32a6d6d2762ed4e189b30ef1c772`.
No whole-ROM formal adoption or global compatibility claim is made.


## Approved artwork and focused checks

See `research/confirmed/SFC_SHERAHA_APPROVED_ART_2026-10-06.md` for scope.
`sheraha_approved_sprite.py` holds the canonical 4-bit indexed source. Ordinary
builds use only the Python standard library; the high-resolution PNG/Pillow are
not required. `convert_sheraha_approved_png.py` is an optional provenance audit
when the exact approved PNG and unchanged 32-byte palette are available.

```sh
python -B -m unittest discover -s tools/unit10_production -p test_sheraha_approved_sprite.py -v
python -O -B -m unittest discover -s tools/unit10_production -p test_sheraha_approved_sprite.py -v
python tools/unit10_production/check_sheraha_art_build.py --baseline /private/previous-candidate.sfc --candidate /private/new-candidate/candidate.sfc --manifest /private/new-candidate/build.json
```

The focused checker verifies the exact three display operand changes, every
other ROM byte, canonical image, relocated unchanged palette, allocation
separation, checksum, and owner hashes. It does not run the game. The runtime
snapshot in `verification_snapshots/sheraha_art_20261006/` requires the recorded
private inputs/Mesen runtime and verifies fresh conversation-to-battle loading.

Use a pre-conversation state made under the new ROM, or cold-load the ordinary
SRAM. The old-ROM MSS cross-ROM test produced 3,846 diagnostics; its successful
render is not a zero-diagnostic pass or proof that those warnings are harmless.
