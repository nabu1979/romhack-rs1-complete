Sheraha approved WSC B runtime verification
Completed 2026-10-06 UTC

RESULT: PASS
ROM SHA256:
3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b

AUTHORITATIVE REPORTS
paired-state-validation.json
dma-validation.json
wsc_b_cold/validation.json
wsc_b_same_rom_restore/validation.json
wsc_b_dma_restore/validation.json
evidence-manifest.json

APPROVED PIXELS
All 11,310 palette indices of the approved 87x130 B asset match the ROM
exactly, at (0,13) within a 96x144 transfer canvas. All remaining canvas
pixels are transparent. Every row and column of the original 87x111 WSC
asset survives; exactly 19 source rows are duplicated. No generated pixels,
redraw, palette remapping, additional opaque pixels or new colors are used.
At a 7:6 pixel display ratio the remaining aspect-ratio rounding error is
-0.384615%, resulting from the requested integral height of 130 vs 129.5.

LOAD, ALLOCATION AND DMA
- Native dimensions return Y=$120B: width 11, height 18.
- Native allocation observed at bitmap entry: actor pointer $BC00, Y=$D700.
  Entry and return agree, so the endpoint spans exactly $1B00 / 6,912 bytes.
- Exactly 3,456 word-copy iterations read 6,912 unique source bytes from
  $22:9000-$22:AAFF and write $7F:BC00-$7F:D6FF, with no excess read/write.
- Copy-return WRAM bytes exactly equal the approved image in ROM.
- Additional read-only $420B tracing observes exactly 18 channel-4 native
  DMA row transfers of 384 bytes each. All 6,912 allocated source bytes
  transfer exactly once, row-by-row to VRAM $1000 + row*$200.
- The last image byte is VRAM $337F. BG tilemaps begin at $4000.
- All 216 complete tiles match final live VRAM, including padded pixels.
- The native engine uploads these rows at relative frames 211-214 and only
  then reuses its staging buffer from frame 215 onward. Final WRAM is not
  a valid copy check; the copy-return dump is preserved as the authority.
- The relocated 32-byte ROM palette at $22:AB00 is unchanged. Live opaque
  entries 1-15 equal ROM exactly. Native transparent index 0 becomes black,
  exactly as in both existing baselines. All 16 live palette entries match.

ACTUAL RENDER
All 8,588 opaque source pixels match the actual native screenshot through
the live CGRAM palette. Canvas origin is (56,39); the visible silhouette is
[56,52,143,182), unclipped. This is the observed placement, not a claim of
retaining the original sprite's bottom baseline. The previous generated-art
baseline ended at y=174 exclusive; B ends at y=182 exclusive.

The six party actors have 36 visible OAM tile rectangles, with leftmost
x=152. There are 9 clear native pixels between the boss's exclusive right
edge and those conservative party rectangles. The entire x>=152 party/UI
screen region is pixel-identical to both the previous main ROM and the
older true-WSC ROM. PPU OBJ range/time overflow flags are both false.

All three battle screenshots are pixel-identical:
wsc_b_cold/battle_native_256x224.png
wsc_b_same_rom_restore/battle_native_256x224.png
wsc_b_dma_restore/battle_native_256x224.png
Each run also includes battle_4x3_896x672.png, nearest-neighbor 4:3 display.
Raw Mesen frames are retained as final.png (256x239); native images remove
exactly 7 verified blank top rows and 8 verified blank bottom rows.

SAVE, PARTY, PUB AND MUSIC
- Cold SRAM boot, native conversation and fresh battle: zero diagnostics.
- Same-new-ROM before-conversation state restore and fresh battle: zero.
- Additional DMA observer restore and fresh battle: zero.
- Paired state restores every WRAM byte of its exact saved checkpoint.
- Persistent party/save region $0000-$11FB, field/VM $1200-$16FF, private
  event $1FF00-$1FF41 and SRAM match delivered savefix-v2 data.
- Before-conversation pub rendering matches both existing cold baselines.
- Party battle records, initial battle context and music-state bytes match
  both baselines. Sheraha's battle record differs only in geometry bytes
  $1706D and $1706F. SRAM remains unchanged throughout.

RECOMMENDED PAIRED STATE
wsc_b_cold/before_conversation.mss
SHA256:
7f0cb473451f256a1fad17662b457b8b6049845dc5c996161929a2f234122972
This checkpoint is BEFORE the conversation, so the subsequent fresh battle
loads B from the new ROM. It is not an old battle-state graphic substitute.

SRAM SHA256:
035ad6b5b61991499def8c7e66a3a60d4268cf20e631cc0bbaa44888b2db8292

REPRODUCE (new output names are required)
python run_sprite.py --rom /absolute/path/candidate.sfc --name fresh_cold --cold --image-offset 0x111000 --image-bytes 0x1b00 --width-tiles 12 --height-tiles 18
python verify_sprite.py fresh_cold --baseline ../rs1-sprite-runtime-20261006/approved_art_v1_cold
python run_sprite.py --rom /absolute/path/candidate.sfc --name fresh_restore --state /absolute/path/fresh_cold/before_conversation.mss --image-offset 0x111000 --image-bytes 0x1b00 --width-tiles 12 --height-tiles 18
python verify_sprite.py fresh_restore --baseline ../rs1-sprite-runtime-20261006/approved_art_v1_same_rom_restore
python verify_suite.py --cold fresh_cold --restore fresh_restore --palette-offset 0x112b00
The recorded DMA run uses run_dma_probe.py with the same restore arguments.
verify_dma.py validates the recorded wsc_b_dma_restore evidence.

SCOPE AND INTEGRITY
Only controller inputs, emulator snapshots, and explicitly declared state
restores are used. Observer callbacks never write memory, alter gameplay or
return replacement read values. Original baseline directories were read-only.
The four proven runner/observer files were copied without modification; the
DMA observer and offline validators are separate additional files.

Coverage is approved-pixel identity, native load/allocation/DMA, initial
battle display, paired-state correctness and preservation checks. This is
not full combat/victory or every-encounter QA. Old-ROM cross-ROM MSS states
are not certified and were not retested; use the new paired state or SRAM.
