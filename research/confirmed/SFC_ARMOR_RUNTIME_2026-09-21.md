# SFC Sheraha defense/resistance runtime confirmation — 2026-09-21

Reviewed: 2026-09-27

## Source identity
- report size: 4,747 bytes
- report SHA-256: `1ecb6da571184da40d4e2f351e3bc8b194f8959706c3555a7642e57c39b386b7`
- checkpoint ZIP size: 3,874,781 bytes
- checkpoint SHA-256: `cd3917189f6c0e1f658bdc4c8c6012973f759839553a1eec94dcd05f147b4c82`
- entries: 194
- expanded total: 5,112,337 bytes
- ZIP CRC: pass

## Main conclusion
The armor-mapping prototype was executed in the restored emulator environment.

Observed:
- runtime reads `22:8118..811D`,
- defense/resistance `B4 00 55 BC 00 00` remains through first AI selection,
- HP40000 and prior stats/mana/learned/action remain intact,
- first dedicated action remains Whirlpool `81:07`,
- action executes through original battle processing,
- player HP 60 -> 0,
- loss processing reaches the title screen,
- transient added-battle context `7F:FF00..FF0F` is all zero after title return.

This is one complete battle-end example, not all representative battle cases.

Recovered MesenCore SHA-256: `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`.

The first continuation attempt used an illegal savestate callback timing and is retained only as failure history. Corrected runs defer savestate creation to a legal main-CPU execution callback.

## Limits
- synthetic event entry,
- one loss example,
- individual resistance effects not dynamically enumerated,
- victory not yet shown here,
- name/graphics and normal event route were still pending.

Later artifacts add display, victory cleanup and field->battle->field return.
