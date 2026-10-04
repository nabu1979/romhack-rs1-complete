# Unit9 — remaining six official stone definitions

Executed UTC 2026-10-04, base main `c72f5afa82d657286667ed2205e2fed9dc67f65d`. **Bounded PASS for six definition corrections and representative native equipment calculation/actor transfer. Unit9 continues; Unit10 remains separately authorized.**

The user's 2026-10-04 clarification confirms these six corrections were intended within the existing WSC-normalized Destiny Stone scope. Earlier “adoption pending” paragraphs remain historical descriptions of the prior decision state. This is not a new custom feature or balance specification.

## Actual source difference and build

The identified original SFC, official WSC and current E8 candidate were checked before writing. Each remaining difference adds missing control bit `0x10`; **no bit shift occurs**. The low equipment class and the other four definition bytes stay unchanged. The original equipment VM branches on `first & 0x30`; class10 enables the existing OR of the definition's two-byte word into character `+68/+69`.

| ID / definition | SFC file | first byte | unchanged mask word |
|---|---|---|---|
| E0 Ruby | 0EE0E0 | 0D→1D | 8044 |
| E2 Topaz | 0EE0EA | 0C→1C | 8010 |
| E3 Opal | 0EE0EF | 08→18 | 8020 |
| E5 Black Diamond | 0EE0F9 | 0D→1D | 8002 |
| E6 Moonstone | 0EE0FE | 0A→1A | 9000 |
| E7 Obsidian Sword definition | 0EE103 | 08→18 | FE00 |

All ten E0..E9 five-byte definitions now equal official WSC exactly. E1/E9 were already equal; earlier E4/E8 corrections are preserved. E7 is the separate equipment definition inspected here, not automatically the Magic/Sheryl event weapon26. No acquisition event or weapon-stat change is made; original weapon-definition region `0ED900..0EDEFF` is unchanged.

- Parent SHA-256: `2f6ae88efc1bdc399c0520022aeb2f69e1e210b47aca4466c0a8fa4bde1f631f`
- New SHA-256: `06ce7fe00e74321ffb7df2ccd0947494e4caf4d11dfd10fc9650ee18eb43e574`
- Size: 2,097,152 bytes; additional allocation0; two independent builds byte-identical
- Exact additional changed offsets: the six above, `007FDC:63→03`, `007FDE:9C→FC`
- All other bytes identical, including music, helpers, common code, events and E4/E8. Entire equipment VM `0ED54D..0ED625` remains identical to original SFC.

## Minimal native coverage

Three fresh target class representatives, existing E9 and a bag-only control were paired before/after. Each target/control equipment run uses ordinary menu input, then ordinary A/acceptance for the original battle initialization. No direct equipment, resistance, stats, PC, event cursor, choice or battle-result writes occur.

`00:A837` reads the actual definition, tests bit08 and compares its low3bits with selected armor index1614. Read callbacks, accepted item movement and pixel-inspected native menus establish:

| representative | native slot / record | field word before→after | battle actor |
|---|---|---|---|
| E0 | finger index5 / 004F | 0000→8044 | same calculated word |
| E2 | neck index4 / 004D | 0000→8010 | same calculated word |
| E6 | arms index2 / 0049 | 0000→9000 | same calculated word |
| existing E9 | neck index4 / 004D | 9000→9000 | unchanged |
| all six in bag, not equipped | no equipment movement | 0000→0000 | not requested |

Native definition reads cover all five bytes. Original `1D:D60F` OR, low/high writers `00:E0E4/E0F3` at VM-next `1D:D61E`, and subsequent actor writes `16068/16069` are recorded. Visible defense is0 for Ruby/Topaz and1 for Moonstone/E9, unchanged by this correction. Character128bytes, bag, progressB8/B9=0/D and enemy maximumHP40000 are preserved apart from the intended calculation/native item movement.

