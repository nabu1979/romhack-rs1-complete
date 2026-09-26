# SFC HP arithmetic / heal-cap / zero-branch path — 2026-09-12

Reviewed: 2026-09-27

## Source

Checkpoint ZIP:

- file: `SFC_HP_arithmetic_path.zip`
- size: `13,130 bytes`
- SHA-256: `ccb628001eb501c89abdf23e84f5f621e62b431c47282d9197f8e5a1e2aaf552`
- entries: `7`
- expanded total: `29,110 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 6/6 match

Source report:

- `deliverables/SFC_HP_arithmetic_path.md`
- SHA-256: `18f4c32b2542c4e69f33c27c8e61a7934ec143034aaeb70bb412fe3b1276eaa2`

Evidence script:

- `analysis/tools/sfc_hp_arithmetic_evidence.py`
- SHA-256: `0895eabd73248422eb812bab67df999c57ca5d2186b2be851110ad063911bf54`

Evidence JSON:

- `analysis/work/sfc_hp_arithmetic_evidence.json`
- SHA-256: `84975f859d732c6f8edb27939884ba241c796f66d01ee5a0662955483ce81e6d`

No emulator run, gameplay operation, ROM modification, CPU/RAM injection, or savestate change was performed.

Base ROM:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

## Current / maximum HP roles

The previous copy-path analysis established that the enemy-record first word is copied unchanged to both:

- `7F:600E + slot*0x100`
- `7F:6010 + slot*0x100`

This unit connects those locations to arithmetic behavior.

### Current HP

The `600E` side is used by the subtract-and-floor-zero path at `1D:C6DA`.

Scoped semantics:

`p = 0x600E + ((u8[1375] & 0x1F) * 0x100)`

`u16[7F:p] = max(u16[7F:p] - u16[13D7], 0)`

The resulting value is loaded into work value `138D`.

This establishes the `600E` side as the **current-HP field for the reviewed path**.

### Maximum HP

The `6010` side is loaded into work value `138F`.

The healing-cap path around `1D:C596` implements:

`u16[138D] = min(u16[138D] + u16[13D7], u16[138F])`

Because `138D` is the current-HP working value and `138F` is used as the healing ceiling, the `6010` side is established as the **maximum-HP field for the reviewed path**.

Thus the earlier strong inference is upgraded for this path:

- `7F:600E + slot*0x100` = current HP
- `7F:6010 + slot*0x100` = maximum HP

The slot number is a battle-slot selector, not the enemy ID itself.

## Damage subtraction

At `1D:C6DA`, the current HP field is reduced by the word in `13D7`.

If subtraction would go below zero, the result is clamped to zero.

The relevant native arithmetic path uses unsigned comparison/carry behavior rather than interpreting bit15 as a signed negative flag.

## Healing cap

Around `1D:C596..C5AD`, the reviewed path computes current HP + amount and caps the result at maximum HP.

The comparison is unsigned.

No 32767-specific clamp is present in this reviewed path.

## Unsigned comparison basis

Relevant native handlers inspected in the source artifact include:

- `00:E29A` / file `00629A`
- `00:E59D` / file `00659D`
- `00:E4DE` / file `0064DE`
- related operand-read/condition handlers around `00:E459`, `00:E36D`, `00:E058..E0B3`

The reviewed operations compare multi-byte values using carry/equality from high byte downward.

No reviewed branch treats bit15 as a sign bit for the HP arithmetic shown here.

Therefore the old hypothesis "values above32767 become negative in this HP arithmetic path" is **not supported by this path**.

This does not prove every HP-related operation in the game is unsigned-safe.

## Zero judgment and state update

The path beginning around `1D:98F7`:

1. calls the current-HP subtraction routine,
2. compares resulting `138D` with zero,
3. takes a positive-HP continuation when current HP > 0,
4. otherwise proceeds through additional processing,
5. reaches `1D:C6F4`,
6. ORs bit `0x20` into `7F:600D + slot*0x100`,
7. continues through `1D:CF8A` and later `1D:D030`.

This establishes a **zero-HP judgment connected to a battle-slot state update**.

The exact game-semantic name of bit20 is not assigned here.

A separate path near `1D:AEC3` zeros current HP and writes `0x80` into the adjacent status byte; bit20 and bit80 must not be conflated.

## What is now confirmed

For the reviewed path:

- enemy-record first word initializes current and maximum HP fields,
- current HP is `600E + slot*0x100`,
- maximum HP is `6010 + slot*0x100`,
- damage subtraction floors at zero,
- healing caps at maximum HP,
- reviewed comparisons are unsigned,
- zero current HP branches into a battle-slot state update path,
- no 32767-specific clamp/sign rejection was found in these reviewed operations.

## What is not yet confirmed

Still unproven:

- complete defeat processing,
- defeat animation / enemy removal,
- battle result completion,
- return to battle command flow,
- HP display behavior,
- every HP caller/path,
- an experimentally safe maximum HP,
- HP40000 in live battle execution.

Therefore:

- there is currently **no evidence from this path that HP40000 needs a local arithmetic patch**,
- HP40000 is **not yet approved as battle-safe**,
- Unit2B runtime boundary testing remains necessary before final HP decision.

## Unit 2A conclusion

The approved Unit2A exit condition required mapping:

- source HP field,
- load/storage destination,
- current/max HP,
- subtraction,
- sign/range behavior,
- defeat/zero judgment,
- relevant healing/max-HP path,
- minimum points needed for Unit2B.

That scope is now satisfied for one coherent reviewed path.

**Unit 2A is complete.**

The unresolved "full defeat processing" is downstream of the zero judgment and is not required to keep Unit2A open.

## Unit 2B observation targets

The source artifact proposes boundary-value execution using the already identified locations and routines.

Representative cases include:

- 40000 - 1
- 40000 - 40000
- 40000 - 40001
- max40000 with 39999 + 2 healing cap
- explicit boundary values 32767 / 32768 / 40000 where needed

The runtime test should observe:

- initial current/max HP retention,
- subtraction result,
- floor-to-zero behavior,
- healing cap,
- zero-branch state update,
- only as much downstream defeat processing as needed to exclude a hidden boundary failure.

These cases are proposals only and have not been executed.

## Historical next-step text

The old Work response proposed moving into Unit2B boundary-value execution.

That is historical workflow text, not a current user request, and does not automatically start the runtime test.


## Later natural-battle zero-path confirmation

A later natural Aisha battle defeat confirms that the reviewed zero-HP path is reached from ordinary battle damage:

`C6DA -> C6F3 -> 9902 -> C6F4 -> CF8A -> D030`

Observed status transition:

`00 -> 20`

The game then exits battle, returns to the grassland, performs the rescue sequence, changes party state, and starts a forced rematch.

This confirms downstream use of the zero branch in one original player-defeat case.

It does **not** prove enemy HP40000, enemy defeat/victory handling, or global fixed-battle return semantics.

See `research/confirmed/SFC_AISHA_DEFEAT_RESCUE_2026-09-12.md`.
