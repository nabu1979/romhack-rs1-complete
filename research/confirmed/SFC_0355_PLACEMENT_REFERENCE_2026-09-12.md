# SFC event0355 placement reference — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_0355_placement.zip`
- size: `4,831 bytes`
- SHA-256: `180f0d3e544cefad81eb1c9b34487c3a2647cb810d79b9db9f14604044b72d5f`
- entries: `4`
- expanded total: `12,904 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3 match

Source report:

- `deliverables/SFC_0355_placement.md`
- size: `3,483 bytes`
- SHA-256: `0be5c72fb8b1793a9be94027867d07b468fa7deac50bbeac6da42656ac898ebe`

No gameplay operation, ROM modification, CPU/RAM injection, or savestate update was performed.

Base ROM SHA-256:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

## Directly confirmed ROM facts

The targeted placement parser examines two selected placement blocks as a bounded structural comparison:

- map index `0A` — contains the previously naturally observed conversation `034D`
- map index `15` — contains a placement record whose candidate event field is `0355`

### map index 15

Placement block:

- start: `0x0C0C7D`
- end exclusive: `0x0C0CF2`
- header bytes: `6B 26 1A 27 00 00 00 2F 5C 07 70`

Target record:

- file offset: `0x0C0CB6`
- raw: `00 0F 3C 4D 04 0D 55 03 00`
- bytes +6/+7: `55 03` = event ID `0355`

Within the scanned symbol/placement region, the contiguous byte sequence `55 03` occurs at this target location for the selected relation check. The event-field interpretation is also structurally consistent with the map0A control block, where the same parsing rule locates the already observed natural conversation `034D`.

Thus the following is accepted as a **direct ROM relationship within this bounded placement structure**:

> placement block index 15 contains one parsed record referencing conversation event0355.

This does not by itself identify the human-readable map name or prove runtime rendering.

## Strong inference: map name is Orville

Header byte +7 of map index15 is:

`2F`

Using the candidate name table at 8-byte spacing:

- name index `2E` -> file `0x0E6EB0` -> raw `BD C8 DA C8 FF FF FF FF`
- name index `2F` -> file `0x0E6EB8` -> raw `C0 F6 72 E4 FF FF FF FF`

The source analysis interprets these as:

- `2E` = イスマス
- `2F` = オービル

The earlier 10-byte-spacing hypothesis was rejected because it cut through name data; 8-byte spacing gives structurally coherent fixed-width entries.

Because the SFC placement loader and display-name lookup were not dynamically traced in this unit, **map index15 = Orville is retained as a strong inference, not a direct runtime confirmation**.

Do not promote the provisional common-character decoding of byte `F6` to authoritative displayed punctuation/text.

## Strong inference: initial placement coordinate (60,77)

Under the selected record format used consistently for the two bounded blocks:

- target record bytes +2/+3 = `3C 4D`
- decimal = `(60, 77)`

The map0A control record for natural conversation034D parses to `(36,14)` under the same rule.

Therefore `(60,77)` is retained as the **strong candidate initial placement coordinate** for the 0355 record.

This has not been confirmed by:

- the runtime SFC placement loader,
- on-screen NPC rendering,
- moving-NPC current coordinates.

## Unknown fields

For the 0355 record:

`00 0F 3C 4D 04 0D 55 03 00`

the meanings of all fields are not fully established.

In particular, this unit does not establish:

- the exact meaning of leading `00 0F`,
- the exact meaning of `04 0D`,
- whether the NPC is unconditional,
- NPC sprite identity/name,
- whether it is specifically a ship operator,
- movement behavior,
- runtime facing,
- visibility/condition rules.

## Relation to event0355 call candidate

A prior reviewed unit established that event0355 is:

`1B 00 6E 1B 00 70 00 71`

and therefore calls children006E and0070 in sequence under the reviewed opcode1B semantics.

Those child records are ship-guidance text fragments.

The placement evidence and ship-guidance text are mutually consistent with an "Orville guide NPC" interpretation, but the NPC role itself remains **strong inference**, not direct on-screen identification.

## Not confirmed

Still unconfirmed:

- screen-level identification of the specific NPC,
- natural interaction with that NPC,
- runtime resolver entry0355 from that NPC,
- actual current coordinate if the NPC moves,
- conditions required for the NPC to exist/respond,
- reachability from the current Ismas-start save,
- whether reaching this target requires substantial story progression.

## Embedded old-Work question

The original Work response ended by asking whether Orville can be reached quickly from the current early-Ismas state.

That question is historical workflow text from the old Work response. It is **not** treated as a current user question and is not answered by this review unit.

## Next research boundary

The artifact itself leaves a reachability decision open.

If this line of investigation is resumed, the next research question should be chosen explicitly in Chat rather than inferred from the old Work question.

Possible bounded choices include:

- statically confirm map15/Orville loader/name semantics,
- identify the runtime NPC record and screen representation,
- determine reachability conditions from the current state,
- compare reachability against fallback candidate0077.

No gameplay operation is authorized by this artifact review alone.
