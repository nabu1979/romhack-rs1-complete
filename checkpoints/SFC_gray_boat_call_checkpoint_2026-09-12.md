# SFC natural boat conversation child-call checkpoint — 2026-09-12

Reviewed: 2026-09-27

## ZIP identity

- File: `SFC_gray_boat_call.zip`
- Size: `736,093 bytes`
- SHA-256: `64e52caf8525effd753bd6674a744b4e5d641a20874f1247da1891c451ee0b16`
- Entries: `28`
- Expanded total: `1,980,660 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 27/27 match

## Review result

Accepted as **natural-input confirmation of a normal field parent -> child call**.

Confirmed:

- natural conversation resolver ID0130,
- original normal table / mode1684=00,
- DP1200,
- parent depth0 and parent execution range,
- opcode1B child call to0015,
- depth1 child context and preserved parent slot,
- decline branch closes the conversation and returns to the field,
- all three bounded supplied runs exit code0.

Not confirmed:

- ordinary child0015 end through A154/A168,
- parent0130 resume at A0A5,
- execution of parent0130 after cursor E8A7,
- the "board" branch,
- final control-flow semantics of 01FF / raw `40 4B`.

## Evidence identities

- report: `d092f17fe9ea998c0bbe80750905756f36f49952462f0de02dd91d1c4e480beb`
- contact trace: `0c8663ea754597bf45a6f0383a6666f334180ae64baaf8cc0e5d2937e263d9d4`
- decline trace: `364a0ba2c6f286240d783c1c7c5ee1514aec3c22f2be2da129865d33b10b038c`
- finish trace: `47056ac08fa63983f5c87e5c7f5b966b3f3ed5f1a62f9e0d1df2c39209e453ec`
- contact Lua: `5d7727e6712299980aa8ae404afbb976e7d45985ad97eeb524f8ac2c14f979f8`
- decline Lua: `42d8078f8ea6f9e8a36ea1a3dc35d06c7e6f30cd0aad47c5e12f688b056c8e2c`
- finish Lua: `212b2ad44573aec424f0597e27be34f831ec57217e32503371b6a9a6e5b3d493`
- contact screenshot: `f194abe4d0a10bd876dc83a6f07eb9c388499eafd488edf347e800b3d7ca2129`

## Repository-native evidence

Stored under:

`checkpoints/SFC_gray_boat_call_2026-09-12/`

- `trace_key.tsv`
- `gray_boat_contact.lua`
- `gray_boat_decline.lua`
- `gray_boat_finish.lua`

## Historical next-step text

The old Work proposed static analysis of the "board" branch next. That proposal is not a current user request and is not adopted automatically.
