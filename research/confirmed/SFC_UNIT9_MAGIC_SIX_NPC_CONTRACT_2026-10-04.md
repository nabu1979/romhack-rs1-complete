# Unit9 Magic six-NPC scene: bounded static contract

Initial static-contract status (historical; later bounded implementation/results are recorded below): source contract only. No ROM changes, new actor slots/RAM, emulator runs, save-data changes, or GitHub writes. The current fixture remains `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`. No Magic/Unit9 completion claim.

## Confirmed official behavior

WSC F9 pointer `054672=E4CF`, records at `05CFFA`; SFC F9 pointer `0C01F2=F0F6`, records at `0C7702`.

Both versions have sleeping actors07..0C at right79:4A/4B/4C and left71:4A/4B/4C, settings00/68 and event02A8. WSC adds separate standing actors0D..12 (settings08/0A, event00FF, initial7F:7F). SFC instead uses0D..12 for its existing six other NPCs, beginning58:65. The earlier observed SFC actor12 wander belongs to that existing group; it is not WSC standing actor12.

Official replacement order (`0A25EE..0A264D`):

1. 0A→10 at71:4A
2. 09→0F at79:4C
3. 0C→12 at71:4C
4. 08→0E at79:4B
5. 0B→11 at71:4B
6. 07→0D at79:4A

Each pair queues02 coordinates plusE6, then blocks with0F01. Old0B/0C are relocated79:7F; other old actors7F:7F. After all six swaps,041F is called at0A264E; only afterward does the wake/home text execute at0A2651. This proves semantic ordering; no WSC rendered-frame measurement was performed.

After the text, all six departure queues are built before one common0F01. Delay order is10,0E,12,0F,11,0D, using0..5 copies ofE4. Routes converge onx75 and continue downward:

- 10:71:4A→73:4A→73:4C→75:4C→75:50
- 0E:79:4B→75:4B→75:51
- 12:71:4C→75:4C→75:52
- 0F:79:4C→75:4C→75:52
- 11:71:4B→75:4B→75:51
- 0D:79:4A→77:4A→77:4C→75:4C→75:50

Each then relocates80:80. It is a staggered concurrent procession, not six individually blocking complete departures. C0=2 follows the common wait at0A26C8; update is0A26CA. Actual visual spacing and frame timing remain unobserved. No individual speaker identity is inferred.

## Why a literal port is invalid

- WSC4A (`384797..3847FA`) appends into24-byte per-actor queues; SFC4A (`00:B2BA..B2F9`) overwrites a count and payload in16-byte per-actor blocks. At most15 payload bytes fit without crossing a slot.
- WSC00 consumes one service pass; SFC00 stalls the current actor command (`01:C3E7`).
- WSCEn delays n×9 eligible service passes: dispatch sets timer8, then8 timer decrements. ThusE4=36 andE6=54 eligible passes, not proven video frames. In-flight motion can defer actor service. WSC source: timer382FF6..383085, unit decrement38333D, E handler3833B1..3833BC.
- SFC NPC high-E entry points toRTS at01:C424. It does not implement that delay. Native player-side E timing is a different mechanism and has not been established as an equivalent.
- SFC0F01 operates the original player command loop. Existing child0174 supplies4A20/02/E2/00/0F01; equivalence to WSC's all-actor completion wait must not be presumed.

## Confirmed native asset resolution

WSC group18 descriptors at050480 and SFC group18 at0CFC80 match23 of24 words. Slot0A differs: WSC06B5, SFC0000. The exact descriptor06B5 is already used by16 other original SFC group entries; the first is0CF81A (group00/type0D).

Native loader01:D18E, particularly01:D1A9..D1C2, masks descriptor to7bit index35. Since bit40 is clear, it resolves bank0D:EA00, file06EA00, and copies512bytes via the native MVN. This asset exists in original.sfc (403 nonzero bytes); its hash is recorded in contract.json. Native renderer01:DA41 onward also derives palette/tile values from this descriptor.

This supports adding a reference to existing SFC assets. It does not prove WSC/SFC pixel identity or a newly rendered standing pose. The prepared savestate already contains old graphics RAM/VRAM. Changing only the ROM descriptor will not establish that the new tiles were loaded. The two observed native JSR01:D18E callsites are01:BD29 and01:C170; selecting a safe refresh/re-entry path remains work. Do not patch VRAM or force actors from the test observer.

## Candidate, not selected implementation

Reuse SFC actors07..0C in place, preserving SFC0D..12. Logical WSC→SFC correspondence for awake actors would be0D→07,0E→08,0F→09,10→0A,11→0B,12→0C.

Native47 (`00:AF68..AF7A`) can write a supplied native address. Original events already use it to reset command cursors (for example47/11/6C/00). Potential state fields are settings143E+i, graphic kind145D+i, event147C+2i, command cursor1165+i. Native loader writers01:CFD8..D00E and interpreter01:C38D..C3FF establish these meanings. Merely finding these writable fields is not proof that the proposed conversion preserves transient movement/OAM state or refreshes graphics.

Persistence also differs: WSC sleeping records requireC0 in0..1, whereas SFC F9 originals use unrestricted flag00 range0F. Any in-place scene must avoid sleeping actors reappearing on a genuine map reload after completion. A B8 mapping is a proposal; no record conditions or flags were changed here.

## Next two bounded investigations

1. Native asset refresh and in-place transition. Establish a safe original graphics-load path, then show whether07..0C can become the source-backed standing visual without allocating actors or touching0D..12. Decision evidence: source-backed initialization/writers, actual representative PNG, untouched existing NPCs, and all writes originating from the event/engine rather than the observer. Stop if safe initialization needs broader state rebuild or if actor-state lifecycle is ambiguous; return the exact requirement before implementation. Map-reload/B8 condition work remains explicit, not silently included.
2. Native-only stagger/wait translation. Derive the SFC actor scheduler, playerE timing, and synchronization predicate; determine whether existing commands can preserve six routes, source start order, spacing policy and completion-after-all-exits. Static WSC36-service timing must be kept distinct from actual SFC video frames. Stop if existing mechanisms cannot express the needed predicate/delays; report the smallest content-scoped hook requirements, without adding a common interpreter opcode, new RAM, or flag architecture.

## Verification

`tools/check_contract.py` takes `--sfc`, `--wsc`, `--current`, and `--output` paths, reads hash-pinned binaries, and emits sanitized JSON only. It validates record expansion/mapping, replacement and exit command boundaries, source-native opcode anchors,24 descriptor words, existing descriptor references and the native asset source. Normal andPython-O outputs are identical. This is a static checker, not a runtime test or an emulator of every handler. Human source analysis supplies the service-pass interpretation above.

## Repository publication and current authority

Base main for publication is4d1c52846bc5ea9390fe417e1964e6a00ee35671. Public checker is `tools/unit9_magic_six_npc/check_contract.py`; aggregate is `research/evidence/UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.json` (SHA256145117f708a7a1604e653a32dbf33755cb2b3a5fc7b8cd194dfc9c64caa3ff54). Inputs and complete required bytes are hash-pinned. User's2026-10-04 reminder that WSC-specific events must conform to WSC, and that their own recollection should be checked, is applied: source ordering is established above, rendered timing is not invented from recollection or service counts. The existing SFC escape policy and Unit10 approval boundary remain unchanged.

## Follow-up: investigated native wait facilities are insufficient

No newruntime or implementation was used for this follow-up. `tools/unit9_magic_six_npc/check_wait_contract.py` pins original SFC/WSC/current ROMs, seven exact source anchors and17 player-counter model cases. Normal/-O outputs are byte-identical. Aggregate `research/evidence/UNIT9_MAGIC_WAIT_CONTRACT_2026-10-04.json` SHA256c3993c13a00431d8ab2ae9988cc4ddbdc43d94829d44da44ae24c89c59f89d4d. This is not an emulator, video-frame measurement or blanket impossibility proof of every original facility.

WSC0F01 dispatch384896→383A36→383C06→383A3D selects state04.38390A..38395E calls382F87 and remains blocked while carry/busy. Eligible IDs are i<F064 plus special20. Queuecount/nonzero currentcommand/timerF28C/inflight actor+5B all contribute busy; every queuedcommand including final02 relocation waits for actor+5B=0 at382FF6..382FFC. Completion resets queue markersFF, state05 advances. For these well-formed sixqueues this establishes that the C0=2 after0F01 is after all exits, not an arbitrary player wait.

SFC0F01 path00:A172→01:8005/BEAC→BFF4→82E2 runs player buffer7E:A300. It exits on payload00 or a phase-cycle limit:834C..8359 incrementsDP87 whenever1C=0 and ends atA300count, then drains player readiness. It has no established NPC-completion predicate. PlayerEn8484..849A decrements only at1C=0;8172..817F cycles0..16. Unobstructed E2/count02 takes34−p bodyiterations for startingphasep0..16 plus finaldrain; not measuredframes, andprelude/eligibility can adddelay.0174 can therefore return withE0 still in its buffer, as mage-hide evidence does. It is not an all-NPC completion certificate.

NPCschedulerC384 performs threeJSR C38D plusfallthrough, four successive opportunities;7Ecycles00..1E, eachactor isvisited every7or8scheduler invocations. Eligibility includescursorbit40clear/settings&0C/nonzeroqueue/cursor≤count. HighE stillRTS C424 and00stalls. No source-backed equivalence mapsWSC E4 toSFC playerE4/fourE2/36frames. Native movement zero-count handlers (e.g.C60C..C62A) advancecursor without waiting interpolation;02 atC425..C455 teleports immediately. Residual-motion14BA/B+2i and14F8/9+2i, drained byD8B0..D916/D981..D9D8, must gate finalhide as well as finalcompletion.

The known six WSC exit queues are at most14payloadbytes. Expanding append into one write can fitSFC15payloadbytes; buffer capacity expansion is not established as necessary for these exits. The problem is00/En/motion-gate/completion semantics. An unused queue-tail could be a state candidate only after ownership/lifetime/cursor-unreachability proof; no byte is allocated here, andFF00..11 is not spare.

Minimum scene-local requirements: exactF9/phase/owner/07..0C initialization guard; source delay progression and releaseorder while earlieractorscontinue; expliciteligible-clock mapping; eachhideaftermotiondrain; allownedqueues/motion/hidden-state complete before progression; timeoutneverPASS; originalfallback forunrelatedactors; proven abort/reset/load lifetime. Current examined4A/playerE/0F mechanisms are insufficient by themselves. Next is a source-grounded scene-local seam/state proposal before implementation. NewFFcontract/RAM/commonopcode/globaldriver changes require an explicit boundary decision. The material/init result is separately confirmed and does not solve orchestration or mapreload/B8persistence.

## 2026-10-04：候補Aの限定stack/ABI probe（正式scene未採用）

Magic専用stack-local候補Aの第1入口だけで、4 pumpからの正常復帰・live-frame reset・8 guard拒否を限定確認。stable4f091f…は不変。36 native service呼出（32 thunk＋00:8003 4回）、C38D16回、NMI4回を観測し、元CPU/live stackと40-byte局所frameの契約を保持。対象07..0Cのservice、後半入口、IRQ重複、stack下限所有権、非reset unwindは未確認で、Aの全体安全性は未確定。

### 入力・接続と観測

