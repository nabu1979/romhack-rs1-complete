# SFC natural field conversation child call — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_gray_boat_call.zip`
- size: `736,093 bytes`
- SHA-256: `64e52caf8525effd753bd6674a744b4e5d641a20874f1247da1891c451ee0b16`
- entries: `28`
- expanded total: `1,980,660 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 27/27 match

Source report:

- `deliverables/SFC_gray_boat_call.md`
- size: `4,929 bytes`
- SHA-256: `d092f17fe9ea998c0bbe80750905756f36f49952462f0de02dd91d1c4e480beb`

All three supplied bounded runs have exit code 0.

No ROM patch, CPU/RAM injection, or artificial event-ID redirection was used in this checkpoint.

## Directly confirmed natural call

Starting from:

`analysis/work/gray_verified_field_ready/last.mss`

the supplied input script uses normal controller input to speak to the guide NPC.

At frame2517:

- resolver `00:9FF7 -> 00:A01A`
- event ID `0130`
- mode1684=`00`
- DP=`1200`
- depth=0
- Y=`0000`

At parent resolver completion `00:A070`:

- parent current=`1A:E89C`
- parent end=`1A:EB00`

At frame2519 the parent reaches opcode1B handler `00:B385`.

Before child resolution:

- parent current advances to `1A:E8A7`
- depth becomes 1 at `00:B399`

Child resolution:

- `00:9FF7`: X=`0015`
- `00:A01A`: X=`0015`, Y=`0008`, depth=1
- `00:A070`: child current=`1A:8B48`, child end=`1A:8B87`

During child execution, parent slot0 remains:

- current=`1A:E8A7`
- end=`1A:EB00`

Therefore the following is accepted as **natural-input runtime evidence**:

> normal field conversation parent `0130` calls child event `0015` using the original normal resolver and depth-separated execution context.

This is independent of the earlier artificial `0046 -> 002E` entry-redirection fixture.

## ROM correlation

Parent0130:

- file range: `0x0D689C..0x0D6B00` end exclusive
- start bytes include:
  `1F 00 1E 1F 01 00 2D BC 1B 00 15`
- opcode1B starts at file `0x0D68A4`
- after consuming child ID0015, parent cursor is `0x0D68A7` / CPU-context `1A:E8A7`

Child0015:

- file range: `0x0D0B48..0x0D0B87`

The saved screenshot and report show the ship-information prompt and choices. The image body is not stored in GitHub; its source ZIP identity is retained.

Source screenshot identity:

- `analysis/work/gray_boat_contact/screen.png`
- size: `11,911 bytes`
- SHA-256: `f194abe4d0a10bd876dc83a6f07eb9c388499eafd488edf347e800b3d7ca2129`

## Decline branch

The supplied continuation selects the initial decline option and later closes the conversation window.

At frame2617:

- resolver receives ID `01FF`
- depth remains 1
- the child execution slot changes to `1B:8B49..1B:8B4B`

This does not create a new call depth.

At frame2619:

- `00:A0DE`
- depth=0
- parent slot still contains `1A:E8A7..1A:EB00`
- child slot still contains `1B:8B4A..1B:8B4B`

At frame2735:

- `00:9FB0`
- depth=0

The final bounded run returns to the same field/boat area and exits normally.

## Important limitation: parent resume not confirmed

This checkpoint does **not** show the ordinary child-end sequence:

`A154 -> A168 -> parent A0A5`

for event0015.

No `PARENT_RESUMED` marker is present.

The parent cursor remains `1A:E8A7` in the observed context through the decline/exit path.

Therefore the correct status is:

- natural NPC -> parent0130: **confirmed**
- parent0130 -> child0015: **confirmed**
- depth0 -> depth1 context separation: **confirmed**
- decline branch returns to field/conversation closed: **confirmed**
- ordinary child completion -> parent0130 continuation: **not confirmed**

The interpretation that the decline branch terminates the whole conversation without executing the remaining parent body is strongly supported by the observed path, but the entire intervening instruction stream was not continuously traced and is not promoted beyond that evidence.

## Design implication

Natural gameplay now confirms the same original parent/child context separation previously seen in the artificial normal-table fixture.

Overlay provenance design must also account for a child path that exits the conversation as a whole rather than necessarily returning through the ordinary parent-resume sequence.

This checkpoint does not choose a hook, RAM layout, or final control-transfer representation.

## Savestate identities

Start:

- `analysis/work/gray_verified_field_ready/last.mss`
- size: `130,328 bytes`
- SHA-256: `29bc28951140de11c1e739ed453e2c3f04c058980f34c80c352a2290e0c8ca2f`

Child-call entry:

- `analysis/work/gray_boat_contact/call_entry.mss`
- size: `130,315 bytes`
- SHA-256: `dc3185efb403541d9850654ec700dfb93026bb359f4d10efdc2d7431d6a4332f`

Choice-display stop:

- `analysis/work/gray_boat_contact/last.mss`
- size: `131,757 bytes`
- SHA-256: `355d2beab4bc7e0604f43954b5062bee20e956a57547c1f1690af5ea1bee49ec`

Decline continuation stop:

- `analysis/work/gray_boat_decline/last.mss`
- size: `132,013 bytes`
- SHA-256: `fd3fb6df771339fd97d21d955221917179c1bb52982fe7b19acdb20e43fc6931`

Final field state:

- `analysis/work/gray_boat_finish/last.mss`
- size: `130,644 bytes`
- SHA-256: `3cf1014234cd5ab93815f4e09ab6e1acdbe05e80bb8e1a3c2e55ccd8e8e345be`

These binary states are not stored in GitHub; identities are retained.

## Historical next-step text

The old Work response proposed statically examining the "board" branch of event0015 next.

That is historical workflow text from the old Work response. It is not treated as a current user request and does not automatically select the next task.
