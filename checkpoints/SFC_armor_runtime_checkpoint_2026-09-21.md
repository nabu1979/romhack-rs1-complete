# SFC armor-runtime checkpoint — 2026-09-21

Reviewed: 2026-09-27

- report SHA-256: `1ecb6da571184da40d4e2f351e3bc8b194f8959706c3555a7642e57c39b386b7`
- ZIP size: `3,874,781 bytes`
- ZIP SHA-256: `cd3917189f6c0e1f658bdc4c8c6012973f759839553a1eec94dcd05f147b4c82`
- entries: `194`
- expanded total: `5,112,337 bytes`
- ZIP CRC: pass

Accepted runtime scope:
`synthetic event -> ROM-side enemy creation -> defense/resistance init -> dedicated AI -> spell execution -> player defeat -> title -> context clear`

Validation values:
- ROM SHA-256: `8a9e866c7bf3828df9d0b4b3df03d546d10c7135c0b75351620c848022778e83`
- defense/resistance: `B4 00 55 BC 00 00`
- HP: 40000
- first action: `81 07`
- player HP: 60 -> 0
- context after title: all zero
- normal battle-end examples in this checkpoint: 1

Not proven here: victory, multiple representative patterns, all resistance effects, final name/graphics/event route.