- stable SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0` を保持。private probe v2は `ea179ddfe44f1f0279f89426530138831c8ac9b31681f18a83612ae13c9d44b9`。共通hook/原版service byte不変、新persistent RAMなし。空き領域への一時probe配置であり、production配置の承認・所有権確定ではない。
- 既存Magic専用bridge21:E100に登録source限定の00FFを追加。第1source22:C2AC/endC2D3/continuationC2AE。継承bridgeはprobe内21:E800へ移し、8 guard不一致はそこへ委譲。第2C2C8もbuilderに存在するが未実行。
- 既存near-mage state `8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4` から、以前と同じ明示的B8/石/船record setup後の通常入力でframe855に新入口到達。自然な全story取得とはしない。実入口はnative mode、P=A0/M8/X16、A=FF00、X=Y=0、DP1200/DB00、SP1F0D、scope5A20/B8=1。
- guard-only入口state `45cdbaff77a484855e50eadf4c17265b13e8865b0052a80226d9737715c062c4`、RAM `d0c6693994857c175fb4c6ad899a9c760c0f57fd022a8dc5ebe8bb6afaf42636` を短縮再開。保存時ROMはv1 `a1945506cbaa1e57a844ef78abc52f98f07536e0b0ec15f18152ed66965905c7`。v2との差はchecksumと未実行scene tailのみ、bridge/event layout一致を検査した互換再開であり、同一ROM stateとは呼ばない。observerのCPU/game RAM書込みなし。
- private thunkはPEA8014/JML01:callee、原版RTS→既存01:8015 RTLで復帰。4 pumpで32 thunk呼出/32 return、各pump先頭00:8003を含め36service。実C38D走査IDは15..1F,01..05で、対象07..0Cのeligibility/movement証拠ではない。
- 4frames/exit0/診断0。元P/A16/X/Y/DP/DB/SPとlive stackを復元しC2AEへ戻る。B8=1のまま。locals1ED9..1F00の38固定bytesを保持、counter2bytesは4→0。idleSP1ED8、観測SP最低/実stack書込下限1EB5。push後SP1EB4の可能性があり、全命令/全call-chain最大や下限領域所有権の証明ではない。NMI4観測、IRQ0はIRQ安全性の証拠ではない。

### 中断・拒否対照と失敗履歴

- 40-byte frame生存中にconsole reset、原版00:812A TXS後SP1F1F。180frames後scope0000/B8B9=00、旧runner復帰0/SAVE0。exit0だが001760/001761の未初期化read診断2件を保持し原因未確定。今回title LOADは未実行。
- scope/phase/depth/bank/source/end/map/B8の各1fieldを宣言済み初期setupだけで変える8 helper-unit negatives。全件exit0/診断0、21:E800入口でCPU/live stack/他WRAM一致。解放済みstack1F07/1F0C/1F0Dの3byte差だけ。自然なゲーム経路の対照ではなく、拒否分岐以降へ進めない。
- 初回v1はprobe counter後M16の復帰漏れをguardが検出しFAIL。修正版の全855frame接近runは90秒timeout/exit124でFAIL、最終ABI reportなし。全命令observer負荷が候補だがtimeout位置/原因は断定しない。上記短縮4frame結果だけを成功として扱い、失敗を消さない。

### 再現・停止境界

証拠 `research/evidence/UNIT9_MAGIC_STACK_ABI_2026-10-04.json`（SHA-256 `70e39d2d17fe31a7a537c673b5e24cf0fb7053e9068f92ddef60b0c41c7196bc`）、source `tools/unit9_magic_stack_abi/`。原版/安定版/一時probeのnative segments byte一致、LoROM file→CPU対応、独立build、保存結果checker normal/-O一致を確認。新規runtimeを増やさず、親側もchecker出力一致を確認。

再実行する場合はpinned private入力を各CLIへ渡す。
1. `run.py --mode guard --build-version v1` で前記入口stateを作る（fixture_v1は失敗履歴と同世代の入口再現用）。通常modeの旧全命令observerはtimeout失敗の記録用で、推奨経路ではない。
2. `isolate.py --state <guard/final.mss> --guard_rom <guard/probe.sfc>` でv2短縮4pumpのみ。state隣の同名.ramも必要。
3. `edges.py --state <guard/final.mss>` でresetと8拒否。全CLIのstable/original/core/runner/workは明示引数、hash固定。check.pyはstable/original/work/outputを受け、保存済み全runを照合する。raw ROM/state/RAM/logはprivate保持。

ここでAの採用を止める。必要な次の判断はstack下限所有権/割込を含む最大深度、およびreset以外の非局所離脱でextra CPU frameを安全に解放できるか。後半入口・対象NPC・stagger/routes/hide・全6完了・map reloadも未証明。石rollback/B8強制完了を実装せず、B（共通NPC hook/new storage）へ自動移行しない。新RAM/既存FF契約/共通code変更が必要なら具体的変更範囲を承認へ戻す。scene/Unit9全体PASS、Unit10開始承認ではない。

## 2026-10-04：inactive入口のIRQ/NMI・予約寿命を限定閉鎖

追加のsource条件付き短測定で、第1入口のinactive4-pumpについて実H/V IRQ無効・4200全mirror書込0・NMI非重複・既存接触予約不変を確認。これで前段のIRQ/NMI不明をこの条件内だけで閉じる。active6人/standing/movement/後半入口は未確認、stable4f091f…不変。

- 追加2本は各4frames/exit0/診断0。新ROM変更なし（既存probe ea179d…）、同じ互換入口stateを使用。実internalRegisters.enableHorizontalIrq/enableVerticalIrqは13境界ともfalse、cpu.irqSource=0、全128 bank mirrorの4200書込み0。7F:8020=00を保持しoptional02:AC04はAC1C→AC5Aへ抜ける。
- EF27はindex2..5/descriptor00で処理を飛ばす。C38Dは15..1Eのcursor40、正規化後00..05のcursorC0でbit40早期return。以前の「1F」は正規化前の走査cursorで実actorは00。全てC0とはしない。対象07..0C、collision21:D000、contact writer、event consumerには到達しない。
- pending9bytesは入口/途中/復帰同一・writer0：18F0=02D0、18F6/F7=00、180A=0000、15F9=06、15FD=12、11AD=00。これは一般にpending不変という契約ではない。active F-family contactは9531→9569..95CCで単一slotを上書きできる。consumerはpump外80FE→8121→8144/8149、BEF2による18F6消去もあるため、全sceneで「後回しされるだけ」と断定しない。
- 実stable94CC→21:D000を含め、指定pumpに同期的nonreset CPU-frame放棄経路は確認されない。F9ではD10Dが保存値を復元しD111→94ED RTS。ただし今回inactive経路からは未到達。今後VM/playerqueue/fieldmain/menu/map/battle/title dispatcherをlocals生存中に追加すると再分析が必要。通常cancelも同じepilogue経由が必要で、native cleanupへ直接jumpしない。

### stack合成とNMI測定の分離

source読解によるnative最大36bytesは00:8003→02:8044→C2B3→CB90：
JSL3＋88F3保存10＋bank02前保存4＋JSL3＋JSR2＋C2B3保存4＋JSR2＋CB90内部8。
idle1ED8→1EB4、CB9F PHAが1EB5へ書いてSP1EB4となる。観測値から逆算した上限ではない。
815D5、EF27 inactive7、C38D早期return5、現在sleeping描画17以下、player描画9以下。成立前提は上記inactive条件に加え1600/1620/16BD/19A0/1686=00、既存座標/settings/kind/zero-motion。通常データ書込みはDP/scratch・actor・OAM1A00..1BFF/属性1C00..1C1E・bank7F等、候補1E00..1FFFと非重複。CB90のstack-relative書込みは自frame内。これは当該呼出し集合の条件付き非重複で、1E00以降を全ゲーム専用stack予約領域と認定するものではない。

単一NMIはhardware4＋software10＋JSR二段4=18bytes。IRQ無効からNMI非重複は導けないため別に測定：
- 8488入口4回→84AB RTI→実postRTI00:893Eが全件対応、nesting depth1、RTI前後pendingNMI=false。
- DMA込みmemoryManager.masterClockの入口→実復帰は7440/7448/7440/7440。次entry間隔357356/357364/357386。8488はhardware push後、entry間隔にはdelivery latencyも含むので普遍的cycle上限とはしない。
- 各回DMA channel6/mask40、source00:1A00→OAMDATA、0220=544bytesのみ。HDMA420Cは00→03。未選択channelのlength0000を65536-byte転送とは扱わない。
- この実windowの非重複とsource合成を合わせ、native36＋単一NMI18=54bytes/SP≥1EA2を当該条件内で使える。NMI source-cycle全般保証やactive scene上限には外挿しない。

現集約証拠SHA-256 `22615b3454cc2469a4b434acdc26984f5c9fb9d466194750964136bf798e9f3f`。旧70e39d…は前段時点の履歴。個別証拠 `UNIT9_MAGIC_STACK_IRQ_PENDING_2026-10-04.json` / `UNIT9_MAGIC_STACK_NMI_DMA_2026-10-04.json`。toolsのirq_pending.pyとnmi_dma.pyはstable/original/state/guard_rom/core/runner/work引数、同一pinned入力を使用。個別・集約checker normal/-O一致、親側再検査一致。source36byte合成は上記明示したbranch読解で、機械的な全CFG証明とはしない。

次はinactive入口の反復を止め、既存native立姿初期化と公式routeの最小動作でactive07..0Cを扱う限定設計へ移る。movement/queue、standing描画、自然に走査される他NPC/contact、既存21:D000の到達前提を再合成する。gfxreload/追加scriptでscheduler位相が変わるため、旧187E=15や固定pump数をそのまま継承せず実入口から判断し、cursorを試験側で強制しない。新commonhook/RAMが必要とはまだ判明していない。Aの正式scene採用/全退出/Unit9全体PASS/Unit10承認にはしない。

## 2026-10-04：6人active first-stepの限定pair

6人のnative立姿初期化後、公式routeの最初の通常歩行1stepと停止対照を3pumpで比較し、原版writerによる6座標更新・正常ABI復帰・対象外RAM保護を限定確認。補間は残り、可視移動/全退出の完了ではない。

stable4f091f…は不変。private temporary control ROM `070e2d7945aee4559b2a176309676ef40f075413e389d497663776fb4870c9f9`、candidate `ae5c8d229731bfa4ee76928cb1b67a59dd1afd38d2558ccaf5879f4563d5f65e`。2本とも同じ150-byteのnative4A/47初期化とdescriptor06B5補完、1sentinelだけを使用し、sourceC342/resumeC344/endC367を独立生成。旧C2AC/C2D3を流用しない。立姿source/assetは前の素材probeと同じ。共通hook/原版service/newpersistent RAM/既存FF契約の変更なし。

### 入力・native起動

既存near-mage endpointに130writesの明示初期setupを行う既存方式を保持し、通常Y/Bによるgfx再ロード1回と会話入力で各ROMから新入口へ985framesで到達。4A6回・47 30回、6体zero-transientと設定/素材をguardで確認。両ROMは自分自身から生成したentry stateを使う。自然な全story/取得経路とはしない。
control state `31640e3bececf8f86e2edbb275a9924ba7f56bc5783515facc2491dc7c54de5a`。candidate stateはJSON manifest参照。entry CPUは一致、全RAM差は対象6queue payloadの6bytesだけ。
自然な187E=02、181D=02/181C=01を確認して3pumpに固定。schedulerを試験側で書かない。02..0Dを12回serviceし、07..0Cを各1回、最後に既存0D/F4を通常処理する。

candidate queue（awake in-place順）は0A:42、09:34、0C:44、08:34、0B:44、07:32、各count02/後続00。WSC first directional legのnative対応で、E4/E6待機や後続routeは含めない。controlは同count/同script長で全て00/00。各4Aの後、47でcursor00/event00FF/kind0A/settings08（最後）にする。既存0D..12は変換・queue置換しない。

### 観測結果

- canonical pairは各3frames/exit0/診断0、3pump、24 thunk/24 return、12 actor service。先頭00:8003を含むnative service数は27。40-byte局所frameと元CPU/live stackを復元し、C344選択時に停止。wake本文/後半sentinel/B8完了は実行しない。
- 07/08/09は原版STA01:C57Aでx79→78、0A/0B/0CはSTA01:C5ECで71→72。callback CPU.pcはstore後なのでC57D/C5EFで記録される。3n/4n handler各3回を観測。queue32→31/34→33/42→41/44→43はnative handler＋source STA C58D/C5FFとentry/final bytesによる対応で、queue書込callback直接観測とはしない。
- 最終全RAM差60bytes＝座標6＋向き/settings6＋補間6＋queue6＋対象OAM36。全て対象07..0Cのみ、他bytes一致。各target cursor01。candidate補間は右列0F、左列10が残る。controlは座標不変・補間0。B8=1維持。
- 既存0D/F4はCAF7を2回、9661を1回。試行5C:61対player75:4A、DP7C0013/8B004C/high-byte91/93/AB/AD=00を実calleeで観測。pending setter9531/既存21:D000/consumerは0。接触予約・他NPCは実entry→returnも不変。通常3n/4nはcollision9661を直接呼ばないので対象6人の衝突policy検証とはしない。
- 実IRQ H/Vは無効、全128mirror4200書込0。NMIは各3組entry→RTI→実復帰、重複なし、DMA各544bytesのみ。各7440master clocks、次周期control357352/357390、candidate357352/357368。観測minSP/stack書込下限1EB5は全命令最大証明ではない。
- control preliminary1本を保存し、canonical pairはread-only callee値telemetryとCPU mirror address正規化を追加したもの。失敗や追加matrixにすり替えない。
- 両PNGは実画素確認済み・byte一致（SHA `88119d03d223e8170a2548b06e4ef309ec076a7ddffd8b124dcce563a81eb258`）、6体立姿。最後のserviceによる移動は描画反映前であり、この画像を可視歩行/補間完了の証拠にはしない。

### active source boundと限界

29 spans/21 anchorsをcheckerで照合。原版通常移動最大9bytes、立姿方向描画19、既存0D/F4 RNG18／collision＋21:D000 F9 fallback25で、quiet00:8003のsource36以内。単一NMI18を加えた54/SP≥1EA2は明示前提付き。1600/1620/16BD/19A0/1686のquiet fieldsはentry/returnで全0だが各8003境界で専用telemetryしていないため、call中不変を独立に実測したとはせずconditionalのまま残す。正常復帰/局所保存のruntime結果とsource最大深度を分離する。補足source読解：9803→9A0C→9A19は1600/1620!=FFで直帰、9806→8B00は16BD=0ならHDMA register/DP05だけ、quiet88F3/8020=0とreviewed movement/render/RNG/F9helper/NMI write-setは5fieldを書かない。0D試行先!=playerで9531→C1ADも除外されるため、この閉じた3pump集合ではentry0から不変を条件付き帰納として扱える。専用telemetryを実施したことにはしない。一般stack所有権/任意割込/任意gfx/全sceneへ外挿しない。

証拠 `UNIT9_MAGIC_ACTIVE_WALK_2026-10-04.json` SHA `8b45a1ff7e9230c1d6eaa0109f64aefd8d2ec723fede2846aa604393945e98c9`、source bound `UNIT9_MAGIC_ACTIVE_SOURCE_BOUND_2026-10-04.json` SHA `e509ff8b220bcc1042e781f14e4f04ff97359f15977c41b767242ef045485bc9`。source5本は `tools/unit9_magic_active_walk/`。replay.pyのside=control/candidate、mode=guard/activeを使い、各guardのentry.mss＋lineageを対応するactiveへ渡す。stable/original/core/runner/workを明示、private入力hash固定。check.pyのstable/original/work/source/outputで保存結果を照合。normal/-O出力一致と親側再検査一致、独立builder/差分限定確認。raw ROM/state/RAM/imagesはprivate保持。

次の未確認要素は、公式first leg0A:71→73を最後まで実行したときのqueue終了とmotion drainの分離。3pumpを超えるとEF descriptor61→F425や他の0E..12が自然に走るため、今回の条件/上限をそのまま延長しない。descriptorや他NPCを抑止せず追加経路/接触geometryをsourceで限定した後、最小drain predicateを検証する。待機E4/E6のeligibleclock、全route/hide/全6完了/mapreload、A正式scene採用は未完。新RAM/commonhookが必要なら具体契約を承認へ戻し、Unit10別承認を保持する。

## 2026-10-04：native0A first-leg terminalとmotion drain

0A一人の公式first leg（71:4A→73:4A）で、native queue終端後も補間が残ることを観測し、補間4bytesが0となったpositive predicate後だけ復帰する限定probeを確認。全6退出・待機clock・scene採用ではない。

stable4f091f…は不変。temporary candidate `b1effaedfb368766ccd33b880d1cc52644498be1f9693e137b0418f131140bf5`、control `84d02c2976ae191d5c9fdfe00f1bda26128aee589eda50a375dd3580651925dd`。
前の6人first-stepから明示的に狭め、0Aだけnative42,00、他5人は00,00。原版4A/47で初期化し、observerがqueue/CPU/schedulerを書き換えない。各自ROMでY/B gfx reloadとnative会話を経て985frames/自然cursor02へ到達し、その同ROM stateで再開。全story/通常取得経路とはしない。

- 実0A serviceはpump3/10/18/26/34。3/18で原版STA01:C5ECが71→72→73、queue STA01:C5FFが42→41→40。callback PCはstore後C5EF/C603。
- 26でcursor02/count02/current00だが補間byte150D=09、little-endian word150C=0900。00は停止するためcursor>countを要求しない。
- 35で座標73:4A、count02/cursor02/payload40,00、14CE/14CF/150C/150D全0、kind/settings/field/scope/source/end等を満たし、inline predicate後だけ正常復帰。35はsource-supported capであり成功条件ではない。外部timeoutやcounter到達で成功にしない。
- controlは成功candidateと同じ35pump。各280thunk/35 native008003＝315 service、140正規化actor選択、35 NMI/RTI。元CPU/live stack/40-byte局所frame契約を保持、VM continuation実行前に停止。B8=1、wake/hide/後続route未実行。
- 全WRAM差23bytes＝0A状態4＋0A OAM16＋終了済local3。他全byte、使用済call stack、gfx処理、無関係なnative動作は一致。既存actor12は両方で60:49→60:4Aへ通常移動し、凍結/復元しない。
- 9531/既存21:D000到達9回は、actor11の試行62:4Eが8回、actor12の60:4Aが1回。hero75:4Aとは異なり9539→955F CLC/9560 RTSで戻る。push/data writeなし、C1AD予約枝に進まず、既存25byte collision bound内。pending予約writer0。
- EF61はpump7/15/23/31で原版F425を実行。NMI8/16/24/32はchannel4/5各64＋6のOAM544＝672bytes、それ以外544。NMI最大candidate9120/control9128 master clocks、最小次entry周期357342。各35組entry→RTI→実復帰（893B又は893E）、pending/重複なし。実H/V IRQ無効、全128mirror4200書込0。
- quiet fields等を今回は各008003と必要境界で確認。F425 stack16、他guarded枝はquiet native36以内、単一NMI18を加え54/SP≥1EA2は依然その前提内のsource合成。観測minSP/最低stack書込1EB5は全命令最大・全ゲーム所有権の証明ではない。40-byte frameは8-byte header＋6×4 records＋8 canary、delayは0、predicate追加callなし。

実PNGを作業担当と親が確認し、candidateでは左列先頭0Aが中央寄りへ2tile移動、controlは元位置。active restore直後のentry PNGは黒く、実terminal/final画像だけを使う。装飾のための追加frameは実行していない。全6退出画像として扱わない。

証拠 `UNIT9_MAGIC_MOTION_DRAIN_2026-10-04.json` SHA `f8205f106d490564aba7136cb3167207b5a5f4a17de13c86b23a31b6960271fa`。
tools `tools/unit9_magic_motion_drain/` の5本。private原source gate4e6bd167…／addendum1ae48670…を変更せず保持。公開JSONはprivate絶対path3箇所だけをrepo-relativeへ除去したmetadata exportで、gate `1529214b0bbbbb477813b074d59482dfefc25ab26ee6c0286b0b1da5329614f0`、addendum `ba1058742da50743c40e642bf3a4d60d879472a13b14f20ee5739fb16b35a319`。技術spans/条件/trace rowsは不変、publication欄が元private hashを特定する。公開addendumは公開gate hashへリンク。historical runtime identity/evidenceは元raw gate hashのままであり、同一ファイルと誤認しない。

再現はreplay.pyでcandidate/control各guard→active、sourceを--gateへ、control --exposureはcandidateの実成功数。stable/original/core/runner/state/lineageはhash確認付き引数。公開source gate/addendumを使う新replayは新identityとなる。addendumのcandidate trace hashもcheckerの固定照合対象なので、新実行で無条件に同じtrace hashになるとは主張しない。過去62artifactの検証にはhistorical raw gate/addendumを使う。check.pyはstable/original/work/source/prior/output、addendumはsource隣のsource-addendum.json。priorは前のactive source bound。normal/-O一致、62保存artifact hashと親側checker再確認、offline predicate negative20単独field＋実control/実terminal状態を拒否。追加runtime matrixではない。

C3E7 traceのACTUAL_COMMAND列はload前の18CA残値なので実commandとは呼ばない。実nonzero dispatchはC3FC、terminal00はsource branch＋queue/cursor snapshotで確定する。

次はこのdrain predicateをphase境界に使う設計へ進むが、以下の公式clockに合わせる必要がある。単なる長いplayer wait、timerzeroだけの完了、B8強制更新は採用しない。全route/6人hide/mapreload/正式scene/Unit10は未完。

## 2026-10-04：公式WSC delay transitionとscene clock（実装未採用）

WSC Enの残作業はR=9×remaining units＋timer。En fetchと最初のunit消費は同じeligible passでRが1減り、timer08設定後8回はdecrementだけ。1→0となったpassで次commandをfetchしない。E4は36pass/次commandは37、E6は54/次55。先頭00は別の1pass、終端Enのqueue-empty確認も後続pass。SI+5B motion-busyならtimer/unitsとも進まない。anchors：382FF6..2FFC、383056..3085→3403、383088..309F、383273..32F3、383317..333D、3833B1..33BC。既存wait contractと合わせたsource読解であり実WSC runtime測定ではない。

より重要なのは時計の単位。WSC normal field callbackはVBlank-paced game updateで全actorを一度serviceする：
- boot3F1BEE..1BFEがC000:00A7 callbackを設定、main3F3FC0→3C00AE→F000:4070。
- 3F4070..407Aがword0502を保存しHLTで変化待ち。0502はvector26/IRQ6 handler3F1C40の3F1CBCで増え、B6へ40をackする。IRQ6=VBlankは[MAME hardware implementation](https://github.com/mamedev/mame/blob/master/src/mame/bandai/wswan.cpp)でも照合。
- 3C0132→0144→0FBD、mode02→0FE4→3E2C12、3E3408でinterpreter3835BBを一度呼ぶ。state04の38392Cが382F87全actor sweepを一度実行し、busyでreturn。clearはstate05へ進めて0F01をadvanceしreturn。
- 最初に0F01へ入ると同じinterpreter呼出し内でstate04へ進めるため、初回sweepのための余計なupdateは不要。
- F191≥3/F192=0、C000/F0C0のstate gate、actor motion-busy等で実進行はskipされ得る。0502のelapsed deltaは使わずmissed VBlankをcatch-upしない。3F3FF0..3FF6にはscanline8Fに応じた追加waitもある。

証拠 `UNIT9_WSC_MAGIC_SCENE_CLOCK_2026-10-04.json` SHA `15bc8cb2f79f7381125f9ecb3c671fa666bbebd603cf048c3e4409e4ae674694`、WSCidentity/14anchors/18spansを検証。semantic cadenceは手読解、sourcehash一致だけの自動的意味証明とはしない。

従ってSFCの4actor巡回で各actorが選ばれる回数を36/54数える案は、公式のscene-update時計と同一扱いできない。SFCでの共通scene-update機会と各actor eligibilityの対応を明示してから実装する。WSC/SFC display時計、実sceneのoverrun/skip、実秒・rendered-frame spacingは未測定で換算率未採用。新timer16bitは40-byte既存recordに収まる候補だが、algorithm/hook/storage採用や実時間同値を意味しない。これを曖昧な承認で済ませず、SFC原版service・背景NPC保護と整合するscene-local接続を具体化する。

## 2026-10-04：2 shared updatesの機能確認（診断例外あり）

scene共通updateの接続候補を固定2updateで機能確認。原版の背景4体巡回を維持した後、6人を各1回追加serviceし、2回目の重複でも二重stepなし。候補の自然接近に診断21,341件を保持し、工程全体cleanとはしない。

stable4f091f…不変。各自ROM/endpoint setup→native Y/B reload・4A6/47 30回→frame985/cursor02の自stateで再開。temporaryのsource/候補ROM hashはJSONに固定。追加のcommonhook/newpersistent RAM/FF配置変更はない。原版の公開APIではない01:C397をsource根拠付きのselected entryとして呼ぶ。

- 各updateは既存008003/815D/EF27/D836/D2DC/C38D×4を保ち、その後07..0Cを一巡。通常02..05→06..09、追加07..0C×2。各2updates、通常8＋追加12＝actor20、thunk28/return28、先頭008003含むnative call30。
- native C3FFが進める巡回cursorと限定scratch11bytes（187E/1890/1892/1898/189C-D/18AA/18AC/18CA/18CE-F）、CPU10bytesを追加sweep前後で退避/復元。保存21bytesを008003/renderへ跨がせない。自sideの直前/直後CPU・scratchが一致、cursorは06/0Aへ復元。40-byte localsは全不変（6R16=0/phaseMOVE=1）、code上2updateをunrollしただけでtimer loopではない。
- 公式firstleg42/34/44/34/44/32＋00を保つcandidate対、全00のcontrol。1回目は候補6coordinate native stores、非stack差30、対照cursor差6。2回目は補間0Fの原版busy guardが再stepを拒否し、追加sweepの非stack差は両方0。native00終端/phase移行はこの新adapterで未検証。
- 最終全WRAM差117bytes＝対象座標6/向き6/補間6/queue6/OAM84、通常serviceの18CA1（候補native09の33対controlの保持F4）、最終writer特定済みdead stack8。他全一致。各sweep自体のcontext復元とsourceの限定write-setで背景継続を確認し、candidate/controlのscratchを無条件同値とはしない。
- 各2NMI/RTI、IRQ無効/4200全mirror書込0、OAM DMA544。候補7440/7448、対照7440/7440master clocks、実RTI target893B/893Eの相違を保持。pending work/request02D0/B8=1は不変。
- selected追加pathはCPU10+scratch11+native9+singleNMI18=48、quiet最大54/SP≥1EA2が条件付き上限。観測minSP/write1EB5は全命令最大や全ゲームstack予約の根拠ではない。source契約は15anchors/21spansを固定、意味は手読解。
- 4processはexit0。guard_candidateだけ未初期化read21,341件、他3本0。全て別addressに各1回、bank00:687/01:223/7E:17702/7F:2729。原因未確定、抑止/再試験/設定変更なし。active機能結果と診断cleanを分離する。
- 実PNGは同じ6人立姿で、新しい可視歩行の証拠にしない。装飾frameなし。

証拠 `UNIT9_MAGIC_SHARED_UPDATE_2026-10-04.json` SHA `dcf5341830684a1b8c685aca162e6f24d4675b840e5e0c6d0992aa97741b4504`、source `UNIT9_MAGIC_SHARED_SOURCE_CONTRACT_2026-10-04.json` SHA `d9c034ff36ed1de8898d06feee3c7ba4c354ad41a5ed30c59ab84812ed4279fb`。tools5本 `tools/unit9_magic_shared_update/`。replay.pyは各sideのguard→同ROM active、check.pyはstable/original/work/source/output引数。normal/-O一致、78artifact hashes、親側再検査一致。元診断logはprivate保持。固定2updateの結果を任意loop/scene完成へ昇格しない。

設計上はWSCの共通game-update機会をSFC原版frame service1回へ対応させるscene-local候補とし、各actorのbusy条件を保つ。表示Hz/実秒/pixel完全同値を主張しない。次は公式08 prefix00,E4,34だけの38共有update：1で00、2..37で36delay、38だけでrelease/初step。35→38の既存callee source条件は別に確認し、新R/phase codeのstack/owned-write guardは再検証する。timer0の37で成功扱いせず、他5人保持、全6退出・後続route・hide・Unit10は進めない。

## 2026-10-04：公式E4 prefixの共有clock境界

公式08 prefix00,E4,34を38共有updateで限定確認。1で00、2〜37で36待機、37のR0では動かず、38だけでnative初step79:4B→78:4B。全6退出やE6の証明ではない。

temporary candidate `fe789b692aa8c8ffd0081a4ce73c2bc006d5aff9f801f574274660232c256547`、control `b33c1df1893d686157a278a3411d99eb87455322c9ae436596228ccb89ff32f2`。stable4f091f…不変、各ROMのnative4A/47/Y-B/endpoint setup→自ROM stateを使用。新4processはexit0/診断0。前工程の候補接近21,341診断は原因未解決の履歴で、今回0を修復証拠としない。

- Controller746bytes、既存40-byte stack frameのheader counterと08のR/phaseのみを更新。追加push/call/newRAM0。公式R=9units＋timerに沿い、update1でleading00、2でR36を初期化して同じ機会に35へ減算、37で0に到達、次38でrelease。counter38だけで成功にしない。
- CPU STA21:EBC7（callbackEBCB）がowned queue A481へ00→34を1回。count02/cursor01/tail00はresetしない。追加selected native serviceのSTA01:C57A（callbackC57D）が79→78、34→33、補間10を作る。前37までqueue/座標不変を保存ledgerで確認。他5人は00保持。
- 各38pump、通常152/追加228＝actor380、532thunk/return＋008003×38。通常cursorと11scratch/fullCPUの追加sweep前後復元、caller/live stack復帰、pending work/B8B9・他NPCを保護。Rを通常/重複actor訪問ごとに減らさず、private controllerを共有updateごとに一度実行。
- 最終全WRAM差10bytes＝08 gameplay4＋dead call-stack5＋終了済local phase1。最終writerを照合。他全byte/OAM一致。実PNGも一致し、first-stepの可視移動証拠とはしない。36/37/38の保存は追加frameなし。
- 各38NMI/RTI、IRQ無効/4200書込0、重複なし。DMA6=544×38、DMA4/5=64×4ずつ、計21,184bytes。両側durationは7440×28、7448×6、9136×2、9120×2master clocks。native非接触判定/F9 fallback各10回、実接触/dispatcher/予約書込0。
- 38-update source gateは152 ordinary callsでも各0D..12が5visits、EF61が7/15/23/31で旧有限geometry/write class内。新controller code自体は別にstack/store/predicateを検査。conditional selected48/quiet54（SP≥1EA2）と観測1EB5を分離し、全ゲームstack所有権は主張しない。
- emitted controllerを読むoffline semantics68casesでR不変量・busy時R保持・premature release/final predicate拒否を確認。offline busy caseはnative runtime busy/pause再開の証明ではない。今回のfixed38 idle-eligibility前提を任意sceneへ広げない。

証拠 `UNIT9_MAGIC_E4_CLOCK_2026-10-04.json` SHA `360ad7d03f52784d1bb0dbfcd544fb25be7fb506e9287cc7037759bef5d4d1ec`、source `UNIT9_MAGIC_E4_SOURCE_CONTRACT_2026-10-04.json` SHA `9a0f1d010e1266bae147a5247d65a5aa881f8a5985740215f52bff4ad331430c`、native gate `UNIT9_MAGIC_38_UPDATE_SOURCE_GATE_2026-10-04.json` SHA `308bde60ed4a3e51736746d08d0e5d1c921445c2e96119bb5df42da62a4b5707`。
tools6本 `tools/unit9_magic_e4_clock/`、replayはsideごとguard→同ROM active。checker引数stable/original/wsc/work/source/output、normal/-O完全一致と親側再検査一致。source/runtime/hashは機能限定の証拠で、stable採用・実秒/Hz/pixel同値・E6/full leg/後続route/hide/全6終了/Unit9全体を主張しない。

次は最初のwake一人だけ。WSC02公開が1機会、E6が54、空queue認識が1で56。native4A/47の前にpublication用1update sentinel、後にE6＋empty用sentinelを置き、次の人/041F/台詞へ入る前で止める設計。実layout/両return/native順序を新たに検証し、38のgeometryを56へ無条件継承しない。全6 wake/exitは未完、Unit10別承認は不変。

## 2026-10-04：first wake・E6・empty barrier

最初の0Aだけの順次起床を56updateで限定確認。update1後に原版4A/47で立姿を公開し、E6のR0到達55では終わらず、56の別phase後に復帰。5人は寝たまま、次の人/台詞は未実行。

各自ROMのnative endpoint/Y-B経路を使用し、stable4f091f…は不変。source/dataの原版2NPC hide/showをSFC0Aのin-place変換に対応し、原版0D..12を借用しない。
first sentinelC2AC→C2AE、24-byte native fragment、secondC2C6→C2C8。C2C8の未登録00FF marker2bytesを含む挿入30でendC2ED/final-exitC2EB。最終stopはrestored bridge21:E197のJMLA0A5直前で、markerも本文も未fetch。両helperの40-byte frameは独立して閉じ、間の4A1回/47 5回は実際のnative VMで実行した。

WSC sourceは02公開1機会、E6 54機会（2..55）、empty recognition1機会（56）。Rは54で1、55で0だがphase1/busy、56でphase2/復帰。SFC queueは最終count1/cursor1/payload00を保持し、物理的に空にしたのではなくWSCのempty認識に相当する別private phaseで完了を判定する。controlは同形native fragmentでsleeping定義を保持し、同56updateの対照とする。

Canonical4processはexit0/診断0。全WRAM差16bytes＝0A definition/cursor/queue6＋OAM8＋終了済stack/phase2。他5人、背景、pending、B8=1を保持。各56NMI/RTI、OAM544×56＋DMA4/5各64×7、effects/普通serviceも継続。実画像は左列先頭1人だけが立ち、controlとの差169pixelsはその16×16領域のみ。画像を親も確認。全6完成画像とはしない。

初回active observerはcursor write後PCをC3D2と誤判定し、保存途中でtimeout124/最終reportなし。部分結果をFAIL保持し、原版STA後のC3D3へ観測器だけを訂正、同ROMの検証済みfirst-entry stateからcanonical pairを1回実行。ROM変更で失敗を隠していない。追加同条件runなし。既存21,341診断も解決扱いしない。

証拠 `UNIT9_MAGIC_FIRST_WAKE_2026-10-04.json` SHA `5079a5ae296b82c4920aa80c5181793d13d348d8459eb106f2ff84cd39a57702`。tools6本 `tools/unit9_magic_first_wake/`、SOURCE/DESIGN JSONを併記。checkerはstable/original/wsc/work/source/design/outputを明示（--designは公開DESIGN JSONへ）。normal/-O/親側出力一致、738有限offline casesは追加runtime/一般busy安全性の証明ではない。native intermediate VM/frameとhelper側stack条件を分け、source条件付き上限を全ゲーム所有権としない。

次はこの単位を公式順0A,09,0C,08,0B,07へ展開し、最後のwait後も次interpreter機会を確保して台詞直前で止める設計。全6/後続route/退場/mapreload/Unit9全体/Unit10は未完。

### 長いwakeに向けた背景geometryの独立source結果

`UNIT9_MAGIC_BACKGROUND_CUT_2026-10-04.json`（SHA `f87af1ef5f1bb8c2dfc06f8ebef7a1031c2740176d34291a7c2ad78f1e438441`）はgeometryだけを閉じる条件付き根拠。F4は固定wander boxではなくhero方向を選ぶため、短時間の歩数限界を336へ外挿しない。

Native A20EはDB7Eでbottom plane6000+128*y+xを参照。x67/y48..67の32bytes（raw WRAM08467..093E7、CPU7E:8467..93E7、stride80）は、DPE4=0F00と原版table0CD700で全てpropertyE000。上planeに関係なくC000を保ち、cursor80の両modeが9707/973D→9763で接触処理前に拒否する。F4のy範囲とunit-stepを保てば0D..12はx≤66、hero75:4Aから最低15tiles離れ、±9水平描画帯/接触に入れない。

後続runでは32bytes/hero/DPE4/座標high bytes等を実入力で再確認し、書込みがないことを監視する。これはまだ全6 runtimeではなく、effect/IRQ/NMI/stackの別条件を免除しない。切断列や固定heroが変われば、visible renderer D87C/DA41と9531→C1ADを再調査する。背景を凍結する変更は行わない。

## 2026-10-04：全6人の順次起床・336 update限定pair

公式順0A,09,0C,08,0B,07の起床を、共有update1/57/113/169/225/281で原版4A/47により公開。各E6のR0到達55/111/167/223/279/335はまだbusyで、別empty phaseの56/112/168/224/280/336後だけ復帰する。12個の40-byte caller frameはそれぞれ閉じ、native VMをまたいで保持しない。最終PC21:E1B4/sourceC354、未登録marker未fetchで停止。337機会・041F・本文・退出・B8=2は未実行。

Temporary candidate `4ed5b13720751c0eaac777ca016b6f42d0f2767e6d96d76f7a912f9559156ad9`、control `105aad8b26342c737461263ad84d7f8c303380ec62796587a22646f357984358`。stable4f091f…は不変。既存の明示endpoint setupとnative接近/Y-B経路から各自ROMの入口を取得し、別ROMへのstate移植は行わない。eventは377bytes/endC379、6組のpublication/wait登録と原版4A×6/47×30。原版0D..12を借用しない。

Canonical4processすべてexit0/診断0。各336pump、ordinary1344、追加owned2016、thunk帰還4704。各追加sweepのCPU/11scratchと各caller/live stackを復元。背景0D..12は各43visits、heroから観測最小16tiles。既存32tile cut・hero・DPE4・quiet/pending条件を保持し、背景を凍結しない。各NMI/RTI/実帰還336、IRQ0、DMA420回/188,160bytes。全128mirror4200、NMI非重複、source条件付きstackを検査し、全ゲームのstack所有権へ外挿しない。FF01は原版effect61の00→04を許すのでdescriptor16bytes全不変とはしない。

候補488,944/対照479,983 WRAM writeをentryから再生し、各保存境界と照合。最終差97bytes＝definition24＋cursor6＋queue6＋OAM48＋scratch4＋終了済phase6＋dead stack3、説明不能差0。scratch1898/189Cは各側のordinary scratch復元、18FA/18FBは原版renderer01:DA61。全WRAM同一ではない。実PNGで候補の6人立姿、対照の6人睡眠を確認した。

観測FAILを2件保持：最初は固定300秒/途中276updateでexit124。実測に基づく600秒runは336復帰とstage_6保存後、同じexec callback内の二度目createSavestateがAPI例外となりexit124。終端を単回capture blob再利用→result/flush/stopへ整理し、0frame/WRAM write0のsmokeはexit0/診断0・復元RAM一致。未描画PNGは黒のためsmokeの表示同一性は不成立として保持。修正後canonical候補の全write ledgerとstage_6 RAM/MSS/PNGは600秒失敗runとbyte一致。失敗の昇格やROMの変更で隠さず、過去公開observerも変更しない。

証拠 `UNIT9_MAGIC_ALL_WAKES_2026-10-04.json` SHA `ad28e4cb399979edaf321b92e4cb7d4cabed4f273eedaaeeaa23638c250ed01d`。SOURCE/DESIGN/FAILURES JSONを併記、背景条件は既存 `UNIT9_MAGIC_BACKGROUND_CUT_2026-10-04.json` を再利用。tools7本は `tools/unit9_magic_all_wakes/`。checkerはstable/original/wsc/work/source/design/background/outputを明示し、normal/-O/親側出力一致。578 offline negativesはruntime busy/中断の証明ではない。ROM/state/raw RAM/画像/runtimeはprivateに保持する。

再現：replay.pyのguardは既存source endpointから各side固有ROMのnative入口を作り、activeは同sideのguard entryとlineageを要求する。checkerへ --source research/evidence/UNIT9_MAGIC_ALL_WAKES_SOURCE_2026-10-04.json --design research/evidence/UNIT9_MAGIC_ALL_WAKES_DESIGN_2026-10-04.json --background research/evidence/UNIT9_MAGIC_BACKGROUND_CUT_2026-10-04.json を渡す。stable/original/wsc/work/outputはprivate入力・生成先を指定する。capture.luaは今回observerと共用し、同一callbackでsavestateを二度取得しない。

次はsourceで確定した0A単体の公式route42,12,42,14,02 80 80,00の区間drain/最終非表示を最小pairで検証する候補。各区間4motion bytes=0、native cursor、尾部00とemptyを別々に確認し、予測164というcap自体を成功にしない。6人並列退出、337/041F/text接続、stage2 mapreload、連続自然storyは未完。stable採用・Unit9全体PASS・Unit10開始へ昇格しない。

## 2026-10-04：0A単体の公式全route・非表示・caller復帰

WSC10→SFC0Aの公式route（leading00、42,12,42,14,02 80 80,00）を候補/同窓holding対照で限定確認。71:4A→73:4A→73:4C→75:4C→75:50→80:80。native10歩、各区間4motion bytesが0の34/66/98/162だけで次commandを公開し、162で原版02、163でOAMの8座標をF0、164のNMIでOAM DMA配送。尾部00とemptyを分離し、164というcapだけでは成功にしない。対照は71:4A/cursor01のまま。これは単体退出で、6人並列退出・041F/text・B8=2は未接続。

前段all-wake ROM `4ed5b13720751c0eaac777ca016b6f42d0f2767e6d96d76f7a912f9559156ad9` の終了state `bb844447ed3bf5a2351b36bcc4b36ac4b0d52263302367ee6a0b28d8d3220255` を使用する、明示的なcross-ROM互換seam。自ROMで336prefixを再実行したとは称さない。未fetch C354以降と既存12lookupで未到達のE179 miss枝、未使用ROM、checksumに変更を限定。既実行E1B4/12登録/上限00C0/endC379は保持。新gatewayはC363の限定scopeだけ処理し、他missは元delegateへ戻す。

新ROMへの復元時にCPU/hardware602 scalar linesと全128KiB WRAMが一致。そこからnative4A×1/47×1を0frame/259writeで実行し、各ROM自身のC363入口を保存。候補/対照入口RAMも一致。seamのraw before値はlong-WRAM address正規化不足で各8rows誤っていた。rawは保存し、baseline＋先行実writeによるderived値で全RAM再生を検査する。active route ledgerには同誤り0。無根拠なstate移植やprivate RAM強制で開始しない。

Temporary candidate `49a32d1dd24387c55b5e4deea6cc3d50c9381ea7d0662f11ea62d1a4c08aab8f`、control `b736d39bef940eb6ec90de8f9226113cb8b4e42433891f50cd24d11be5ad1c57`。gateway728/scene2073bytes、既存40-byte stack-local構成。new persistent RAM/common hook/FF契約変更0、stable4f091f…不変。

本体pairは164/164update、両側exit0/診断0、候補241,538/対照241,961writeを検査。各164 complete NMI/RTI・IRQ0、既存背景/terrain cut/quiet/pending/CPU/scratch条件を保持。最終差18bytes＝選択actor座標2＋cursor1＋OAM座標8＋終了済call-stack return-address2＋route payload5、全件実writerへ帰属。実画像は候補で0Aだけ不在、対照で6人立姿。pixel一致は追加ACにしない。

本体はhelperのRTL後、gatewayのcaller pull前で停止。保存した同ROM finalから6-byte epilogueだけを0frame/0writeで継続し、両側exit0/診断0でSP1F0D、DP1200、DB00、A=A400、X=Y=0、P=A0を実復元、各RAMは本体finalとbyte一致。最初の候補補助確認はresult保存後にprocess50秒timeout/exit124となったためFAILを保持。active=false＋終端callback除去をcapture/stop前へ揃えた1回修正版が成功。self-loop再入は原因仮説で、旧traceから断定しない。旧wrapperがtimeout stdout/stderrを失った限界を記録し、今後は保持する。route本体の再走はしていない。

証拠 `UNIT9_MAGIC_ONE_DEPARTURE_2026-10-04.json` SHA `3b206fe5e1b414afb1b8e92ae94d018c40e33199672a8c82877bd85959ff8046`、SOURCE SHA `76331cc76994e297018fa4e525582c8e6fe7533ed5e4544639106e949b42af2a`。tools8本 `tools/unit9_magic_one_departure/`、normal/-O/親側保存検査一致、69 offline negativesと原版11source spansを確認。checkerの --base/--legacy-state/--legacy-ram/--baseline/--candidate-seam/--control-seam/--candidate/--control/--candidate-close/--control-close/--failed-close/--source-contract/--original/--wsc/--output は全て明示指定。baseline、seam各側、route各側、closure各側と失敗補助のprivate保存directoryを渡す。source-contractは公開SOURCE JSON、base/stateは上記all-wake入力。replay.pyの各mode/CLIを使い、binary/raw ledger/画像/runtimeはrepoへ置かない。

次は公式6人分のE4時間差/全routeを同じ共有updateで扱うための設計・新controller検査。既存40byte枠・scene-local接続で閉じる条件を確かめ、共通hook/新RAMが必要なら実装前に戻す。337/041F/text接続、6人並列退出、stage2/mapreload、自然story、全scene採用は未完。Unit9全体PASSやUnit10開始ではない。

## 2026-10-04：6人の公式時間差退出・344 update限定pair

公式queueをWSC原版から照合し、6人の時間差退出を候補/holding対照で限定確認。departure順は0A,08,0C,09,0B,07、leading00とE4×0..5に対応する初回releaseは2/38/74/110/146/182。各actorがbusyのときは自身のR/phaseだけを止め、他の人物のdelayを続ける。全6人各10tile、合計60 native steps、22 command publications、12 coordinate hide writesを確認した。各区間の補間完了後だけ次command/02を公開し、literal80:80・native OAM非表示・実NMI配送・尾部00・別empty認識が6人すべて成立して344で復帰。344到達のみでは成功にしない。

Native holding payloadは07/0Aが8bytes、他4人が6bytes。6組の4A/47が82bytes＋sentinel2で、旧C354..C379の余白には収まらない。そのため旧終了stateを移植せず、各新ROMで真正な起床prefix336updateを通した。新sentinelC3A6/endC3CB、各frame1321で自ROM入口を取得。既存明示endpoint setup130writesの由来は継承し、長い自然storyを踏破したとはしない。両側entry state SHA `517935f6d21acf0cfb083e489c967e91ff724b0250ea282a42091e0f1883e351` と全RAMが一致。

Candidate `726d58bb971cc4e991b77acfcf2c6132f5a9245b00d0a7fa5d5d328aaf3a7bcb`、control `f2030e08135462e10540ce1666e0e2a2d71262c8d18d41d326f4d5fbaa3d942d`。候補controller3050/scene329/gateway1019bytesを実baseの未使用FF領域へ配置。40byteは4-byte header＋6×4-byte R/phase/C7＋12-byte tailを保ち、pushを増やさない。原版3n full-legのscratch/stackも照合した。新persistent RAM/common hook/FF契約変更0、stable4f091f…は不変。

両本体344update/exit0/診断0。候補465,034・対照508,118 WRAM writeから全128KiBと全宣言snapshotを再構成し、before誤読0。各2064 owned calls、4816 thunk returns、344 complete NMI/RTI、IRQ0、最大NMI9136 master clocks、観測minSP1EB5。source/quiet/IRQ/NMI条件付き54byte上限と観測minを分離する。背景cut、通常巡回/effect、pending/player/inventory条件を保持。各本体finalから同ROMのnative caller epilogueだけを0frame/0writeで継続し、両側exit0/診断0でA/X/Y/P/SPを実復元した。

最終差99bytesは全件実writerへ帰属：actor座標12＋cursor6＋route payload22＋OAM座標48＋終了済A/P保存stack2＋renderer-Y残値1＋非表示OAM tile/attribute残値8。
- 18B0は原版rendererのscreen-Y workspace。D936..D958で可視actorごとに初期化し、DA04/次PCDA06で減算する。候補の最後の可視07/Y50はD0→CF、対照の最後の0C/Y4Cは90→8F。次の可視D850経路は読出し前に初期化し、cullのDA0F→E3E4は参照しない。D2DC/C38Dは消費せず、008003/NMIはDP1200を使う。selected scratch11の拡張ではない。
- actor09/0CのOAM tile/attribute8bytesは原版DFD0/DFF5 writer。E3E4はF0座標だけを書き、tile/flipは残す。ordinary logのactor欄はscheduler contextなので、renderer actorはledgerのDP00とOAM destinationから復元して照合した。
未知領域を先に許可せず、このsource寿命と正確なwriter/contextで限定的に帰属した。全WRAM同一や一般の全renderer安全性を主張しない。

準備失敗3件を保持：tupleのLua出力parse errorはcallback前/ゲーム書込0、exit124。従来approach用1200frame capを流用した両prefixはFAIL_FRAME_TIMEOUT（process exit0でもFAIL）。ROMは変えずjob構文preflightとapproach≤1200/prefix≤336updates・337framesを分離し、予測1321/総上限1537を起動前照合。0frame終端smoke後、native departure pairは一組だけ。構文/停止callback/stack/新end/capを一括preflightし、単回captureと再入防止を共用した。

証拠 `UNIT9_MAGIC_PROCESSION_2026-10-04.json` SHA `ff2bcccb7217922e150dd4e1a3541c5574f19683bd52299f3269bb08989e8307`。SOURCE `403c65662951caf0b037236a254d6c93b81632baedd91af82ab139fa6c49dc4c`、RENDER_RETENTION `b05b8aed52261364ce6b9e55eaa86255abead9fd1b5b85d8f123967c81d6af74`、FAILURES JSONを併記。tools13本 `tools/unit9_magic_procession/`。normal/-O/親側保存検査が一致、emitted controller258negativesとledger checker6negative casesを検査。offline actor-busy caseは追加native busy割込み実験ではない。

再現：fixture/replay/preflight/checkerは同tool directoryで使用。check.pyへ --stable/--original/--wsc/--reference-ram（既存all-wake final RAM）と、--candidate-prefix/--control-prefix/--candidate/--control/--candidate-close/--control-close/--terminal のprivate保存directory、--outputを指定する。--source-manifest/--render-manifest/--failuresはそれぞれ公開SOURCE/RENDER_RETENTION/FAILURES JSONへ明示指定。Python source checkerは兄弟tool importで、JSON名やprivate配置に依存しない。raw ROM/state/RAM/画像/runtime/ledgerはrepoへ置かない。実画像で途中の隊列と全6人退出、対照の立姿を確認した。

次は041Fに相当する台詞配置の限定native検証。source上041Fは接近方向CEに応じたbox/tail配置であり人物waitではない。既存SFC13/30を最初10の後へ置く案の窓生成と2行目維持を確認する。337 interpreter機会・041F/textから退出への接続、B8=2・再mapload、自然storyとfull scene採用は未完。Unit9全体PASS/Unit10開始へ昇格しない。

## 2026-10-05：native台詞配置・点滅onの可視tail

6人起床後の固定field stateに対し、WSC041Fのbox/tail配置を既存SFC13/30で表す限定pairを確認。041Fは人物waitやspeaker-ID指定ではなく接近方向CEに応じた配置設定。CE0・hero75:4Aの今回stateで、WSCの右上awake actor直左に相当する領域をnative30/C7へ適応した。general camera/他方向を検証済みとはしない。

候補bytecodeは最初10の直後に30 C7 /13 0Cを置き、本文2行を表示してnative12で停止。candidate26bytes（C354..C36D、12はC36C）、control22bytes（12はC368）で37byteの未fetch tail内に収めた。旧all-wake ROM4ed5b137…のfinal stateを、未実行tail＋checksumだけ変更したROMへ復元する明示的cross-ROM互換seam。endC379/12登録/既実行bridgeは不変で、自ROMprefixの主張はしない。候補 `f03d71166225f59615641b2550bd6f8194bd9fef91cb4eeacc61214d3551b78e`、対照 `80be25c1e9b5b534c0a8a870ee22ff5311ee1bc269d8462c3a0442a2dea9f395`。stable4f091f…不変。

本文は「うーん よくねた／さて いえにかえるか」。1142B0..C3の符号列は1MiB原版SFCではなく、安定fixture上の移植済み本文である。WSC原文0A2651以降と照合し、この出典区別を補正する。文字/fontの追加・文言変更はしない。

候補11frames/8470writes、対照9frames/8151writes、両exit0/診断0。各18glyphをnative rendererが処理し、window生成は一回。候補はA443の未生成条件→A498→9AAAへ入り、second10後の再生成0。DD14/SP1F05のゼロ入力12待機で停止し、15 close・caller return・退出・B8へは進まない。全128KiB write再生、6人/pending/player/inventory/flagsの一時書換え0を確認。最終RAM差488bytesはdialogue workspace14/pointer1/frame clock1/window11/HDMA458/nativePRNG cursor1/dead stack2へ実writerで帰属。候補は2pump長いためclock/PRNGの原版時間差を含み、同一時間露出の回帰とはしない。

native30/C7はtarget168:104/shape00となり、9E8Aの既存tail終端179..183/Y115がactor07の左上体（OAM184..199/Y111..126）へ向く。SFC固有形状・指定粒度への適応で、speaker名やWSC全pixel同値の証明ではない。最初の停止PNGは両側ともtail不可視だったが、欠陥ではなくnative12の点滅off相だった。初回A498の戻り自体も128Eをclearし、第二10をまたいで生成tailは保持される。9A19の周期処理は128Eを読まず1600/160B/160C..Eを使う。13再指定は986Dで既存窓を閉じるため不要。

同じ各final stateからbodyを再走せず、点滅counterAD→AE→AF→B0→B1の4pumpだけを補助確認した。両側4NMI/RTI/実帰還・exit0/診断0、tail再描画2、glyph配送/window再生成/進行入力/15への進行0。5frame/30秒上限、単回capture/再入防止を共用。保存shape/XYによる9A40→99CDの再描画と実配送を確認。off→onのpixel差は各95px、原版tail12行だけで本文/body/背景は同一。候補の可視tipは画像Y122/X179..183（nativeY115＋overscan7）、対照はY106/X136..140。両実画像を確認し、off相をtail欠陥と扱わない。

証拠 `UNIT9_MAGIC_SPEECH_LAYOUT_2026-10-05.json` SHA `b141e49910b0b9251fef27da28a24fb7f2b273828983c36e985c5145b9e0b402`、BLINK_ON `9cb0be0b02f98ad111f8d318094907252369b5d72735527651b35b654056a601`、SOURCE `ec6049cd7c145e17980dfce416c659df41c0167cd42b684c355d152b59ab863b`。tools9本 `tools/unit9_magic_speech_layout/`。本文/on両checkerはnormal/-O/親側結果一致。

再現：check.pyへ --base（all-wake candidate ROM）/--stable/--original/--wsc/--contract（公開SOURCE）/--state/--reference-ram（all-wake final）/--candidate/--control（private実行directory）/--outを明示する。on_check.pyは --original/--candidate/--control/--on-candidate/--on-control/--out を明示。--verify-onlyは指定outの保存JSONを照合する。Python依存は兄弟toolとして配置し、binary/state/rawRAM/画像/runtimeをrepoへ置かない。

この成果は固定stateのnative台詞配置と可視tailまで。337 interpreter機会・wake→text→15 close→全退出→B8の一連接続、再mapload/自然storyは未完。別途、公式拒否C0=1と現B8の畳み込みに関わる出現条件consumerが見つかっており、Unit7契約との対応判断を先に整理する。値追加/flag流用/6人filterを独断実装しない。new common text hook/persistent RAM/FF契約/font変更0、full scene採用・Unit9全体PASS・Unit10開始ではない。

## 2026-10-05：承諾側wake・台詞・退出・既存B8更新の接続

既存の人工B8=1/eight-stone endpointから、自ROMでnative承諾/stone除去/lossを通し、6人起床→337機会→2行台詞→通常A/native12→15閉鎖→6人時間差退出→既存B8=2 setter→元root/caller復帰点まで一回の実行で接続した。対象は既存PoC prefixからの接続であり、未移植の冒頭WSC particle sequenceや拒否/再訪を完成扱いしない。

Candidate `e3cdbf8f925729f777985035da0491e833179dff7b74b3eaa2278bde1c816108`。新end/registry/順序を変えるため旧終了stateを移植せず、fresh own-ROM runを使用。既存native承諾/loss prefixと最後のB8 tailはbyte同一。C354に13番目の一機会barrier（before336/last337、全6awake、R0・phase1→2）を置き、C356 text、C36E native12、C36F native15、C370 queue準備、C3C2 departure sentinel、C3C4既存setter、C3CB final00FF、endC3CD。既存C400上限内。registryはE220..E2EF、13×40byte templatesはF440..F647、prefix codeはEA00..F43F。candidate controller3060/gateway1039/scene329bytes。new persistent RAM/common hook/FF契約変更0、stable4f091f…不変。

全体上限2100frame/600秒とphase別条件を設け、frame1695/exit0/診断0で終了。6人empty336の後、textは337以降で開始。18glyph/window一回、4回の無入力wait後の通常Aをframe1337で受け、native15が窓を閉じた後だけframe1339で退出controllerへ入る（1600=0）。前段のC7配置/原版点滅方式を再利用し、同じ本文を再試行した別runを繋いだものではない。

各人のreleaseは2/38/74/110/146/182、22 publicationsと全6empty predicatesがdeparture344で成立。その後だけ原版writer00:C7DEがframe1683に$10F9を1D→2Dへ一回更新（B9保持）。final00FFは元の1A:E04E..E04Fをロードし、ROOT1A→RTS→root caller→outer RTL→01:C0DA/SP1F14に到達。元caller自身のPLD/PLBと01:C0FCの18F6処理は未実行なので、field全体の静止完了とは呼ばない。original pending02D0を強制消去せず、そのまま保持した。

14回の自然な非対象gate委譲でCPU/register/live stack/sourceを照合した。人工の別control setupや、全guardの網羅を追加主張しない。playerとnative stone除去後のinventory、context/pendingを宣言境界で検査。背景cutは5captureで不変、原版actor12は60:49→61:49と通常動作を続けた。今回は接続境界/targeted writeのlean観測で、前段の全WRAM write matrixを新runで再演したものではない。既存source/各componentの限定証拠と、この接続証拠を区別する。

normal/-O/親側の保存checker出力が一致。重複/早期B8、337欠落、return欠落、pending消去、ROM変化の5種類の不正証拠を拒否。native runは一回で失敗/再走なし。実行前の連続FF配置案は実base照合で棄却し、JSON tuple/list正規化のchecker訂正はprepare historyに保持。実speech/途中formation/final画像を確認した。speech captureのtail点滅相と、前段で確認したon相は混同しない。

証拠 `UNIT9_MAGIC_ACCEPTANCE_SCENE_2026-10-05.json` SHA `f7ea2f21f5d3b52d20d3fa7c6b4309da14a97ee0ea43dd7be09a887f74b0d5b6`。CONTRACT/OFFLINE/CHECKER_TESTS/PREPARATION JSONとtools8本 `tools/unit9_magic_acceptance_scene/` を併記。check.pyへ --stable/--original/--wsc/--work（private run/target）/--outputを指定する。offline.py/check_tests.pyも明示private入力で再検査可能。ROM/state/RAM/PNG/raw log/TSV/identity/shellはprivate保持し、公開はsourceと数値metadataのみ。

承諾側の接続が成立しても、Unit7のB8意味は変更しない。公式C0=0/1を区別する再訪consumerの判断は別途保留で、state追加/flag流用/filterは未実装。冒頭（07,E1）×8はWSC particle生成で、現SFC対応は未証明。元callerの後続処理、他approach/camera、自然story、refusal/revisit、全scene採用、Unit9全体/Unit10は別の未確認範囲として残す。

## 2026-10-05：元caller後処理の19命令だけを継続

承諾接続の同ROM `e3cdbf8f925729f777985035da0491e833179dff7b74b3eaa2278bde1c816108`、final state `582555a7cd0b6bb09a47d2643cf95f496b97afb5644ea79964c637f7f08ed8da` から、原版01:C0DA..C0FEだけを一回継続した。body/入力/setup/ROM書換え0。19命令・64 CPU cycles・0frame、interrupt経路/境界pending NMI/IRQなしで、01:BEC9を実行する前に停止。process exit0/診断0。PLD/PLBと原版の向き更新/clear/RTSによりSP1F19、DP1800、DB01、A0004、X0006、Y0000、P20となった。

native4writeはopcode C0E4→18FD C0→00、C0F7→1444 04→04、C0FA→18FD 00→00、C0FC→18F6 00→00。全128KiBの実差は18FD一byteだけ。全NPC、player/inventory、B8/B9=2D、scope/context、stack内容は不変。18F0のevent ID02D0は残るが、このinputのrequest-valid18F6は元から0で、未処理の有効requestが残る証明ではない。向き処理状態18FDとID/valid flagを分ける。ID残値だけからfieldの稼働/静止を判定しない。

証拠 `UNIT9_MAGIC_CALLER_CLEANUP_2026-10-05.json` SHA `5fd6343d50f6467056463dae795bc89164a9b210890a3c0f1fb21d9ae6241f13` とCHECKS JSON。tools4本 `tools/unit9_magic_caller_cleanup/`、run.pyは --rom/--state/--ram/--original/--core/--runner/--workを明示し、capture.luaは兄弟file。check.py --work はprivate preflight/runtime/run資料を読む。normal/-O一致・親再検査PASS。公開はsource/数値metadataのみ、private path付きpreflight/runtime、raw trace/ROM/state/RAM/PNGはlocal保持。最終state SHA `b79900a6c7c5a6bbcdc4c8c116f0751e4391b2fd4ed1194710ea5239959248fc`。

同一ROM/stateのこの後処理だけを閉じた。field loop全体、quiescence、拒否/再訪、Unit7の新state/filter、stable採用/Unit10は主張しない。冒頭effectの対応探索と拒否後の状態契約判断は別残件として保持する。

## 2026-10-05：拒否・再訪の状態対応と冒頭effectのsource境界

追加runtime/ROM変更なしの限定source照合。WSC F9の睡眠07..0CはC0/01（0..1）、awake0D..12・Mage06・別群13..18はC0/00（0のみ）。両loaderの範囲は上位nibbleが下限、下位が上限のinclusive比較で、拒否recordはruntime IDを詰める。公式0406はMageを80:80へ隠して0F01後、0B50F1でC0=1。承諾0407はC0=1を経由せず、全6退出後の0A26CAで2を設定する。現Unit7のB8=1はSheryl完了後の提案前C0=0と拒否後C0=1を畳み込むため、C0/00→B8/00直訳は正当な提案前にもMageを消してしまう。Unit7静的契約§3の「拒否を区別する後続consumer未確認」という前提に対し、F9出現条件が具体的consumerとなる。既存0..3 SAVE/LOAD証拠を否定する結果ではない。

原版SFC02D0入口0DCDFEの3B AA 82は選択前のAA|2。限定した02D0/03F9/03FA/0174には後段の別AA outcome更新を確認できず、同じ入口AA更新を持つWSCではさらにC0を更新する。これだけでAAの利用可能性を一般に否定したり、拒否区別へ流用可能と断定したりしない。他consumer/保存寿命との同等性は未確認。保存されたdecline endpointのB8=1/Mage旧位置は、その後も永続的にMageが残る証明ではない。またevent ID残値とrequest-validは別であり、個別inputのflagを確かめず「pending」と判断しない。新enum/flag流用/6人filterを含む変更は未実装、拒否・再訪の契約見直し回答待ち。

冒頭0407の(07,E1)×8はactor06の姿勢変化ではなくWSC既存8-slot transient sprite生成。originはplayer record EFE9の描画座標F039/F03B。C8:F69Cはsprite-resource pointerであり、初期解析のcallback表現を訂正する。確認したvariant0はtile1F6の単一8×8 sprite、offset(-3,-3)。4tile loadを4frame animationとはしない。実appearance/色は未観測なので光・煙等の名称を確定しない。source条件下でspawn機会1,11,…71、最後のE1完了80、別empty81。effect更新がactorより先で、33更新目に解放する。0F01はparticle寿命を待たず、続く1410は40 eligible interpreter increments。frame/秒への換算やSFC実装の採用はしていない。EE/EFは既存audio dispatch経由、4614は7byte設定までの確認で、音や画面効果の同等性は未検証。

直接足場があるSFC F9の01/61/0E→EF27/F425系列はtile/paletteの周期更新であり、独立位置/速度/age/割当・解放のAPIを確認できない。このfamilyだけを対応候補から除外する。既知原版02D0/03F9/03FAのactor06 queueは02 75 47または02 7F 7F、WSC03F9の0422→0423→0424はCE/台詞geometryで、次の独立sprite sceneの足場は得られなかった。限定したconfirmed/reviewed資料検索の否定結果であり、全ROMにbackendが存在しないという証明ではない。次に必要なのは原版SFCで短命の独立spriteが出る具体scene・操作・直前stateまたは映像位置。入力待ちで探索を止め、新pool/RAM/common hook/asset/NPC-slot流用は選定しない。

source証拠は `UNIT9_MAGIC_REVISIT_SOURCE_2026-10-05.json`（SHA `fb0c6f0c24a937ca085cde3892e48ed306f568a31f2665d8fd65b59fb1bde9b3`）と `UNIT9_MAGIC_INITIAL_EFFECT_SOURCE_2026-10-05.json`（SHA `ade44d1411d67976a498d0190e2ca7bcfede269eefaa83001761506406ad7c07`）。入力identity・source spans/hash・限定結論を保存し、未採用filter案/未実行matrixはexportから除外。元private sourceのhashとexportの訂正点を併記した。stable4f091f…不変、承諾probeの限定性・自然story未完・Unit10別承認を維持する。

## 2026-10-05：実動画の授受確認とユーザー採用の簡略演出

ユーザー提供のWSC動画 `https://www.youtube.com/watch?v=LFsIJ8UWuxw` を添付MP4の実frameで確認した（127.510884秒、30fps、SHA `c3350a9d38f11495d57b646635f13f34d383eb98d34200a165f7e7477eebf5ce`）。57.0〜58.5秒の剥奪ではplayer頭上の複数の青い十字状の光が上方のMageへ重なる。別の石本体spriteは確認できない。59.0/59.233秒の背景白化は人物を残す別の閃光で、59.5秒にはMageが消え、59.733秒に喪失本文。104.5秒以降の回収では鳥が船の周囲へ飛来し、105.5〜109.5秒の複数sampleに船上方の小さな青い光、111.5秒に返却説明が見える。石実体と発光という二層を仮定した説明は撤回する。sampled動画frameであり、source update数・全発生回数・音の観測証明ではない。

