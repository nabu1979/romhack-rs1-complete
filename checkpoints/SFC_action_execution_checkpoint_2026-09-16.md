# SFC action-execution checkpoint — 2026-09-16

Reviewed: 2026-09-27

## Source identity

- report size: `6,463 bytes`
- report SHA-256: `36d5f9ecfb71713dbfb034ba5fd12b5dd5ed7db69cee92b048dbc97b5b4f21e6`
- ZIP size: `1,060,273 bytes`
- ZIP SHA-256: `0e8b26ba95d341cda190308e5b11a43cfbef94be934107bfb4e70ab0bd429759`
- entries: `41`
- expanded total: `1,860,389 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 40/40 match
- ZIP report equals separately supplied report

## Review result

Accepted as **dedicated selector -> original action/effect processing -> next AI-entry evidence**.

Confirmed:

- Healing Water `81:00`: enemy HP 20000->29245, water mana40->39, next AI at frame449,
- Drain `64:00`: player HP10000->9599, enemy HP20000->20401, water mana unchanged, next AI at frame510,
- Water Gun `81:04`: player HP10000->9001, water mana40->37, next AI at frame449,
- updated actor mana is reloaded into next-AI work mana,
- learned masks are also retained/reloaded,
- added-battle context/private selector state persists through action execution,
- same selector ROM as prior checkpoint; no new effect patch.

Not confirmed:

- WSC effect amounts,
- all12 actions,
- target/status semantics,
- natural battle startup,
- real enemy-data/formation integration,
- next selector execution,
- full-battle equivalence.

## Key source hashes

- observe.lua: `643eb9da08bd1ef5506bff24f58c9dfc70c8a81354ac1a6db8353a6219d4df82`
- run_cases.py: `d6c41eb11256a39d2da433d9c3b21afa7133877d31339dbe61a889769cbc6966`
- snapshots.lua: `1e0be4265b0e746314b28c267325879cb0752d38f81ea59349e98ca1e2a3c745`
- verify.py: `2e4670144fc97eeba808651306fb34c129e5071928ede1774705cf5c5ab8104c`
- validation.json: `f4540cb053732980c531f82c0e3978ca4d8692ad2ed7a6146604b3645648d8fa`
- Healing Water log: `13f0eeee93e102f79a20246c38c25f3fe7c8594fe0b489ccf5ad6b40e26605e3`
- Drain log: `5fbc22db3e1d17d0c83dc729cca295ed689d2313106d0e0cdd26436fc45efbdf`
- Water Gun log: `db260565217cd0b612a6b194689e844dd14d47fc9016bba1b59dcf837ab84b7c`

## Savestate identities

- Healing Water selected:125,950 bytes / SHA `e7540b05ce3f044386b2a11a266e13cf7cad1f5f99983aed9eeb2d11451e9a20`
- Healing Water next AI:128,651 bytes / SHA `b14281ad673a4cde1b3e05bff56c78092a99c8525b0331f89c2f74a953e6b2ba`
- Drain selected:125,722 bytes / SHA `f48ccab3ce5a840d7b66014aeba2e9e4ea8b37779386b9a17aa8f8cb7c2bb042`
- Drain next AI:128,937 bytes / SHA `d8aeef911790a286b84b63bede0f4491e0f05660e1fbc60c8f97476badb0e817`
- Water Gun selected:125,842 bytes / SHA `d8783c47a11f2e3807ebef2e06eeeb8770d6571927f8fc0f558861c7ab757d6c`
- Water Gun next AI:129,488 bytes / SHA `e7b1144c0a1b757d733ba765dcbec381db824b1f315dcc24bce6c4950a2199dc`

Binary states are not stored in GitHub.

## Unit state

Unit2C remains **in progress**.
