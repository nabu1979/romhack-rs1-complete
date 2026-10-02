# Unit 7 completion checkpoint — 2026-10-03

Status: **Unit 7 PASS / completed.**

Confirmed runtime result:

- research/confirmed/SFC_UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md
- research/evidence/UNIT7_PERSISTENCE_RUNTIME_2026-10-03.json

Static allocation inputs:

- research/confirmed/SFC_UNIT7_FLAG_ALLOCATION_STATIC_2026-10-03.md
- research/confirmed/SFC_UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.md

## Final Unit 7 allocation

Persistent:

- event flag B8
- WRAM $10F9 high nibble
- values 0=PRE_SHERYL, 1=SHERYL_DONE, 2=MAGIC_RETURN_READY, 3=MAGIC_DONE
- native save-slot byte +0x8F9

Adjacent B9 remains independent in the low nibble and was preserved in runtime cases.

Transient:

- 7F:FF00..FF0F added-battle / selector context
- 7F:FF10..FF11 overlay scope

Do not reserve legacy FF20..FF41 for the final design merely because the 9/23 PoC used it.

## Runtime closure

Completed bounded checks:

- B8=0/1/2/3 × original/PoC SAVE -> live mutation -> LOAD: 8 cases PASS;
- native checksum and CD CD terminator valid;
- B9 nonzero sentinel preserved;
- original control retains transient fixture state;
- PoC load invalidates FF00..FF11 and preserves adjacent FF12;
- original 00:818A changes controlled $10F9=AD to00;
- consumer stages0/1/2/3 classify to masks 00/01/03/05;
- reserved stages4 and15 return fail-closed FF.

The consumer helper is only a bounded storage/branch fixture. Full event wiring remains Unit 9.

## Private inputs used

The current Unit 6 private handoff was verified before use:

- 633/633 manifest entries matched size/hash;
- PoC ROM b2f9c35c...;
- state d49fd939....

The historical resume package was used only to recover the previously recorded Linux execution environment:

- MesenCore.so 15df6e44...;
- runner 2a730528....

No private binary is committed to GitHub.

## Do not restart

Do not reopen Unit 7 to:

- search for three separate persistent flags;
- reserve FF20..FF41 again without new required-path evidence;
- rerun the same B8 SAVE/LOAD matrix merely for repetition;
- move full Sheryl/Magic event integration into the RAM-allocation unit;
- interpret the bounded collision audit as universal proof for every unknown indirect engine path.

A later discovered required-path collision may reopen the specific allocation decision. Generic uncertainty alone is not a Unit 7 blocker.

## Exact next boundary: Unit 8

Continue the approved plan at:

**Unit 8 — measured capacity / reproducible build**

Use the now-fixed Unit 7 storage allocation together with already measured enemy/image/music/code representations.

Unit 8 must:

1. assemble an explicit placement map for added code/data/assets;
2. report measured sizes and remaining margin;
3. verify a reproducible build from documented public tooling plus identified private input ROM where required;
4. detect any modification of original bytes outside approved hook/data changes;
5. use 2 MiB if the measured additions fit; do not enlarge merely for convenience.

Do not perform full official event integration as part of Unit 8. That remains Unit 9.

Unit 10 still requires separate explicit user approval before final implementation.
