# Unit9 — Magic actor06 final hide — 2026-10-04

Magic追加承諾内のactor06最終退場を限定PASS。石8種消去後・喪失台詞前へ原版と同一の4A0603027F7F＋0174同期を接続。同じ会話の原版01:C43Dが術士座標1133/1134を7F/7Fへ書き、後続喪失/起床/B8=2/通常終了を保持。新2MiB SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`。

Base main32d47ca23ea236fc187548d866c0bff2e595dec2; parent ROM06ce7fe00e74321ffb7df2ccd0947494e4caf4d11dfd10fc9650ee18eb43e574. Actor06 is the native F9 NPC selected for event02D0 (15F9=06, event table1488). WSC0407 at0A25C1 has the final hide after stone erasure, before loss/wake text. Original SFC02D0 at0DCFCC and03FA at0E25BB contain the same hide;03FA follows it with1B0174. Original0174 at0D7A58 is4A2002E2000F01. Original handlers and scripts remain byte-identical. Whole03FA is not called, avoiding its unrelated dialogue.

## Build and native contract

The existing198-byte acceptance script in512-byte slot atfile114200 grows to207 bytes. Nine inserted bytes are hide plus original0174 call. Two existing accept-end operand bytes change C2C6→C2CF and C2C4→C2CD; checksum/complement four bytes are refreshed. New RAM0,2MiB retained, independent build identical. All changes are enumerated in the aggregate. Other scripts, music, stone definitions, boat hook and unrelated helpers remain unchanged. This is a bounded PoC, not final placement adoption.

Four primary runs compare accept/decline parent versus candidate. Preparation reuses the known mage_approach state8978ef78… with AA0/B8=1/B9D, eight stones and explicitly transplanted authentic parked recordE5061D30.130 explicit initial writes change9 bytes; no actor/hero coordinate, CPU/event cursor, choice/result or subsequent RAM forcing. This remains a prepared endpoint, not full story/normal F9→F4 traversal.

Candidate timing: eight native removals frame795; original01:C43D writes mage coordinates7F/7F frame802; child0174 returns normally816; loss816; wake855; B8=2 frame885; NPC_RETURN897; then60 idle frames close request/context. Original native child depth0→1→0 preserves the added parent. Command cursor116B01→04 is processing advancement, not an independent visibility flag.0174 also performs its expected native player synchronization buffer changeA300..A302=021000→02E000. Hero75:4A, stone result/B9 and parked record persist.

At loss/wake/NPC_RETURN the paired actor region1100..119D differs only at mage coordinates1133/1134 and cursor116B; actor state143E..147B matches. Decline parent/candidate matches all128KiB WRAM. Actual before/after PNGs were inspected: mage absent at old position, hero and room remain rendered. No later02D0 conversation is used as proof of this acceptance.

## Post-conversation difference and validation

After60 idle frames actor0x12 differs at114C4A→49 and145058→59. Two read-only60-frame resumes from each saved NPC_RETURN reproduce each original final full WRAM exactly. Original writers01:CC22/01:CBE6/01:CC32 move that actor at relative33/49 frames in parent and15/31/46 in candidate. This measures native movement timing; it does not establish an ultimate timer cause. No freezing, corrective actor writes or broad masking is added. All138 final acceptance WRAM differences are listed. Full-WRAM equality is claimed only for decline.

Six completed processes (four principal plus two idle observations), all exit0/diagnostics0.156 artifact hashes,14 negative controls, normal/-O complete saved verification pass. Supplied core/runner hashes are pinned; source-build provenance and general diagnostic causality remain unproved. Stop is asynchronous and savestate restore does not restore debugger-access metadata.

## Reproduction and remaining scope

Keep six files together in `tools/unit9_magic_mage_hide/`. Build independently with `python fixture.py --parent PARENT --original ORIGINAL --wsc WSC --output INDEPENDENT --manifest MANIFEST`. Run `python replay.py --parent PARENT --original ORIGINAL --wsc WSC --state STATE --park PARK_RAM --core CORE --runner RUNNER --work WORK`, then `python idle_replay.py --parent PARENT --core CORE --runner RUNNER --work WORK`. STATE is the pinned mage_approach.mss with matching sibling.ram; PARK_RAM is the existing verified landing RAM containingE5061D30. Run `python check.py` with the same replay inputs plus `--independent INDEPENDENT`; use `--verify-only` and repeat with `python -O`. Input/source/artifact hashes and complete differences are recorded in `research/evidence/UNIT9_MAGIC_MAGE_HIDE_2026-10-04.json`, SHA25638ddc798d6ff52da38a432f9552f3a79db3c4302160fffd3b230a487c33589bc. Raw binaries/states/images remain private.

Only final actor06 hide is closed. WSC initial16-byte actor animation, party07..12 choreography, return-side actors and CE-relative wake-display translation remain unimplemented. SFCactor command buffers use16-byte stride including header; do not copy the WSC16-byte payload blindly. CE is relative contact direction; its source maps toSFC15FA saved at dialogue-local128A, but exact displayoffset translation/lifetime is unverified. Current fixed3024 is not claimed equivalent to direction0 officialconfiguration. No fullMagic/Unit9 PASS, production conversion, Unit10 or BPS approval.