動画の光は授受そのものを表すと確認した後、ユーザーは「剥奪はセリフと効果音、画面全体の明滅だけ」「回収も…セリフと効果音と鳥の演出」を指定した。この明示方針により、青い光の移動は両側とも追加しない。以前のscene限定particle/OAM追加承認待ちはこの方針で置き換える。WSC完全再現とは呼ばず、公式の進行を土台にしたユーザー採用の視覚簡略化とする。明滅は動画の背景白化と原版SFC機構を優先し、人物まで白くする新方式へ無断拡張しない。拒否/再訪のUnit7見直しは別の回答待ちで、この指定から承認を推定しない。

回収のsourceは040B（0B3304..0B3437 exclusive）に9体×3のqueue列、0B33E1の全体待ち、その後9石返却がある。各approach末尾08は剥奪07と同じallocator/resourceを使い、player画面Y-32から正Y速度で下降する。07のY-8から負Y速度の上昇とは反対方向。今回08の光は省略しても、原版の効果音要求ECと鳥の移動/待機の役割は別に扱う。040C/040Dは配置・明滅/待機等、040E/041Eは本文と条件付きplayer移動、最後に0072。現stableの66byte scriptと344byte resolverは旧台詞/所持品subsetと一致し、入口で9個を与えてから選択本文/0072/B8=3へ進む。鳥、08、公式の返却時点、後段配置/移動は未実装。以前のnative帰還/保存PASSをこれらの可視演出へ外挿しない。

