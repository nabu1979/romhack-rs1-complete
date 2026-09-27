# SFC Sheraha name / battle image connection — 2026-09-22

Reviewed: 2026-09-27

## Source identity
- report size: 6,849 bytes
- report SHA-256: `1f929359ab216869685705151af509f6358bba619c0c1e469515b903b1b17868`
- checkpoint ZIP size: 6,400,077 bytes
- checkpoint SHA-256: `edbbcd5c7c6a20514cf1da8b431b71e64799cefdc1b49e89f834e17e293e40e1`
- entries: 319
- expanded total: 8,002,675 bytes
- ZIP CRC: pass

## Main conclusion
The added Sheraha battle displays a WSC-derived battle image and the name `シェラハ` during normal target selection while retaining added-battle HP/stats/defense/resistance/AI behavior.

Name encoding `C7 EC E2 D5 FF FF FF FF` is shared by the identified WSC and SFC source locations.

Image source:
- WSC packed4bpp 88x112 px,
- 154 tiles,
- 11x14 tile metadata,
- 16-color WSC palette.

The recorded WSC runtime tile buffer matches all154 source tiles.

SFC conversion:
- preserves every pixel color index,
- converts to SNES planar4bpp,
- adds one transparent 8px column on the right for SFC even-width allocation,
- no redraw/scale/interpolation,
- palette component conversion `(v << 1) | (v >> 3)`.

Independent review of the checkpoint confirmed the converted 11 source columns match WSC decoded pixel indices and the 12th column is transparent.

## Runtime confirmation
- F5 ROM creation,
- Sheraha name/image,
- HP40000,
- WSC stats,
- defense/resistance,
- first action `81:07`,
- one loss path to title,
- transient context clear.

Target-selection screen visibly shows `シェラハ`.

## Local regression control
With only the added enemy-ID source changed F5 -> 6D:
- actor 256 bytes match,
- rendered screen RGB matches pixel-for-pixel.

This is a bounded control, not a global all-enemy regression proof.

## Limits
Normal official event access, victory-field return, reward and BGM were still pending here.
