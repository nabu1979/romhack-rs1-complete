# SFC F5 dispatch audit checkpoint — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- size: `10,763 bytes`
- SHA-256: `33c833c26384c7591bf08445d9847425cb6cf74817f159c64d0a0c23ca119d95`

ZIP:

- size: `203,042 bytes`
- SHA-256: `6fbcb06c805ccf379c58bb2830ed8546eee034a0a401089c51d19914ecfc68ef`
- entries: `25`
- expanded total: `509,375 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 24/24 payload files match
- ZIP report equals separately supplied report byte-for-byte

## Review result

Accepted as **F5 bounded-reference audit + local AI reconnect evidence**.

Confirmed:

- normal selector records: 368,
- fixed selector records: 128,
- enemy placement cells: 1024,
- F5 cells in those placement groups: 0,
- F5 original loadout is real and nonblank,
- documented loadout span owner set for F5 region = F5 only,
- direct enemy-ID entry `02:B8C0` exists outside normal/fixed formation-table resolution,
- event-area 29 raw F5 bytes remain unclassified,
- spell reconnect at `1D:853A`,
- equipment/Drain reconnect at `1D:8633`,
- three local reconnect cases reach `1D:864C` with expected metadata.

Not confirmed:

- global F5 unused status,
- all direct-ID producers,
- corrupted/bug route reachability,
- production hook,
- added-battle provenance representation/lifetime,
- target/effect equivalence,
- final F5 adoption.

## Validation

`validation.json`:

- status: PASS,
- fixed_records: 128,
- normal_records: 368,
- enemy_group_cells: 1024,
- F5_cells: 0,
- documented_loadout_records: 232,
- F5_span_owners: [F5],
- resume_cases: 3.

## Key source hashes

- audit.py: `67587c42ec5e5912aa81c695f6b91f19d3026e90427ed68aef3f339c42352061`
- audit.json: `b73de329890b1d19bf0e151e21c78eb0052a34eb8a95649a4a30b6a859794a92`
- resume.lua: `441f69902df94c04f80734b06a90bf2002a4f35cded44ad308ac26daa85d7d50`
- resume.tsv: `caf876ebb017979ffc0f7753b053c76679f5241a9e550947cf9e31ee6bdb4cad`
- verify.py: `5bc50ea2138309ef87f08ccd4115e3eb335d107c206800559a7c92187f5820ce`
- validation.json: `ed571698474d729c199650104d8cb1cb44361c3a965b566e93e7dff5b81e9c6a`

## Historical conservative audit retained

The ZIP also includes the older conservative F5 byte-scan tooling:

- old audit script SHA-256 `c48329dd1d59508dcabe3c06659d500b6f090ffc03e487d641369786a149d109`
- old audit result SHA-256 `e46ed54831ea7cf7eed751f39e016b6283efcf76638470088c920cc43a24caba`

The newer structural audit supersedes any simplistic "F5 byte absent/present means free/used" interpretation.

## Unit state

Unit2C remains **in progress**.

A context-gated Sheraha-specific resolution path is now supported as a design direction, but no production hook or final F5 reuse decision is approved by this checkpoint.
