# Unit9 — natural Sheraha Song30 routing and lifecycle — 2026-10-04

**Bounded natural routing/lifecycle verified, with one isolated diagnostic exception.** Normal and optimized-Python saved-evidence verification both pass. This is not Unit9-wide regression, Unit10 final layout, or a BPS release.

Authoritative sources were read in the required order at repository main`67cdd5cae1acdd03854a727ab1fac2fb3af4af7b`: README → WORKFLOW → approved remaining-work plan → Song30 checkpoint. The dependency snapshot is not a genuine Git clone; no repo AGENTS or relevant local skill directory was present in the tree.

Final verification covers59 completed runs:17 principal/continuation cases with diagnostics0, plus42 guard executions with the single exception below. It verifies2,835 local artifact hashes,57 completed native services,29 wrapper calls and2 Song30 rewrites,21 guarded native-boundary pairs,66 exact decline/idle control artifacts, and18 rejected semantic evidence mutations. Raw artifacts remain local; aggregate evidence stores compact directory digests.

## Result and implementation

The existing mapAA approach state now reaches the fixed accepted Song0x30 through normal front-A, original dialogue/choice, and native battle initialization. The observer does not write a music request, the SPC RAM, sound ports, CPU entry, VM cursor, or outcome on the principal paths. Normal ID7D escape remains adopted; no WSC F7 suppression is added.

The sole new call-site change is the bank byte of VM native call `1D:D39C`: native target `04:8004` becomes temporary wrapper `24:8004`. The wrapper changes only request byte `7E:1701` from02 to30 when the existing pending origin, accepted scope, owner slot, battle command, VM cursor/return and ordinary start request agree. It then tail-jumps to the original `04:8004` service. Other request bytes, local13F6, saved field1121, ordinary music, driver, BRR samples, and accepted four-voice payload remain unchanged. There is no new RAM.

- Parent: 2 MiB SHA256 `8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77`
- Candidate: 2 MiB SHA256 `737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248`
- Wrapper: 296 allocated bytes at CPU24:8004 / file120004, within a verified512-byte erased pocket. This is a temporary PoC allocation, not a final Unit8/Unit10 layout decision.
- Actual ROM differences: wrapper287 bytes differ fromFF; original call-bank byte04→24; checksum4. Total292 differing bytes,296 newly allocated bytes.
- Exact original-region offsets:007FDC..007FDF and0ED39F. No other predecessor bytes change.

Normal and optimized-Python independent builds are byte-identical. Seven independent opcode-model test methods cover645 executions, including530 accepted and115 rejected guard/ABI combinations. Full A including its hidden high byte, X/Y/P/DP/DB/S and the VM stack are preserved; rejected cases delegate without song rewriting. Build evidence distinguishes actual changed bytes from reserved capacity.

## Native origin and ABI correction

At the original native music start, observation establishes:

- request1700..03=`01 02 0F 4F`; local13F6=02; saved field1121=10
- VM1D:D3A0, stack pointer165E, top return80BC
- pending context=`01 08 C7 09 00 00 00 01 00 00 00 00 00 00 00 00`
- owner row=`01 80 22 02 80`, depth1; scope5A04; legacy parent-validFF41=5A; original command090E
- native entry A8060/X0006/Y1703/P20/DP1200/DB00/SP1EDA

An earlier request8C uses the same native VM call but top return8085. It is delegated. The ending field restore uses top807B and is delegated. Active markerFF04=A5 is created later and is deliberately not used as an initial guard. 1703 is not fixed to00; its native4F/6F values are retained.

A preliminary wrapper at20:8C00 exposed a real ABI issue: the VM native-call builder leaves the target high address byte in A's hidden upper byte, so native entry became8C60 instead of8060. Relocating to24:8004 preserves the original target address8004 and A8060 without an extra register repair. The preliminary99ba9245… candidate is not the validated deliverable. Native entry/return comparisons and the full-width opcode model cover the corrected candidate.

The authentic isolated test boundary is original00:DFD4 with VM cursorD39C, before it decodes the ROM target. The ordinary native-call interpreter advances the cursor toD3A0. Negative tests alter a declared guard only after the native JSL stub is formed, then stop at the original service entry; they never force a PC or inject a natural-path request.

