# SFC context-memory / clear-hook checkpoint — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- size: `10,151 bytes`
- SHA-256: `e561de725a7ad2c5bea9f0aef57a2002e598dff9cb87a15c4afbd587e7871e23`

ZIP:

- size: `299,875 bytes`
- SHA-256: `8e7d45f5b8ead00f7d97a5f0f0035cd634c48dc0e8bb2f1963ed5c0055146376`
- entries: `32`
- expanded total: `470,649 bytes`
- ZIP CRC: pass
- `checkpoint_files.json`: 31/31 payload entries match
- ZIP report equals separately supplied report byte-for-byte

## Review result

Accepted as **Unit2C context-RAM candidate / explicit-clear evidence**.

Confirmed:

- candidate range `7F:FF00..FF0F` = 16 bytes,
- no access to `7F:F000..FFFF` in the reviewed 251-frame field/contact/start window,
- positive-control window `7F:6000..601F` recorded 45 accesses,
- normal save does not persist the candidate,
- normal load leaves candidate contents unchanged,
- original reset initialization clears candidate,
- original battle cleanup leaves candidate contents unchanged,
- local load and cleanup hooks clear exactly the candidate,
- successful/rejected load return values remain original,
- reviewed native return registers match,
- adjacent sentinels remain unchanged for local clear hooks,
- original/patched SRAM images are byte-identical.

Not confirmed:

- candidate is globally unused,
- production RAM reservation,
- event-origin setting path,
- request promotion into active battle context,
- full lifecycle across all battle exits/interrupts,
- full game load/menu/reset behavior.

## Validation

`validation.json`:

- status: PASS scoped checks
- native routines each: 5
- save images equal: true
- watched accesses: 0
- positive control accesses: 45
- globally unused proven: false
- battle-origin setting connected: false

## Key source hashes

- build_probe.py: `cbbc64c7935541976c54e0e73d1c929218c7adff4c8142adb542ce88d8961086`
- save_load.lua: `2d4c18e089df775ecdfca1f75b0e54307906d4f31cdcc9f8e8532c9681e77345`
- watch.lua: `e023a94c8f08144d4210ee02892a7297c060603f5ea1189e1e8941688a8a27b0`
- verify.py: `c5b3e02d9d09f26597dedd1a8708f0ed1522f262c4bbbed179bc470ece2dea4f`
- validation.json: `9a7ad1f9be0328cf2999317623535302ef39bf75a911696ae73cae2952496967`
- probe_manifest.json: `b44f4d23300d8fcf8c30ec705f1e921f73121958ec6d7d3d07bb8dff09c17222`
- original.tsv: `51de6c778d1ab1aac5247dfff0e43cb9afd4fac0e75475bdf0246ccda80374a0`
- patched.tsv: `ec9382e934c394d823eb46a18ddc8187e6d82b56a0f8e9e5af0168e4593c0dec`
- watch.tsv: `df59187f03374090918b8a36f91fa1306ac763fa07a461499b8ea658430e4390`
- original/patched SRAM SHA-256: `4b7fdb672c3c803927e4ba62b6d1d270481640939d616098a8d767cc7f77a5f4`

## Probe ROM

Generated non-release clear-hook probe:

- SHA-256: `29f080d6de84c812730e48c021729bc8870eda16d89cac4a86194a46588afb5e`
- size: 2 MiB by the same experimental extension mechanism as adjacent PoCs.

Probe ROM is not stored in GitHub.

## Unit state

Unit2C remains **in progress**.

The candidate16 bytes are not yet an approved production allocation.

The source artifact's next-step proposal to connect the event-origin request setter is historical workflow text and is not automatically executed.
