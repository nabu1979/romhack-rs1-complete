# Unit9 Magic six-NPC scene: bounded static contract

Status: source contract only. No ROM changes, new actor slots/RAM, emulator runs, save-data changes, or GitHub writes. The current fixture remains `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`. No Magic/Unit9 completion claim.

## Confirmed official behavior

WSC F9 pointer `054672=E4CF`, records at `05CFFA`; SFC F9 pointer `0C01F2=F0F6`, records at `0C7702`.

Both versions have sleeping actors07..0C at right79:4A/4B/4C and left71:4A/4B/4C, settings00/68 and event02A8. WSC adds separate standing actors0D..12 (settings08/0A, event00FF, initial7F:7F). SFC instead uses0D..12 for its existing six other NPCs, beginning58:65. The earlier observed SFC actor12 wander belongs to that existing group; it is not WSC standing actor12.

Official replacement order (`0A25EE..0A264D`):

1. 0A→10 at71:4A
2. 09→0F at79:4C
3. 0C→12 at71:4C
4. 08→0E at79:4B
5. 0B→11 at71:4B
6. 07→0D at79:4A

Each pair queues02 coordinates plusE6, then blocks with0F01. Old0B/0C are relocated79:7F; other old actors7F:7F. After all six swaps,041F is called at0A264E; only afterward does the wake/home text execute at0A2651. This proves semantic ordering; no WSC rendered-frame measurement was performed.

After the text, all six departure queues are built before one common0F01. Delay order is10,0E,12,0F,11,0D, using0..5 copies ofE4. Routes converge onx75 and continue downward:

- 10:71:4A→73:4A→73:4C→75:4C→75:50
- 0E:79:4B→75:4B→75:51
- 12:71:4C→75:4C→75:52
- 0F:79:4C→75:4C→75:52
- 11:71:4B→75:4B→75:51
- 0D:79:4A→77:4A→77:4C→75:4C→75:50

Each then relocates80:80. It is a staggered concurrent procession, not six individually blocking complete departures. C0=2 follows the common wait at0A26C8; update is0A26CA. Actual visual spacing and frame timing remain unobserved. No individual speaker identity is inferred.

## Why a literal port is invalid

- WSC4A (`384797..3847FA`) appends into24-byte per-actor queues; SFC4A (`00:B2BA..B2F9`) overwrites a count and payload in16-byte per-actor blocks. At most15 payload bytes fit without crossing a slot.
- WSC00 consumes one service pass; SFC00 stalls the current actor command (`01:C3E7`).
- WSCEn delays n×9 eligible service passes: dispatch sets timer8, then8 timer decrements. ThusE4=36 andE6=54 eligible passes, not proven video frames. In-flight motion can defer actor service. WSC source: timer382FF6..383085, unit decrement38333D, E handler3833B1..3833BC.
- SFC NPC high-E entry points toRTS at01:C424. It does not implement that delay. Native player-side E timing is a different mechanism and has not been established as an equivalent.
- SFC0F01 operates the original player command loop. Existing child0174 supplies4A20/02/E2/00/0F01; equivalence to WSC's all-actor completion wait must not be presumed.

## Confirmed native asset resolution

WSC group18 descriptors at050480 and SFC group18 at0CFC80 match23 of24 words. Slot0A differs: WSC06B5, SFC0000. The exact descriptor06B5 is already used by16 other original SFC group entries; the first is0CF81A (group00/type0D).

Native loader01:D18E, particularly01:D1A9..D1C2, masks descriptor to7bit index35. Since bit40 is clear, it resolves bank0D:EA00, file06EA00, and copies512bytes via the native MVN. This asset exists in original.sfc (403 nonzero bytes); its hash is recorded in contract.json. Native renderer01:DA41 onward also derives palette/tile values from this descriptor.

This supports adding a reference to existing SFC assets. It does not prove WSC/SFC pixel identity or a newly rendered standing pose. The prepared savestate already contains old graphics RAM/VRAM. Changing only the ROM descriptor will not establish that the new tiles were loaded. The two observed native JSR01:D18E callsites are01:BD29 and01:C170; selecting a safe refresh/re-entry path remains work. Do not patch VRAM or force actors from the test observer.

## Candidate, not selected implementation

Reuse SFC actors07..0C in place, preserving SFC0D..12. Logical WSC→SFC correspondence for awake actors would be0D→07,0E→08,0F→09,10→0A,11→0B,12→0C.

Native47 (`00:AF68..AF7A`) can write a supplied native address. Original events already use it to reset command cursors (for example47/11/6C/00). Potential state fields are settings143E+i, graphic kind145D+i, event147C+2i, command cursor1165+i. Native loader writers01:CFD8..D00E and interpreter01:C38D..C3FF establish these meanings. Merely finding these writable fields is not proof that the proposed conversion preserves transient movement/OAM state or refreshes graphics.

Persistence also differs: WSC sleeping records requireC0 in0..1, whereas SFC F9 originals use unrestricted flag00 range0F. Any in-place scene must avoid sleeping actors reappearing on a genuine map reload after completion. A B8 mapping is a proposal; no record conditions or flags were changed here.

## Next two bounded investigations

1. Native asset refresh and in-place transition. Establish a safe original graphics-load path, then show whether07..0C can become the source-backed standing visual without allocating actors or touching0D..12. Decision evidence: source-backed initialization/writers, actual representative PNG, untouched existing NPCs, and all writes originating from the event/engine rather than the observer. Stop if safe initialization needs broader state rebuild or if actor-state lifecycle is ambiguous; return the exact requirement before implementation. Map-reload/B8 condition work remains explicit, not silently included.
2. Native-only stagger/wait translation. Derive the SFC actor scheduler, playerE timing, and synchronization predicate; determine whether existing commands can preserve six routes, source start order, spacing policy and completion-after-all-exits. Static WSC36-service timing must be kept distinct from actual SFC video frames. Stop if existing mechanisms cannot express the needed predicate/delays; report the smallest content-scoped hook requirements, without adding a common interpreter opcode, new RAM, or flag architecture.

## Verification

`tools/check_contract.py` takes `--sfc`, `--wsc`, `--current`, and `--output` paths, reads hash-pinned binaries, and emits sanitized JSON only. It validates record expansion/mapping, replacement and exit command boundaries, source-native opcode anchors,24 descriptor words, existing descriptor references and the native asset source. Normal andPython-O outputs are identical. This is a static checker, not a runtime test or an emulator of every handler. Human source analysis supplies the service-pass interpretation above.

## Repository publication and current authority

Base main for publication is4d1c52846bc5ea9390fe417e1964e6a00ee35671. Public checker is `tools/unit9_magic_six_npc/check_contract.py`; aggregate is `research/evidence/UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.json` (SHA256145117f708a7a1604e653a32dbf33755cb2b3a5fc7b8cd194dfc9c64caa3ff54). Inputs and complete required bytes are hash-pinned. User's2026-10-04 reminder that WSC-specific events must conform to WSC, and that their own recollection should be checked, is applied: source ordering is established above, rendered timing is not invented from recollection or service counts. The existing SFC escape policy and Unit10 approval boundary remain unchanged.