WSC F4はC0=0の普通23recordを除外し、C0=2のMage＋9鳥をruntime06..0Fへ詰める。原版SFC F4は普通23体が06..1Cを使い、native上限1F未満の残りは1D/1Eだけなので9鳥を単純追記できない。ただし普通06..0Bの6体は既存鳥kind42/group04/type02/descriptor0948を使用し、index48の原版512bytes（file071000..0711FF、SHA `3d28af5988721b5a5c72561fc8476e5ff025c9e4cc8821d79af64b8d353e69a4`）はnative4bppと01:DCC0..DD23のtile合成で羽を上げ下げした鳥として実画素確認した。新しい鳥bitmapは不要な候補。WSC palette/pixel同一性やSFC実runtime適合は未検証で、素材存在だけでは9actorの利用権を得ない。

正常終了の原版0072は0D2E65の0860で無条件にmap0015/42:4Eへ移り、その後に0194/0174を呼ぶ。warp前に選択/同map復帰/早期returnはない。大きな旧F4 actor snapshotではなく、通常の移動先map再構築を終了境界に使う案を検討できるが、再構築そのものとreset/割込/失敗時の寿命はまだ証明していない。

次は既存F4/B8=2/該当船/capacity条件の回収scene内で、普通のactor/通常mapを保つ一時構成、公式relative route/時間差/全体待ち、返却タイミング、配置/台詞/player移動から既存0072への接続を一つの限定変更として設計・検証する。具体actor枠/復元方法は未選定。剥奪は既存SFC効果音/明滅commandのsource対応から短い検証へ進む。新common hook/恒久RAM/Unit7状態/Unit10が必要になった場合だけ、その具体境界で止める。stable4f091f…は変更していない。