Head class08 reuses the closed E8 original-menu/OR/transfer result, its unchanged definition and byte-identical common VM. Its saved evidence was rechecked:180 hashes/11 negatives PASS; no new head runtime is claimed. E3/E5/E7 have exact static five-byte/mask proof and class-contract coverage, rather than new individual runtime cases. No six separate investigations or full-party matrix is introduced.

Preparation writes exactly128 bag bytes `101D..109C`: test item/count1, then26/E0/E1/E2/E3/E6/E9/E5/E7/count1, remaining108 bytesFF. This is explicit initial possession. The existing one-member mapAA approach state retains its historical06CD-warp lineage; there is no new warp or long walk.

## Regression and saved verification

- 18 new processes:10 menu/possession +8 battle, all exit0 and diagnostic count0. Menu660frames; battle653frames.
- Existing E9 menu/battle and bag-only pairs match **all128KiB WRAM** exactly.
- Target battle pairs differ only at intended character/actor mask bytes: Ruby/Topaz `0068/0069/16068/16069`; Moonstone `0069/16069`.
- Target menu pairs add the expected definition cache13C9 difference. Ruby also has exact native work differences `1396:67→68`, `1649:67→68`, `164C:03→04`; they are retained without assigning an unproved cause. Those additional differences are absent at the paired battle boundary.
- 324 artifact hashes,12 semantic negatives+3 builder negatives; complete saved report and normal/`-O` verify-only PASS. Tools contain no private absolute paths and Python checks do not rely on assert.
- The prior E4-tested effect-consumer block `0EC96C..0EC991` is unchanged. This step demonstrates native definition loading, mask calculation and battle transfer; it does not newly test incoming damage, name individual immunities/statuses, or claim WSC live-effect equivalence.

Old diagnostic exceptions remain, including E8's24,152-diagnostic control run. Savestate-restored debugger access metadata, asynchronous stop and functional boundary snapshots remain distinct. No diagnostic sweep or cause-resolution claim is added. Prior music/SAVE/story evidence remains tied to its own hashes; this is not whole-game regression or Unit9 completion.

## Portable reproduction

Keep `fixture.py`, `replay.py`, `probe.lua`, `check.py` together under `tools/unit9_remaining_stones/`. Use the existing hash-pinned runtime and private inputs. `HEAD_EVIDENCE` is the existing published `UNIT9_EMERALD_E8_2026-10-04.json`; no head replay is required.

```sh
python tools/unit9_remaining_stones/fixture.py --parent "$PARENT" --wsc "$WSC" --output "$INDEPENDENT" --manifest "$MANIFEST"
python tools/unit9_remaining_stones/replay.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --work "$WORK"
python tools/unit9_remaining_stones/check.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --independent "$INDEPENDENT" --head-evidence "$HEAD_EVIDENCE" --work "$WORK"
python tools/unit9_remaining_stones/check.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --independent "$INDEPENDENT" --head-evidence "$HEAD_EVIDENCE" --work "$WORK" --verify-only
python -O tools/unit9_remaining_stones/check.py --parent "$PARENT" --original "$ORIGINAL" --wsc "$WSC" --state "$STATE" --core "$CORE" --runner "$RUNNER" --independent "$INDEPENDENT" --head-evidence "$HEAD_EVIDENCE" --work "$WORK" --verify-only
```

Sanitized aggregate: `runs/evidence.json`. ROM/core/runner/state/raw RAM/PNG/logs remain private; no new bundle. Pixel-inspected meaningful screenshots already exist at `e0_fixed/final.png`, `e2_parent/final.png`, `e6_fixed/final.png` within the private run output.

Next: promote this bounded result, then reconcile genuinely required remaining Unit9 paths. Magic actor work is separate; no music changes, escape-policy reopening or Unit10 final architecture/layout/BPS work. Recommended next reconciliation model: GPT-6.1 Sol / Medium, using source/evidence rather than further class or party matrices.
