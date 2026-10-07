# Unit10 source-built candidate

This is a reproducible candidate with bounded Sheryl evidence and the
2026-10-07 WSC-original B body plus original-size face restoration. Whole-ROM release adoption remains separate. See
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
The superseded generated-art identity is
`13d3e2f1d580733841381f5da7112f814d9e32a6d6d2762ed4e189b30ef1c772`.
The B-body baseline identity is
`3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b`.
The current original-face restoration identity is
`6a8caedbcdf551e7cdb6c0e76574f32384b8f5f18517637ffc49d5e94267970c`.
No whole-ROM formal adoption or global compatibility claim is made.


## Current B body with original-size WSC face rectangle

See `research/confirmed/SFC_SHERAHA_ORIGINAL_FACE_2026-10-07.md`.
Current production uses `sheraha_wsc_facefix_sprite.py`, which retains the
`sheraha_wsc_b_sprite.py` body and copies the original 12x13 face rectangle 1:1.
Only 86 indexed pixels inside a 12x18 face/edge window change. Original hair and
neck rows provide the small boundary connection. The rest of the B image,
palette, canvas, allocation and loader code are unchanged.
This does not restore the whole head/helmet to its original size.

The ordinary build still needs only the identified original SFC/WSC, accepted
SPC and Python standard library. PNGs, image generation, Pillow, and prior ROMs
are not build inputs. Historical B/generated-image checkers remain for their
own named candidates and are not FaceFix acceptance checks.

```sh
python tools/unit10_production/test_sheraha_wsc_facefix_sprite.py --wsc /private/original.wsc -v
python -O tools/unit10_production/test_sheraha_wsc_facefix_sprite.py --wsc /private/original.wsc -v
python tools/unit10_production/check_sheraha_facefix_build.py --baseline /private/b-candidate.sfc --candidate /private/new-candidate/candidate.sfc --initial-trial /private/initial-unscaled-trial.sfc --manifest /private/new-candidate/build.json --wsc /private/original.wsc
```

The read-only checker validates the original trial's exact face rectangle,
the entire unchanged B region, the full ROM diff, palette, owners and checksum.
The runtime snapshot `verification_snapshots/sheraha_facefix_20261007/` requires
recorded private inputs and Mesen runtime. Use the FaceFix ROM's newly captured
pre-conversation MSS or the ordinary SaveFix v2 SRAM. Different-ROM MSS restores
are not certified as interchangeable.