証拠は `UNIT9_MAGIC_VIDEO_OBSERVATION_2026-10-05.json` と `UNIT9_MAGIC_RETURN_VISUAL_SOURCE_2026-10-05.json`。前者は時刻/記録frame/hashと目視範囲、後者は原版/stable identity・event/handler/map/素材span hash・差分を保存。動画、抽出PNG、原版画像bytes、ROM/runtimeはprivate保持。source比較とoffline画像確認のみで、新しいgame runtime/描画実装はまだ行っていない。

## 2026-10-05：原版dark pulseの限定primitive

ユーザー採用の明滅候補として、既存0F/F1→14/01→0F/F0を一往復だけ確認。all-wake finalの未fetch C354/endC379を使うcross-ROM互換seamであり、自ROMの起床prefixを新たに通した証拠ではない。base `4ed5b13720751c0eaac777ca016b6f42d0f2767e6d96d76f7a912f9559156ad9`、state `bb844447ed3bf5a2351b36bcc4b36ac4b0d52263302367ee6a0b28d8d3220255`。stable4f091f…と既存handler/controllerは今回変更なし、setup/game RAM write0。

入力brightness15/forcedBlankfalse/11AD bit02 clearをguard。candidateは暗転15pump＋最初1401の4pump＋復帰16pump、表示配送用の末尾1401を含め39frames/pumps/NMI。対照は1411＋末尾1401で40。native14は先にA334を呼び、この入口ではdisplay-buffer処理が2pumpあるため、operandだけから2*nとは数えない。1frame差を隠さず、同時刻の全RAM回帰とはしない。初回observerはこの前処理を見落として有限上限でFAIL、対照は開始せず、観測/終了条件だけを訂正した一組で正常復帰した。

実中間PNGは全黒、復帰PNGは対照とpixel同一。actual brightness0→15、forcedBlankfalse、11AD=00を維持。CGRAM全512bytesは前/中/後/両側で同一（`c4a885c5d82047b3444eb1ef4cddba2c12d5388a7468f3a2c211f8012eb349ce`）、CGRAM write0。candidateのnative brightness write34、control0。最後は00:A0A5/SP1F0Dへ通常復帰。WSCの人物を残す白背景flashと同じ見た目ではなく、画面全体を暗くして戻す簡略候補のprimitiveで、剥奪sceneへはまだ接続していない。

原版音もsource照合した。WSC EE/EFはeffect6E/6Fだが、SFCの同じtable rowsは全0で、0BEE/0BEFを同等の可聴音として採用できない。既存83/86はnonzeroだがメニューwrapper等の使用例で、魔術的意味/聴感は未確認。別の限定試聴候補に留め、このflash pairは音要求0。40/34はCGRAM3色のみ変更し、40/50は固定色2DF0への復元なので、全背景白化/任意元palette復元と誤認して採用しない。

証拠 `UNIT9_MAGIC_NATIVE_BLINK_2026-10-05.json` SHA `ea5302cca5a85c21e45492068b8f8b6030e935e23c70c15976af3bad876a959b`、source時点の提案/未試聴範囲は `UNIT9_MAGIC_NATIVE_SOUND_BLINK_SOURCE_2026-10-05.json`。normal/-O/親保存checker一致、実PNGを目視確認。tools4本 `tools/unit9_magic_native_blink/`。run/checkは --work/--base/--state/--ram/--core/--runner を明示し、capture.luaは兄弟file。portable引数化後は保存検査/syntaxを確認し、native pairを再走したとはしない。ROM/state/CGRAM/画像/raw trace/失敗runはprivate保持。音の選択、剥奪への接続、鳥の回収scene、拒否/再訪、Unit10はこのprimitiveのPASSに含めない。

## 2026-10-05：一体の鳥と原版移動先再構築（機能観測・process FAIL併記）

既存F4の鳥素材を使う一体07で、native4A一回/47十三回による初期化、native右一歩、32共有更新の補間完了、後続0072の移動先再構築を観測した。stable4f091f…は不変。candidate `1e4878a58bea265b962eeee3110f643eed79cff77c23a8939ab95a4f54c2f8a7`、control `b9279f6e33427b146063b211d4a21aa2612b89145c189c4b57164895663971ce`。完走processの全体PASSではなく、保存されたpositive境界の機能証拠と失敗を併記する。

入力は人工B8=2/B9=D/所持品初期条件と既存上陸・船接触に遡るlegacy state。旧2cc/現4fの0step復元と未fetch22:C400までの5frameで、CPU/device/WRAM/VRAM/CGRAM/OAM/PNGが一致し、3947差分ROM bytesのread/execはそのprefix中0。現4f入口stateは `3e707d4a3c8cb9fb1320a7e74d04c63d3d1b0d891f3719676b5776b7f0ac7c5e`。これはprefix限定の互換性で、旧ROMのstory全体や後続音/warp全経路の同一性ではない。既存stage2 SRAMはF9なので長距離歩行・warp注入へは戻らなかった。

DP80 bit80 clear、07のmotion/terrain0をguardし、CPU実行の原版4A/47で07だけをinactive40の間に1D:2E/settings1C/kind42/eventFFへ初期化、cursor00で公開。observer側のRAM/VRAM注入0。候補は01:C5EFでXを1D→1Eへ一回更新し、settingsの方向は1Fへ通常遷移。補間は2unit/updateで9までにdrain、停止対照は1D:2Eに留まる。32追加serviceのCPU/11 scratch/live stack、32NMI/RTI、IRQ/非局所event guardを確認。最下位観測stack write1ED9/SP guard1EBDで、一般最大depthの保証とはしない。5比較点の全WRAM差は07状態/queue/OAMだけ、player/所持品/B8B9/予約状態を保持。実frame8で鳥表示を確認し、周囲の通常actorも動作。9鳥・全routeの証拠ではない。

各自ROMのbody_return保存点から、通常Aを30frameごとに入力して既存台詞/0072を継続した。record再生成78、OAM消去85、motion初期化/再描画123、元caller return194でmap0015/42:4Eへ到達。07は移動先の原版3F:44/settings11/kind12/eventFF/cursor80/motion0に再構築され、B8B9=3D・scope/depth/予約は通常終端値へ。return点と30idle後の全WRAM/PNGは両側byte一致。device差は累積cycle2項目だけ各206。既存入口の早期9-item grantは今回変更しておらず、公式の返却時点への接続は残件。

失敗を保持する。①入口準備の2frame想定は実5frameで不適切、有限8上限の準備で閉じた。②初回pairはLua config予約語returnの未quoteで初期化前FAIL。全key quoteと事前syntax検査を追加。③修正pairはpositive32/body_returnに達した後、重い観測が台詞中に60秒上限となりexit124。candidateはscript load前に7083 uninitialized-read診断、後は0、controlは0。④軽量継続は帰還/30idleを観測したがendFrame内のinline createSavestateで止まり、final RAM/PNG/stateは有効、final MSS/resultなし、両exit124。ゲーム機能が観測できてもこれらを完走PASSにしない。

後続の承認済み補助一回は、safe execのreturn保存点から0frameで共通capture helperを呼び、exit0/診断0でMSS/result/flush/stopを完了した。CPU/WRAM/non-SPC device一致。一方、保存前TSVとの全device比較は176のSPC/DSP/timer field差でFAIL、音声状態同一性は未証明。この補助は保存・終了方式だけの確認で、前のFAILを修復した再走ではない。future field observersは兄弟共通helper必須、snapshotは登録exec callback内だけ、endFrameはfinish要求を立てるだけとする局所guardを実装しsyntax検査。修正版field observersの本体再走はしていない。

公開metadata `UNIT9_MAGIC_RETURN_BIRD_2026-10-05.json` SHA `ef77d15a0f7f29c73461ad80b9fca6c5772f602630da1dbc44df7e05288b5cd3`、private完全検証JSON SHA `4ddb4c63ebba49545163cfd13aa7a451c556869f068bbab94c2a7a5e0dd54a58`。176field名/不一致の事実を公開し、raw SPC値はprivate保持。normal/-O/親checkerのprivate/public出力が一致。tools11本 `tools/unit9_magic_return_bird/`、verify_evidence.py --work/--base/--output/--public-outputで保存資料を再検査する。prepare_entryは --old-rom/--current-rom/--state/--reference-ram/--core/--runner/--work/--mode、one_bird_runは --base/--state/--reference-ram/--core/--runner/--work、close_bird_runは --lineage/--core/--runner/--work、terminal_smoke_runは --rom/--state/--reference-ram/--reference-state/--core/--runner/--workを明示。raw実行資料/ROM/画像/stateはprivate。普通23actorのtakeover、9鳥の並行動作、reset/LOAD/再訪・正式scene採用・Unit10へは外挿しない。

## 2026-10-05：既存効果音83/86の要求・試聴出力（未採用）

音の番号直訳を避けるため、既存SFCメニューwrapper等で使用される83/86を、同じ未fetch tail互換入口から各18frameだけ要求した。各一回のnative0B request/driver return/SPC受理を確認、両exit0/診断0、observer game write0。実packetは01/83または86/11/F8で、元のfield wrapperの0F/4Fとは異なる。この試験は発音経路を閉じるもので、魔術演出に適切な音だと確定しない。既存4019→1E15の石除去VMは所持品word消去だけでSFXを指定せず、既知reward接続も原版取得音の根拠にならなかった。小範囲では意味の合う原版音の使用例を特定できず、83/86はfallback試聴候補のまま。

SPC受理点のRAM/DSP/registerから標準SPCへexportし、installed libgmeで各2秒/32kHz/stereoのWAVを生成。83はvoice7、86はvoice6/7の初期効果音割当に合わせて他声部を試聴時だけmute。波形は異なり、peak2226/7899、gain追加なし。元driver/sampleとgame ROM音源の変更なし。ただし効果音終了後は同じ声部にBGMが戻り得るため、純粋に分離した効果音ではない。SPC formatに合わせたF0..FF mapped-register正規化とtimer/DSP内部位相の再初期化もあり、Mesen実行のbit同一録音とはしない。聴感評価/scene採用は未確定。

raw upper-voice KONは4/5回。初期effect voice maskに一致するKONは3/4回だが、後のBGM再利用を含み得る。dynamic ownershipをtraceしていないので「全て効果音由来」とした初期metadataの表現を訂正し、旧hashをprovenanceへ残した。修正はlabel/検査の限定性だけで、runtime/SPC/WAVを再実行・再生成していない。回収のWSC EC/index6Cも原版SFC row024671..024679が全0と確認（隣の6Dも0）。授受どちらもWSC番号の直訳で鳴るとはいえない。

証拠 `UNIT9_MAGIC_NATIVE_SFX_2026-10-05.json` SHA `9ff0fd636877ae3f8c11cfce7d49ba22f9a1599d8a055fb46dac9f24d72d5ef2`、AUDITION JSON SHA `b2555417dab0a4771f0ef6d1528399cf3bfd1fc952d3f9a620cc2c9b0a7a187b`、tools4本 `tools/unit9_magic_native_sfx/`。normal/-O/親checker一致。check.pyは --work/--base/--original、run.pyは明示private入力、render.pyは保存captureから試聴を作る。原版音源/SPC/RAM/DSP/WAVはrepoに置かず、WAVは別途ユーザー試聴用に保存。stable4f091f…不変、既存曲再設計/新音生成/音の正式採用ではない。鳥sceneの設計は音の選択と独立して進める。

## 2026-10-05：回収SE選択と乗船入口の限定確認

ユーザーは試聴2つ目の既存86を回収用SEとして選択した（Slack1791175782.349569：「二つ目は回収の際のSEとして使えそうだね」）。剥奪用83は不採用。回収には試聴時の原版packet `01 86 11 F8` を接続し、鳴る時点・BGM・終了復帰を検証する。元音源変更はしない。この選択はUnit7拒否/再訪契約の承認ではない。83/86の前節「未採用」は試聴前の履歴として保持する。

回収の公式順を再照合し、鳥の前に乗船とplayer移動があるため入口を限定確認した。stable4f091f…から、既存resolverの入口135byte早期grantだけをNOP化し、C400へ原版0F93/1402を置くprobe。入力はlegacy NPC_CALL state `5f91c647bb7ae08951b4ccf27ca8d6bf346e6ecbe02c6347f7958d404001c97e`、RAM `beccbb20022ce2a3f982674b2e1ff25b762bc9a1b3a0d09bd319c95fc07052d0`。人工B8=2/B9=D・空所持品条件を継承し、現ROMの自然storyではない。

30frameで原版C056/C07Dを各一回通り、hero1E:30→1D:30、BF/10FB=3、motion drainを確認。所持品/B8/B9は不変、observer game write0、exit0/診断0。ただしBF確定後のD836が0で、保存PNGには人が重なり、元判定FAIL_VISIBLE_FINISHを保持した。同じfinal MSSから将来の未fetch部分だけを0F01/1402へ変えた9frameの表示継続では、原版D836/D2DC各一回と8表示frameを通り、人OAM05/1FがF0へ隠れ、実PNGは船だけになった。乗船を再実行していない。

表示継続も全船OAM不変という過剰条件でFAIL_FRESH_OAM_OWNERSHIPだった。差はtile byte4箇所24/25→26/27のみ、座標/attribute保持、hardware OAMとWRAM一致。原版DB2E/DE19/DF40のboat animationによる交替とsource照合し、限定した表示機能を確認する。両FAILを変更せず、全process/scene PASSへ言い換えない。保存はいずれも00:A0A5/SP1F0Dのexec内共通helperで完了。直接0F93は通常接触caller後処理のterrain bit80を再現せず、11A0=34と通常B4等の差が残るため、通常接触の全状態同一とはしない。

訂正：乗船状態はBFで、1684 bit01ではない。WSC opcode28はflagが指定範囲内のとき次2bytesをskipする。0408/1E81はX≤30hexで3F=0、X>30で1なので、正しくはX≤30→0409/player31左、X>30→040A/player41右。以前の逆向き説明を撤回する。今回の乗船後X1Dは左を選ぶが、前移動はまだruntime未実行。またwrite callbackのPCは次命令を示しており、座標writerは乗船01:8BF9（報告8BFC）、一体鳥01:C5EC（前節の報告C5EF）と訂正する。F4後段actor06はkind14、F9魔道士06はkind09で、同一人物/同じ素材と未確認のまま呼ばない。

証拠 `UNIT9_MAGIC_RETURN_BOARDING_2026-10-05.json` SHA `d3b317701f1549b77699fc82967a9a94e80087f13ff8eb97298573335b07787a`。tools6本 `tools/unit9_magic_return_boarding/`。verify_boarding.pyは --base/--wsc/--original-sfc/--source-state/--source-ram/--native-control-ram/--work/--output を明示し、保存証拠だけを再検査する。normal/-O/親checker一致。native-control RAMはSHA `3e769fd840b7500886b3d877bb0f8aef66befb234775af6754cb4b6d2b582e3b`。raw ROM/state/RAM/画像はprivate。

次は同じgrant前入口から、scene限定の普通actor所有→原版乗船/公式前移動→9鳥の時間差route/86→全体完了後grant→既存帰還を接続する。後段actor06の配置/台詞話者・移動は別の未完要素として残し、9鳥部分を回収scene全体と呼ばない。stable不変、拒否/再訪・Unit10別承認を維持。

## 2026-10-05：乗船・9鳥・選択済み86・遅延返却・原版帰還の限定接続

grant前の互換legacy NPC_CALLから、原版乗船→tile/layer後処理→公式左前移動→9鳥の時間差route/SE86→全非表示・empty後の9個返却→既存台詞/0072帰還を一連で確認した。人工B8=2/B9=D・空所持品の入力lineageを維持し、自然storyや回収scene全体の完成ではない。stable4f091f…不変。

最初に普通06..1Cがmotion0であることをguardし、cursor bit40でsceneの間だけ非表示/非serviceとする。player/boat0..5は原版で乗船し1E:30→1D:30/BF3。直接0F93に欠けた通常接触suffix01:98DB..98FFを既存call-return方式で呼び、tile/layerから11A0=B4を原版処理で再計算する。flagsを試験側から直接代入しない。公式分岐に従う原版0F31で1C:30へ移動後に9鳥を初期化。終了は旧mapへのsnapshot復元ではなく、元0072の無条件warpと移動先map15/42:4Eの通常再構築へ接続する。

両側は480実共有更新・175原版cardinal tile writesで全9鳥を完了し、各actorの時間差/arrival/terminal/empty時点が一致。sourceからの保守上限667、offline model663はruntime実数と区別する。保守式は各actorのR＋16×総tile数＋移動command数＋7で、全体は9体の最大値。1更新ごとの完全renderと各actor一回service、固定anchor/設定、各区間drainが前提。到達上限だけを成功条件にせず、全phase/非表示/emptyを別検査する。候補のみ9 logical08時点でpacket01/86/11/F8を要求、driver return/SPC受理各9。無音対照は0。同じBGM ID1Bと低声部note-on9件を保持した。効果音と上声部を共用するため、そのKON差と音声内部状態をbit同一とはしない。

全9鳥が80:80/motion0/terminal/emptyとなるまで所持品write0。frame516で既存62slot helperによる18writes（9個）を行い、frame708で元callerへ帰還。B8B9=3D、scope/pending清掃、移動先原版actor recordとOAM再生成を確認。480組のNMI/RTI、IRQ0、CPU/status/11scratch/live-stackの各境界検査が通過。最下位観測SP1EBCは観測値であり一般最大depthではない。共通hook/恒久RAM/原版音源変更0。両process exit0/診断0、終端はsafe SNES exec内の共通helper一回でcapture/flush/stop。最終修正版の全128KiB WRAM・原版港PNG・OAMは両側byte一致。SE呼出し前の1702/1703を既存CPU stackへ保存し、原版driverが要求をAPUへ送りackを受けた後に復元する。1706/1707のBGM cacheは直接触らず、原版が帰還先曲ID10/parameter0F4Fへ更新し、対照と一致した。device差はSPC内部58項目とCPU累積時間2項目で、波形/device全体同一とはしない。

失敗は保持する。offline初回はactor07..0Bの4377bytesを4096byte枠へ置いてguard失敗、0Bを既存の別FF枠へ移して双方を既定範囲に収めた。次はsceneとthunkの重複guardで停止し、既存audio/scene間の確認済みFF隙間にthunkを配置して重複/参照検査を保持した。いずれもROM出力前。最初のruntimeはframe104/update68の最初の音でFAIL_AUDIO_ABI_ps、対照未実行、grant0。原版driverのPLP後のPLD/PLBでNが変わる（P A1→21）ことを保存stack/sourceで確定し、scene音呼出しの外側PHP/PLPだけを追加した。P完全一致検査を緩めず、追加stack1byteを検査した修正版pairが上記結果。原版driver/音packet/sampleは不変。その最初の修正版run2は機能完走したが、最終1703/1707がF8/4Fで異なり、SE用parameterが次BGMへ残る終了復帰条件を満たさなかった。原版04:8545..8572のack後はrequest pairを戻せる一方、cache1706/1707は音楽側所有とsource確認し、既存CPU stack2bytesでpair保存復元を追加。PLPを最後へ置いてexact CPU/Pを維持する最終run3 pairで全WRAM一致まで閉じた。run2のpositive機能証拠と2byte残差も保存し、旧結果を書き換えない。

