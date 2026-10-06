Sheraha approved-art focused runtime verification, 2026-10-06

RESULT
PASS for cold SRAM startup and new-ROM paired pre-conversation MSS restore.
Candidate ROM SHA256:
13d3e2f1d580733841381f5da7112f814d9e32a6d6d2762ed4e189b30ef1c772

This tester does not alter the parent source, ROM, gameplay, HP, music, coordinates,
or event data. It uses controller inputs to continue the native Sheryl conversation
and freshly initialize the battle. All observer callbacks are read-only.

CLEAN AUTHORITATIVE EVIDENCE
approved_art_v1_cold/validation.json
approved_art_v1_same_rom_restore/validation.json
paired-state-validation.json

Recommended paired state:
approved_art_v1_cold/before_conversation.mss
SHA256 498d8a8a2c75b368408280d32f610421abf6527062ebbb7ecf71450bf3269c3e
This is BEFORE conversation, not a battle state. The new battle loads its art from ROM.

Screenshots from the clean same-ROM restore test:
approved_art_v1_same_rom_restore/battle_native_256x224.png
approved_art_v1_same_rom_restore/battle_4x3_896x672.png
The 239-row raw Mesen frame is preserved as final.png. Native crop is exactly rows
7 through 230, with verified 7-row top and 8-row bottom blank overscan removal.
The 4:3 view is nearest-neighbor scaling of the native image to 896 by 672.

PROOF
- One native Sheryl conversation and one new battle initialization.
- Scoped dimensions return Y=$100B, bitmap entry and return occur once.
- Exactly 3,072 16-bit copy iterations, 6,144 unique source bytes read and destination
  bytes written. Source $22:9000-$22:A7FF; destination $7F:BC00-$7F:D3FF.
- Copy-return WRAM image bytes exactly equal the candidate ROM image.
- All 192 source tiles match final VRAM, base byte offset $1000, row stride $200.
- All 7,582 opaque source pixels exactly match the screenshot through live CGRAM.
- Canvas origin (56,47); visible bounds [59,53,143,174), no clipping.
- Native screen placement moves the visible bottom 8 pixels below the old sprite.
  It does not retain the previous on-screen foot baseline.
- Persistent party/save records and all party battle records equal the baseline.
- Sheraha battle record differs only at graphics geometry bytes $1706D/$1706F.
- Initial battle context and music-state bytes equal the baseline.
- Delivered savefix-v2 SRAM is unchanged before and after battle.
- New-ROM pre-conversation party/save region $0000-$11FB, field/VM $1200-$16FF,
  private event $1FF00-$1FF41, and pub screenshot match delivered v2 exactly.
- Paired-state restore reproduces every WRAM byte of its original checkpoint.
- Cold and paired-state battle screenshots are pixel-identical.
- Cold baseline, cold candidate, same-ROM baseline restore, and new-ROM paired
  restore have zero uninitialized-read diagnostics.

RETAINED CAVEAT
approved_art_v1_mss restores the old-ROM delivered v2 MSS into the changed ROM.
It renders the art correctly but emits 3,846 uninitialized-read diagnostics.
It is retained as diagnostic evidence, not used as the clean release path.
The tests establish a zero-diagnostic cold/new-paired-state alternative; they do
not establish that every cross-ROM restore diagnostic is harmless.

REPRODUCE
python run_sprite.py --rom /absolute/path/candidate.sfc --name fresh_cold --cold --image-bytes 0x1800 --width-tiles 12 --height-tiles 16
python verify_sprite.py fresh_cold --baseline baseline_cold
python run_sprite.py --rom /absolute/path/candidate.sfc --name fresh_restore --state /absolute/path/fresh_cold/before_conversation.mss --image-bytes 0x1800 --width-tiles 12 --height-tiles 16
python verify_sprite.py fresh_restore --baseline baseline_mss

LIMIT
This is focused sprite loading, pixel correctness, initial battle display, and
state-preservation coverage. It is not full combat, victory, or all-encounter QA.
