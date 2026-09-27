# Sheraha spell-storage mapping checkpoint — 2026-09-14

Reviewed: 2026-09-27

## ZIP identity

- file: `Sheraha_spell_storage_checkpoint_2026-09-14.zip`
- size: `535,450 bytes`
- SHA-256: `688680be79004007eaa0b5a9e34bdf603921f9a97f781028bd95783464039d8f`
- entries: `29`
- expanded total: `681,590 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 28/28 payload entries match

## Review result

Accepted as **Unit2C spell-storage translation evidence**.

Confirmed:

- WSC five pair block `A8 B1 A8 55 A8 41 28 00 A8 48`,
- observed WSC work arrays:
  - power `00 28 00 28 00 28 00 28 00 28`,
  - learned `00 B1 00 55 00 41 00 00 00 48`,
- direct SFC copy misplaces the fourth pair power,
- translating only `28 00 -> A8 00` makes the SFC loader output both arrays identically,
- 12 learned-bit-derived spell candidates identified.

Not confirmed:

- SFC candidate-generation consumer behavior,
- actual battle selection of all 12 spells,
- probability/turn/HP conditions,
- Drain encoding,
- F5 safety,
- integrated battle equivalence.

## Source identities

- report: `41ff43fc8d61eaad790cb315c99c4ddd378daa5489c0c9ba2a41b1c94d60ba85`
- checker: `66771959b08b5565caeb6fa696100225845bc9541e10e54e147f617407656615`
- WSC observer Lua: `a42a5ac0f9121df6fddc139176ecfb895ebb83cce018cc4cdcc80db2b36cca5a`
- SFC probe Lua: `c2d7655274002e9e75e1a4fcf302eb748a8aa1c1df69964b82306590850c6406`
- evidence JSON: `582499b8444e50da256d85ff2cbc458943d896ee29ad71250c8c6f31940bbfda`
- SFC probe TSV: `dff1a5c9fb6c41a23cb31218acf4d376cb95abcc6d44cb2438199ace548ff498`
- WSC F5 read TSV: `7cca3bf83889fec7158b7db8df3c683adb84f1300f710341c6afa9c5600ce36f`

## Failure-history identities

- early SFC stop TSV: `eeda01a22de8c34f41579de2bdfdf760b90971d124883181288e5a93ef51fcbf`
- WSC partial-save-error TSV: `7fdefa96ed047b97d188a2322cded19d11ffb7e849f7331c3b2de045153b5f76`

These are retained as failure diagnosis, not success evidence.

## Key state identities

- WSC fixture-ready: `412e9052a2a41d160e28e3f2cb6d521582408cd718670559afd65bbafbfb0a6e`
- WSC battle-entry: `6249b8ba0e3407c1ebc1b3048c2dd802862b13f22d077fa159ac317870a84b30`
- WSC F5-loaded: `c36d4882fb4dd1a67e58b0935de15c587a6fa2ed2e212d59f3234512574c9512`
- SFC case1: `896a4af596d2989ae47ac3b0053fb07a4537513af9d89c21f03f6e55280b3fbd`
- SFC case2: `1e63e2a7737e1a794b70eb63e4da1d86558856744173b35ef87166970efa743a`

Binary states are not stored in GitHub.

## Unit status

Unit2C remains **in progress**.

The next old-Work proposal (trace the SFC learned-bit consumer) is not automatically executed.