後段actor06（F4 kind14）の出現/配置/話者・playerとの位置関係はまだ未接続であり、今回の9鳥/返却/帰還を公式回収scene全体の完成と呼ばない。剥奪SEは83不採用のまま別候補未確定、明滅primitiveの承諾scene接続も残る。Unit7拒否/再訪、自然story、Unit10別承認を維持する。

最終candidate SHA `ff6b2afe936a1ed1d663d946f34fb081e3a975442958cd1876b4a04c323c85c8`、silent control `6b2af9a542f45c14800410d0fc457447a337413aa653afa3ee880f496ac96027`。証拠 `UNIT9_MAGIC_RETURN_NINE_2026-10-05.json` SHA `cde7b9e4f611d528a3a76615b58f39ade8d0053f1350af65175438b203794247`、normal/-O/親checker一致。offline normal/-O SHA `56318782ca9a9a574040595187749456ab8da4c22d825bf3aeb8397bfe126958`。tools6本 `tools/unit9_magic_return_nine/`：verify_evidence.py --work/--base/--wsc/--output は保存artifact検査のみ、fixture.py/offline.py/run.py は明示private入力と兄弟observe.lua/capture.luaで再現する。入力state/RAM/runtime hash、source spans、FF空間、stack前提、旧失敗とrun2残差はJSONへ保存。ROM/state/SPC/raw RAM/画像はprivate。今回は左入口だけで、右入口・reset/LOAD/再訪・後段actor06・自然storyの追加runtime証拠ではない。

## 2026-10-05：回収後の人物06・後段台詞・最後の船移動

公式040C/040Dは、回収説明の後に人物06を置き、040Eの別台詞を表示してから船を外側へ一歩進め、0072へ戻る。西/X≤30hexは人物を船の右2tile・左向き、東/X>30は左2tile・右向き。F4 recordはsettings04/kind14/event00FF。F9魔道士kind09と同一素材ではなく、原版descriptor0711/graphic11の512bytesが既存F4ロード済み画像に一致し、新素材を追加しない。WSCの別EF音/20・10明滅は、ユーザー採用「回収＝台詞・効果音・鳥」の簡略範囲では追加採用しない。86は9鳥の授受時点に限定する。

既存run3に鳥完了後の中間MSSがなかったため、同じ検証済みROM/input/runtimeを一度だけ進め、frame516/update480で9鳥empty・9個返却後の未fetch22:CA41/endCA83を保存した。上限524frame/80秒、台詞/退出再演なし、exit0/診断0。MSS SHA `3efc62704d3a2dcc524086e4b19d39128888966af8114c8ca4744478fc781059`、RAM `87c7ebf628c307789d1a6e36e119e3366876a04a5fca9d5719990f71e6b80d22`、CPU00:A0A5/SP1F0D/D1200/DB00。これは人工B8=2/B9=D・legacy入口のlineageを継承する。

後段候補はそのslot/endをguardした既存private gatewayで、実CPUに新script範囲を設定させる。観測側のPC/RAM/flag書込み0、共通hook/恒久RAM変更0。保存時live chainはnativeのみで、旧鳥controller frameはない。将来tailとの互換性を確認するcomponentであり、新ROM全prefixを自然に通した統合証明ではない。

西側の初回runは436frame、native47×12/4A×1、人物06を1E:30/左向き、13更新、船1C:30→1B:30の原版移動一回、map15/42:4Eへの再構築までexit0/診断0。所持品と既存進行/音parameterを保護し、新しい86要求0。機能条件は通ったが、実画像の吹き出し先端が人物より左に出るためvisual ACは未達として保持した。後段040Eの本文は先行040B説明とは別で、本文破損を示す証拠ではない。

左右はsource/offline照合し、runtimeは供給された西側のみ。右入口・自然story・拒否/再訪・Unit10へ外挿せず、stable4f091f…への採用とも区別する。

訂正は既存native表示機構だけで行った。SFC先頭10が128Eを消すため、既に6人台詞で確定した「最初10の後に13/30」を適用。WSC30の座標は直訳せず、SFC既存style0C・pointer tableのscreen-cell式に従い、西の人物画面座標(160,128)にnativeB8を対応させた。東48はsource/offline候補のみ。修正版の実PNGでは小さい窓と先端が人物の下端へ接続し、本文を読めることを確認した。pixel完全一致や新rendererを追加せず、初回のvisual未達画像/判定は保持する。

修正版も436frame・人物13更新/13sweep・NMI/RTI13、原版outward move一回を経てmap15/42:4Eへ復帰。B8B9=3D、scope/pending清掃、移動先record/OAM再生成、BGM parameter0F4Fを確認。終端はsafe SNES exec内共通helper一回。追加EF/flash/86要求0。実画像の話者方向/可読性と機能ACを確認して区切り、追加runtimeは行わない。

初期offline guardはexit suffixの11/12byte数え違いとprivate gatewayの768byte枠超過を出力前に検出した。元suffix12bytesをそのまま保持し、重複domain guardを共通化して681bytesへ収めた。guard削除・新しいROM範囲確保はしていない。最終candidate SHA `5bf9ac8ee48a03452281a1fb88760154df3ae1348d39fcce2df143aae35332bb`。両run exit0/診断0、初回visual FAILと修正版の実画像評価を分ける。

証拠 `UNIT9_MAGIC_RETURN_SPEAKER_2026-10-05.json` SHA `c557235d03bc4b1f339edd61aa768d2a536d263053e3cae71aa2d3d8359d774d`、source根拠は `UNIT9_MAGIC_RETURN_SPEAKER_SOURCE_2026-10-05.json`。normal/-O/親checker一致。tools7本 `tools/unit9_magic_return_speaker/`。verify_tail.pyは --evidence/--base/--wsc/--legacy-state/--legacy-ram/--destination-reference/--core/--runner/--output を明示し、保存証拠を検査する。--baseは直前9鳥run3 candidate ff6b2afe…、--destination-referenceは同run3終端WRAM hash fc7a820b…、元入力は前節のNPC_CALL state/RAM、runtimeは既存pinを使う。source-facts.jsonはSOURCE JSONと対応する。capture_seam.py/run_tail.pyは明示入力と兄弟helperを使い、ROM/state/RAM/PNG/raw deviceはprivate保持する。

残件は左右/中断/再訪のうち必要な未確認条件、剥奪SE選択と明滅接続、自然な連続story。後段を確認しても旧Unit7拒否状態の判断待ちやUnit10別承認は解消しない。

## 2026-10-05：最新回収ROMの西入口を一本で接続

ROM `5bf9ac8ee48a03452281a1fb88760154df3ae1348d39fcce2df143aae35332bb` は変更せず、検証済みgrant前NPC_CALL入力から952frameの連続実行を行った。state loadは入口一回のみ、途中save/reload・PC/RAM注入0。既存9鳥/後段observerを、実際に到達した00:A0A5/CA41で観測上だけ引き継ぎ、古いseam stateへ差し替えていない。prefix128、9鳥667更新/669frame、後段768、全体1565frame、runner180秒/外側190秒の有限上限内でexit0/診断0。

原版乗船/前移動、9鳥480更新/175歩、選択済み86の要求/return/SPC受理各9、全非表示/empty後の18返却writesをframe516で確認。その同じCPU実行から06の13更新、既存nativeB8の読める台詞、外側への一歩、map15/42:4E/B8B9=3D/予約とscope清掃、BGM pair/cache0F4Fへ進んだ。人物/台詞/港の実PNG、final128KiB WRAM/OAMは後段run2とbyte一致し、画像の話者方向も実画素で再確認した。これで現在のprivate gatewayの入口委譲→9鳥→後段→元returnを同じROMで閉じた。人工B8=2/B9=D・空袋のlegacy入力は変わらず、自然story/右入口/全device波形同一とはしない。

証拠 `UNIT9_MAGIC_RETURN_CONTINUOUS_2026-10-05.json` SHA `5a32be8069deca18b5cbd64a18fc5ab0f95009897330ec6377ba206ca4c5c29b`、normal/-O/親checker一致。追加toolsは既存directoryのrun_continuous.py/verify_continuous.pyだけ。verifyは --run/--component/--rom/--state/--entry-ram/--destination-reference/--core/--runner/--nine-observer/--nine-build/--tail-build/--output を明示する。nine側は既存run3、componentは後段run2の保存artifactを使う。runは既存pin済みobserverを組み合わせ、同じ意味の全matrix再演は行わない。raw ROM/state/RAM/audio/画像はprivate、stable不変。

統合前のread-only比較も区切った。stable4fを基準に、承諾6人fixture e3cdbf…は8496bytes、現在回収5bf9ac…は13175bytesを変更。共通変更位置7229のうち454は同値、6775は異値（checksum4bytesを含む）。主にbank21のprivate gateway/controllerが重なり、単純なbyte結合では両sceneを保存できない。同値byteも制御フロー互換の証明ではない。入力identity・比較式・範囲は `UNIT9_MAGIC_FIXTURE_OVERLAP_2026-10-05.json`。まだROM結合/配置変更/採用はしていない。次の統合には既存sceneの一時配置とdispatchを整合させる必要があり、Unit7拒否判断・剥奪SE/明滅・右側/必要中断・自然story・Unit10の未完を残す。

## 2026-10-05：承諾6人と西回収の一時共存PoC

衝突していたfixtureをsourceから再構築し、同じ2 MiB candidate `2096b6b17a66c508ab5f309811c22620d76ab3a1a39634990dba59f54272a802` で承諾側と西回収側の既存ACを確認した。stable4f091f…への採用、Unit9全体PASS、Unit10正式配置ではない。両sceneの実行は別々の検証済み人工入力からで、F9からF4までの自然な連続storyを通してはいない。

回収codeはbank相対JSR BEE4を含むため21に保持し、承諾側の8ブロック/8016bytesを、3入力全てでFFの23:D200..FD49（11081bytes）内へ移設。low address、相対branch、frame寸法、algorithmを維持し、private JSL/JML/table参照61箇所とfallback1箇所だけを明示再構築した。bulk byte置換ではない。両元fixtureのsource再buildは各pinned ROMと完全一致。candidateは回収baseから8252byte差、空間/参照/重複/2MiB guardを維持。

private21:E100→23:E100の承諾判定後、不一致はsaved P/A/X/Yを復元して21:DD00へ渡す。回収側のDD00→D200→E800→BC00と共通hookを保つ。承諾marker5A/20、回収5A/21はそのままで、移設先PBR23へ追従させない。DB01/DP1800と復元、native PEA8014/JML01 thunkのRTS→RTL契約も維持。新しいpersistent RAM/共通hook/状態意味は追加していない。

原版file0CFC94..95の0000→B506は、起床NPC用group18/type0Aの画像参照として明示保持した。WSC対応wordと一致し、既存SFC06EA00..06EBFFの512bytesをnative loaderが読む依存で、試験入口のwarp/flag細工ではない。一方、承諾の130 WRAM endpoint初期化と通常Y→Bによる画像再読込はharness側の人工条件として分離し、ordinary map-entryを証明したとはしない。

同じcandidateで承諾1695frame/337wake/344departure/22publication/late B8一回、西回収952frame/480鳥/13人物06、両exit0/診断0。回収は入口state一回だけで、9つの選択済み86・遅延返却・後段台詞/外側一歩・原版map15復帰とparameter復元を維持した。15件の実acceptance-miss→DD00でA/X/Y/P/D/DB/SP/emulation、live caller stack、6byte slotが一致。承諾の自然な非対象gate14件もE800経由でframe保持。回収final全128KiB WRAM/OAMは先行版と完全一致し、dead stack除外は使わない。承諾5場面と回収3場面のPNGも各先行版とbyte一致し、実speech/formation/後段台詞を目視確認した。承諾全WRAM同一や全device/波形同一は主張しない。

公開用metadata `UNIT9_MAGIC_COEXISTENCE_2026-10-05.json` SHA `fc32c5ac35bc351a4492b496a7e37e3820e10d744e8e99607a4fe10faf0e13f0`、private完全checker SHA `dfa2474b1a802eea1605e0dd837657c831930629d04fe69028f2106e9a6e3cd2`。normal/-O/親検査一致、公開選択field/元hashも親側照合。tools11本 `tools/unit9_magic_coexistence/`。verify.pyは --stable/--original/--base/--wsc/--work/--acceptance-reference/--return-reference/--output を明示し、baseは5bf9ac…、参照は元承諾e3cdbf…と西回収continuousを使う。prepare_return.pyは既存のpinned observerを組み合わせ、実行済みROM/observer/helper/configを出力path正規化後に再構築できる。最終portable化後は保存検査を行い、追加runtimeしたとはしない。ROM/state/raw RAM/audio/画像はprivate保持。

未完はordinary mapload/右入口/必要な中断・再訪、剥奪SE選択/明滅接続、自然story、Unit7拒否状態判断。共存化によってこれらをPASSへ変更せず、回収後段の別EF/flashとblue particleは未採用のまま。剥奪側のユーザー採用明滅方針は維持し、その接続を未完として扱う。

## 2026-10-05：active bank23のreset→既存保存LOAD（16診断を保持）

共存ROM2096b6b1…を変更せず、最初の起床中にconsole resetし、既存slot1をnative title/file/YesでLOADする限定ACを確認した。frame987の23:EFA1で0Aは立姿、40byte局所frameのcount2/R53、SP1ED8/DB01/DP1800、scope5A20/B8B9=1D。そこからreset要求一回。原版clear routineは988と1217の二回通るが、console reset二回ではない。最初のclear終端999でFF00..FF41は0。preview3回とactual LOAD1回を区別し、actual1434→1435の後180frame、計1615で終了。

元の8192byte SRAM `130f59429e83052c02eb10e7f6ef0192eddce77df59f2b5807b4784c5065b1f1` をそのまま使用し、map02/42:56、B8/B9=0/D、所持品/装備/field BGM10を復元。native曲10のsequence/driver/fixed BRRも既存証拠と一致した。owned controller再開/演出完了/late B8更新/SAVE/SRAMwrite/報酬/storage/新戦闘は0。通常のcleared-scope dispatcher23:E100は6回・93命令を実行し、旧scene再開とは区別する。SRAM変更なし、CPU/device/全dead stack同一や自然storyは主張しない。

初回はbank23の広い範囲を数え、この正常dispatcherを誤拒否したobserver-AC FAILとして保存。sourceでowned controller/continuationを限定した一回の訂正runで閉じた。両exit0だが16診断があり、歴史的reset/LOADのaddress・順序と一致する例外として保持し、全体cleanや原因解消とはしない。追加cold-title対照は必要な差がなかったため実行していない。

canonical callbackの失敗記録はpersist/flushしてからerrorとなり、成功run中の失敗fileは0。今後用observerにはfirst-failure保持→callback無効化→emu.stopを追加し、syntax/pure-Lua stub検査を行った。実行済みobserverは別file/hashで保存し、将来のstop pathをnative実証済みとはしない。これだけのための第三game runは行わない。

証拠 `UNIT9_MAGIC_ACTIVE_RESET_LOAD_2026-10-05.json` SHA `a3132ea6c2b56f624046dbc5ef8772a2ab1084560dba11bed7b068ec0da561bb`、84 native artifact hashes/7 semantic negatives、normal/-O/親checker一致。tools7本 `tools/unit9_magic_reset_load/`。check.pyは --work/--acceptance-job/--historical-load/--development-work/--output で保存検査。observer_executed.luaがcanonical実行source、observer.luaは将来error-stop強化版と明示する。承諾130 WRAM初期化/Y→B刷新、保存位置/checksum修正とmapAA warpの既存lineageを保持し、新しいSRAM加工はしていない。実active/復帰PNGを確認した。stable、Unit7拒否/再訪判断、右側/普通mapload、剥奪SE/明滅、Unit10の残件は不変。

## 2026-10-05：原版詠唱音96のsource照合・短い試聴候補

剥奪用83の不採用後、Dark Web85:06/global spell2Eの詠唱経路だけを照合した。caster animation EF→script1E:DBB9→call1E:EA0Fの先頭22 96へ到達するsource鎖を確認。native packetはlinked record type04なら01 96 0F 2F、それ以外は01 96 0F 6F。effect index16の原版row0243C1は335A/3373の2streamを持つ。これは共用し得る詠唱音の使用例で、剥奪専用や最適な音という証明ではない。target animation AFに隣接する22ADを到達音と見なす推測は採用せず、96を別のEF経路で根拠付けた。28 source spans/hashはSOURCE JSONに保存した。

01 96 0F 2Fの一例だけを既存native-driver手順で試聴化。all-wake base4ed5b137…/statebb844447…の未fetch tail互換入口から0B96を実行し、04:8004で元field packet019611F8を確認後、1702の11→0F、1703のF8→2Fという明示test setup2writesだけを行った。原版driver/dataを変えず、要求/return/SPC受理各1、18frame/18pump、00:A0A5/SP1F0Dへの通常復帰、exit0/診断0。実Dark Web戦闘、own-ROM prefix、effect終端は実行・証明していない。6F側packetも未試験。

捕捉SPCからinstalled libgmeで2秒/32kHz/stereoを出力、peak12830/gain1。初期割当voice6/7以外を試聴時だけmuteするが、終了後のBGM再利用を含み得る。mapped-register正規化とtimer/DSP内部位相の再初期化があり、純粋なSFX分離やMesen bit同一録音とはしない。WAV SHA `3d247da6520b0f5fb55b57548993447cc4a795585826d32e485360c30de50157`。聴感確認・剥奪用採用・scene接続は未確定で、既に選択済みの回収86を置換しない。

`UNIT9_MAGIC_SFX96_SOURCE_2026-10-05.json` SHA `d7e0611ce3ac6d55f7471caaf120044d2f4f254aa8fd9c6f082391894fed7f7a`、`UNIT9_MAGIC_SFX96_AUDITION_2026-10-05.json` SHA `9fe8795a26b2f777516343c8471bc0aec70d00510de34f63341467aab86bf25a`。normal/-O/親checker一致。tools4本 `tools/unit9_magic_sfx96/`、check.py --work/--base/--original/--source-contract は保存検査、render.pyは捕捉stateからprivate auditionを生成する。ROM/SPC/raw audio/WAVはrepoに入れない。現在共存candidate2096b6…/stable4f…とも変更なし、Unit7/Unit10境界も不変。

### 同日：剥奪用96の人間選択

候補96の上記WAVに対し、ユーザーは「良いね。これで進めて」と返答した（Slack1791197190.830809。直前の質問は原版Dark Web詠唱音96を剥奪に使う試聴評価）。剥奪用は原版packet01 96 0F 2Fで進め、既存の明滅へ限定接続し、CPU/statusと音parameter/BGM復帰を検証する。音源/曲の調整はしない。前節とAUDITION JSONの「未採用」は技術capture作成時点の履歴で、この人間選択が現在の方針。まだsceneへ接続済みとはしない。回収86とUnit7/Unit10境界は不変。

## 2026-10-05：選択済み剥奪96とnative暗転を承諾sceneへ接続

共存candidate2096b6…をsource再buildし、八種のnative消去の直後、既存Mage hide/0174/喪失台詞の前に単一cueを接続した。元subsetにはEE/EF要求が既にないため、旧placeholderとの二重発音ではない。ユーザー選択のpacket01960F2Fとnative0F F1/14 01/0F F0/14 01を使う。公式のEE先行・EF/白背景flashを完全再現するものではなく、採用された簡略演出の一往復暗転である。

一時2 MiB候補SHA `d14ee70ab6bc235af365a2818bd96044af78b58f1bb88a33ae509e39c3e47134`。承諾scriptへ10bytes追加し、後続参照をsource再配置。private gateway254bytesと確認済みFF pocketの98byte helperだけを使い、既存saved frame/5A20/mapF9/B8=1/end guardを保持。helperの12bytesはstack寿命で、原版04:8004呼出し後にrequest parameter pairとCPU/Pを復元する。共通hook/new persistent RAMは0。回収codeへの差は既存承諾end operand2bytesだけで、回収86/鳥のmatrixは再走していない。既存の原版graphics descriptorは保持し、今回baseから原版域への追加差分はchecksum4bytesだけ。guard失敗の自己loopはobserver/capで停止する未到達debug経路で、一般的な安全fallbackとはしない。

