# Unit9 Song0x30 native transfer / selection PoC — 2026-10-04

**Bounded PASS.** The accepted four-voice payload now transfers through the unmodified original 65816 loader and SPC driver, selected through an explicit game-side request seam. Cold and warm transitions, same-song preservation, and paired existing-song controls pass. This is not natural Sheraha selection, a new musical acceptance, Unit9 completion, or Unit10 production adoption.

ROM/SPC/savestates/runtime remain private. The repository records only source, aggregate evidence, identities and bounded conclusions.

## Authoritative inputs and fixture

Read current README, WORKFLOW, approved remaining-work plan and `UNIT9_MAGIC_MENU_SAVE_2026-10-04` at main `99799366df5bb969941853e6ffef83021a442e4f`, plus the prepared static findings and accepted-song checkpoint. Source copies are under `source/` for private provenance.

- Predecessor: 2 MiB, SHA256 `2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`.
- Original SFC: SHA256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`.
- Accepted SPC: SHA256 `be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff`.
- Exact accepted sequence: 3,564 bytes, SHA256 `ca6dc9015cdeb2b1a45e3d0a1aa275e0d59c3da68d17ef44bea167d128bc25fe`.
- New bounded candidate: 2 MiB, SHA256 `8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77`.

Data-only registration of previously null hexadecimal song0x30 / decimal48:

- File `118000..118DED`: `EC0D` native length wrapper and exact accepted sequence, total3,566 bytes. Temporary PoC placement.
- File `024890..024892`: stored pointer `000021`, converted by original04:85B5 to CPU23:8000.
- File `024F80..024F83`: sample words1/8; remaining28 bytes unchanged zero.
- Checksum/complement refreshed.
- Actual deltas: 3 registration bytes, 4 checksum bytes, 3,566 expansion bytes. Everything else byte-identical to predecessor.
- New executable hooks0, new RAM0, BRR duplication0, musical changes0, existing-song replacement0.

Two fresh-process builds match exactly. Seventy-two builder negative guards pass, with full-input and subordinate-guard tests explicitly distinguished. `--verify-only`, an independent reconstruction/checksum comparison, and Python optimized-mode verification pass.

## Runtime setup and authority boundary

The provided core and runner were used directly, with hashes checked before every principal run:

- Core SHA256 `177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7`.
- Runner SHA256 `024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96`.
- Prepared quiescent field state SHA256 `2c5d7a1c638786836556b25a6a46a77c9526d28fdd0817e77315fd595909b7ac`.

This state is the already-declared artificial mage endpoint; it is not proof of a normal full-story route. Exact current-core source-to-binary rebuild provenance remains unproved.

Live checks establish `spcRam` size65,536, `spcDspRegisters` size128, required SPC state fields, SPC CPU callbacks and main-CPU savestates. Port observations use actual callback values at04:2140..2143, matching DB04. They do not use SNES debug-peek port values. No per-poll text logging is used; changed acknowledgements and total callback counts are saved.

Cold test starts from ROM reset, observes original bootstrap04:8000 once, and reaches the normal title music request at frame45. Before replacement, cache1740..175F is all zero,1760=4800,current songFF, and all nine original bootstrap blocks match the accepted source. No cache or SPC state is preloaded.

Field tests restore the identified source once, press ordinary Y and menu cursor inputs, and let original callers reach04:8004 normally. The observer then explicitly supplies only WRAM1700..1703=`01,song,0F,00`. Every setup write, including unchanged values and original bytes, is logged. Original return sites are03:8ACF for cold title,01:81F6 for field Y, and00:DD5A for native menu cursor sounds. There is no SPC RAM preload, Lua port write, CPU-entry/PC forcing, song-byte replacement, or gameplay outcome change. These are test-triggered requests, not natural event routing.

After the final selected request, ordinary B closes the menu and the game runs90 more frames. Final field image was visually checked; prepared gameplay data below1200 and persistent/context state at1FF00+ remain unchanged. No event request is pending.

## Principal results

Four principal native processes,17 service requests,16 full transfers and1 original same-song request; all exit0. Observed uninitialized-memory diagnostics are0 in these four processes.

1. `cold30`: cold→30,173 frames. Empty cache is native-initialized. Accepted sequence3564 bytes in1782 two-byte packets. Original sample1/8 transfer totals7578 bytes in2526 three-byte packets. Active directory is4800/481B and587D/6456; tuning17/FF and ADSRFFE0/FFEF match acceptance.
2. `transitions`:472 frames, requests30→00→30→15→30→23→30→30. This covers15→30,23→30,30→00,30→15,return-to30 and30→30. First warm30 retains sample8 at76B0 with its original logical content/relative loop/tuning/ADSR; no fixed-address assumption is used.
3. `control_predecessor`:312 frames,00→15→23→0D on the prior target.
4. `control_candidate`:312 frames, identical00→15→23→0D requests on candidate.

Both existing-song controls are byte-identical across72 raw comparison artifacts: complete WRAM, SPC RAM, DSP registers, CPU/SPC state, port packets/changed acknowledgements, traces and final PNG. **Masked comparison bytes0.** This includes original native cache compaction for song23: sample8 moves6DDD→587D,3357 bytes, native command07 and original SPC move handler once; both versions agree exactly.

Every full transfer has:

- Exact native sequence packet bytes and exact resident sequence bytes.
- Complete changed-ack sequence matching every nonterminal port0 write; native handshake wraps255→1, skipping0.
- Native sequence/sample/metadata/terminator phase and original SPC transfer handlers.
- Every transferred BRR packet decoded, matched to original samples and to final RAM; compaction independently matched to pre-move bytes.
- All requested program samples resolved through current directory addresses; BRR bytes, loop-relative offsets, tuning and ADSR equal original source.
- All nine original bootstrap blocks unchanged, including driver0800..1B02, fixed samples, bootstrap directory/metadata and high-RAM data.
- Original echo startC000 and no sample overlap; sequence stays below3000.
- A/X/Y/DP/DB restored, original caller live stack intact, SP restored by native RTL, request cleared and current-song ID correct.

Native PLB executes after PLP and sets N/Z from restored DB; the checker models this original behavior rather than incorrectly requiring unchanged N/Z. Other status bits are preserved. The paired controls additionally match the complete states exactly.

30→30 keeps the original volume/control request path. There are no sequence, BRR, metadata or compaction transfers; five writes are exactly `(port3,00),(port2,0F),(port1,0F),(port0,81),(port0,00)`. Sequence/sample bytes remain intact. It is deliberately not a restart.

Ten runtime semantic mutation guards reject altered sequence, driver, fixed sample, dynamic sample, loop offset, tuning, ADSR, port payload, port acknowledgement and live stack. Saved artifact hashes and input/source identities are also checked. Full verify-only passes under normal Python and `python -O`.

## Observation corrections and diagnostics

- The static preparation's metadata entry04:84C5 is one byte early. Executed metadata phase begins04:84C6. The exact packet and bytes establish the corrected boundary.
- The original SPC command-loop13CE can be reached more than once before/during a request; observed count1/3/4 is not itself a restart count. Copy2/Copy3/move counts and native phases provide transfer evidence.
- Before the principal runs, API exploration with a600-frame/30-second limit returned124 without a completed frame-boundary report. It was not treated as a native-transfer failure or PASS. A subsequent90-frame cold API probe completed0 and emitted two original-song21 uninitialized-read diagnostics at1760/1761; that probe had no Song30 candidate and no dispatch substitution. Its log remains in `api_probe/`. The90-frame prepared-field compatibility probe completed0, as did a preliminary15/23/0D seam run.
- The first four candidate/control exploration runs also completed0; the principal four were rerun after adding strict preflight pins to the portable runner. Earlier exploratory artifacts remain under `exploration/` and are not counted twice as independent coverage.
- Zero diagnostics in the principal observer configuration is a bounded measured result, not a claim that all earlier or full-game diagnostics have been fixed.

## Sources and evidence

The Python/Lua tools are repository sources. Aggregate records are research/evidence/UNIT9_SONG30_TRANSFER_BUILD_2026-10-04.json and UNIT9_SONG30_TRANSFER_RUNTIME_2026-10-04.json. Raw work-directory artifacts listed below remain private; ROM, SPC, MSS, raw memory/packet dumps, PNGs and supplied runtime are not committed.

- `tools/unit9_song30_transfer_fixture.py`: strict builder/static checker.
- `tools/run_probe.py`: portable, hash-pinned single-case native runner.
- `tools/unit9_song30_transfer_probe.lua`: request seam and native observers.
- `tools/check_song30_transfer.py`: complete saved runtime checker and semantic negatives.
- `build_evidence.json`: static deltas, preservation, independent build and72 negatives.
- `runtime_evidence.json`: complete aggregate, logical artifact filenames/hashes, all requested conditions,72 exact controls and10 semantic negatives.
- `cold30/`, `transitions/`, `control_predecessor/`, `control_candidate/`: private raw evidence and per-run identities.
- `target.sfc`, `independent/target.sfc`: private identical candidate builds.

## Portable reproduction

Let W be an empty work directory, H the existing private bundle, P the verified predecessor ROM, S the identified prepared field state, and T this source tools directory. The tool source needs only Python's standard library and the supplied native runtime.

```sh
python T/unit9_song30_transfer_fixture.py --target P --sfc H/private/original.sfc --spc H/music/song30-accepted-4voice.spc --work W
python T/run_probe.py --rom W/target.sfc --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner --out W/cold30 --songs 30 --frames 200 --timeout 160
python T/run_probe.py --rom W/target.sfc --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner --out W/transitions --state S --songs 30,00,30,15,30,23,30,30 --frames 850 --timeout 240
python T/run_probe.py --rom P --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner --out W/control_predecessor --state S --songs 00,15,23,0D --frames 650 --timeout 220
python T/run_probe.py --rom W/target.sfc --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner --out W/control_candidate --state S --songs 00,15,23,0D --frames 650 --timeout 220
python T/check_song30_transfer.py --work W --sfc H/private/original.sfc --spc H/music/song30-accepted-4voice.spc --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner --state S
```

Append `--verify-only` to fixture/checker commands for saved-evidence rechecks. Do not rerun a native command into an existing output directory; the runner rejects overwrite. Output raw jobs keep exact execution paths privately; aggregate evidence uses logical names and hashes, allowing verification from a moved work directory with supplied inputs.

## Remaining boundaries

No pitch/KON/KOFF/two-loop playback trace or new human listening was performed in this step. Exact accepted bytes and logical samples were preserved; that is a transfer/selection result, not an additional whole-playback claim. Do not adjust the accepted sound to make another test pass.

Next bounded work is native four-voice playback/pitch/KON/KOFF/two-loop validation with the accepted payload unchanged, then natural Sheraha/battle lifecycle selection. No full-story navigation, complete party/other-pub/interrupt regression, full-game protection, production legacy-RAM conversion, final hook/layout choice, BPS release, or Unit10 approval is implied. The temporary bank23 placement is not production adoption. Existing Unit9 limitations remain open.