## Lifecycle evidence

- Initial approach: front-A → official dialogue → native upper choice → original pending start →30. Accepted sequence3564 bytes and logical BRR/relative-loop/tuning/ADSR are verified through original loader packets and resident SPC state.
- Victory: explicitly initialized equipment and current enemyHP50/max40000 fixture, followed by native inputs/combat. Enemy reachesHP0; original victory song1D and cleanup/field redraw restore song10; E4/count1 is stored once; B8 becomes1, B9 remainsD; context closes.
- Escape: explicit initial durability/stats/RNG fixture, enemy current/maxHP40000. Native menu selects ID7D, native actor state becomes0800, non-victory cleanup restores song10, storage0, B8/B9/inventory/equipment preserved, context closes.
- Fresh acceptance after that escape: same field position, a fresh front-A conversation and upper choice restart30 through the original loader. No LOAD, warp, event request, or music request injection.
- Defeat: the initial unstrengthened heroHP83 attempted native ID7D but was defeated by the enemy before escape execution. This naturally observed failure is reused as defeat evidence. Native song12 → original init/title →18, context0, no reward helper or storage. Its predecessor follows the same lifecycle. No redundant forced defeat run was needed.
- Decline and90-frame choice idle retain field song10 and inventory/progress. Completed-victory revisit uses the official completed dialogue without a new battle or reward.
- Forty-two isolated guard runs form21 candidate/predecessor pairs, including cleared-context ordinary song02, all provenance components, VM cursor/bank/return, request kind/song/parameter/local and stack-pointer rejection. This ordinary-song control proves the scoped call contract; it is not a new natural ordinary-enemy encounter from world traversal.

Candidate/predecessor final lifecycle comparisons require exact persistent/gameplay bytes00000..011FF, command/result015F0..015F3, battle actor state16000..17FFF, and context1FF00..1FFFF, plus the same native outcome events. Full final-WRAM differences are65 bytes for defeat,67 for successful escape,39 for victory and41 for revisit, with exact address/value ranges in the aggregate. These differences are enumerated separately rather than silently masked; differing transfer duration is only a possible timing influence, not a proved explanation of every residual.

Candidate/predecessor boundary comparisons distinguish the required self-modifying native-call bank byte and dead stack bytes from live state. Accepted routing permits only1701=30 before the original service. The service's own A/X/Y/DP/DB/live-stack return contract is checked, with original PLB-after-PLP N/Z behavior. Logical sound state and sample placement may differ after selecting02 versus30; this is not hidden by broad gameplay masks.

## Setup lineage, diagnostics, and limits

The initial mapAA state SHA256 is`0ece419c0de04622c435c7718242cf514317a9adab413a6b61135cff65c1796a`. It comes from the previously declared native06CD warp plus approach fixture, at hero62:05 facing down toward moving Sheryl62:07. This work performs no new warp and no long-distance walking. It does not establish natural full-story progression or other pub/party coverage.

Victory and successful escape explicitly declare initial equipment, nonzero HP, stats and RNG setup. Music requests, enemyHP0, battle results, reward/progress, CPU entry, or choice values are not forced on those paths. Victory does not demonstrate depletion of all40000HP. The natural defeat case contains no new combat setup.

Principal lifecycle runs have zero reported uninitialized-read diagnostics. Isolated `guard_v2_accepted_target` has1377 such diagnostics, while its predecessor has0; captured boundary CPU/live-stack/protected WRAM comparison is separately checked. Its setup changes onlyFF11 from04 to05 after original dispatch; the matched predecessor uses the same source and mutation. The first reported addresses are00126F/001270/001271,7FFF00/02/03/07/10/11, then7F0000/01/02. The log has no execution PC or timestamp. The diagnostic remains unexplained and is not described as fixed. This is not an all-diagnostics-zero or global regression result.

Four initial isolated guard jobs were manually interrupted because the first observer attempted a second savestate at the same service callback. The corrected observer reuses the already-captured boundary files for its stop result. Those interrupted jobs and preliminary placement runs are exploratory, excluded from completed-case claims. Per-run observer versions and source hashes remain explicit in private evidence.