候補と同じ暗転を残した無音controlは、ともに1725frames/exit0/診断0。frame925でgame codeから要求・native ack、926でSPC受理を各一回確認し、observerによるaudio writeは0。CPU/P/全live caller stack、1702/1703、1705/1706/1707を復元・保持した。943で全面黒、964で元画面へpixel完全復帰、39frames/CGRAM保持/write0。続く337wake・台詞・344departure/22publication・late B8一回・caller復帰を保持し、自然な非対象委譲16件でABIを確認した。終端までBGM10の継続と75 music KON、効果event最終979/終端1725、SPC8F=0を確認。波形一致や新たな聴感評価ではない。

pairの8画像はbyte一致し、最終128KiB WRAM差は1701のinactive request ID96対83の一byteだけ。1700は0、parameter/cacheは0F4Fである。旧1695frame版との比較では5画像の40/44/220/56/56pixelsと最終WRAM50bytesが異なるため全差を記録し、時間差だけで原因を断定しない。装備・袋・hero・全actor座標・B8は旧版と一致し、旧版とのpixel/device同一は主張しない。

`UNIT9_MAGIC_CONFISCATION_CUE_2026-10-05.json` SHA `23b8448574cd2ad7412a5b2656fdbf0e6ad876467ed7939d81aee42f58b53f1f`、full saved checker SHA `768cc8a0da71b82c98a89d116fd6a304dc9eee65da8eabb70ba9c7c9e69846ca`。normal/-O/親検査一致、10 semantic/4 input negatives拒否。portable source7本はtools/unit9_magic_confiscation_cue/。check.py --work/--base/--stable/--original/--wsc/--reference/--outputで保存検査し、baseは2096b6…、referenceは同base承諾実行。run.pyはさらに既存--acceptance-job/--core/--runner/--out/--sideを指定する。最終guard強化後のsource再buildは実行ROMに一致し、observerは実行時から不変。130write人工endpointとY/B刷新のlineageを維持し、自然story/ordinary mapload/全中断の証拠へ拡張しない。stable4f…、Unit7拒否/再訪判断、Unit10別承認は不変。

## 2026-10-05：右岸への通常接触と同版の右側回収

剥奪cueを含むcandidate d14ee70…を変更せず、右側の未実行分岐を確認した。まず歴史的4164ebのB8=2乗船state（SHA `457cbe32f4d51549235cab1dac66edf28ea2d68d120c57ece3a74eec1c2bc9c7`）をloadし、128KiB RAMとCPU00:893E/SP1F12を照合。これはnative1206待ちの途中で、idle境界ではない。無入力で予測した01:80CE/SP1F1F/A0010/X0000/Y0032/P23/D1800/DB01へ戻った後に入力を開始した。使用native code/地形の一致を先に確認し、途中RAMやPCを調整しない。

保存map planesと原版F4 propertyを根拠に、船1D:30→1D:45→43:45→43:30の80tile海路を通常入力で移動。全海路は上層00/水面61・63、上陸先42:30は実証済み西岸1E:30と同じ空いた緑地で、42:31の松明を避けた。738frames/exit0/診断0、42:30へ上陸して船43:30へ右向きA、native NPC_CALL01:C0D6/X0072のresolver前で保存。map planeは既存保存RAM由来で、原版から新しく展開した地形ではない。最終23通常actorのflags/motionは全0、既存kind/eventを保持。入口取得の上限900frames/120秒、ROM変更/試験側RAM書換え0。

この入力の袋には26/E0/E1/E2/E3/E6/E9が一個ずつ既にあり、空き55recordsだった。歴史的な人工B8=2の条件としてそのまま保持し、旧西側の空袋期待値を流用しない。取得state SHA `1ebd9044e8ccbbafe589d70b87c7c501c537e4b9089f525d43af373145ae3b3f`、RAM SHA `b0cbd6a99af5e5fc2ec75bb402279991d9535bad23af46846157f6a688c40322`。

その同版stateから別の一実行を開始し、途中reload/ROM変更/初期RAM writeなしで右側回収を969frames連続確認。原版乗船で43:30、terrain A4、0F41で44:30、9鳥は480更新で全退場、86の要求/native return/SPC受理は各9。frame516で18writesにより旧7recordsを保持して新9recordsを追加し、合計16/空き46・reserved4bytes保持。これは人工入力での既存挿入処理の結果で、通常剥奪後storyの所持数を16と定義するものではない。

後段453frames、人物06は42:30・settings07・13更新、native30/48の吹き出しが左の人物を指す実画像を確認した。最後の0F41で船45:30、原版0072でmap15/42:4Eへ戻りB8/B9=3D・scope0・原版actor06を再構築。後段の追加86は0。最終BGM10、request parameter/cache0F4F、exit0/診断0/FAIL fileなし。既存observerを右座標/向き・実袋に限定して再合成し、九鳥667更新/後段768/全体1565frames・180秒の上限を保持した。source/controlを変更したROMを作らず、西側/無音対照/海路の再実行もしていない。

証拠RIGHT_CONTACT JSON SHA `8201d14d69c544ce9599793eea67da09c69197fe5be8aece4f95515e3cd8f8e5`、RIGHT_RETURN JSON SHA `ec89075de1de2be5b0f303170e3f8a300b99b369ba8c848413b672a0f77cf2b4`。tools/unit9_magic_right_contact/3本は既存capture.luaをhash pinで指定し、verify.py --run/--source-ram/--outputで保存検査。tools/unit9_magic_right_return/2本は既存unit9_magic_return_speakerの連続composerとnine/tail observer・metadataをpin付きで再利用し、CLIの全入力を明示する。親の保存検査も一致。raw state/RAM/画像/ROMはprivate。右側の接触から帰還までを確認したが、自然な承諾→長いmap間移動のstory、ordinary F9 mapload/再訪、他中断、全体回帰は未証明。stable4f…への採用とUnit10は未承認、Unit7拒否状態判断は引き続き別回答待ち。

## 2026-10-05：native title LOADからF9素材を供給

現在candidate d14ee70…をcold bootし、既存native slot1 SAVEの8192byte SRAM `c229ae82cca90d1d7d170bcdba8c3ab9d282c28aadad0259619ea1676a663cff` をそのままLOADした。旧2cc40a…の承諾後・原版会話終了後に作られた保存で、歴史的人工入口/B8=2/空袋/駐船record F4003056を含む。最新6人scene後のSAVEではない。旧MSS復元、新warp、flag/PC/VRAMへの試験側書込み、Y/B刷新、歩行、SAVEは0。

preview3件（307〜310）と実LOAD1件（457→458）を区別し、実LOAD後180frames・計638framesで停止、exit0/診断0。実LOAD_RETURN時のmapは0000で、保存block復元と後続map構築を区別した。529でmap側01:BD29→01:D18Eを一度通り、menu側01:C170は0。530でdescriptor fetch01:D1A9のX0494/Y C000とword06B5、正しいMVN先頭01:D1C0のA01FF/X EA00/Y C000を実測した。旧menu observerのD1C1指定はoperandであり、直接のMVN入口証拠には使わない。この訂正で過去のmenu経路/pixel/staging RAM比較を撤回するものではない。

531→536のnative01:D169→D18D転送により、7F:A000..DFFFの16KiBがVRAM byteC000..FFFFへ届いた。standing素材の7F:C000..C1FFとVRAM byteE000..E1FFは、原版file06EA00..06EBFF/512bytes/SHA `037b6e919a54841d27fe0685e033a5844459c72aae651f168a3f74e0d48bd85d` に転送後・最終で一致。最終F9/75:4A/B8B9=2Dのfieldとdepth/mode/scope0を確認し、全captureとbacking save fileのSRAMは入力にbyte一致した。

`UNIT9_MAGIC_F9_NATIVE_LOAD_2026-10-05.json` SHA `3ef534573e866fc047f18ff62a3f8796f2b334f2a7b50b5abd0a3f31a5f7b0b1`、35 artifact hashes、normal/-O/親保存checker一致。tools/unit9_magic_f9_load/のrun.pyは --rom/--sram/--original/--capture/--core/--runner/--out を指定し --prepare-only 後に --prepared-run で一度実行、check.py --run/--output は保存検査。上限750frames/120秒を固定し、延長/再実行なし。READMEのcurrent statusだけを最新限定成果へ更新し、履歴はここに保持する。

このPASSは「既存保存からのnative F9再構築が必要なstanding素材を供給する」という条件に限る。旧SRAMの寝た6人/Mageの表示を正しい再訪仕様とはしない。一方、その古い保存画像だけで最新の実退出後SAVEも人物復活すると断定しない。次の未確認は最新承諾endpointの通常field/menu/SAVE/LOADでの人物状態伝播。Unit7拒否/再訪filterの変更、自然story/隣接map入口、stable採用、Unit10は別境界のまま。

## 2026-10-05：最新の6人退出後stateからnative SAVE→LOAD

旧保存での寝た6人の表示と区別するため、現在d14ee70…候補の実承諾・剥奪cue・6人起床/退出済みendpointから一回だけ継続した。same-ROM MSS SHA `150e55334aeef547945f802d2cf717f6114a4169018156f4167f9d768a3c7843`、RAM SHA `842910f56c9aafa93cb3faf3eb12a2c875a4b25c6b7a908d775e67b5de05bd0b`。元の130write/Y/B初期化の人工lineageは維持するが、今回のROM変更・試験側ゲームRAM write・新warp・歩行は0。原版caller epilogueから01:BEC9へ戻り、18FD C0→00だけの差を確認。120framesの無入力fieldで6人の8080座標とB8/B9=2Dを保持した。

native slot1 SAVEは607→609に一回、menu preview LOAD6回は一時WRAM交換として別計数。B/Bで783にmenuを抜け、784の01:C170 graphics刷新後も900まで6人は非表示だった。900にreset一回、title preview3回、actual LOAD1356→1357、以後180framesで計1537まで実行。LOADで新SRAM0800..09FBがWRAM1000..11FBへ一致し、座標12bytesを00→80へ戻す原版MVN00:8850を確認（write callbackのPC8853は次命令）。最終00:893EのfieldでF9/75:4A/B8B9=2D、scope/depth/mode0、空袋・六人不在を画像とRAMで確認した。上限1700frames/240秒、追加runなし。

重要なのは保存座標の維持である。LOAD後の人物定義は原版settings00/kind68/event02A8へ戻るが、8080座標で表示されない。原版full-record01:CFBD/compressed-FE01:D0BFのDP80/BMIはrestore条件で座標書込みを飛ばす。実捕捉1880=82と結果が整合するが、そのbranch自体を別途instrumentしたとはしない。F9元6recordの00/0F無条件定義は不変なので、fresh-mapのWSC C0=2除外条件が成立した証拠ではない。

raw observerのCF0D「FRESH」/CF1B「RESTORE」は同じrecord passの入口とFF終端を誤って命名したもの。record_loads=2は二回reloadではなく一passの二観測点として訂正した。1429のfieldラベルもgraphics MVN途中なので、安定fieldの根拠は1537のCPU/画像とする。write journalは記録されたaddress範囲だけで、mirrorを全正規化した監査ではない。

新8192byte SRAM SHA `3a98683e77af1df6eeee41112f1b25b48768c8869e5cdf06e8a4b46cbf7304a7`、slot1 checksum6EDD/terminatorCDCD。5094 native writesは607..609だけ、slot2/3は不変。SAVE直後・以後のcapture・最終backing fileがbyte一致し、元private入力は上書きしていない。exit0だが未初期化read30件を保持する。log全byte/SHA `02c58be2580d7be2ec74a4d9766b7dd6d99b4f8ef15ded0bba9652ab1c44e30c` は歴史的stage2_slot1_target/originalと一致。canonical active-resetの16件とは異なる系列で、共通原因やdiagnostic-freeとは主張しない。

`UNIT9_MAGIC_ACCEPTED_SAVE_2026-10-05.json` SHA `5b851add58dffee99d9876c171e5c3b34e3e8509bad7b5e4e54ddec948fbbf43`、normal/-O/親保存checker一致。tools/unit9_magic_accepted_save/3本は、実行後にwrapper/checkerの環境固定pathを明示CLIへ整理した公開版。run1のobserver/config/helper・runtime artifactと旧private evidence49389fb2…は不変で、別directoryのprepare-onlyがROM/observer/helperと出力先だけ正規化したconfigを再現することを検査した。追加native実行0。check.pyは --run/--prepared/--historical-evidence/--old-slot1-target-log/--old-slot1-original-log/--canonical-reset-load-log/--output を指定し、他のprivate inputを別配置にする場合も個別CLIで明示する。

現在sceneからの通常SAVE/menu復帰/title LOADでの非表示維持を限定確認したが、隣接mapからの再入場、拒否と承諾を分けるpersistent条件、自然story、最終回帰は未解決。新flag/filter実装は行わず、Unit7の保留判断とUnit10別承認、stable不変を維持する。

## 2026-10-05：拒否・再訪は既存B8を維持し、限定的な差を残す

ユーザーは拒否/再訪の不整合について「残しててもいい」「どちらでも大きな差はない」とし、見直しを裁量委任した（Slack1791207161.529459）。石の再消去・重複返還・進行不能の具体影響を先に調べ、変更を小さくする方針で評価した結果、**新しい拒否flag/filterを作らず、既存B8=0〜3とsave互換を維持する**。残す差は人物の再訪表示と、B8=1の拒否後も条件を満たせば提案を受け直せること。WSC C0による拒否の不可逆性と完全一致したとはしない。この特定問題の判断待ちは解消し、Unit10の別承認は維持する。

current d14ee70…の実物で、提案gateはB8=1/八石/空き9、船接触と返還はB8=2/空き9と既存native条件を検査することをsource照合した。B8=2/3は追加剥奪のgateを通らず、B8=3は追加返還を通らない。容量不足はB8=2のまま無授受となり、空きを作れば再試行できる。元のF9 Mage/6人recordは00/0F、AA|2は選択前なので拒否結果の代用にはしない。

委譲先の原版02D0/03F9/03FA/0174・台詞子eventも不変で、追加の石消去を含まない。02D0のcommon1E16は消去1E15と異なる。1D:C06A→D719/C08FはRAM1125をROM09:BC60+2×10F5のthresholdと比較し、成立時だけ10F5更新とD455の原版flag更新を行う。会話ごとの無条件加算ではない。今回のindex2/counter50/threshold64では不成立。原版の条件付き進行処理自体は残るため、全条件で会話の副作用が0とはしない。

最小runtimeは既存の拒否後field MSS `bd8cdd63735087b3e05bba87c85d0f2b4743745f820636a179b55ae18c435d10`／RAM `11f590341e018223beeff83ba2d639b1cd875c2a185da9214be475ed14977962` から二件だけ。old4f…とcurrentのnative復帰codeを照合し、全WRAM/CPU一致後、00:893B/SP1F12から01:80CEへ自然復帰して通常Aを使った。fresh-map移動そのものは実行せず、B9=D/hero75:4Aの準備field条件である。
- 再拒否：初期write0、choices2/2で再提案一回・再拒否、639frames。Mageは75:49に残る。
- 完了相当：初期10F9の1D→3Dと空きrecordのE8:01追加という3writesだけ。原版の第2選択source1B:CF5Dから03FAへ進み、595frames。九石を保ち、原版処理でMageは7F:7Fへ隠れる。

両exit0/診断0、NPC_RETURN後60frameでnative field復帰、scope/depth/request-valid0。袋・装備・B8/B9・AA/AB・10BC・10F5・1125・flags40..9Fを保持し、common15/item writesは0。選択write journalはAAAB=2Dと10BC=00の同値再書込みだけ。全mirrorの書込み監査ではない。上限各1200frames/120秒、再試行/ROM変更/全scene再演0。実proposalと最終画像を確認し、normal/-O/親保存checkerは一致した。

証拠 `UNIT9_MAGIC_REVISIT_RISK_2026-10-05.json` SHA `b45f914aa975d5ef84878923e336cae01bc5a82c606842af708a90fa5a57a99c`、portable tools4本はtools/unit9_magic_revisit_risk/。run.py prepare/executeはROM/old-ROM/original/state/RAM/core/runner/capture/case/workを明示し、check.py --run/--reference-ram/--outputは保存検査。今回の再開では最新private作業directoryが見つからなかったため、残存pinned入力とmain5965…のsourceから5bf9…→2096…→d14…をoffline再buildし既知SHAへ完全一致させた。過去の欠けたruntime state/evidenceを復旧したとはしない。

二例を一般的な安全保証には広げない。特に追加提案gateはB8 high nibbleを検査する一方、承諾choreographyの後段は固定の全byte1Dとhero75:4Aを要求する。任意B9/接近位置からの承諾は既存PoCの通常入口統合制約として残り、今回の拒否方針で解決したとはしない。自然map間story、必要な最終回帰、stable採用/Unit10も別の未完境界である。

## 2026-10-05：独立B9を保持し、対応外接近の取引開始を防止

旧d14ee70…の提案gateはB8 high nibbleを読む一方、承諾後段5箇所は全byte1Dとhero75:4Aを要求していた。原版00:818Aは10F9を00へ初期化し、B8 setter00:C7BDはB9を保持するため、Dを通常入口の前提にはできない。また原版人物接触01:8930/94CC/943C→01:C0D6は75:4Aだけを入口としない。石消去後の狭いguardに頼ると通常入力の取引とscene条件が食い違う。

限定候補SHA `dffec46b679344bf0a3c170e2daa4213f462f54567e65da5461ad7047e0b876c` は5比較をB8 maskへ変更し、提案前のM8 long X/Y検査でhero75:4A以外を原版へ戻す。旧gate148bytesの先頭4/後続144は不変、22bytes追加。prefix増分4bytesに合わせ520byteのframe素材を23:F440→F444へ移し、13pointerだけ+4。計32bytesの拡張先は全FFを検証し、重複/範囲guardを保持。common hook、新RAM、stack depth、save形式、回収実装は変えず、原版域の追加差はchecksumだけ。normal/-O offline buildはROM/metadata一致。

入力は既存拒否後field MSS bd8cdd63…/RAM11f59034…で、原版codeと復帰frameを照合し通常Y/Bで旧素材cacheを刷新してからA/choices2→1。B9=Dはsetup0、B9=0は初期10F9の1D→10だけ。両1603frames/exit0/診断0、8石消去、96一回、39frame暗転、起床337、台詞、退出344、late B8 setter一回、原版callerとfield60まで到達。終値2D/20、音parameter/cache、live stackと指定保護範囲を確認し、normal/-O保存checker一致。12組の同時点128KiB WRAMは10F9一byteだけが異なり、12組のPNGは完全一致した。全背景人物不変や自然storyを主張しない。

初回Dはpost-loss opcode12の通常Aをobserverが送らず850frameでFAIL。原版00:DD14/22:C2B4の零入力待ちを確認して2frame Aだけ追加し、同ROM/state/上限の一回再試行を行った。旧FAIL/observerは保持。B9=0の保存checkerはsetup前RESTOREDまで0を要求したため一度FAILし、元1Dの来歴とsetup以降の0保持を分けて訂正した。native再走はなく、RESTORED1D、適用後10の126境界/20の8境界を確認。

側面は74:4Aの松明を避け、75:4A→75:4B→74:4B→73:4B→73:4A→73:49→74:49の通常6歩を各移動drain付きで確認。初期write0、actor06/event02D0→choice2→gate拒否→原版03FA→field60、702frames/exit0。追加提案・石授受・B8変更・cue/6人sceneは0。保存checkerはこの局所条件まで成立したが、初期setup.pngが0byteでFAIL。後段画像は非空で実見した。2824件の未初期化read診断はアドレスだけを持ちframe/PCがないため、発生時点や新コードとの因果は未確定。初期RAM/CPUはpin一致、同一exec-only helperによる一度のcaptureであり、空PNGを成功へ読み替えず再走もしていない。

証拠は `UNIT9_MAGIC_ENTRY_BOUNDS_2026-10-05.json`（SHA `89de079589d78a6dec23276ccaece82c130e59f6ac29a6f847a1e58ca37d3205`）、再現sourceはtools/unit9_magic_entry_bounds/。任意B9はsourceで独立maskを示した範囲、runtimeはD/0だけ。側面は安全な原版委譲の局所証拠に留まり、保存FAIL/診断を閉じていない。全方向の追加scene対応は正式採用前残件。stable4f…、既存拒否方針、自然story/必要回帰/Unit10別承認は維持する。

