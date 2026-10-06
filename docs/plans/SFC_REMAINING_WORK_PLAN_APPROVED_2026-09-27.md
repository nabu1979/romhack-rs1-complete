# SFC remaining work plan — approved 2026-09-27

Source artifact:

`SFC_remaining_work_plan.md`

Source SHA-256:

`a64f10f63942512456adbf31bc0265416d934b206157812962a2061db53c74a8`

Status:

**User-approved research/execution plan.**

This is not approval to start final implementation.


## Current consolidated status — updated through 2026-10-06

The chronological migration/review of the original Work sequence is complete.

Authoritative current progress:
- Unit 0: PASS.
- Unit 1: PASS.
- Unit 2A: PASS.
- Unit 2B: PASS.
- Unit 2C: PASS for the approved expressibility/F5-bounded-audit exit condition. Scoped ROM-side F5 creation, WSC stat/action data, defense/resistance and dedicated-selector integration are demonstrated. Final RAM/data placement is a later integration concern.
- Unit 3: PASS. Bounded loss, victory cleanup, and field-origin Sheraha battle return are demonstrated.
- Unit 4: PASS. WSC-derived Sheraha name, image and palette are converted and displayed with a bounded original-enemy control.
- Unit 5: **PASS for the approved research/conversion exit condition (2026-09-28).** The user listened to the delivered original-driver four-voice preview and accepted its sound without further adjustment. The decoded WSC composition, SFC sequence representation, measured 3,564-byte capacity, two loop returns and unchanged original driver/sample bytes satisfy Unit 5's bounded exit. Full 65816 bulk transfer, in-game song selection, event integration, and regression remain separate unverified work; this is not production implementation approval. Current checkpoint: `checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md`.
- Unit 6: **PASS / completed 2026-10-02.** Existing confirmed evidence was integrated into the minimal overlay contract without new emulator execution. Required official-addition paths now have bounded provenance, resolver ABI, one-level overlay/original call and ordinary-return, direct-jump, native/abort lifetime and permitted-difference rules. The reviewed WSC graph does not require arbitrary nesting or another multi-level unwind fixture. NMI evidence at the actual five-store helper windows plus countdown-expiry coverage and the selected real battle IRQ ownership result provide no demonstrated need for a shared token, interrupt mask or extra return hook. Unobserved IRQ callers and failed-load return to a live overlay caller remain conditional on future required-path reachability rather than Unit 6 blockers. Final RAM/flag placement, persistent official event state, production hook layout and full integration remain later units. Confirmed contract: `research/confirmed/SFC_UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md`; checkpoint: `checkpoints/UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md`.
- Unit 7: **PASS / completed 2026-10-03.** Persistent official progress is fixed to original event flag B8 (WRAM $10F9 high nibble) with ordered values 0=PRE_SHERYL, 1=SHERYL_DONE, 2=MAGIC_RETURN_READY, 3=MAGIC_DONE. The adjacent B9 low nibble was preserved. Transient execution state is fixed to 7F:FF00..FF11; the legacy FF20..FF41 parent-backup PoC allocation is not retained. Runtime validation covered B8=0..3 × original/PoC native SAVE->live mutation->LOAD (8 cases), valid checksum/terminator, B9 preservation, PoC transient invalidation, original initialization 00:818A clearing a controlled $10F9=AD to00, and bounded consumer classification for Sheryl/Magic return/Magic completion with reserved values failing closed. Public replay tools and machine-readable evidence are in the repo. Full official event integration/menu-level save-flow/end-to-end regression remain Unit 9. Confirmed result: `research/confirmed/SFC_UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md`; checkpoint: `checkpoints/UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md`.
- Unit 8: **PASS / completed 2026-10-03.** A bounded 2 MiB capacity/reproducibility specimen was built twice independently from the identified SFC Rev.1 ROM, the reviewed 9/23 integration PoC expansion payload, accepted Song30 SPC/sequence, and confirmed later Unit 6 helper representations. The specimen reserves 33,500 expansion bytes and leaves 1,015,076 bytes free (96.8052%). Within the original first 1 MiB, only ROM-size byte `007FD7` and checksum/complement `007FDC..007FDF` change; unauthorized original-byte changes are zero. Output SHA-256 is reproducible as `c494e5baac7ffe414de6b8a7bfc6db02c74de67bcda0c7063d6a82a84f75a311`. Historical expansion envelopes are intentionally conservative supersets and are not promoted as final hook layout. 2 MiB remains the target; Unit 9 must fit within the remaining measured margin or explicitly reopen capacity. Confirmed result: `research/confirmed/SFC_UNIT8_CAPACITY_BUILD_2026-10-03.md`; checkpoint: `checkpoints/UNIT8_CAPACITY_BUILD_2026-10-03.md`.
- Unit 9: **研究・統合結果を評価用に提出可能、次は本人判断待ち（2026-10-06）。無条件完了・診断許容・Unit10承認ではない。** The field dialogue -> battle -> victory -> field redraw -> post-battle dialogue skeleton works. The bounded Sheryl gate/reward component is now PASS: the official seven-stone set `26/E0/E1/E2/E3/E6/E9` is checked across party equipment plus the original 62-record common inventory search geometry, one free original common record is required, B8>=1 classifies completion/revisit, and the bounded reward path inserts `E4,count01`, changes B8 `0->1`, preserves B9, rejects full inventory, and prevents duplicate reward at B8>=1. The native-input two-choice component is also bounded PASS (2026-10-03): ordinary map02 conversation input displays official explanation/choices; upper and down-up choices reach original02:8000 before initialization, lower decline closes both windows and returns to field without inventory/B8 mutation or stale-result postbattle text, and90-frame idle preserves waiting. Six paired delegation controls match CPU/live stack and other WRAM; five used-stack bytes differ with recorded NMI return addresses/helper push-pop. This uses the historical private skeleton, not final Unit7/production architecture. Confirmed choice result: `research/confirmed/SFC_UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.md`; choice checkpoint: `checkpoints/UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.md`. Initial gate placement is now bounded PASS (executed UTC2026-10-02): only B8=0 + seven stones + one free original common record enters the native choice; denied/completed states use original SFC dialogue. Seventeen condition/input cases and three original-dialogue entry controls passed, preserving inventory/equipment/B8/B9 and caller DP scratch. Incremental allocation270 bytes; original-region differences from the choice predecessor are only four checksum bytes. At the gate-only stage official full-bag cancellation/revisit was not connected, and classifier02 was not unconditional permission for revisit text. Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md`; gate checkpoint: `checkpoints/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md`. Victory-only reward connection is now bounded PASS (2026-10-03): recorded native acceptance -> original initialization -> native victory/cleanup -> one E4/count01 and B8 0->1 with B9 preserved -> existing postbattle dialogue -> field. Actual defeat goes through original00:818A reset/title without qualification or award; native cancellation and eight isolated authorization/storage controls give no reward. This reward-only step did not test actual LOAD/escape/interruption; the later reset-to-LOAD result follows below. Incremental allocation291 bytes,2 MiB maintained; additional original-region changes only checksum4 bytes. Seeded current50/max40000 victory is not full HP depletion/balance validation. Historical parent-backup RAM remains PoC-only. Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.md`; reward checkpoint: `checkpoints/UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.md`. Official silent full-bag rejection and seven-stone-conditioned revisit are now bounded PASS (2026-10-03). Correction: WSC045A is5-byte3F=1/exit with no text; no sentence is invented. Initial seven stones+B8=0+full original62 common records return silently. B8=1..3+seven stones displays the unchanged official response regardless of capacity; missing stones or reserved B8 use original fallback. Twenty-two native conditions and three original-dialogue entry controls passed, including wait/close and initial accept/cancel, preserving inventory/equipment/B8/B9.400 incremental expansion bytes;2MiB maintained; original-region additional changes only checksum4 bytes. Existing reward/choice logic retained; no new combat-outcome or production-layout claim. Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_REVISIT_2026-10-03.md`; revisit checkpoint: `checkpoints/UNIT9_SHERYL_REVISIT_2026-10-03.md`. Official E4 definition/native-equipment/limited-effect validation is now bounded PASS (2026-10-03): E4 first byte0D->1D enables the original resistance OR; original menu finger equipment transfers8001 resistance to the native battle actor. Existing D3 and bag-only paired controls remain unchanged. Original Dark Web85:06 damage739->0 and nonmatching light-school84:00 damage359->359 were measured with native cost9/1. Fourteen runtime exits0 and both final verify-only checks passed. The2MiB fixture changes only one E4 byte plus two checksum bytes relative to revisit; additional expansion allocation0 and all other code/data identical. These are bounded fixture outcomes, not exhaustive effects or WSC damage-magnitude equality. Confirmed: `research/confirmed/SFC_UNIT9_DIAMOND_E4_2026-10-03.md`; E4 checkpoint: `checkpoints/UNIT9_DIAMOND_E4_2026-10-03.md`. Actual console-reset -> native title/file/Yes LOAD abandonment is now bounded PASS (2026-10-03): choice wait and initialized Sheraha battle sources; B8=0..3/B9=D restored; inventory/equipment/SRAM retained; no old-context award/storage or invalid overlay resumption. Five target/original pairs match LOAD-return CPU/live stack and other WRAM, with18 preview/14 actual-return used-stack bytes explicitly recorded. Four fresh conversations preserve loaded progress: stage0 new choice/cancel and stages1..3 official revisit, without duplicate reward. The reset clears context before LOAD, so LOAD-only clearing and failed-load return to a surviving overlay caller are not established. Twenty runtime exits0 and final verify-only PASS. ROM/allocation changes0; E4 fixture hash unchanged. Confirmed: `research/confirmed/SFC_UNIT9_NATIVE_LOAD_2026-10-03.md`; LOAD checkpoint: `checkpoints/UNIT9_NATIVE_LOAD_2026-10-03.md`. Actual native-menu escape/non-award/lifetime is now bounded PASS (2026-10-03): ordinary ID7D selection -> original state0800 effect -> nonvictorious phase07 cleanup -> field/NPC return. Authorization runs once and returns0; storage0, no E4, B8/B9 and inventory/equipment unchanged; final context/scope/FF41 zero. Fresh initial-choice cancellation also closes normally. Seven runtime exits0 and final verify-only PASS; original menu comparison matches all WRAM, cleanup comparison matches CPU/live stack with13 explicit transient-byte differences and no used-stack differences. Historical parent restoration remains used; no production RAM claim. ROM/allocation changes0. User-adopted SFC specification (2026-10-03): ordinary ID7D escape remains available in the Sheraha battle, then ends as nonvictory with no reward, closed context and field return. The WSC F7 normal-escape suppression is intentionally not connected to SFC; this measured difference is no longer a pending compatibility fix. WSC analysis facts remain unchanged; WSC result/reward parity is not claimed. Confirmed: `research/confirmed/SFC_UNIT9_NATIVE_ESCAPE_2026-10-03.md`; escape checkpoint: `checkpoints/UNIT9_NATIVE_ESCAPE_2026-10-03.md`. The old escape-suppression investigation/connection step is cancelled by the user; do not perform it. Ordinary gameplay-menu SAVE -> console reset -> title/file/Yes LOAD is now bounded PASS (2026-10-03): actual escape-field B8=0 slots1/2/3 and native-reward-field B8=1 slot1, four target/original pairs. Selected-slot checksum/CDCD, B8/B9, inventory/equipment/position and saved SRAM are preserved; no extra award/storage, final field/context closed. Four pairs at44 SAVE/LOAD-return boundaries match CPU/live stack/other WRAM with explicit used-stack-only differences, and saved SRAM images are identical. Two SAVE-cancel/No controls write no SRAM; two post-LOAD fresh conversations do not duplicate rewards. Fourteen native processes exit0, final complete report/payload verify-only and syntax/ZIP checks pass. Title LOAD initially selects the unique valid saved slot; six save-menu previews plus three title previews and one actual LOAD are distinguished. Victory source is the existing nonzero current50/max40000 native fixture, not forced B8/E4/result. ROM/allocation changes0. Confirmed: `research/confirmed/SFC_UNIT9_NATIVE_MENU_SAVE_2026-10-03.md`; SAVE checkpoint: `checkpoints/UNIT9_NATIVE_MENU_SAVE_2026-10-03.md`. Normal map02 counter-A approach and victory return/walking are now bounded PASS (2026-10-03). User-fixed operation: outside counter next to Hawk, face up and press A when moving Sheryl is directly ahead across one intervening tile; battle must return to that outside position. The old43:54 fixture was inside the counter with no walking proof. A one-time actual SAVE position/checksum adjustment plus native reset/title LOAD instantiates42:56; subsequent normal inputs walk42:57->42:56 and enter dialogue/choice/battle without CPU/cursor/choice/position/result/B8/E4 forcing. The predecessor front-A control cannot enter. A249-byte map02/up/A/hero-row56/current same-column active kind48/event00FF NPC lookup helper preserves original nearest-NPC precedence and selects only Sheryl across the counter; no actor relocation/query writes/new RAM. Original delta is4-byte hook plus4-byte checksum;2MiB maintained. At the map02 stage, fixture SHA-25666aa8c57cec8dff7dd8662fa7a09db442d43a5f4aa95df4667ce9683622b76d9. Eighteen processes exit0 and final complete report/payload verify-only PASS: accept/cancel/idle/off-front/direction-only/predecessor controls, missing-stone/Hawk original-event delegation pairs, native current50/max40000 victory/reward/postbattle return at42:56, then normal walking to42:57 and nonduplicating revisit. Shared-counter-helper original controls match CPU/live stack/other WRAM with explicit used-stack15/6-byte differences; pure original LOAD/walking/field PNG is separately compared. Diagnostics remain unresolved: LOAD16 each, original walk2769, target accept2805; other14 cases0. This is functional bounded PASS, not diagnostic-free global regression. Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_COUNTER_A_2026-10-03.md`; map02 checkpoint: `checkpoints/UNIT9_SHERYL_COUNTER_A_2026-10-03.md`. MapAA native approach/counter-A/victory return/walk is now bounded PASS (2026-10-03). One native warp06CD setup builds5E:08, then native walking reaches62:05/down and current Sheryl62:07 across counter62:06. Pure original and map02-only predecessor front-A miss; the existing helper adds only mapAA/down/hero row05/queryrow06/active same-x kind48/eventFF at row07, retaining map02/up/row56. Helper249->311 bytes,62 incremental bytes,new RAM0,2MiB retained,additional original-region changes checksum4 only. At the mapAA stage, fixture SHA-256893aedc65da13209fe42df3b2289333d32dc5034245fa043b1e6a16f6b5c1608. Twenty-one native exits0 and complete report/payload verify-only PASS: original/target warp and walking PNG equality, accept388/decline347/idle/off-front/direction-only/predecessor/pure-original A controls, two original-dialogue CPU/live-stack/other-WRAM equality pairs with used-stack15/6-byte differences, and map02 regression. Native current50/max40000 victory1294 returns62:05 with one E4/count1/B8=1/B9=D/context0, normal up input walks62:04, and revisit158 returns62:05 without duplicate/rebattle. Diagnostics remain unresolved in pure-original warp3800/A2440; other19 runs0. Not global regression/production architecture/full-world proof. Confirmed: `research/confirmed/SFC_UNIT9_SHERYL_MAPAA_2026-10-03.md`; mapAA-stage checkpoint: `checkpoints/UNIT9_SHERYL_MAPAA_2026-10-03.md`. Magic Island acceptance/decline and explicitly requested return-event connection are now bounded PASS (2026-10-04): 26 cases cover eight-stone removal, refusal preservation, equipment, gates, idle, nine-stone return, native0072 exit and post-arrival B8=3. The count0 free-slot failure of native giving was corrected using the verified62-record insertion helper. Original fonts remain unchanged; user-directed hiragana replaces unavailable 救/帰. At that predecessor stage, native boat-contact entry, complete actor choreography and B8=2/3 SAVE/LOAD remained unverified. Predecessor checkpoint: `checkpoints/UNIT9_MAGIC_CONNECTION_2026-10-04.md`; confirmed: `research/confirmed/SFC_UNIT9_MAGIC_CONNECTION_2026-10-04.md`. That position/operation clarification and native-entry step have since reached the bounded result below. User-directed early consultation when placement/operation causes stagnation is recorded in WORKFLOW. Other remaining work is other interruption/protection, normal approach/party/map breadth, Magic Island/Emerald integration, Song30 in-game routing, other save interruption/protection, production RAM/hook conversion and final regression. Confirmed component: `research/confirmed/SFC_UNIT9_SHERYL_GATE_REWARD_RUNTIME_2026-10-03.md`.
- Unit 9 native boat follow-up (2026-10-04): user-confirmed cliff/torch avoidance and native landing/reboarding established the input route. A 201-byte scoped helper at01:98CB now queues native0072 only for matched vehicle3/mapF4/B8=2 with nine free common records and inactive context. Native21 cases, six isolated guard pairs and the prior26-case regression passed; seven ordinary fallback pairs and six guard pairs match CPU/live stack/other WRAM apart from six used-stack bytes. New2MiB fixture `2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`, newRAM0, original delta hook5+checksum4 bytes. Historical artificial boat-state lineage, explicit initial boundary setup, remaining diagnostics, missing complete accepted-field journey/choreography and production limits are preserved. Boat-step checkpoint: `checkpoints/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md`. The planned B8=2/3 actual menu SAVE/reset/title LOAD step has since reached the bounded result below; prior magic_save1 saves=0 remains historical non-success.
- Unit 9 Magic persistence follow-up (2026-10-04): B8=2/3 × target/original slot1 native SAVE→console reset→title LOAD passed. Twenty-two paired return boundaries match CPU/live stack/other WRAM/SRAM except12–18 explicitly recorded used-stack bytes. Slot checksum/CDCD, complete62-record inventory+reserved bytes, equipment, B8/B9, AD/BF, map/position and vehicle persistence are retained. Four cancel/No controls have SAVE0/SRAMwrites0; both stages reopen/close menu after LOAD. Twenty-two recorded processes exit0 and complete report/payload verify-only passes; ROM/allocation change0,2cc40a…fixture retained. accepted_field's pending original02D0 request required ordinary dialogue normalization; its four persistent side effects match original controls. Prepared stage2 and artificial-boat-lineage stage3 are separate sources, not a continuous story. Diagnostic residuals and no-extra-Magic-award claim limited to inventory/progress equality are explicit. Current checkpoint: `checkpoints/UNIT9_MAGIC_MENU_SAVE_2026-10-04.md`. The initially proposed long accepted-field→boat walking exploration was stopped after the user's route-length feedback. Normal map-to-map continuity remains unverified; the follow-up below reconciles only added-component contracts.
- Unit 9 Magic endpoint reconciliation (2026-10-04): one prepared nearby-mage endpoint with AA0, B8=1/eight stones and an explicitly transplanted authentic parked record passed native approach/acceptance. AA becomes2, the eight stones are removed, B8 becomes2/B9 remainsD, parked recordE5061D30 is retained, and execution/request state closes after60 idle frames. One new runtime exit0/diagnostics0, ROM change0; no repeated return/SAVE or new warp runs. Seventeen listed component fields match the existing empty-bag native return input, but AA/map/position and the complete states differ. Natural map-to-map propagation, full story/choreography and saving/returning this new endpoint remain unproved. Confirmed: `research/confirmed/SFC_UNIT9_MAGIC_ENDPOINT_CONTRACT_2026-10-04.md`. This method change does not relax Unit9-wide exit conditions or confer overall PASS. Next bounded work is original65816 transfer/in-game selection of the already accepted four-voice Song30 payload; preserve original driver/existing songs and do not treat a PoC placement as Unit10 production approval.
- Unit 9 Song0x30 transfer follow-up (2026-10-04): data-only registration of previously null SFC slot0x30 transfers the exact accepted four-voice payload through unchanged original65816 loader/SPC driver. New2MiB fixture `8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77`;3 original registration bytes+checksum4,3566 expansion bytes, hooks/newRAM/BRR duplication0. Four principal native processes/17requests exit0/diagnostics0, cold/warm/same-song transitions, all9 bootstrap blocks, packets and logical BRR/loop/tuning/ADSR/ABI pass. Existing00/15/23/0D controls match72 full artifacts with zero masking. Builder72 and runtime10 negative controls, normal/optimized verify-only pass. Explicit WRAM request seam is not natural Sheraha routing; no new listening or full two-loop/pitch/KON/KOFF playback claim. Current checkpoint: `checkpoints/UNIT9_SONG30_TRANSFER_2026-10-04.md`. Next bounded work is fixed-payload native playback observations, then natural battle/lifecycle selection. All prior Magic continuity/choreography/interruption/production/global-regression gaps remain; no Unit9-wide PASS or final-placement approval.
- Unit 9 Song0x30 playback follow-up: 固定payloadのnative再生もbounded PASS（2026-10-04）。8,000frames/exit0/診断0、4声の5,107segments・812controls・2,278 DSP KON・1,997 ties・368 rest releasesが一致し、各声の原版F1 loop returnを2回確認。21 semantic negativesとnormal/optimized verify-only PASS。ROM変更0、9bootstrap blocks/sequence/sample不変。準備済みfield＋明示request seamであり、自然なシェラハ戦選曲は次工程。 Cold-title prefix reaches one loop before original next-song initialization at frame5603; its interrupted process is not a completed-run PASS. Prepared-field artificial lineage, initial API diagnostics and no new listening/PCM-equivalence claim are retained in the existing Song30 checkpoint.
- Unit 9 natural Sheraha music follow-up: 自然なシェラハ開始選曲/lifecycleを限定確認（診断例外1件あり）。通常A→承諾で曲30、勝利1D→field10とE4一個、通常ID7D逃走→field10/非報酬、敗北12→init/title18、逃走後再承諾で30再始動。新296-byte wrapper/newRAM0、original追加差分call先bank1byte＋checksum4。2MiB候補SHA-256 `737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248`。 59 completed runs verify57 native services,21 strict guard pairs and66 exact decline/idle artifacts; normal/optimized verification and645 CPU-model cases/18 evidence negatives pass. Seventeen principal cases have diagnostics0; one synthetic scope-mismatch guard has1377 unexplained diagnostics while its predecessor has0. Final lifecycle WRAM residuals are enumerated rather than claimed identical. Prepared-mapAA/native-warp lineage and seeded combat conditions remain explicit. Ordinary song02 is protected by a scoped dispatch control, not a new ordinary-enemy traversal. Confirmed: `research/confirmed/SFC_UNIT9_SHERAHA_MUSIC_ROUTING_2026-10-04.md`. The subsequent bounded diagnostic attribution is recorded below. No musical changes, global regression, production RAM conversion or Unit10 approval.
- Unit 9 single-guard diagnostic follow-up: 単一scope不一致guardの診断追跡は3組/6fresh実行で区切り、全て0件。候補34/前段29個の比較可能な過去境界artifactがbyte一致。過去1377件の全address/orderはoriginal VM読取り3、wrapper6、保存境界/非同期stop後1368へ対応。診断access metadataはLua state復元を跨いでも0のまま、debugger初期化clock依存のenable条件をsource/局所binaryで確認した。ただし過去runの初期clock/enable flagは未観測で原因未確定、wrapper欠陥/修正/診断解消は主張しない。ROM変更0、元1377例外を保持。 300artifact hashes/8negative controls and normal/-O saved validation pass. Further identical repetition is unnecessary. That selected interruption test has since reached the bounded result below.
- Unit 9 Song30 reset/LOAD follow-up: 曲30実戦中のreset→既存slot1のnative title/file/Yes LOADを候補/前段一組で限定PASS。各638frames/exit0、3preview＋actualLOAD1回、曲30/02→boot21→title18→保存field10、map02/42:56・B8/B9=0/D・所持品装備を復元。旧contextはLOAD前に消去し、その後180frames非復活。SAVE/SRAMwrite/報酬/storage/新戦闘0。 No ROM/save modification, existing SRAM130f5942…lineage retained. Normal/-O checks cover378artifact hashes,26paired boundaries,14semantic negatives and14audio-return ABIs. Both runs retain16diagnostics. LOAD-return differences are used-stack only; final WRAM differs in usedstack50bytes and nativecall bank16B5. Scope is one existing slot/B8 stage/party. Reset clears context before LOAD; this does not establish independent LOAD-only clearing, failed-load live-parent return or interrupted SAVE. Next choose one actually reachable remaining entry/interruption/protection gap from existing source/evidence, without treating conditional Unit6 failure branches as unconditional new AC.
- Unit 9 second-member entry follow-up: 2人partyの第2member装備石による通常入口を限定PASS。原版ホーク加入が全128-byte member2 recordと人数1→2を初期化。その後の明示fixtureでE0だけをbagから合法な第2member指slot00CFへ移し、通常シェリルA→classifier1→二択→中止を確認。E0だけ欠く対照はclassifier0→原版会話。 Three main cases exit0/diagnostics0; both fullcharacter records, inventory, B8/B9 andposition retained, battle/storage0, contextclosed. Native original-dialogue pair matchesCPU/live stack/protectedWRAM except15 used-stack bytes. Normal/-O,8semantic negatives and172artifact hashes pass. No ROMchange. Genuine originaljoin is distinguished from explicit E0 equipment setup and retained refusal developmentrun. This closes one two-member stride branch, not full-party/all-map breadth or native equipment recalculation. Confirmed: `research/confirmed/SFC_UNIT9_SECOND_MEMBER_GATE_2026-10-04.md`. Next reconcile only genuinely required unresolved entry/interruption/protection evidence; no repeats of this closedcase or Unit10 advancement.
- Unit 9 Emerald E8 follow-up: Emerald E8の公式定義08→18を補完し、通常head装備→原版再計算8000→native battle actor転送を限定確認。前段737e6f…からE8/file0EE108とchecksum007FDC/007FDEの3bytesだけ変更、2MiB/追加allocation0。新SHA-256 `2f6ae88efc1bdc399c0520022aeb2f69e1e210b47aca4466c0a8fa4bde1f631f`。 Ordinary head menu calculation and native battle-actor transfer pass; no direct equipment/resistance injection. BE and bag-only control WRAM fullymatch. Independent builds,10exits0,180artifact hashes,11negatives and normal/-O saved validation pass. One BE-fixed battle has24152 unresolved diagnostics; other9have0. Initial possession, one-character mapAA historicalwarp lineage and no effect-name/damage equivalence remain explicit. Other equipment/music/helper bytes unchanged. Confirmed: `research/confirmed/SFC_UNIT9_EMERALD_E8_2026-10-04.md`. E0/E2/E3/E5/E6/E7 official0x10 differences are known data facts but adoption of their six changes is unconfirmed; they remain unchanged. Next consolidate required-path evidence/residuals and clarify that adoption decision rather than invent new exhaustive tests. No Unit9-wide PASS or Unit10 permission.
- Unit 9 remaining stone normalization follow-up: 既定のWSC石正常化方針をユーザーが再確認し、残6定義E0/E2/E3/E5/E6/E7へ公式controlbit0x10を補完。bit shiftではなくenablebit追加で低位class/他4bytes不変。全10定義E0..E9が公式WSCと5bytes一致。新2MiB SHA-256 `06ce7fe00e74321ffb7df2ccd0947494e4caf4d11dfd10fc9650ee18eb43e574`、前段2f6ae88e…から6bytes＋checksum2だけ変更、allocation0。 The user's2026-10-04 clarification confirms existing intent rather than introducing a new feature. Representative native classD/C/A menu/OR/battle transfer passes; class8 reuses closed E8 evidence and unchangedVM. ExistingE9 andbag-only fullWRAM controls match; targetbattle differences are intendedmaskbytes only, menuworkingdifferences explicit.18exits0/diagnostics0,324hashes,15negatives,normal/-O pass. E3/E5/E7 individually have exactstatic definitions/class-contract coverage, not new per-item runtime. No acquisition events, weapon26 conflation, damage/status-name or WSC live-effect claim. Prior diagnostic exceptions remain. Confirmed: `research/confirmed/SFC_UNIT9_REMAINING_STONES_2026-10-04.md`. Next source-only clarification is Magic0407/041F actor/position display omitted bycurrent text-focusedsubset; actualminimumSFC visualoutcome andCE mapping are unresolved. Original0072 delegation and normalmapcontinuity are separate facts. No new longwalking, broadenedmatrix, Unit9-widePASS or Unit10permission.
- Unit 9 Magic actor06 final-hide follow-up: Magic追加承諾内のactor06最終退場を限定PASS。石8種消去後・喪失台詞前へ原版と同一の4A0603027F7F＋0174同期を接続。同じ会話の原版01:C43Dが術士座標1133/1134を7F/7Fへ書き、後続喪失/起床/B8=2/通常終了を保持。新2MiB SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`。 Same original6bytehide+0174sync inserted aftererasure beforelosstext; script+9bytes/endoperands2/checksum4,newRAM0. Fourprimary+twoidle runs exit0/diagnostics0,156hash/14negatives/normal/-O pass. Decline fullWRAM equality; actorregion atloss/wake/NPC_RETURN differs onlymagecoordinates/cursor. Later actor12wander difference is traced to originalwriters and retained with no unproved timingcause. Preparedendpoint/parkedrecord lineage remains. Confirmed: `research/confirmed/SFC_UNIT9_MAGIC_MAGE_HIDE_2026-10-04.md`. Next source-local work is CErelative-contact wake-display lifetime/offset translation, not intermediate16byteanimation copy or newparty/return choreography. FullMagic/Unit9 and Unit10 approval remain open/separate.
- Unit 9 actual wake-display observation: 起床本文の実表示を方向0で180frames無入力観測し、exit0/診断0、ROM/試験RAM書込み0。本文10が原版00:BED7で128Eを消去するため、実際は128Aを読む自動00:98BCで描画される。以前の『13/30が現在wakeの方向を迂回する』静的結論は、介在10を見落としたため撤回。 Existing direction0 wake state held180frames;normal/-O verifiesrestore/source/pixels/hashes. Actualanchor136,88/shape32, retaineddirection0, readabletext; no correctspeaker/all-direction/WSCpixel-equivalence claim. WSC07..0C→0D..12 are sixmapNPC replacements, not establishedpartyavatars. User's six-figure wake/ordered-exit concern prioritizes this already-requiredgraph; source/rawbehavior rather than recollection alone defines its implementation. Next mapSFCactors/nativecommands for replacement/wake/speech/exit, with actualtiming tests when mapping is known. No geometrypatch or newUIengine is justified by the withdrawn staticpremise.
- Unit 9 six-NPC scene static contract: 6 map NPCのWSC source契約を確定し、SFCとの差を記録（実装/runtime0）。WSCは6体を順次入替後に起床台詞、6queueを時間差で中央x75へ合流/下方退出させ、全体待ちの後C0=2。SFC0D..12は別の既存NPCなので逐語ID移植不可、24byte追記/WSC00/E待機もSFC16byte上書き/停止/未実装と非互換。 Source-backed06B5 standingasset exists inoriginalSFC andisused16times; F9descriptor2byteadd isonlycandidate pendingnativegfxrefresh proof. In-place07..0C transformation isproposed toprotectexisting0D..12, butnative47fieldwritealone doesn'tprovefullinitialization. WSC36/54service waits arenotmeasuredvideoframes. Nexttwo bounded investigations areassetrefresh/in-place initialization andnative scheduler/wait expressibility; stop beforecommoninterpreter/newRAM changes ifnative-onlyfails, reportminimumscopedrequirements. End-state maprecord/B8condition remainsunimplemented. Staticchecker normal/-O identical, noROM/runtimechange. Confirmed: `research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md`.
- Unit 9 standing-material/wait follow-up: 素材/zero-transient初期化の限定probeがPASS。通常Y→Bで既存06B5をnative再ロードし、原版4A/47で07..0Cを立姿へ変換。0D..12を含む他NPC/全座標/queue/移動状態を保持。stable4f091f…は不変、probeは完成sceneへ未採用。 Nativegfxrefresh andin-place47/4A proveuprightvisual underpinnedzero-transientstate; exactotherNPC/coordinate/queue/motion preservation, NMI savedPC1byte exception explicit,normal/-O/10negativecases. Temporaryprobe isnotstablequest adoption anddoesn'tclosewake/exit/persistence. Staticwaitproof7anchors/17models confirmsinvestigatedSFC4A/playerE/0F can'tsupplyWSCeligible-delay/allactor-completion/motion-before-hide contract; noframeequivalence claim. Exitqueuesmax14bytesfit15payload, butstatetailownershipunproved. Next present scene-local seam/ownership/clock/cleanup/controls BEFOREimplementation; reportapprovalboundaryifnewRAM/FFcontract/commonopcode/globaldriver needed. Confirmedmaterial andwaitcontract documents retainalllimits.
- Unit 9 scene-local A ABI probe: Magic専用stack-local候補Aの第1入口だけで、4 pumpからの正常復帰・live-frame reset・8 guard拒否を限定確認。stable4f091f…は不変。36 native service呼出（32 thunk＋00:8003 4回）、C38D16回、NMI4回を観測し、元CPU/live stackと40-byte局所frameの契約を保持。対象07..0Cのservice、後半入口、IRQ重複、stack下限所有権、非reset unwindは未確認で、Aの全体安全性は未確定。 Reset診断2件と初期M幅bug/全接近timeout FAILを保持。次はIRQ/stack所有・非reset unwindの安全契約判断。A正式scene採用とBへの自動移行を停止し、必要なcommon code/new storage変更は具体的承認事項にする。証拠 `UNIT9_MAGIC_STACK_ABI_2026-10-04.json`、六NPC confirmed追記。後半入口/対象NPC移動/全退出/mapreloadは未確認。
- Unit 9 inactive lifetime follow-up: 追加のsource条件付き短測定で、第1入口のinactive4-pumpについて実H/V IRQ無効・4200全mirror書込0・NMI非重複・既存接触予約不変を確認。これで前段のIRQ/NMI不明をこの条件内だけで閉じる。active6人/standing/movement/後半入口は未確認、stable4f091f…不変。 native stack36＋nonoverlapping NMI18はsource/実window条件付き。次はactive6人のnative初期化/公式route最小動作の設計へ進み、自然scheduler位相/動作handler/standing描画/contact予約を新たに限定する。旧inactive上限やpump数を外挿しない。新RAM/commonhookの必要性はまだ判明せず、必要なら具体契約を判断へ戻す。
- Unit 9 active first-step follow-up: 6人のnative立姿初期化後、公式routeの最初の通常歩行1stepと停止対照を3pumpで比較し、原版writerによる6座標更新・正常ABI復帰・対象外RAM保護を限定確認。補間は残り、可視移動/全退出の完了ではない。 Target-only60byte RAM差、他NPC/pending不変、各3frame/診断0。54byte上限は明示条件付き。次はfirst-leg motion-drain。長いwindowでEF61/F425/他NPCが動く追加source条件を閉じ、旧inactive/3pump上限を外挿しない。stable/A正式scene/全退出/Unit10境界は不変。
- Unit 9 one-leg motion-drain follow-up: 0A一人の公式first leg（71:4A→73:4A）で、native queue終端後も補間が残ることを観測し、補間4bytesが0となったpositive predicate後だけ復帰する限定probeを確認。全6退出・待機clock・scene採用ではない。 35pump pair、target23byte差、原版EF61/DMA672も保持、normal/-O/62hash/親検査一致。次はWSC VBlank-paced scene共通updateとSFC個別eligibilityの時計接続設計。E4/E6の36/54はsource確定だが4actor巡回数/実秒へ単純換算しない。算法・換算率・正式sceneは未採用、commonhook/newRAMが必要なら具体契約を判断へ戻す。
- Unit 9 shared-update follow-up: scene共通updateの接続候補を固定2updateで機能確認。原版の背景4体巡回を維持した後、6人を各1回追加serviceし、2回目の重複でも二重stepなし。候補の自然接近に診断21,341件を保持し、工程全体cleanとはしない。 背景巡回保持とCPU/scratch復元、第二sweep非stack差0、normal/-O/78hash一致。次はofficial00,E4,34だけを38共有updateで検証し、timer0とreleaseを分離。実秒/pixel同値を追加完了ゲートにせずSFC適応差を明示、既存保護/全scene/Unit10境界を保持。
- Unit 9 official E4 prefix: 公式08 prefix00,E4,34を38共有updateで限定確認。1で00、2〜37で36待機、37のR0では動かず、38だけでnative初step79:4B→78:4B。全6退出やE6の証明ではない。 共有clock/frame-local R、37/38境界、10byte差、新4process診断0、68offline cases、normal/-O/親検査一致。旧診断未解決。次はfirst wakeのpublication02→E6→emptyを56update/2sentinelで限定検証。原版native writersを保持し、全scene/Unit10へ外挿しない。
- Unit 9 first-wake follow-up: 最初の0Aだけの順次起床を56updateで限定確認。update1後に原版4A/47で立姿を公開し、E6のR0到達55では終わらず、56の別phase後に復帰。5人は寝たまま、次の人/台詞は未実行。 serial native VM/55→56 boundary、16byte差、canonical4process診断0、normal/-O/親検査一致。旧observer timeout保持。次は6人の公式順と台詞前barrierへ展開する設計。長いwindowのgeometryは新32tile cutの不変条件を確認し、背景を止めない。全route/退出/mapreload/Unit10は別残件。
- Unit 9 all-six wake follow-up: 公式順0A,09,0C,08,0B,07を336update/12callerで限定確認。原版4A/47を使い各E6のR0とemptyを分離、背景巡回とIRQ/NMI/geometry条件を維持。4process exit0/診断0、97byte差全帰属、normal/-O/親検査一致。観測FAIL2件は保持し、同callback二重captureだけ訂正。C354未fetchで、337/041F/text/退出/B8=2未実行。次候補は0A単体の公式42,12,42,14,02 80 80,00の区間drainと非表示。全6並列退出/mapreload/自然story/正式scene/Unit10は残件。
- Unit 9 one-departure follow-up: 0A単体の公式全routeを164update候補/holding対照で限定確認。全区間drain、10歩、literal80:80、OAM非表示/NMI配送、18byte差全帰属、両側exit0/診断0。cross-ROM互換seamを明示し、sameROM finalから0frame caller復帰も閉じた。raw seam各8 before誤読と初回補助closure timeoutは限界/FAILとして保持。normal/-O/親側検査一致。次は公式6人のE4時間差/全route controllerを既存40byte枠で検討。041F/text/全6退出/mapreload/正式scene/Unit10は未完。
- Unit 9 six-departure follow-up: 公式6人の時間差退出を344update候補/holding対照で限定確認。各自ROMのfresh336wake prefix、actor別busy、計60歩、全6hide/OAM/NMI、99byte差の原版source/writer帰属、両側caller復帰まで検査。normal/-O/親検査一致。observer準備FAIL3件保持、stable/newRAM/commonhook/FF契約不変。次は既存13/30で最初10後の台詞配置と2行目維持を限定確認。337/041F/text接続・B8/mapreload・自然story/full scene/Unit10は未完。
- Unit 9 speech-layout follow-up (2026-10-05): 固定6人起床stateでnative30/C7・13/0Cを最初10後へ置き、2行18glyph/一回窓生成を限定確認。本文候補11/対照9framesと4pumpの点滅on補助はclean、全RAM差はwriter/原版時間差へ帰属、normal/-O/親検査一致。337/15 close/退出/B8との一連接続は未確認。公式拒否C0=1とB8畳み込みの新consumerをUnit7契約と比較し、値追加/flag流用/再訪filterの前に判断へ戻す。stable/full scene/Unit10境界不変。
- Unit 9 accepted-scene connection (2026-10-05): 既存人工endpointからfresh一本でwake337機会→台詞/通常A/15→全6退出→既存B8=2→元caller01:C0DAまで限定接続。1695frames clean、14自然非対象gate対照、normal/-O/親検査一致。pending02D0を保ちcaller後処理前で停止、field静止/自然storyではない。冒頭WSC particle、拒否/再訪の新consumerとB8契約判断、他approach/camera/full sceneは残件。state/flag/filter変更は承認前に進めない。
- Unit 9 prepared return continuity (2026-10-06): 承諾前の船所属6byte整合、本人許可の戦闘能力10byte補助、未実行helper除去時の明示ROM切替という来歴を持つ同state経路で、通常トンネル/階段/3勝利/真正船接触→九鳥・86各9回→九石各1→台詞/一歩→原版帰港/B8=3/context閉鎖を確認。保存checkerによる限定終端確認で、元observer3FAILと最後8075診断を保持。drain helperは未実行/不採用。完全自然story・単一ROM全経路・全体cleanとはしない。既存必須ACとの終了評価を次に行い、Unit9全体PASSやUnit10を先取りしない。詳細は現checkpoint/SIX_NPC confirmedとNATIVE_RETURN_ENDPOINT証拠。
- Unit 10: **PLANの実行を承認（2026-10-06）。** `docs/plans/SFC_UNIT10_PLAN_2026-10-06.md` の工程1から開始し、進行/停止条件を満たす場合のみ後続工程へ進む。正式採用・配布は別判断。

Historical progress notes below are retained for auditability. Where older paragraphs call a later-completed unit "current", "not started", "fixture only" or "still unresolved", this section and the status table supersede that temporal label while preserving the older evidence description.


- Unit 9 user-selected presentation policy (2026-10-05): 実WSC動画で剥奪/回収の青い光を確認後、ユーザーが剥奪を台詞・効果音・明滅、回収を台詞・効果音・鳥へ簡略化するよう指定。青いparticle描画は追加しない。原版SFC鳥素材はoffline確認済み、9体のscene限定配置・普通map保護・公式返却時点/後段接続は未実装。既存音/明滅機構と限定sceneで検証し、WSC完全再現とは呼ばない。新common hook/恒久RAM/Unit7拒否状態/Unit10は別境界。詳細はSIX_NPC confirmedと現checkpoint。

- Unit 9 recovery sound decision (2026-10-05): ユーザーが試聴2つ目の既存SE86を回収用に選択（Slack1791175782.349569）。試聴packet01/86/11/F8を変更せずsceneへ接続し、時点/BGM/終了復帰を検証する。剥奪用83は不採用・別候補未確定。音源再設計、Unit7拒否/再訪契約、Unit10の承認には拡張しない。

- Unit 9 confiscation sound decision (2026-10-05): 候補96の原版Dark Web詠唱音試聴（packet01/96/0F/2F）に、ユーザーが「良いね。これで進めて」と回答（Slack1791197190.830809）。剥奪用96を原版音源のまま明滅へ限定接続し、CPU/statusと音parameter/BGM復帰を確認する。回収86は維持。Unit7拒否状態やUnit10の承認には拡張しない。

## Preserved research policy

Maintain:

- SFC Rev.1 as the base,
- current plan-3 / branch-dispatch-segment-overlay direction as a candidate rather than an already-proven final implementation,
- original-game preservation requirements,
- WSC primary-source priority for official additions,
- completed Phase 1 results without redoing them,
- historical PoC results only within their reviewed scope.

Two ordering rules are explicitly approved:

1. image/music expressibility work does **not** wait for provenance analysis to be globally complete,
2. save/RAM impact is checked **before RAM/flag placement is finalized**, while capacity is finalized **after enemy/image/music/code representations have measured SFC sizes**.

Every numbered unit retains its own exit condition. Under WORKFLOW updated2026-10-02, reproducibly self-validated outcomes may be promoted without mandatory Chat/model review; ambiguous acceptance, policy choices and explicit user approval boundaries still return to the user. This does not remove Unit10 approval.

## Remaining work and exit conditions

| Order / artifact | Main risk / decision | Dependency | Exit condition | Approval |
|---|---|---|---|---|
| 0. Common test log / start-state ledger | confusing environment failure with game behavior | existing ROM/core/runner/state | record hashes; restore; controller/input configuration and actual acceptance; logging; savestate create/reload; clean explicit stop; no Lua exception | **PASS / completed 2026-09-27** |
| 1. One normal field conversation + input sequence | proving access to real normal-side parent/child behavior rather than only construction/fixture tables | unit 0 + reusable field state | enter by normal input; correlate resolver table selection, DP, depth, parent/child cursors and parent resume; retain entry/return state+log | **PASS / completed 2026-09-27** |
| 2A. HP storage / processing-path map | whether HP40000 needs any correction at all | original enemy records + battle processing + existing analysis | map HP load destination, current/max HP, subtraction, sign/range tests and defeat judgment; identify minimal dynamic test points; static-only result must not be called safe | **PASS / completed 2026-09-27** |
| 2B. HP boundary runtime test / change-size evaluation | signed/range boundary, damage/healing/defeat behavior | Unit 2A + bounded battle state | compare 32767/32768/40000 only where needed; observe retention, nonlethal/lethal behavior and relevant heal/max-HP path; if failure exists, identify smallest local correction or safe fallback limit | **PASS / completed 2026-09-27** |
| 2C. Enemy format / F5 bounded audit | original variable-length format expressibility and ID collision | sufficient HP representation knowledge + WSC target spec | determine whether required actions/equipment/resistances can be expressed; inspect structural F5 references and remaining special-route risk | **PASS / completed 2026-09-27 review consolidation** |
| 3. Fixed battle + return limited test | win/loss event-return breakage | needed parts of 1 and 2 | identify target victory/loss/event return connection and pass one bounded example; no full battle-engine audit | **PASS / completed: bounded loss, victory cleanup, field-origin return** |
| 4. Shelah image restoration / conversion | graphics format and size limits | WSC asset + SFC drawing analysis | identify official image/layout/palette; determine SFC conversion, size and any limited drawing differences | **PASS / completed: scoped name/image/palette runtime display** |
| 5. Track 30 intermediate representation / conversion | music commands, instruments, transfer capacity | WSC track30 + SFC music analysis | decode needed commands/loop; determine SFC representation and measured capacity without changing existing songs | **PASS / 2026-09-28: native RS1 driver preview measured and validated; user accepted its sound. In-game transfer/selection/integration remain other-unit work.** |
| 6. Minimal overlay connection specification | mixing original/added provenance; call/jump/return correctness | 1, 3 and reviewed resolver/boundary evidence | settle only required paths: provenance, ABI, context lifetime, permitted differences; do not exhaustively decode unknown paths | **PASS / completed 2026-10-02: minimal required-path contract confirmed; final RAM/production placement remains later work** |
| 7. RAM / flags / save impact table | temporary-state collision and official-state persistence | candidate layout from 6 + confirmed Phase1 flags | separate persistent official state from transient metadata; test save/reload, initialization and revisit in required states **before final placement** | **PASS / completed 2026-10-03: B8 persistent progress + `7F:FF00..FF11` transient allocation runtime-validated** |
| 8. Measured capacity / reproducible build | 2 MiB fit and unauthorized original modifications | measured forms from 2,4,5,6,7 | report actual placement, sizes and margin; detect any unapproved original-byte modification; use 2 MiB if sufficient | **PASS / completed 2026-10-03: 33,500-byte conservative reservation, 1,015,076 bytes free, reproducible 2 MiB specimen, unauthorized original-byte changes 0** |
| 9. Integration PoC / protection / regression report | integration failures invisible in isolated tests | required items from 1–8 | run one path from real entry through dialogue/conditions/flags/battle/result/reward/end/original return, save behavior, relevant interruption and original protection | **評価資料提出可能／本人の次工程判断待ち（2026-10-06）。既存ACの限定機能証拠は揃うが、最新8075診断は原因未解決・同入力の原版対照未実行。船setup/戦闘強化/明示ROM切替/上側未実証を保持。AC対応・比較済み範囲・未解決範囲と次の選択は最新checkpointの終了評価節を参照。無条件PASS/Unit10開始ではない。** |
| 10. Start final implementation | unresolved-risk acceptance | integration PoC report | present remaining issues and adoption choices; user explicitly authorizes final implementation | **PLAN実行承認済み。工程1から進行/停止条件に従う。正式採用・配布は別判断。SFC_UNIT10_PLAN_2026-10-06.md参照** |

Units 2–5 are priority risks capable of forcing method changes.

Graphics and music are independent risks of comparable importance and must not be indefinitely deferred merely because overlay provenance still has open questions.

G&S is consulted only when an actual SFC-specific constraint warrants comparison.

## Unit 0 common-test acceptance criteria

A common environment/run is **PASS** only if all of the following are demonstrated in one bounded round trip:

1. Identify actual ROM/core/runner/state files and record their hashes.
2. Restore state from a main-CPU exec callback and record expected PC/DP/screen state.
3. Confirm Port1 `SnesController` configuration.
4. Record both API-side input state/readback and a game-side accepted effect; API success alone is not acceptance.
5. Exercise logging, savestate creation from a legal main-CPU exec callback, reload that saved state, and explicit stop.
6. Confirm runner exit code and absence of Lua exceptions.

If a save request originates from a frame callback, defer actual `createSavestate` execution until the next main-CPU exec callback.

Do not proceed to game-behavior conclusions when the common test fails.

### Unit 0 completion record

Unit 0 is accepted as **PASS** from `SFC_common_probe_field_checkpoint.zip`.

The accepted execution form used:

- one bounded process to restore, exercise input, create a legal savestate and stop,
- a second bounded process to reload and compare the exact CPU + WRAM snapshot,
- a later short diagnostic in the same checkpoint to confirm right/A input at both SNES JOY1 and sampled game-side RAM.

This differs from the earlier wording "all in one bounded round trip", but the user explicitly accepted this checkpoint as satisfying the intended common-test gate. The acceptance requirement is not weakened for future test environments: save/reload, input delivery and clean-stop evidence remain mandatory.

Evidence: `research/confirmed/SFC_PHASE2_COMMON_TEST_GATE_2026-09-11.md`.

Unit 1 is complete. Historical progress notes below are retained for auditability.

## Unit 1 start-state rule

The previously recorded field-state candidate is:

`analysis/work/sfc_call_v14/last.mss`

- size: `130,003 bytes`
- SHA-256: `6f65db1c521d86ee328d0cadd932e447243ea90b3c1bbac3169085c3fd9d2e64`

It must be re-located from prior checkpoint material and then:

- identity checked,
- restored,
- screen/state verified.

Do not assume availability merely because its hash is documented.

If it cannot be reused, reconstruct a field start through bounded recorded input.

If expected input does not produce an expected short transition, investigate input configuration/readback/game acceptance rather than extending waits or adding periodic input.

The prior artificial `0046 -> 002E` call-return fixture is **not** a substitute for natural field reachability.

### Unit 1 progress: static natural-call candidate

A read-only ROM scan has now identified event `0355` as a strong natural-conversation candidate:

- raw `1B 00 6E 1B 00 70 00 71`,
- child calls `006E` then `0070`,
- both child records are ship-guidance text fragments,
- no gameplay or savestate change was made.

However NPC/map placement and natural reachability are still unknown.

Before more gameplay input, identify the NPC/map reference for `0355`. If it is materially expensive to reach, compare candidate `0077 -> 0045`.

This advances Unit 1 evidence but does not satisfy its exit condition.

### Unit 1 progress: event0355 placement narrowed

A targeted placement comparison now directly links event `0355` to one parsed record in map index15.

Strong inference only:

- map index15 corresponds to オービル,
- target initial coordinate is `(60,77)`,
- the target is an Orville guide/ship-information NPC.

Screen-level NPC identity, natural interaction and reachability remain unconfirmed.

This is still progress within Unit 1 and does not satisfy the natural conversation exit condition.

The old Work response asked whether Orville is quickly reachable from early Ismas. That historical question is **not** a current user instruction and does not itself choose the next execution unit.



### Unit 1 progress: natural field child call confirmed

A natural-input field conversation now directly confirms:

`0130 -> 0015`

with:

- normal table `1684=00`,
- DP=`1200`,
- parent depth0,
- child depth1,
- parent cursor/end retained while the child uses its own slot.

This is independent of the earlier artificial `0046 -> 002E` fixture.

The chosen "decline" branch closes the conversation and returns to the field, but it does **not** show the ordinary child-end `A154/A168 -> parent A0A5` resume path.

Therefore Unit 1 is substantially advanced but its exit condition is still not met.

Evidence: `research/confirmed/SFC_NATURAL_FIELD_CHILD_CALL_2026-09-12.md`.

The old Work response proposed examining the "board" branch next. That proposal is historical workflow text and does not itself select the next current task.

### Unit 1 progress: board/decline branch semantics

Static ROM analysis now confirms:

- decline target `01FF` uses `40 4B`,
- its native handler clears `$9B` and jumps to `A0DE`,
- therefore decline explicitly terminates the whole conversation stack,
- insufficient-funds event `01C9` ends through the same termination path.

The successful "board" branch reaches a sequence ending in `1E 0B`. If common processing0B returns normally with depth1, the already-confirmed A0D2/end-check/A154/A168/A0A5 mechanism provides a route back to parent0130.

That parent resume is still conditional/static only and Unit 1 remains incomplete.

Evidence: `research/confirmed/SFC_BOAT_BOARD_BRANCH_STATIC_2026-09-12.md`.

The old Work proposal to execute the boarding branch is historical text only; it does not authorize gameplay/payment/map movement.

### Unit 1 completion record

The successful "board" continuation has now been dynamically observed from the saved natural conversation state.

Confirmed in one complete natural example:

- parent `0130` resolved in normal table,
- child `0015` called at depth1,
- parent cursor/end retained,
- child reaches current=end `1A:8B87`,
- A154/A168 returns depth `1 -> 0`,
- parent context `1A:E8A7..1A:EB00` is reselected,
- A0A5 is reached with X=`0000`,
- script stops before the first resumed parent opcode,
- checker passes and runner exits code0.

This satisfies the approved Unit1 exit condition.

Evidence: `research/confirmed/SFC_NATURAL_FIELD_PARENT_RETURN_2026-09-12.md`.

The next **planned** research unit is now Unit 2A (HP storage / processing-path map), but this review does not start it automatically.

## Unit 2 HP policy delta

Approved source:

`docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md`

Current decision rule:

- keep HP40000 if original SFC handling is already safe,
- keep HP40000 with a small bounded local correction if needed and explainable,
- if support would require broad battle-engine/enemy-format changes, stop pursuing 40000 and use an empirically confirmed safe SFC-original upper limit,
- the safe upper limit is **not yet known**,
- do not assume 32767,
- do not assume a signed-limit defect,
- do not assume any HP patch is required before Unit2A/2B evidence,
- do not rebuild the whole enemy-data format solely for HP,
- HP policy does not authorize changes to other Shelah stats/official behavior.

F5 remains undecided. Existing literal scans do not establish global safety.

G&S 65535 handling remains a technical exploration hint only after a concrete SFC-specific failure is identified.

Display/save paths are investigated only if the actual HP flow reaches them.

Unit2A is therefore a **mapping unit**, not an implementation unit.

### Unit 2A progress: enemy-record load candidate

A bounded raw-ROM pass has identified a strong common-bytecode candidate around `0EA3EE..0EA440`.

Direct observations retained:

- selected enemy entries are 16-byte records,
- candidate base value `8A08`,
- sequence includes `04 1E`, `C1 10 E3 08 8A`, and `1F 05 F3 D8`,
- called block `0ED8F3` is `27 96 27 96 06`.

Candidate interpretation only:

- bank selection,
- index×16,
- base addition,
- word read/cursor advance,
- HP semantics.

Unknown and still required for Unit2A exit:

- destination RAM,
- current vs maximum HP identity,
- post-load transform/clamp,
- damage subtraction,
- sign/range comparison,
- defeat/zero judgment.

The raw first words FE/FF=`FFFF` are not evidence that runtime HP65535 is valid. Likewise 16-bit storage does not prove HP40000 is safe.

Evidence: `research/evidence/SFC_HP_LOAD_CANDIDATES_2026-09-12.md`.

Unit2A remains incomplete.

### Unit 2A progress: first-word RAM copy confirmed

The selected enemy-record first word is now statically confirmed to be copied unchanged into:

- `7F:600E`
- `7F:6010`

The same source word feeds both destinations.

This path does not contain a confirmed 32767 clamp/saturation/sign-bit rejection.

That statement is intentionally local to initialization/copying and does **not** establish HP40000 battle safety.

Current role assignment remains a strong inference:

- `600E` = current HP
- `6010` = maximum HP

Still needed for Unit2A exit:

- semantically close the two RAM roles,
- connect current-HP candidate to damage subtraction,
- connect to defeat/zero judgment,
- identify the relevant max-HP/healing path,
- identify minimal Unit2B observation points.

The earlier `27 96=read` hypothesis is corrected: `27 96` increments pointer1396.

Evidence: `research/confirmed/SFC_HP_COPY_PATH_2026-09-12.md`.

### Unit 2A completion record

The HP arithmetic path has now been connected far enough to satisfy the approved Unit2A exit condition.

Confirmed for one coherent reviewed path:

- `600E + slot*0x100` is current HP,
- `6010 + slot*0x100` is maximum HP,
- current HP subtraction floors at0,
- healing caps at maximum HP,
- the reviewed comparisons are unsigned,
- currentHP==0 enters a battle-slot state-update branch,
- no 32767-specific clamp/sign rejection is present in the reviewed initialization/arithmetic path.

The downstream defeat animation/removal/battle-return sequence is not fully traced, but Unit2A required the **defeat/zero judgment**, not full battle-result completion.

No HP40000 patch is added on static evidence alone.

Evidence: `research/confirmed/SFC_HP_ARITHMETIC_PATH_2026-09-12.md`.

Unit2A is therefore **PASS / complete**.

### Unit 2B completion record

Boundary execution is now complete for the reviewed arithmetic path.

Artificial original-ROM execution covered 26 cases:

- 17 damage cases,
- 9 heal cases,
- boundary families 32767 / 32768 / 40000,
- nonlethal subtraction,
- exact lethal subtraction,
- overkill-to-zero,
- healing below/equal/above max,
- explicit 40000→32768 and 40000→32767 crossings.

All 26 observations matched expected values.

Decision:

- **no HP40000 arithmetic patch for the reviewed path**,
- no evidence requiring fallback to32767,
- do not copy G&S HP correction.

Process-status nuance:

- the 26-case outer suite completed observations but process exit was124 due runner timeout,
- case26 was separately restored and replayed to completion with exit0.

This distinction is retained; timeout is not rewritten as a clean suite exit.

Evidence: `research/confirmed/SFC_HP_BOUNDARY_RUNTIME_2026-09-12.md`.

Unit2B is **PASS / complete**.

Real-battle defeat/removal/result/return remains an integration gap, not a reason to reopen the arithmetic decision.

At that checkpoint, Unit2C was the next planned unit and had not yet started. Later reviewed evidence below advances it to in progress.

## Supporting Unit 3 evidence obtained out of sequence

A natural original Aisha defeat/rescue sequence has been observed and is retained as a **baseline**, not as completion of Unit3.

Confirmed:

- normal-input battle defeat,
- HP1 -> HP0 through the mapped zero branch,
- `C6DA -> C6F3 -> 9902 -> C6F4 -> CF8A -> D030`,
- battle termination and grassland return,
- no-input rescue NPC join,
- Aisha restored to1/50,
- second character initialized at100/100,
- automatic transition into a two-enemy rematch.

This shows that an original loss path may legitimately chain battle end -> field/event rescue -> party mutation -> forced rematch.

It does **not** establish:

- target Shelah fixed-battle loss behavior,
- enemy victory handling,
- generic battle-return semantics,
- rematch command/input normality.

For this original Aisha baseline, repeating deliberate losses is unnecessary unless a new specific defect requires another reproduction.

Evidence: `research/confirmed/SFC_AISHA_DEFEAT_RESCUE_2026-09-12.md`.

The approved plan order remains unchanged. Unit2C has now started.

## Unit 2C progress: variable-length loadout capacity

Confirmed from original SFC code and one natural encounter:

- enemy record size: 16 bytes,
- +0C/+0D loadout pointer into bank1E,
- +0F upper3bits encode 0..7 equipment-like pairs,
- +0F lower5bits encode presence of up to5 spell/school pairs,
- each pair is2 bytes,
- +0E bit7 selects an optional-prefix path,
- natural enemy7D reads its loadout from1E:9D9B through the native09:F0xx path.

Inherited WSC Shelah extraction, not re-read in this unit:

- loadout pairs: 6 non-FF,
- spell-side pairs: 5.

Therefore **item count alone fits the SFC original format**, and there is no reason to globally fixed-length all enemy records merely to fit these counts.

Still unresolved:

- WSC/SFC spell semantics,
- action candidate/probability representation,
- optional-prefix need,
- F5 structural/special-route collision safety.

Important F5 correction:

- F5 has an existing loadout pointer1E:A05A,
- equipment count5,
- existing10-byte body,
- therefore F5 is not globally blank.

Evidence: `research/confirmed/SFC_LOADOUT_CAPACITY_2026-09-12.md`.

### Unit 2C progress: Shelah spell-storage translation

A later bounded WSC/SFC mapping checkpoint confirms the five stored spell pairs and the one required version translation.

WSC pairs:

`A8 B1 / A8 55 / A8 41 / 28 00 / A8 48`

Directly using those bytes with the SFC loader leaves the learned bits correct but places the fourth pair's power on the wrong side.

Translating only:

`28 00 -> A8 00`

makes the original SFC loader produce the same observed 20-byte power/learned work values as WSC.

This is a **data-format translation result**, not an AI equivalence result.

The learned mask yields 12 candidate spell IDs/names, but actual SFC candidate generation, selection probability/conditions, Drain representation and F5 collision safety remain unresolved.

Evidence: `research/confirmed/SHERAHA_SPELL_STORAGE_MAPPING_2026-09-14.md`.

### Unit 2C progress: WSC normal action-selection model

The WSC target behavior for normal-state Sheraha has now been reconstructed.

Confirmed:

- choose a school from current mana using `R(9)` plus forward search,
- qi may be selected despite no learned spells and then falls back to Drain,
- magic-attempt threshold uses enemy-specific AI plus rank-dependent common bonus,
- learned spells are scanned bit7->bit0 within the selected school,
- insufficient-mana spells are skipped without consuming the adoption RNG,
- spell adoption threshold uses intelligence plus a rank-dependent table,
- if no spell is selected, action falls back to Drain,
- mana consumption persists into later turns,
- the tracked normal main path does not directly switch behavior on own HP or elapsed turn count,
- target selection is a downstream stage.

Validation:

- 4096 incoming PRNG states at fixed rank0/intelligence80/initial mana: model vs original CPU action+RNG state, 0 mismatches,
- 27 representative/state-variant cases: 0 mismatches,
- water mana40->39 observed and retained for the next AI call.

The 4096 result is a conditional state enumeration, **not measured battle frequency**.

This closes the WSC target-AI side, not SFC implementation equivalence.

Still required for Unit2C:

- determine whether SFC battle AI can reproduce the same school/mask/mana/PRNG decision structure with bounded changes,
- resolve Drain representation on SFC,
- complete F5 structural/special-route collision audit,
- decide final SFC data placement.

Evidence: `research/confirmed/WSC_SHERAHA_ACTION_SELECTION_2026-09-14.md`.

### Unit 2C progress: SFC/WSC action-selection comparison

The SFC original AI path has now been compared directly against the reconstructed WSC Sheraha model.

The storage side remains usable, but **unmodified SFC AI is not equivalent to WSC Sheraha**.

Material differences confirmed:

- school-start random result range: WSC 0..8 vs SFC 0..9,
- original F5 magic gate: WSC128 vs SFC0,
- per-spell threshold:
  - WSC `min(255,2I+64+8r)`,
  - SFC `min(255,2I+128+4r)`,
- acceptance boundary:
  - WSC `R(255)<p`,
  - SFC `R(255)<=p`,
- bound255 random range:
  - WSC 0..254,
  - SFC 0..255,
- PRNG y cycle:
  - WSC 0..15,
  - SFC 0..14,
- after insufficient/rejected spell:
  - WSC continues from the retained learned mask,
  - SFC can continue scanning bits of the candidate spell-definition first byte.

The SFC pointer behavior was observed directly and can yield non-learned IDs in local tests.

Validation:

- 31 local cases,
- 26 controlled RNG-return cases,
- 5 original RNG-return cases,
- selected action, pre-target RNG state, every RNG draw, threshold and pointer fallback all match the ROM-derived comparison model,
- mismatches: 0.

This means changing only F5's enemy-specific value is insufficient.

A narrow Sheraha-specific selector is now a technically justified **proposal**, because changing common AI/PRNG globally would broaden risk. It is not yet an approved production architecture.

Still unresolved:

- SFC correction-index source/value in the target battle,
- target selection/effect equivalence,
- F5 structural/special-route collision safety,
- exact selector hook and return contract,
- final data placement.

Evidence: `research/confirmed/SFC_WSC_SHERAHA_ACTION_COMPARISON_2026-09-15.md`.

### Unit 2C progress: F5 bounded reference audit and reconnect points

A structural audit now distinguishes "not present in known formation tables" from "globally unused."

Confirmed:

- normal selector records: 368,
- fixed selector records: 128,
- enemy placement cells: 1024,
- F5 placement cells: 0,
- selector values remain inside placement/occupancy group range00..3F,
- original F5 retains a real loadout at `1E:A05A`,
- documented status-record loadout-span audit finds F5 as the only owner of its 10-byte loadout span.

Not confirmed:

- global F5 unused status.

Reason:

- direct enemy-ID entry `02:B8C0` bypasses the reviewed formation tables,
- one caller derives the ID from RAM1125,
- full producer graph for RAM1125 is not closed,
- 29 event-area raw F5 bytes remain unclassified.

Therefore the evidence supports preserving original F5 data and resolving to Sheraha-specific data only under explicit added-battle provenance.

The same checkpoint identifies local reconnect points for a dedicated selector:

- logical normal-action entry candidate: `1D:8451`,
- spell result -> `1D:853A`,
- Drain/basic equipment result -> `1D:8633`,
- common target-selection entry -> `1D:864C`.

Three local resume cases overwrite poisoned metadata and reach864C with the expected original definition metadata.

This is not a production hook proof.

Remaining Unit2C work is now focused on:

- added-battle origin/context representation,
- context lifetime/clearing,
- exact hook instruction sequence and return contract,
- interrupt/reentry behavior,
- target/effect equivalence as needed,
- final F5 adoption/data placement.

Evidence: `research/confirmed/SFC_F5_DISPATCH_AUDIT_2026-09-15.md`.

### Unit 2C progress: battle native-call bridge PoC

The original battle VM's opcode03 now provides a concrete local bridge mechanism.

PoC result:

- replace only VM `1D:8451..8458` with a native call,
- call added code in bank20,
- for non-target conditions, execute the overwritten original VM instruction in added VM space and explicitly restore VM bank/cursor to `1D:8459`,
- for selected spell/Drain, reconnect through the already confirmed `853A` / `8633` metadata paths.

Validation:

- original cases: 6,
- PoC cases: 8,
- non-target fallback comparisons: 6/6,
- selected reconnect cases: 2/2,
- selected action, target metadata, RNG state, RAM1300..13FF, reviewed VM stack, SP and data bank match in fallback cases.

Full WRAM is not identical.

Each fallback case leaves 18 changed bytes in VM/native-call temporaries, used CPU-stack contents and prior-VM-cursor tracking.

These differences are retained as an explicit compatibility risk rather than called harmless.

The startup observation also shows that active added-battle context cannot be scoped only to the `02:8000` startup JSL; that call returns before action AI begins.

The source proposes separating:

- one-shot pending added-battle request,
- active added-battle context,

with clearing at cleanup/reset/load and defensive stale-context clearing at the next battle start.

That lifecycle remains a proposal and is not yet implemented.

Evidence: `research/confirmed/SFC_BATTLE_HOOK_CONNECTION_POC_2026-09-15.md`.

### Unit 2C progress: context RAM candidate and explicit clear hooks

A later scoped checkpoint tests `7F:FF00..FF0F` as a **candidate** 16-byte transient context region.

Confirmed:

- no access to `7F:F000..FFFF` in the reviewed 251-frame field/contact/battle-start window,
- positive-control range `7F:6000..601F` recorded45 accesses,
- normal save does not persist the candidate,
- normal load leaves the candidate unchanged,
- original reset initialization clears the candidate,
- original battle cleanup leaves the candidate unchanged.

Therefore transient context stored there would need explicit load/battle-end clearing.

A non-release PoC adds two clear hooks:

- load entry `00:8797`,
- battle cleanup entry `02:C001`.

Five original and five patched local routine executions confirm:

- successful load clear,
- checksum-rejected load clear,
- battle cleanup clear,
- original reset clear remains sufficient,
- save behavior remains unchanged,
- reviewed return A/P/SP/DP/DB values match original,
- adjacent sentinel bytes survive the added clear hooks.

Generated SRAM images are byte-identical:

- 8192 bytes,
- SHA-256 `4b7fdb672c3c803927e4ba62b6d1d270481640939d616098a8d767cc7f77a5f4`.

Important boundary:

- `7F:FF00..FF0F` is still not proven globally unused,
- formal per-field offsets are not assigned,
- added-event request creation is not connected,
- request-to-active promotion at battle start is not connected.

Evidence: `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md`.

### Unit 2C progress: added-event request -> active battle context handoff

The previously missing local lifecycle segment has now been exercised.

Synthetic test event:

- event ID0800,
- bank22 event bytes `0E 09`,
- existing battle selector09.

The PoC:

1. initializes context only on exact added-event resolver ownership,
2. arms a one-shot pending request only when event slot/bank/cursor/end/command all match,
3. always delegates to original field native handling,
4. revalidates the pending request immediately before original battle startup,
5. consumes the request once,
6. promotes only a fully matching request to active added-battle context,
7. retains active context after `02:8000` returns to VM80E2,
8. clears state on the tested cleanup/load/alternate-start paths.

Integrated trace reaches startup return at frame142 with:

`01000009A50109000000000000000000`

so the pending token is consumed and the active mark/definition/actual selector remain.

Validation:

- field-side guard cases: 8,
- start-side guard/reuse cases: 11,
- clear-path cases: 3,
- total: 22/22 PASS,
- original-delegate register-entry checks: 20/20,
- adjacent-boundary checks: 22/22.

The test confirms local fail-closed behavior for the exercised mismatch and consumed-token cases.

Important boundaries:

- entry into event resolver is artificial, not natural Sheryl/Sheraha progression,
- `7F:FF00..FF0F` remains only a candidate RAM range,
- field/context token values are PoC choices, not approved format,
- multiple/nested added events and all exit/abort paths remain unproven,
- dedicated Sheraha AI is not yet integrated.

Evidence: `research/confirmed/SFC_BATTLE_ORIGIN_HANDOFF_2026-09-15.md`.

### Unit 2C progress: active context + enemy-ID action dispatch

The combined PoC now carries the prior origin-context format into the action-selection dispatch boundary.

Dispatch requires exact match on:

- active added-battle mark,
- battle definition,
- expected and actual battle selector,
- no pending request,
- no live field handoff,
- current enemy ID F5.

Exact-match cases enter a fixed test spell branch and reconnect through original spell preparation.

All other tested cases execute the original SFC action selection.

Validation:

- original cases: 12,
- patched cases: 12,
- target test cases: 2,
- fallback cases: 10,
- fallback action/metadata/RNG/SP/VM-stack/data-bank/context all match original,
- fallback `1300..13FF` work RAM matches byte-for-byte for all10 cases.

The combined ROM also still completes the prior synthetic event-origin startup handoff.

Important boundary:

- startup and action-dispatch are not yet one continuous run,
- the post-startup16-byte context is copied into an existing AI-entry fixture for the action comparison,
- the target action is fixed `81:07`, not the reconstructed WSC selector.

Evidence: `research/confirmed/SFC_BATTLE_DISPATCH_BOUNDARY_2026-09-15.md`.

### Unit 2C progress: WSC normal selector running on SFC

The fixed-action branch has now been replaced by the reconstructed WSC normal Sheraha selector implemented in 65816 code.

Selector validation:

- 4138 local cases total,
- 4096 canonical x=0..255 / y=0..15 states,
- 42 additional WSC-condition and stat/rank cases,
- selected action, every RNG bound/result/update, RNG call count and final private RNG state all match the model,
- the canonical4096 states also directly match the prior WSC original-CPU `seed_replay.tsv`,
- 80/80 spell costs match between the WSC and SFC tables.

The selector uses a private candidate state in `7F:FF08..FF0F`.

Current seeding PoC:

- copy SFC RNG1210 to private x,
- copy low4 bits of1211 to private y,
- do not advance the common SFC RNG,
- selector updates only the private stream.

This is **provisional**, not approved battle-wide PRNG policy.

Fallback preservation remains:

- 10 non-target cases match original SFC action/metadata/common RNG/SP/VM stack/data bank/context,
- `1300..13FF` work RAM matches in those10 cases.

Important limits:

- startup -> selector is still not one continuous game-state run,
- actual added enemy data/loadout/formation is not integrated,
- target selection and actual spell/Drain execution are not verified,
- battle-wide WSC RNG-sequence equivalence is not established,
- `7F:FF00..FF0F` is still not a final reserved RAM block.

Evidence: `research/confirmed/SFC_WSC_AI_SELECTOR_2026-09-15.md`.

### Unit 2C progress: selected action -> original effects -> next AI

A 2026-09-16 checkpoint continues three selector-chosen actions through original SFC battle processing.

Artificial input fixture:

- player HP/max10000/10000,
- enemy HP/max20000/40000,
- WSC Sheraha mana/masks,
- valid added-battle context,
- private selector seeds chosen to produce each target action.

Observed results:

- Healing Water `81:00`: enemy HP20000 ->29245, water mana40 ->39, next AI at frame449,
- Drain `64:00`: player HP10000 ->9599, enemy HP20000 ->20401, water mana unchanged, next AI at frame510,
- Water Gun `81:04`: player HP10000 ->9001, enemy HP unchanged, water mana40 ->37, next AI at frame449.

All three:

- are selected by the dedicated selector rather than forced post-selection,
- pass through original SFC target/effect processing,
- preserve added-battle/private selector context,
- reload the updated actor mana into next-AI work RAM,
- retain the learned masks into the next AI entry.

This closes the local connection:

`selector -> original action execution/effect -> updated HP/mana -> next AI input`.

Important limits:

- the battle state is artificially prepared,
- natural event/battle startup is not part of these runs,
- WSC target/effect magnitude equivalence is not established,
- only three actions are executed,
- the second selector choice is not run,
- final RAM/PRNG policy and full battle lifecycle remain open.

Evidence: `research/confirmed/SFC_ACTION_EXECUTION_RETURN_TO_AI_2026-09-16.md`.

### Unit 2C progress: expansion-ROM definition -> actor init -> AI selection

A later 2026-09-16 checkpoint removes the per-run Lua injection of the selector's action inputs.

A scoped 15-byte definition at `22:8100..810E` provides:

- HP40000,
- intelligence-equivalent stat80,
- Drain `64:09`,
- five converted spell pairs.

The reader hooks the original actor-initialization tail at `09:F3B4` and expands those fields into the original SFC actor work layout.

Boundary comparison:

- valid target cases:1,
- non-target fallback cases:7,
- fallback actor work area:256 bytes unchanged,
- all8 return A/X/Y/DP/DB/P/SP and context match the prior ROM,
- original enemy-data region remains unchanged.

A single integrated run now reaches:

`synthetic event0800 -> battle startup -> actor init -> expansion-ROM definition read -> AI input -> Whirlpool81:07`

in270 frames.

All15 definition bytes are observed from ROM and the loader executes once.

Important remaining fixture:

- at frame106 Lua still changes only the actor enemy ID `6D -> F5` in RAM,
- therefore actual added formation/enemy generation is not yet connected.

The definition is intentionally incomplete: armor, other stats, resistances, graphics/name and other WSC enemy fields are still inherited from the fixture.

Evidence: `research/confirmed/SFC_DEFINITION_LOADER_2026-09-16.md`.

Unit2C remains in progress. The selector's action inputs can now originate in ROM, but production enemy creation/formation, full Sheraha definition, natural entry, selected-action execution in this integrated run, broader effect semantics and final RAM/PRNG/lifecycle policy remain open.

The extra Aisha rematch follow-up and a generic normal-loss/title prerequisite are not part of the current required path. Recorded observations remain valid; only those old next-step proposals are withdrawn.

## Unit 5 progress — 2026-09-27 bounded parser / structural core

Evidence: `research/confirmed/SONG30_STRUCTURE_AND_SFC_CORE_2026-09-27.md`.

- Both attached ROMs match the recorded base identities.
- Original WSC parser bytes execute in an isolated 16-bit x86 fixture. Four tracks, 2624 note/rest events and the exercised loop back edge match the model; selected immediate channel/global writes also match.
- This is parser execution, not normal-game timing, Mesen input/savestate validation or audio synthesis.
- All tracks have 1053 source ticks of introduction and 4212 source ticks per loop.
- Original SFC duration table cannot express a duration of 5 using the same tick unit. A test-only doubled logical tick unit expresses all used durations.
- The structural core containing notes, rests, ties, octaves and gotos measures 3487 bytes including the 16-byte header. Original bootstrap data starts at SPC $3000 after the sequence destination $2000, leaving 609 bytes within this 4096-byte gap for that particular core.
- That margin excludes tempo, instruments, envelopes and modulation. It is not proof of final fit or an approved timing/timbre policy.
- Unit 5 remains incomplete. The structural result remains valid as a predecessor measurement, but its old resume wording about direct waveform/envelope mapping is superseded by the approved conversion policy below.

## Unit 5 progress — 2026-09-27 SFC/WSC comparison and approved up-conversion baseline

Authoritative new inputs:

- `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md`
- `research/confirmed/SONG30_SFC_UPCONVERSION_EVIDENCE_2026-09-27.md`
- `checkpoints/SONG30_SFC_UPCONVERSION_BASELINE_2026-09-27.md`

Confirmed comparison result:

- Battle 1, Battle 2 and Coup de Grace all reduce SFC 8ch / programs `06,20–26` to WSC 4ch / waveform `1,3`.
- the same WSC waveform can represent multiple original SFC programs, so waveform number is not an invertible instrument identity.
- SFC pan/echo and secondary orchestration are reduced/lost in WSC.
- timing is re-quantized rather than copying the SFC tempo command directly: the verified aligned ratios include `115/192` at SFC tempo145 and `113/192` at tempo148.

User-approved conversion rule:

- preserve WSC official musical content,
- do not preserve WSC hardware degradation as the target sound,
- restore the four surviving voices into recurring SFC RS1 battle roles,
- do not add new melody, counter-melody, chord progression or new section.

Accepted baseline mapping:

- WSC ch0 → SFC program `06`, pitch +14,
- WSC ch1 → SFC program `21`, pitch +38,
- WSC ch2/ch3 → SFC program `20`, pitch +2.

A local v4 preview using actual RS1 BRR samples was accepted by the user as evidence for the no-embellishment baseline direction. The preview audio and its file hashes are not normative; the approved conversion policy and four-voice mapping are the baseline.

G&S 6.5 does not supply a reusable Song 30 conversion in the checked original music pointer/waveform/sequence regions; those regions are byte-identical to the base ROM.

Historical pre-manufacture resume point (superseded by the native-driver preview checkpoint below):

1. encode the accepted four-voice mapping in the real SFC RS1 sequence/control format,
2. convert timing into real SFC driver timing,
3. use original-driver instrument/tuning/volume/pan/echo controls,
4. measure final bytes and transfer placement,
5. produce isolated real-driver playback and check existing-song non-regression.

Do not reopen broad shared-track comparison or add inferred missing four-channel orchestration unless a concrete implementation ambiguity requires it. A thicker 8ch reconstruction is a separate optional variant, not the baseline exit condition.

## Approval boundary

This plan authorizes research units only according to the per-unit confirmation rule.

Current interpretation (2026-10-04): Unit 7 has since closed the bounded allocation decision for B8 and `7F:FF00..FF11`, as recorded in `checkpoints/UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md`. The historical exclusion of final RAM layout below must not reopen that completed allocation unit. It still does not authorize a final production implementation or claim that the legacy Unit 9 PoC has been converted to the fixed allocation/contract. New required-path evidence can reopen only the affected decision.

Historical delegation boundary: the restoration-only sandbox request ended after its state-restoration/consistency report. On 2026-10-04 the user explicitly renewed project execution delegation: 「では、エージェントガバナンスのrs1-complateを有効化し、作業を引き継いで進めよ」 (target: `rs1-complete`). Continue within the existing approved Unit 9 scope under the orchestrated path. The required image-based user clarification has now been received: the brown area ahead is a cliff; detour by sea to a side with exposed green ground and land there. The subsequent bounded landing/native-return result is now recorded in `checkpoints/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md`; it does not expand Unit9/Unit10 approval or claim a complete normal-story route. This changes current execution authorization, not the historical audit result, verified technical scope, fixed SFC + official WSC scope, or Unit 10's separate approval boundary.

It does **not** approve:

- final RAM layout,
- final production hook layout,
- integrated production ROM,
- BPS release,
- final implementation start.

Unit 10 requires a separate explicit user approval.


### 2026-10-05：Magic拒否/再訪の限定判断

ユーザーは当該不整合を残す選択も許容し、具体策を裁量委任した（Slack1791207161.529459）。source照合と二つの準備field相互作用では再剥奪・重複返還・新しい進行不能を示す結果がなく、最小変更を優先して**B8=0〜3と既存save互換を維持し、新しい拒否flag/filterは追加しない**。拒否後の再提案可と再訪表示を既知のWSC差として残す。AA|2を拒否結果として流用しない。

確認範囲と限界はSIX_NPC confirmedおよびREVISIT_RISK証拠を参照。fresh-map移動・任意B9/接近座標の承諾・自然story・全体回帰まで保証した判断ではない。特に承諾後段の固定1D/75:4A条件は別の通常入口統合制約として残す。この判断でUnit7の既定値を変更せず、Unit10も開始しない。

## Unit 5 progress — 2026-09-28 first native-driver preview delivered

The explicit Song30 manufacturing request authorized the first listening baseline. This bounded step is complete; it does not expand Unit10 or final-production approval.

- `research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md` records implementation choices, native execution results, sizes, transfer limitations and existing-song non-impact.
- `checkpoints/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md` is the current resume point and reproduction procedure.
- Approved four-voice policy retained. Existing WSC parser, notes/rests, loops and duration partitioning reused.
- Complete sequence/control size3,564 bytes at `$2000..$2DEB`; gap margin532 bytes; two dynamic samples end at `$6599`.
- Saved SPC replayed128 seconds in original RS1 machine code/BRR/DSP emulation and separately loaded by system libgme. Two loop returns, pitches and tie gates checked.
- The predecessor SFC structural probe had inverted rest/tie labels/opcodes. Corrected tool and newly named evidence retain the3,487-byte measurement; the old hash describes an obsolete specimen. WSC parser evidence is unaffected.
- No ROM, original song, shared driver or BRR mutation; no game integration performed.
- Stop here pending human listening. No extra sound adjustments, variants, inferred8ch, event integration or next major Unit in this work.
- Next: record listening feedback and bound the next task. Recommended model for that review: GPT-6 Sol / Medium, subject to user choice.

## Unit 5 listening decision — 2026-09-28

The user listened to the delivered four-voice original-driver Song30 and said: 「曲は完璧、これ以上はない。進めて」. This is explicit acceptance of the **audible result**, and a request for no further music adjustment. The previous checkpoint's “waiting for listening” status is superseded by `checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md`.

Unit 5 reaches its bounded research exit condition: WSC commands/loop decoded; RS1 format emitted and tested on the actual RS1 SPC driver/BRR/DSP path; final isolated sequence/control size3,564 bytes (532 bytes of music-gap headroom), original driver and sample data untouched. This is not a full-game integration PASS. Remaining original 65816 transfer, selection, runtime co-existence and Sheraha event connection are covered by the later approved research/integration boundaries; Unit10 still requires separate explicit approval. Do not change the accepted sound without new user review.

The next bounded work is Unit6's minimal overlay contract/provenance and ABI closure, using existing PoC evidence. At the Unit6 exit, evaluate the approved exit conditions under the current WORKFLOW and promote or continue based on the recorded evidence; a separate Chat/model review is not a mandatory gate.

### 2026-10-05：通常接触の授受とscene条件を一致させる限定修正

固定B9=Dを承諾後段の条件から外し、独立nibble契約へ戻した。追加sceneは現対応位置75:4Aだけを授受前に許可し、他位置の原版会話を保持する。B9=D/0の承諾2例は保存検査PASS、側面の通常6歩/原版委譲/石不変は局所成立だが初期画像欠損・診断で保存FAIL。ENTRY_BOUNDS証拠とSIX_NPC confirmedを参照。全方向対応やstable採用の完了にはせず、入口範囲/側面観測/必要回帰を残す。新拒否flag/filter・save変更・Unit10は今回に含めない。

### 2026-10-05：方位別の通常接触へ局所一般化

位置限定を正式採用せず、原版selected/接触方位/隣接XYを使うguardと既存台詞座標供給へ一時候補を一般化した。正面・左・右の通常入力を同じB9=0条件で限定PASS。上側の公式fallbackは静的に保持するが通常到達未確定で未実行のため、4方向完了とはしない。FOUR_DIRECTIONS証拠とSIX_NPC confirmedを参照。主人公自動移動、新RAM/stack/common hook、save/拒否方針変更、stable採用/Unit10は含めない。

### 2026-10-06：Unit9評価提出と本人判断待ち

既存ACとの対応を `checkpoints/UNIT9_SONG30_TRANSFER_2026-10-04.md` の「Unit9終了評価の提出状態」へ集約した。限定機能達成、原版対照一致済みのsave/共有入口、未対照・原因未解決の最新8075診断を区別する。本人には、Unit9内の限定診断切り分けを続けるか、留保を明示したUnit10計画判断へ進むかを提示する。後者の計画提出を推奨するが、診断許容・正式採用・Unit10実装開始を承認済みにしない。判断前の新runtimeやproduction変更は開始しない。

### 2026-10-06：Unit10 PLAN作成許可と実行境界

ユーザー回答「進めてね」（Slack1791250725.316089）は、留保を明示したUnit10の計画作成への許可。正本は [Unit10 PLAN](SFC_UNIT10_PLAN_2026-10-06.md)。今回の許可で8075診断の無害性、同条件原版比較、強化/船setup/ROM切替/上側未実証が解決したことにはしない。計画作成は完了、計画内の将来工程は未実行。具体的範囲の調査/実装開始、結果の正式採用、配布はそれぞれ必要な明示判断へ戻す。Unit9の限定達成と既存確定仕様は維持する。

### 2026-10-06：後続のUnit10計画実行承認

本人の「わかったので進めて」（Slack1791251456.295419）により、PLAN工程1の限定診断調査から計画の実行を開始する。計画作成のみの旧状態は履歴となる。条件が成立すれば計画内の後続工程を継続できるが、8075診断の原因/原版比較を未確認のまま許容せず、正式採用・配布は別の明示判断に残す。
