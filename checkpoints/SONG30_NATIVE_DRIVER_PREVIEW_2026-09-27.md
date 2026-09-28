# Song30 native-driver listening preview checkpoint

Manufactured 2026-09-27 UTC; saved 2026-09-28.  
Status at the time of capture: **first real RS1-driver four-voice preview available; waiting for user listening.**

**Successor 2026-09-28:** User listened and accepted the sound with no further musical adjustment. Unit 5 research/conversion exit is PASS. Current resume point: `checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md`. The original SPC/ROM integration limitations below remain.

Manufacturing base main: `9a38499d83de41774c459983e21a610fbb3fe852`.  
Publication base main: `8eba487f1c5ab3ae09626ec336bd196c433d58ab`.

## Read first

1. Current `README.md` and `docs/operations/WORKFLOW.md`.
2. `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md` (unchanged approved musical policy).
3. `research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md` (manufacture, technical choices, validation and limits).
4. This checkpoint supersedes the manufacturing resume instructions in `SONG30_SFC_UPCONVERSION_BASELINE_2026-09-27.md`.

Do not restart WSC parsing, common-track comparisons or manufacture from scratch. Retain the validated existing output and scripts. The previous local v4 renderer remains historical direction evidence, not a normative audio file.

## Listening artifacts

The delivered WAV can be played directly in a normal audio player. The ZIP contains the SPC and Japanese playback instructions. Neither file is committed to GitHub.

| Artifact | Size | SHA-256 |
|---|---:|---|
| `song30-provisional.wav` | 16,384,044 | `203ada9c2e4136d366e3f92013a17fc99ca76450423082c6d95e942a23a134c7` |
| `song30-provisional.spc` | 66,048 | `be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff` |
| `song30-provisional-package.zip` | 21,463 | `f33f71285ad07038e928a53b9e78bbf80896e257f8af9719265d5f2e8b65fc61` |

WAV: 128 s, 32 kHz, stereo, signed 16-bit PCM; no extra normalization/fade. This identifies the provisional artifact, not a permanent required waveform/hash.

## Reproduction only when needed

Run from the repository root on Linux with Python 3.10+, numpy and g++. Both user-provided ROMs must match the strict size/SHA-256 checks in `tools/song30_representability.py`. Do not download substitute ROMs.

Choose backend/output directories **outside the repository**. A fixed libgme revision is fetched by the helper; its source hashes and compiler are recorded in `backend.json`. It is an LGPL dependency, not game music data. No dependency binary is committed.

```sh
python tools/song30_native/build_backend.py --output /tmp/rs1-song30-backend
python tools/song30_native_preview.py \
  --sfc /absolute/path/to/sfc.sfc \
  --wsc /absolute/path/to/wsc.wsc \
  --backend /tmp/rs1-song30-backend/librs1spc.so \
  --output /tmp/rs1-song30-preview
python tools/check_song30_native.py \
  --sfc /absolute/path/to/sfc.sfc \
  --wsc /absolute/path/to/wsc.wsc \
  --backend /tmp/rs1-song30-backend/librs1spc.so \
  --spc /tmp/rs1-song30-preview/song30-provisional.spc \
  --summary /tmp/rs1-song30-native-checks.json
```

The builder emits SPC, WAV, sequence, full private metadata/trace and an aggregate report. **Do not commit the entire output directory.** Only reviewed aggregate reports are eligible for GitHub. If system libgme is unavailable, the optional second C-API playback check reports SKIP; the pinned backend remains required. Historical WSC CPU checks additionally need `unicorn==2.1.4`.

## Confirmed implementation state

- Approved program/pitch mapping `06/+14`, `21/+38`, `20/+2`, `20/+2` encoded in four voices.
- Source ticks doubled, native tempo `168/170/173/174` follows original `AE` values. Relative `9F` dynamics and confirmed `A1` continuations retained.
- Original RS1 tuning/ADSR/BRR; Battle 2 role-based volume/pan/echo choices. Details are Work implementation choices, not added permanent specifications.
- Complete sequence/control data 3,564 bytes at `$2000..$2DEB`, leaving532 bytes before fixed samples `$3000`.
- Two dynamic BRR samples total7,578 bytes at `$4800..$6599`; original directory/tuning/ADSR format. Echo `$C000..$E7FF`.
- Original SPC boot/start and note/control/loop code executed; 128 s includes two loop returns. 4,933 decoded segments / 2,201 attacks agree, 1,927 ties have no unwanted gate-off before continuation.
- Original driver and sample bytes unchanged after playback; original input ROM and existing music not edited.
- Pinned backend rebuild reproduces sequence/SPC/WAV byte-for-byte. Saved SPC also loads/plays using system libgme.
- Old structural probe corrected: RS1 rest=`B4..C2`, tie=`C3..D1`. The WSC parser evidence remains valid. Old core hash is historical; current corrected evidence is explicitly named `*_CORRECTED_2026-09-28.json`.

## Remaining / stop boundary

Human listening and adoption remain pending. Full SNES/Mesen playback, 65816 bulk transfer, music-ID routing, in-game coexistence and event integration are not tested by this isolated SPC fixture. No claim of production completion follows from native SPC playback.

Next action is to receive and record the user's listening feedback, then agree on the next bounded work item. Do not adjust sound, generate alternate arrangements, infer eight voices, integrate Sheraha, advance another major Unit or start Unit10 before that.

Recommended next model: **GPT-6 Sol / Medium** for recording listening feedback, reconciling it with the existing evidence, and defining the next bounded task. If feedback requires unknown native-driver debugging, reassess the model/effort before that new execution unit. User makes the final model choice.