### 側面初動26framesの補助観測（旧FAILを維持）

同じ候補・state・RAM・core/runnerで最初の下1歩75:4Bまでを一回実行し、26frames/5.45秒・exit0/診断0で停止した。上限40frames/runner25秒/外側30秒、step2以降は実行0。restore/capture/各frame/input変更をstdoutへ直接flushし、対象1204..1206/1A00..02の最初のreadだけを記録。runner/coreは不変で、原版入力やゲームRAM/CPUを初期化していない。

setup.pngは258bytesの有効PNG、最初のendFrame後execのPNGは5244bytesで原版fieldを実見。初期WRAM/CPUは元pinと一致した。今回の最初の1206/1204/1205 readはframe0のunwind中、callback報告PCは00893E/008632/0084C7、1A00..02は0084CF。最初のdownはframe9で、これらのreadより後にある。read callbackのPCを命令先頭と同一視せず、旧source候補00895Aを今回の実行PCとして扱わない。

旧2824診断と空setup画像は再現しなかったため、旧診断の発生時点・原因は未確定のまま。上流sourceのstd::endlと同stream markerだけでpinned coreの診断配送順を無条件保証せず、今回診断0を旧全側面caseのclean PASSへ昇格しない。旧証拠/FAILを保持し、追加native再走なし。今回の入力・source・出力hashとportable再現は既存ENTRY_BOUNDS証拠の補助sectionへ記録する。

## 2026-10-05：接触方位guardと原版台詞配置を局所一般化

WSC 0407（0A2512..0A26CD）/0174は主人公の位置正規化を含まない。SFC側にも自動移動を追加せず、原版selected15F9=06・15FA<4・方位ごとのplayer XY一致を提案gateと後段5箇所へ適用した。対応は0→75:4A、1→74:49、2→75:48、3→76:49。SFC01:C1F8..C287とWSC3E4BFE..3E4C48の接触方位算出を照合した。6人の絶対経路は4隣接位置と交差しない。

候補SHA `4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0`。22:C361の30C7だけを同長00FF markerとし、既存private bridgeのexact-source handlerで1293/1294へ30相当値を設定してC363へ戻す。方位0/1/2/3はC7/D8/C7/B8。WSC041F→0421はCE2にも既定配置を使うため上側をC9へ独自補正しない。本文/後続script/6人経路/337・344待機/回収は不変。

private bridgeは23:FDA0、template520bytesは23:F4C0へ移設。gate208bytes、純増code348bytesと定数16bytes、再配置を含む追加所有660bytesは既存FFを確認。旧bridgeは到達不能の履歴として残し、容量/非重複guardを維持した。新RAM、新stack frame/最大push深度、common hook、save形式の変更はない。M16で拒否されるgateをM8の旧no経路へ戻すstubも含め、生成opcodeの1392 guard例、16B9×4方向×5statusの320 layout ABI例、10拒否対照をnormal/-Oで一致確認した。

15FAはnative0F0B/別接触等から再計算され得る。今回のacceptance/0174/6人controllerには0F0Bがなく、scene中のselected・方位・player XY・1805/1806・既存pending/player queueを保護条件とした。Xを方位tableに使った後は既存lookup/outer保存へ復元し、CPU/status/live stackの復帰を確認した。北側の背景cutは追加1tileの静的根拠を確認したが、それだけで北のruntime安全性を主張しない。

runtimeは同じ旧拒否後state bd8cdd63…/RAM11f59034…から各一回、初期10F9の1D→10だけを明示設定し、通常Y/Bで旧描画cacheを更新した。正面は原位置、左/右は松明を避ける対称6歩を全waypointと移動drain付きで実行し、原版actor06/event02D0へ接触。座標/CPU/選択結果の注入は0。正面1586frames、左/右各1722frames、全exit0/診断0。8石消去→96/暗転→337起床→layout handler一回/台詞→344退出→late B8 10→20→原版caller＋field60まで保存checker PASS、normal/-O/親検査一致。全3例でB9=0/接触方位/XY/cameraと既存protected範囲を維持した。

正面台詞PNGは先行版と全pixel一致。左D8と右B8は既存13/0Cの自動上下配置により下側box/上向きtailとなり、両実画像を確認した。これはscene限定の座標供給であり、新しい共通UIではない。上側は74/76:48の松明と近傍壁で短い回り込みが閉じず、中央通路からの別入口側経路も未確定なので実行しなかった。座標注入や長い探索で補わず、方位2のlayout/背景条件はstaticのみとする。

証拠は `UNIT9_MAGIC_FOUR_DIRECTIONS_2026-10-05.json`（SHA `2660d521e3f83aadc486ad38781159cf318893c2321111a6fc39c6b2f4424a2c`）、portable sourceはtools/unit9_magic_four_directions/。旧702frame側面FAIL/2824診断と短26frame未再現は別履歴として残す。新3例のclean PASSは旧原因の解明でも、4方向/自然story/最新候補の全体回帰PASSでもない。stable4f…、拒否flag/filterを追加しない方針、Unit10の別承認を維持する。

### 上側到達の有限source照合と既存定義の残存

保持RAM11f59034…と原版property table19:D700を用い、x6E..7C/y41..55の315tileを通常plane/車両条件・active actor占有付きで照合した。正面成分46tileと上側成分32tileは非接続。正面は75:55→75:56、上側は75:48→75:42→7B:42→7B:55→7B:56という別の南境界へ続く。上側から7B:55までは31歩の地形経路。Mageを無視した2歩の直線は実際の在席条件で使えない。

raw85の青い見た目や高bitを壁の根拠にせず、tile&7Fのdescriptorとnative01:8C6Fの高bit処理を区別した。後者のrequest/plane進行、座標event、部屋外の二通路の合流は未証明。これは静的な地形/占有graphであり通常到達runtimeではない。既存FOUR_DIRECTIONS証拠に図・31歩・source spans・停止境界を保持し、全map到達不能や上側PASSとはせず、追加runtime/ROM/state変更0で区切る。

同時に現4a77…候補のSFC file0EDC80+5×itemIDを原版WSC1D5070からの10recordと照合し、E0..E9の全50bytes一致を確認。既に採用されたE8と他6定義のcontrol bitは現在candidateにも残っている。新たな変更・効果計算の再実験・一般的な回帰PASSではない。

## 2026-10-05：共有dispatchの原版・シェリル接点だけを限定回帰

4方向化が動かした21:E100→旧23:E100/新23:FDA0→21:DD00→21:D200→21:E800→21:BC00の委譲を、前候補dffec46b…と現4a77a19e…で比較した。継承されたdelegateとnative hookはbyte不変。元mapAA approach_targetのMSS0ece419c…/RAM989fd2ff…をpinし、元の06CD warp/七石setupという歴史的来歴を明示。今回の観測側RAM/CPU書換えは0。

原版nearest controlは通常right入力でactor0B/kind45/event0206へ47fに接触し、原版上段選択00から137fに戻り、60f後の197fで停止。各3回の共有chain・26境界のframe/CPU/slot/live stackが一致し、7個の全128KiB WRAMも一致。各wrapperの7byte退避以外のchain内writeはなく、pair間の使用済みstack差も0。金銭/持物/加入の後段へ入らず、bag/進行/partyを保持した。

初回parentは「原版NPCに選択なし」という観測器の誤条件で107fにFAIL。原版1B:9EB2の19 00FF 00FFとevent00FF=1Aにより、index0はreturnへ進むことを確認し、exact slot/index/countだけを許可する一回の訂正再試行を行った。旧FAIL/実行sourceを保持した。未実行のシェリル拒否に対する過剰禁止も、phase01の報酬guard A=0復帰・store未到達を条件に訂正。

そのシェリルparent拒否は215f接触→285f選択→307f下段01→317f帰還したが、共有chain到達0のため377fの観測器終端条件でFAIL。22:BA4Aの19 00FF 0403 10 15 11 15をsource照合し、下段はinline closeへ進む非影響経路と判明した。83byte rootは歴史入力/前候補/現候補で一致。現候補での同じ拒否runは実行せず、このFAILを共有入口PASSへ読み替えない。

必要な接点は上段0403なので、この実行から自然取得したchoice_wait MSS fe70b691…/RAM d1360aaa…（PC00:BADA/SP1F00/scope5A01）を互換入口に使った。保存時点まで共有dispatch未通過、00:BADA・native19・rootとlive stackの参照codeが不変と確認し、通常Aを既存wait+22..23に入力。両候補とも22fで22:BA4D/0403→全delegate境界→21:BC00実行前へ停止した。40f/25秒runner/30秒外側上限で各一回。戦闘02:8000・報酬store到達0、全境界frame/CPU/slot/live stackとsetup/entry/final全WRAMがpair一致、診断0。各run内の使用済みstack5bytesは既存4wrapperの7byte push/popに対応する全値を記録し、pair間差0と区別した。

証拠は `UNIT9_SHARED_ENTRY_REGRESSION_2026-10-05.json`（SHA `4a2490419d1d62fe9e7c95b353864bb82c0b5a05e2f087f87afa1ae77ad3c482`）、再現sourceはtools/unit9_shared_entry_regression/。portable整理は実行後のpath引数化とCLI対象限定で、observer/helperは実行版とbyte一致、追加native実行なし。保存checkerと親側比較は両pair一致。原版会話とSheryl phase5A01のこの接点に限る結果で、全戦闘/報酬/すべての状態/Unit9全体の回帰証明ではない。旧2FAILと元入力の人工来歴を保持し、追加case・ROM変更・stable採用・Unit10は行っていない。


## 2026-10-05：同じ承諾後状態からの通常帰路と回収入口の未完条件

NATIVE_RETURN_TUNNEL証拠の12区間は現4a77…のfront/finalから連続する。通常up/rightと原版の強制移動・階段でF9からF4地表へ戻り、海岸22:31まで移動。原版逃走2回、次マスへの生きた敵占有による入力前停止2回を含む。各MSS/RAM/実行source/runtime hashと復元CPU一致、追加setup0を保存checkerで確認。B8/B9=20、空袋、船記録とscope0を保持する。07の戦闘検出漏れ、09の逃走後field60待機中の再接触、11の3094診断（最初は方向入力前）、12の診断0を区別し、連続診断0や船回収PASSへ読み替えない。checkerは保存証拠の検査であり、単体の全経路再走器ではない。

実ROM21:D353..D563は全actor06..1Cの1400+aと14BA/14F8の残量0を要求し、不成立は21:DA94自己loop。上流resolverはscope/slotを既に変更している。自然mapの現在11体には残量があり、船接触前に停止した。既存ownership開始後のbit40は新しい人物commandと表示を止めるが、原版01:D836→DA0Fは既存補間残量を消化できる。07..0Fを鳥、06を後段話者へ借用し、10..1Cを非表示のまま港map再構築へ進む既存処理と、入口の全静止条件を分ける。取得前に原版停止/残量drainを置く案は未実装で、単純な原版帰港fallbackによる未返却固定は採用しない。

船actor02=1D:30/C0の原因は原版01:ECB6..ECD1の所属判定。入口1009==1015または資源15E6==11B2の場合だけbit40を解除するが、現056F≠06E5かつED10≠DC67。DC67は元の承諾後stateから全12区間に保持され、途中の破損ではない。map1000差は方向/planeのdescriptorであり、この判定では使われない。6個の関連source spanは原版とbyte/hash一致を親側でも確認した。

原版setter01:BD6E..BD95は乗物BFのlow nibble非0のmap更新で、資源15E6を11AE+2×(vehicle−1)、入口/位置を100D+4×(vehicle−1)へ記録。boat3なら11B2と1015..1018の計6byteが契約となる。旧「17項目endpoint」の実比較keysは16個、boat_recordは4byteのみで11B2を含まず、この不足を今回特定した。正常上陸参照clear_green_landは普通Aで離船したBF0/hero1F:30、boat1D:30/入口06E5/所属ED10だが、元の人工B8=2D設定を保持する。旧ROMのstateを未検証で現ROMへ直接loadしない。

現連鎖の途中修正は行わず、承諾前の全6byte明示setupから別試験を構成する方針。既存source・新入力来歴・drain helper安全性と有限ACを先に閉じる。船接触・回収・港帰還は未実行で、完全自然storyやstable採用へ昇格しない。保存state/画像/入力来歴はprivate、repoは選択証拠とcheckerのみ。Unit10境界は不変。


## 2026-10-05：scope前の原版補間drain候補と別の承諾後帰路（履歴：後続で不採用）

候補0f11ff96…は既存private領域だけの局所変更。scope/slot設定前にSP1F02/D1200/DB00・quiet/NMI/IRQ前提と正規pending0004/0041を検査し、actor06..1Cのbit40だけを3byte bitmapへ記録してOR40。原版D836のhidden経路で、既に開始した補間の4byteのうち最初の非0を一回ずつDECする。新command C38D/EF27は呼ばず、座標/status/queue等を変えない。最大Mはactor別の4byte合計maxで1020以下。成功時のみ従来scope設定へ、失敗時はcursorを復元して中立00FFへ戻り、石を返さず帰港しない。1400の非0は待って消えるcounterとは扱わず、取得前に拒否する。

実長はhelper357/362、caller139/147。追加局所frame5byte、sum用一時2byteはnative call前にpop。既存quiet source36byte＋単一NMI18byteという条件下のfloorは1EC1、可視boatを含むD836 CFGの最大19byte＋NMIでは1ED2（既存guard1EA8より上）。source closureと観測時の最大値を無条件の全経路保証にしない。94例の実生成命令検査はnative callをsourceモデルへ置換したoffline結果。旧93例の0 pending条件は正規native0072に適合しないため保存/訂正し、旧候補は未実行。

別帰路試験は4a77の承諾前stateをcode/slot/live stack互換確認後に現候補で復元し、最初だけ船6byteを明示設定（実差2byte）。通常承諾1385f・337起床/344退出/八石消去・B8=2・scope0が診断0で完了。後続の通常トンネル/階段/海岸で11B2=ED10と船の実描画を確認した。10保存区間は後続書換え0、05の3422診断/08の21535診断/04の観測STOPを残す。原版逃走2回後の22:2Fで追尾敵への対処を確認し、船接触前で停止。本人の戦闘強化提案を受け、別fixtureで合法範囲のHP/物理能力/武器のみを補って通常勝利へ進む設計を調査中であり、現時点の強化書込/勝利実走0。敵HP/結果flagやDS/進行/船の直接変更は禁止、自然battlecount/報酬は区別して記録する。

公開source7本と単一drain evidenceはprivate pathをCLIへ移したもので、生成ROM/94例結果/entry-body Luaは準備版と一致。新helperとbodyのnative実行receiptはまだ無く、成功した承諾/帰路をhelper検証へ外挿しない。保存帰路checkerはリプレイ本体ではない。stable不変、Unit10別途承認。

## 2026-10-06：通常帰路の真正接触から九石回収・原版帰港を接続

本人の戦闘強化提案（Slack1791243343.455959）に従い、船所属を承諾前に整合した帰路10区間の終端から別fixtureを作った。fieldの現在/最大HPを999、力と器用さのbase/currentを99、装備枠1をIron Sword04/熟練度0Fとする計10byteだけを一度変更。HP上限は1D:90BC..90F0、能力上限は1D:D7C8..D7D8/947C..949F、熟練度は1D:9307..9326に基づく。94EEのEC0F13は上限0Fの証拠ではなくpointer130Fである。原版actor転送と通常物理action04を使用し、敵HP/結果/進行/石袋/船は注入しない。

14区間の実入力では3体の原版勝利とfield非表示を確認し、金銭105→113→120→135。B8/B9=20・空袋・船所属ED10を保持して原版01:C0D6/event0072へ達した。詳細hash、自然戦闘変化、旧observer STOP/FAILと2858診断はSTRENGTHENED_NATIVE_BOAT_ENTRY証拠とtools/unit9_strengthened_return/check_chain.pyへ保存した。前段帰路の3422/21535診断も解決したとはしない。

**訂正：通常帰路ではdrain helperが必要という推定は成立しなかった。** 通常field01:80CA..8100はD836→D2DC→C384（C38D×4）で新しいactor commandを進めるが、pending4の01:8121..815CはC384を呼ばず、D836/D2DCを続けながら18F7を減らす。delay10hexでは通常17描画passを経てNPC_CALLへ進む。海岸でのM14と異なり、真正接触では全対象のM=0だった。残量最大値や全speed/軸を普遍的に閉じた証明ではないが、このrequired pathで追加helperを実行する必要はなかった。以前の海岸観測から入口loop発生を一般化した記述はこの訂正で置き換える。

helper未実行の01:C0D6/slot1A:E1A2/SP1F14で候補0f11…から4a77…へ明示的に戻した。差分494byteはchecksum4、未実行helper351、未実行caller139のみ。その他全ROM、active code/slot、live return先01:BEC9/814Dは同一。RAM書換え0で実復元を検証し、以後の三つのreturn区間は同4a77…を使用。前段承諾/帰路から単一ROMを使ったという主張はしない。offline94例のhelper資料は歴史として保持し、native採用/成功へ昇格しない。

乗船prefix516framesは480更新、native47=108/4A=9、鳥9体完了後に18record byte writeで九石各1を挿入、SE86のrequest/driver return/SPC受付は各9。NMI/RTI480、IRQ0、追加setup0。prefix後の11frameでCB1F固定期待により停止したが、実待ちはCB1Eのopcode12。原版A3C6のfetchとA3D3のincrementを区別して、その同じstateから4回の零入力待ちと通常A一回を入力した。5frame後のDD14ではA0180/Zclearであり、DD16へ進む原版held-input経路を旧observerが誤拒否した。fresh-edgeのDD1Bだけを正常とする条件を撤回し、保存済みDD14から追加Aなしで405frame継続した。授受/prefix/Aを再走していない。

後段actor06は13更新、native47=12/4A=1、後段台詞・外向き一歩・原版0072・港record再構築へ進んだ。実CF0D評価とBCDE直後の人物数は14。最終AD=8で再filterすると13になるため、後のflagから過去のloader条件を再計算しない。港map0015/hero42:4E、B8/B9=30、scope/context66byte/pending0、九石各1と強化10byteを保持。最終native boundaryは01:C0DA/SP1F14。実台詞/港画像を確認済み。

最後の実行結果は `FAIL_NATIVE_RECONSTRUCTION_AUDIO` のまま保存する。旧fixture由来4F0F固定期待に対し、実入力・三つの終端RAMの1702/1706は一貫して6F0Fだった。原版04:81B8..81BEのA6028E42218606（LDX $02; STX $2142; STX $06）は入力16bit parameterを送信/cacheする。各9SE後の復元もprefix観測で確認した。保存checkerが確認するのは入力値保持であり、PCM同一ではない。最後の8075診断は未解決。元3FAIL・hash・937frames・来歴を保持したread-only評価 `GAMEPLAY_ENDPOINT_CONFIRMED_RUNTIME_DIAGNOSTICS_UNRESOLVED` と区別する。

再現の選択証拠は `research/evidence/UNIT9_NATIVE_RETURN_ENDPOINT_2026-10-06.json`、保存検査は `tools/unit9_native_return_endpoint/`。ROM切替準備receiptは歴史的時点の内容を保持し、実行の成立は後段receiptから照合する。これで準備済み承諾から通常map遷移/通常戦闘/真正船接触/一度の返却/原版帰港への接続を限定確認した。人工船setup・戦闘強化・ROM切替・診断を伴うため、無改変自然story/全入口/全体clean/Unit9全体PASSではない。stable/Unit10境界は変えない。

### Unit9評価への引継ぎ（2026-10-06）

最新の機能終端確認はUnit9研究・統合報告へ提出可能な証拠として扱う。既存ACへの対応表と本人の次工程判断は現checkpoint末尾へ集約。8075診断には同入力の原版対照がなく、原因/無害性は未解決。過去のSAVE境界・共有入口の比較一致で代用しない。明示船setup/戦闘強化/ROM切替・上側未実証を保持し、Unit9無条件完了/診断許容/Unit10承認には昇格しない。
