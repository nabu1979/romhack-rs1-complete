# SFC F5 reference audit and Sheraha AI reconnect points — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- file: `SFC_F5_dispatch_audit_2026-09-15.md`
- size: `10,763 bytes`
- SHA-256: `33c833c26384c7591bf08445d9847425cb6cf74817f159c64d0a0c23ca119d95`

Checkpoint ZIP:

- file: `SFC_F5_dispatch_checkpoint_2026-09-15.zip`
- size: `203,042 bytes`
- SHA-256: `6fbcb06c805ccf379c58bb2830ed8546eee034a0a401089c51d19914ecfc68ef`
- entries: `25`
- expanded total: `509,375 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 24/24 payload entries match
- ZIP report equals separately supplied report byte-for-byte

SFC Rev.1 ROM SHA-256:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

No production hook, patch or finished ROM was created.

## Main conclusion

Within the **known normal/fixed formation-table paths**, enemy ID F5 is not selected.

However:

> this does **not** prove F5 is globally unused or globally safe to replace.

A direct enemy-ID entry exists outside those tables, and the complete provenance of that direct ID value is not closed.

Therefore the safe design direction is to preserve the original F5 definition and resolve to Sheraha-specific data/AI only under an explicitly identified added-battle context.

That is a design proposal, not yet an approved implementation.

## Formation-table audit

Reviewed structures:

- normal encounter selector table:
  - file `0xF0028..0xF0307`
  - 368 records
- fixed-battle selector table:
  - file `0xF0308..0xF0407`
  - 128 records
- enemy-ID placement table:
  - file `0xF0408..0xF0807`
  - 64 groups x 16 cells = 1024 cells
- occupancy table:
  - file `0xF0808..0xF0A07`
  - 64 groups x 8 bytes

Important interpretation:

- selector byte1 = enemy-ID placement group number,
- selector byte2 = occupancy group number,
- the two bytes in a fixed-battle selector are **not two enemy IDs**.

The old split that treated `0xF0908..0xF0A07` as a separate region is corrected; it is the latter half of the occupancy table referenced by the same logic.

Native connection:

- `02:B82A–B88D`: resolve normal/fixed selector pair,
- `02:B488–B4FD`: convert selector bytes to placement/occupancy table pointers,
- `02:B340–B3A7`: read enemy-ID placement cell,
- `02:B3A8–B41F`: read occupancy nibble,
- `02:B420–B487`: pass selected enemy ID to object creation,
- `02:DC57–DCAB`: convert enemy ID to status-record pointer and retain original ID.

Audit result:

- normal records: 368,
- fixed records: 128,
- all selector references remain within group numbers `00..3F`,
- enemy placement cells examined: 1024,
- F5 cells: **0**.

Orientation changes reorder cells and occupancy can remove candidates; neither mechanism invents an F5 ID absent from the placement table.

Thus F5 does not occur through this reviewed table family.

## Battle-number vs enemy-ID distinction

Fixed battle number F5 is not enemy ID F5.

Original fixed battle F5 has selector bytes:

`3B 03`

Likewise fixed battle F7 already has an original selector value.

Therefore neither SFC battle number F5 nor F7 may be treated as a blank enemy-ID reservation merely by number equality.

## Existing F5 data

Original enemy F5 is not globally blank.

Observed:

- name record `0xE6CD2`: ten FF bytes,
- status record `0xF1958`:
  `00 00 00 00 00 00 00 00 00 00 00 00 5A A0 00 A0`,
- loadout pointer: `1E:A05A`,
- equipment count: 5,
- spell-pair count: 0,
- loadout bytes `0xF205A..0xF2063`:
  `00 00 D4 00 D5 00 D6 00 D7 00`.

For the documented status-record set `00..CF, E8..FF`, only F5 itself owns/overlaps this 10-byte loadout span.

This does not prove that arbitrary native/event code never addresses it directly.

## Remaining direct-ID path

A table-independent entry exists:

`02:B8C0`

It accepts an enemy ID directly and passes it into the common creation path at `02:B420`.

One caller at `02:BFC5` passes a value derived from RAM `1125`.

The full producer graph for RAM1125 was not reconstructed in this unit.

Additionally, event-area raw scan `0xD0000..0xE261F` contains 29 F5 byte values.

Those bytes remain **unclassified**:

- do not call them enemy references,
- do not call them proof of no enemy reference.

Save-state corruption, invalid states or bug routes into the direct-ID path are also unclosed.

Therefore global F5 replacement is not justified by the formation-table audit.

## Sheraha-specific AI entry candidate

On the original normal-action path:

- `1D:843D–8450` copies enemy data into common battle work RAM,
- normal action selection starts at VM `1D:8451`.

The post-copy / pre-selection point is therefore a logical candidate to dispatch a Sheraha-specific selector.

Relevant copied state is already available there, including:

- enemy ID `130C`,
- stat/intelligence-corresponding value `1324`,
- current mana `1328..1331`,
- learned bits `133C..1345`,
- equipment actions `1355..1364`.

WSC-specific correction state and PRNG state still require an explicit design.

## Reconnect points into original target-selection preparation

Jumping directly to `1D:864C` after setting only the selected action is unsafe because RAM `13D0` may retain stale metadata.

The reviewed reconnect candidates preserve the original metadata-generation logic.

### Spell result

Dedicated selector supplies:

- `1373 = 80h + school`,
- `1374 = bit/sub-index`.

Resume at:

`1D:853A`

Original code then loads the selected spell definition's metadata byte into `13D0` and continues to `864C`.

### Drain/basic equipment action

Dedicated selector supplies:

- `1373 = 64h`,
- `1376 = corresponding equipment-slot value`.

For the one-slot Drain fixture:

`1376 = 7`

Resume at:

`1D:8633`

Original code sets `1374=0`, loads the equipment action metadata into `13D0`, then continues to `864C`.

Do not generalize slot value7 to all equipment actions.

## Reconnect validation

Three artificial local resume cases were executed from the prior action-selection entry state.

RAM13D0 was deliberately poisoned with `55` before resume.

Results:

| case | resume | action at864C | resulting13D0 | source |
|---|---|---|---|---|
| Whirlpool ID0F | 853A | 81:07 | B4 | 1D:E23B |
| Illusion Mist ID4B | 853A | 89:03 | B4 | 1D:E50B |
| Drain ID64 | 8633 | 64:00 | 10 | 1D:DDB7 |

All three reach `1D:864C` with expected original metadata.

The two spell cases deliberately preserve an arbitrary equipment-slot value99, showing that this reconnect path does not populate every working field. Future dedicated selection logic must preserve/set all required state explicitly.

Validation result:

- resume cases: 3,
- status: PASS.

This is a local VM resume test only.

It is not:

- a production hook,
- an interrupt/reentrancy proof,
- target/effect equivalence proof,
- integrated Sheraha battle proof.

## Design conditions derived from the audit

The source proposes the following conditions for a future implementation:

1. identify that the battle originated from the added event context,
2. within that battle, apply dedicated AI only to the target F5 actor,
3. retain original F5 name/status/loadout and resolve to added data only under added provenance,
4. do not globally change common AI/PRNG tables,
5. fail closed to original behavior when added context is absent/invalid,
6. clear added-battle provenance at battle end/abort/next battle,
7. reconnect through `853A` or `8633` metadata-generation paths rather than jumping directly to `864C`.

These are **design constraints/proposals derived from evidence**, not a completed or approved hook architecture.

## Remaining questions

- exact added-battle origin/context representation,
- lifetime and clearing rules,
- RAM allocation,
- exact ROM hook instruction sequence,
- selector dispatch/origin check,
- interruption/reentry behavior,
- target-selection equivalence,
- actual spell/effect equivalence,
- whether F5 becomes the final implementation ID at all.

## Unit 2C status

This closes the bounded question:

> Is F5 absent from the known normal/fixed formation tables, and can a dedicated selector reconnect to original target-metadata preparation?

Answer:

- yes for the reviewed table family,
- yes for the three local reconnect cases,
- no global-unused proof.

Therefore Unit2C remains **in progress**, but the reason has narrowed from generic "F5 safety unknown" to explicit added-context/hook/lifetime design plus remaining integration semantics.


## Later 2026-09-15 battle-hook bridge update

A later reviewed checkpoint supplies a concrete local mechanism for the previously open "production hook connection" question.

Confirmed there:

- original battle VM opcode03 can call added native code,
- action entry `1D:8451..8458` can be replaced by an 8-byte native-call bridge in a non-release PoC,
- non-target cases can execute the overwritten original VM instruction in added space and return to `1D:8459`,
- target spell/Drain cases can reconnect through `1D:853A` / `1D:8633`,
- six fallback cases match original action/metadata/RNG and reviewed work state,
- full WRAM is not identical; 18 residual bytes remain,
- startup native call returns before action AI, so active added-battle context must outlive startup.

See:

`research/confirmed/SFC_BATTLE_HOOK_CONNECTION_POC_2026-09-15.md`

This does not allocate production RAM or complete lifecycle management. Original F5 remains preserved and the added-context gating direction remains a proposal rather than final architecture.
