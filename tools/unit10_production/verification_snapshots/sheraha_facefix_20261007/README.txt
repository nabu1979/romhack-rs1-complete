Sheraha FaceFix: original unscaled WSC face on the approved B body
Verified 2026-10-07 UTC

RESULT: PASS
ROM SHA256:
6a8caedbcdf551e7cdb6c0e76574f32384b8f5f18517637ffc49d5e94267970c

AUTHORITATIVE REPORTS
static-validation.json
face-screen-verification.json
paired-state-validation.json
facefix_cold/validation.json
facefix_same_rom_restore/validation.json
evidence-manifest.json

ORIGINAL FACE AND UNCHANGED BODY
The 12x13 face from original WSC source [35,20,47,33) is copied at native
1:1 pixel scale to B-body [35,24,47,37), or canvas [35,37,47,50).
Every one of its 156 palette indices matches the first unscaled WSC ROM
(ed4365c6...) exactly. Every face pixel is opaque.

The surrounding narrow 12x18 patch uses only original columns 35..46 and
original rows [19,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,33,33],
placed in B-body [35,22,47,40), or canvas [35,35,47,53). Exactly 86 palette
indices change. All other B pixels, all transparent padding, and the entire
87x130 body outside this window are unchanged. No new colors or redraw.

An independent SNES 4bpp decoder reconstructs both the original and corrected
ROMs and compares the entire 96x144 corrected canvas to this exact expected
construction. The corrected ROM differs from B at 58 bytes total, all inside
the image plus the four checksum bytes. Every other ROM byte is identical,
including dimensions, load/allocation code, DMA logic, events and music.
The 32-byte palette at $112B00 is byte-identical to B and the original
WSC-derived SNES palette.

ACTUAL DISPLAY AND FACE IDENTITY
Cold SRAM and fresh same-ROM restore both enter a new native conversation
and a fresh battle with zero uninitialized-read diagnostics. Every one of
8,588 opaque sprite pixels equals the ROM through the live CGRAM palette.
All 216 complete tiles match live VRAM, including transparent padding.

Direct actual-screenshot proof also finds the first WSC face at native
[91,75,103,88) and the corrected face at [91,76,103,89). The two 12x13 RGB
regions are byte-identical, at the same native scale. Their SHA256 is:
cdee5b437dde61508fab4769f813a6ebc4ea654869a26b8a8750b5bd82b90be4
Thus the face matches the initially delivered unscaled version on screen,
as well as in source indices. Its position is one native row lower because
it is retained within the current B body and its placement.

Compared with B, exactly the 86 corrected source positions change on screen.
Every other screen pixel remains identical. Both corrected battle screenshots
are pixel-identical. The canvas origin remains (56,39), the silhouette bounds
remain [56,52,143,182), and there is no clipping. The leftmost party OAM tile
rectangle starts at x=152, preserving the 9-pixel gap. No PPU OBJ overflow.

Screenshots:
facefix_cold/battle_native_256x224.png
facefix_cold/battle_4x3_896x672.png
facefix_same_rom_restore/battle_native_256x224.png
facefix_same_rom_restore/battle_4x3_896x672.png

The 4:3 image is an actual emulator capture, nearest-neighbor scaled to
896x672. Raw final.png files retain 256x239 Mesen frames. Exactly 7 verified
blank top rows and 8 verified blank bottom rows are removed for 256x224.
The horizontal-to-vertical pixel-display scaling ratio is 7:6.

LOAD, ALLOCATION AND VRAM
Both runs return native dimensions Y=$120B, allocate $7F:BC00-$7F:D6FF
(6,912 bytes), and read exactly $22:9000-$22:AAFF into that allocation in
3,456 word-copy iterations. The copy-return buffer equals the ROM exactly.
Final staging WRAM is not used for this comparison because the native engine
reuses the buffer after upload.

All 216 tiles match native VRAM at byte $1000 with $0200 row stride. The last
sprite byte is $337F, before BG tilemaps at $4000. Live palette entries 1..15
match ROM exactly. Native transparent index 0 becomes black, unchanged from
B and the earlier baselines. All 16 live entries equal the earlier baseline.

No new $420B DMA observer run was necessary: all DMA code, size, canvas and
load logic are byte-identical to B. The prior B trace remains the authority
for the 18 row transfers; this revision separately verifies the entire new
source copy and all 216 live VRAM tiles in both runs.

SAVE, PARTY, PUB AND MUSIC
The fresh state restores every WRAM byte of its exact saved checkpoint.
The persistent save region $0000-$11FB, field/VM $1200-$16FF, private event
$1FF00-$1FF41 and SRAM match delivered savefix-v2 data. Before-conversation
pub rendering is pixel-identical to B and both earlier cold baselines.
Party battle records, initial battle context and music-state bytes match
B and both earlier baselines. Every Sheraha battle record byte, including
geometry, is unchanged from B. SRAM remains byte-identical throughout.

RECOMMENDED PAIRED STATE
facefix_cold/before_conversation.mss
SHA256:
fe0bbf8bfe04cb1a9d9a8ca861e7651781b0d93f653f7df75f88470e43fedc6b

This checkpoint was freshly saved under the exact corrected ROM BEFORE the
conversation. The subsequent new battle loads FaceFix from that ROM.
SRAM SHA256:
035ad6b5b61991499def8c7e66a3a60d4268cf20e631cc0bbaa44888b2db8292

REPRODUCE
Use new output directory names; never overwrite preserved evidence.
python verify_static.py
python run_sprite.py --rom /absolute/path/candidate.sfc --name fresh_cold --cold --image-offset 0x111000 --image-bytes 0x1b00 --width-tiles 12 --height-tiles 18
python verify_sprite.py fresh_cold --baseline ../rs1-wsc-b-runtime-20261007/wsc_b_cold
python run_sprite.py --rom /absolute/path/candidate.sfc --name fresh_restore --state /absolute/path/fresh_cold/before_conversation.mss --image-offset 0x111000 --image-bytes 0x1b00 --width-tiles 12 --height-tiles 18
python verify_sprite.py fresh_restore --baseline ../rs1-wsc-b-runtime-20261007/wsc_b_same_rom_restore
python verify_suite.py --cold fresh_cold --restore fresh_restore --palette-offset 0x112b00
The direct face-screen validator uses the two recorded run names by default.

INTEGRITY AND COVERAGE
The four proven runner/observer/validator files were copied without changes.
No prior evidence was modified. prior-evidence-preflight.json snapshots all
262 files in the B evidence directory; the final manifest verifies them.
Only controller inputs, explicitly declared state restore and snapshots are
used. Observers do not write game memory or replace callback read values.
Coverage is exact face/body pixels, load/allocation, live VRAM, initial battle
display, paired-state correctness, and preservation. It is not complete combat,
victory, every encounter, or old-ROM cross-ROM state compatibility testing.
