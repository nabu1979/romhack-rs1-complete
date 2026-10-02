# SFC Unit 7 static persistent-flag allocation — 2026-10-03

Status: **PASS for the static allocation decision. Runtime save/load and required-consumer validation remain open.**

This document promotes the current Rev.1 static audit into a bounded Unit 7 conclusion. It does not claim Unit 7 PASS and does not approve final implementation.

## 1. Input identity

SFC Rev.1 ROM:

- bytes: `1,048,576`
- SHA-256: `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

Reproducible static evidence:

- `tools/unit7_flag_allocation_audit.py`
- `research/evidence/UNIT7_FLAG_ALLOCATION_STATIC_2026-10-02.json`

The user-supplied ROM was independently rechecked against the same SHA-256 before this promotion.

## 2. Selected persistent candidate

Use original SFC event flag **B8** as the preferred persistent storage candidate.

- flag index: `B8`
- WRAM byte: `$10F9`
- nibble: high
- adjacent original nibble: `B9` in the low half of the same byte
- native save-slot offset: `+0x8F9`

The original event-flag writer at `00:C7BD` preserves the neighboring nibble, so writing B8 does not require overwriting B9.

## 3. One nibble is sufficient

The previously separated logical states are ordered milestones in the reviewed official graph rather than independent booleans.

Use the following logical encoding:

| B8 | Meaning |
| ---: | --- |
| 0 | PRE_SHERYL |
| 1 | SHERYL_DONE |
| 2 | MAGIC_RETURN_READY |
| 3 | MAGIC_DONE |
| 4..15 | reserved / invalid |

### Why the ordering is valid

The reviewed WSC facts establish that Magic Island's required stone condition explicitly includes Diamond item `E4`. The same official addition gives `E4` through the Sheryl/Sheraha reward path. The WSC-side review therefore already concluded that Diamond acquisition precedes Emerald/Magic Island completion in the official required path.

The required state progression is consequently:

`0 PRE_SHERYL -> 1 SHERYL_DONE -> 2 MAGIC_RETURN_READY -> 3 MAGIC_DONE`

The Magic Island refusal path sets WSC C0=1 but does not consume stones and has no reviewed later consumer that must distinguish it from the ordinary non-return-ready state. On the SFC progress nibble, refusal therefore leaves B8 at1.

The C0=2-equivalent transition advances B8 from1 to2 only at the reviewed late return-ready point, after the accepted sequence's wake-up/presentation segment.

The event0072-equivalent completion advances B8 from2 to3.

### Required readers

The intended logical consumers are:

- Sheryl revisit / rebattle suppression: `B8 >= 1`
- Magic Island return-contact route: `B8 == 2`
- Magic Island completed / normal re-travel suppression: `B8 == 3`

Values4..15 are not assigned semantics by Unit 7.

This encoding is a storage decision only. Exact added event bytecode/native code that reads or writes it remains later integration work.

## 4. Static collision evidence for B8

The current audit checks several independent original-use paths.

### Event-script flag commands

In original event area `0x0D0000..0x0E261D`, a conservative scan of flag opcodes:

- `28`
- `29`
- `2A`
- `2B`
- `3A`
- `3B`
- `3D`

finds **zero opcode+operand occurrences for B8**.

This scan can overcount other flags because it is conservative raw scanning; zero hits for B8 is nevertheless a strong negative result.

### Bank16/17 native condition form

The reviewed `01 <flag>` condition form was scanned in banks16/17.

- pattern `01 B8`
- bank16 hits:0
- bank17 hits:0

### Bank19 native flag tables

The two reviewed native flag table families contain no first-byte B8 entry.

### Candidate WRAM byte

The original candidate byte is `$10F9`.

Across the reviewed native-code region before the event-script area, recognized absolute-addressing instructions contain no literal access to `$10F9`.

The common original flag helpers continue to address the event-flag array generically from `$109D`; B8 is therefore available through the existing flag mechanism without a dedicated native address.

### Known limitation

The bank02 map-condition family received a targeted structured review and did not identify B8 as a parsed condition operand. The current evidence does not claim a generic exhaustive parser for every possible bank02 data stream.

Accordingly, B8 is promoted as the **selected static candidate**, not yet as a runtime-proven final allocation.

## 5. Initialization

Original routine `00:818A` clears WRAM `$0000..$16FF` to zero during the reviewed initialization path.

`$10F9` lies inside this range.

Therefore the selected progress nibble begins at:

`B8 = 0 / PRE_SHERYL`

without a new save-format or initialization extension.

## 6. Native save/load containment

The original save/load routines copy WRAM `$1000..$11FB` as a 508-byte block.

Reviewed signatures:

- SAVE `00:86E0..86EF`: source WRAM `$1000`, destination SRAM slot `+0x800`
- LOAD `00:8844..8853`: source SRAM slot `+0x800`, destination WRAM `$1000`

`$10F9` is inside that block and maps to slot `+0x8F9`.

Therefore no SRAM-format extension, extra checksum field, or separate serialization hook is required for B8.

This is a structural result. A bounded native SAVE -> live mutation -> native LOAD execution with B8/B9 observation is still required before final Unit 7 PASS.

## 7. What this replaces

The earlier Unit 7 state model listed three logical booleans separately:

- `SHERYL_DONE`
- `MAGIC_RETURN_READY`
- `MAGIC_DONE`

Their semantics remain valid, but physical storage does not need three bits/flags. For the reviewed required graph they are represented by one monotonic four-bit progress value.

Do not allocate three independent persistent flags unless later evidence establishes a path that breaks the ordered milestone model.

## 8. Remaining runtime checks

Before final allocation is promoted:

1. set B8 while preserving a nonzero adjacent B9 control;
2. execute original SAVE;
3. mutate live `$10F9`;
4. execute original LOAD;
5. confirm B8 restores exactly and B9 remains unchanged;
6. confirm required consumers distinguish:
   - B8=0 vs >=1 for Sheryl;
   - B8=2 for Magic return-ready;
   - B8=3 for Magic completion/re-travel suppression;
7. retain original-path negative controls.

The current static result is sufficient to stop searching for multiple persistent flag slots.

**Persistent allocation status: B8 selected statically; runtime promotion pending.**