The historical FF20..FF41 parent-context machinery remains in the inherited PoC. No production transient-RAM conversion is claimed. Runtime core/runner hashes match supplied inputs, but source-to-binary provenance of that core remains unproved. No musical changes, extra voices, fresh listening/PCM claim, or repeated full two-loop playback test is introduced. Prior fixed-payload playback evidence remains separate.

No GitHub writes, CI, network installation, or ROM/SPC/state/runtime uploads were performed by this worker. Only source, sanitized aggregate evidence and this report are intended for parent publication.

## Reproduction

Required private inputs: predecessor ROM, original SFC, accepted SPC, mapAA approach state, and the already-authorized core/runner. Relevant source is the four files under`tools/`, the independent test file under`tests/`, and existing committed`tools/check_song30_transfer.py` as a checker dependency.

Run the independent model/builder tests and build twice in fresh directories, once normally and once with`python -O`:

    python tests/test_unit9_sheraha_music_fixture.py --target PREDECESSOR --sfc ORIGINAL --report BUILD_TESTS_JSON
    python tools/unit9_sheraha_music_fixture.py --target PREDECESSOR --sfc ORIGINAL --work BUILD
    python -O tools/unit9_sheraha_music_fixture.py --target PREDECESSOR --sfc ORIGINAL --work BUILD2
    python tools/unit9_sheraha_music_fixture.py --target PREDECESSOR --sfc ORIGINAL --work BUILD --verify-only

Run each declared case using its sanitized config and source-state lineage from`runtime_cases.json`; the initial state comes from the private mapAA input, and derived states come from the named preceding case:

    python tools/run_sheraha_music.py --rom ROM --rom-sha256 ROM_SHA --state STATE --state-sha256 STATE_SHA --core CORE --runner RUNNER --config CONFIG_JSON --out NEW_CASE_DIRECTORY

Saved evidence validation, normally and with`python -O`:

    python tools/check_sheraha_music.py --work WORK --sfc ORIGINAL --spc ACCEPTED_SPC --core CORE --runner RUNNER
    python -O tools/check_sheraha_music.py --work WORK --sfc ORIGINAL --spc ACCEPTED_SPC --core CORE --runner RUNNER --verify-only

## Frozen deliverables

- Runtime checker SHA256:`925e5f748c355988ae91c44b2bf6ec31ceacef8e13c4c9fa78a6ad28e69ac3c0`
- Runtime case manifest SHA256:`ac631debee92db3e1593103701c47ea12f507a4c38b8263ccae7e2872aa36f88`
- Runtime aggregate SHA256:`6615ebc5d75c254256c7de05af8468c8006cc21c00114993784ff2a0e57fed00`
- Qualified machine status:`BOUNDED_NATURAL_SHERAHA_ROUTING_VERIFIED_WITH_DIAGNOSTIC_EXCEPTION`

`verification/build_evidence.json`, `runtime_cases.json`, `runtime_evidence.json`, the four new tool sources and independent test source are the minimal publishable technical set. The transfer checker already exists in the repository and is an unchanged dependency. Normal and optimized verification logs are private local artifacts.

## Next bounded work

Use the checked result to update the existing Unit9 checkpoint, confirmed record, README and plan in the authoritative repo. Retain outstanding Unit9 interruption/protection, other party/entry, Magic story propagation and global regression boundaries. Do not advance to Unit10 final implementation, layout or BPS without separate explicit approval. Recommended execution model for the next known-path Unit9 integration/regression work: GPT-6.1 Sol / High.

## Repository evidence names

The sanitized build/cases/runtime files are committed as `research/evidence/UNIT9_SHERAHA_MUSIC_BUILD_2026-10-04.json`, `UNIT9_SHERAHA_MUSIC_CASES_2026-10-04.json`, and `UNIT9_SHERAHA_MUSIC_RUNTIME_2026-10-04.json`. For local saved validation, place the CASES/RUNTIME copies as WORK/runtime_cases.json and WORK/runtime_evidence.json and BUILD as WORK/verification/build_evidence.json; raw artifacts must already exist privately with their recorded hashes. These JSON files are not replacements for raw binary inputs. The existing source-to-runtime version and artifact checks remain authoritative.

Next selected verification is the isolated FF11=05 guard diagnostic differential, holding its saved state and setup fixed, instrumenting initial PC/source lineage without changing the music or weakening the current result's limits.
