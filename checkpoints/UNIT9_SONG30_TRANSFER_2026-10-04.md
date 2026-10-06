# Unit9 checkpoint — Song0x30 native transfer/selection — 2026-10-04

現在の進行状態：Unit9研究・統合結果を評価用に提出済み。Unit10の計画実行を承認済み。末尾の実行開始記録とUnit10 PLANから再開し、工程1の留保を維持した工程2への進行を本人が承認済み。末尾とUnit10 PLANから再開する。正式採用・配布は別判断。

**採用済み4声payloadの原版65816転送・明示request seam選曲がbounded PASS。後続の固定payload4声/2loop再生も限定PASS。後続の自然開始/lifecycleも限定確認（診断例外1件）。Unit9継続、Unit10別途明示承認。**

- transfer段階fixtureは2MiB、SHA-256 `8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77`。
- predecessorは`2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`。前段Magic/通常SAVEの既存結果はそのfixtureの履歴として維持し、新fixtureの全ゲーム回帰とはしない。
- hex0x30（decimal48）の未使用slotへdata-only登録。実登録3bytes＋checksum4bytes、追加sequence/length3566bytes。hook0/newRAM0/BRR複製0、既存曲置換0、音の調整0。
- 2回build byte一致、72 builder negatives、4主要native process/17requests/全exit0/診断0、10 runtime semantic negatives、normal/optimized Python verify-only PASS。
- 既存00/15/23/0Dの対照は72 complete artifactsでbyte一致、mask0。原版cache compactionも一致した。

## 確認内容

file118000..118DEDへnative長EC0D＋採用sequenceを置き、024890..024892を000021、024F80..024F83を01000800へ登録。原版04:85B5は格納pointer210000をCPU23:8000へ変換する。これは一時PoC配置でありproduction採用ではない。

原版loader/共通SPC driverを変更せず、cold→30、warm30→00→30→15→30→23→30→30を確認した。原版callerに通常入力で到達してからWRAM1700..1703だけへrequestを明示設定する試験seamであり、SPC RAM/port/PCを試験側から強制しない。自然なbattle routingではない。

native sequence packetとresident3564bytesが採用値に一致。9個のbootstrap block、固定sample、各BRR/relative-loop/tuning/ADSRを検査。coldではsample1/8は4800/587D、warmでは原版cacheに従って別位置となり、論理内容で一致を判定した。same-song30は原版どおり再転送/再始動せずvolume/control requestだけを処理。caller A/X/Y/DP/DB/live stackとSPを保持し、PLB後のN/Zは原版挙動として扱う。最後に通常Bでmenuを閉じfield継続を確認。

metadata開始は04:84C6（静的候補84C5を訂正）。portはDB04の04:2140..2143 callback値で観測し、debug-peekの0を転送データに使わない。初期API探索のtimeoutと2件の原版診断はconfirmedに履歴として保持し、主要4実行の0診断と混同しない。

## 正本・再現

- `research/confirmed/SFC_UNIT9_SONG30_TRANSFER_2026-10-04.md`
- `research/evidence/UNIT9_SONG30_TRANSFER_BUILD_2026-10-04.json`
- `research/evidence/UNIT9_SONG30_TRANSFER_RUNTIME_2026-10-04.json`
- `tools/unit9_song30_transfer_fixture.py`
- `tools/run_probe.py`
- `tools/unit9_song30_transfer_probe.lua`
- `tools/check_song30_transfer.py`

各portable command、input/source/runtime hashes、cold/warm条件、packet/metadata/ABI検査とnegative controlsはconfirmed/JSONに記録。toolsは標準Pythonと既存runtimeで動く。ROM/SPC/MSS/raw RAM/packet/PNG/runtimeをrepoへ置かない。所定の新規workへ生成し、保存証拠はfixture/checkerの`--verify-only`で確認する。

## 転送時点の次候補と承認境界（後続結果は下記）

固定payloadのnative SPC側4声/control/pitch/KON/KOFF/2回loop復帰は下記の限定範囲で確認済み。当時の次候補だった自然なシェラハ戦開始・終了/逃走/再入での選曲とfield音楽復帰は下記の後続結果へ進んだ。音色・tempo・balanceの追加調整、推定8声化、既存曲置換はしない。差異があれば原因と採用済み音への影響を報告し、勝手に音を変えて合わせない。

長いdungeonの逐次歩行はユーザー指摘で停止済み。Magicの正常map間伝播・連続story・全actor演出、他party/入口/中断、production legacy RAM変換、全体回帰は未確認のまま保持する。今回の転送PASSで完了基準を緩めず、Unit9全体PASSとしない。Unit10最終実装・最終配置・BPS releaseは別途明示承認。

推奨：GPT-6.1 Sol / High。原版driver観測と固定payloadの比較を優先し、新しい音の設計や不要な探索へ広げない。

## 後続：固定payload native playback（2026-10-04）

固定payloadのnative再生もbounded PASS（2026-10-04）。8,000frames/exit0/診断0、4声の5,107segments・812controls・2,278 DSP KON・1,997 ties・368 rest releasesが一致し、各声の原版F1 loop returnを2回確認。21 semantic negativesとnormal/optimized verify-only PASS。ROM変更0、9bootstrap blocks/sequence/sample不変。準備済みfield＋明示request seamであり、自然なシェラハ戦選曲は次工程。

2回目のloop returnは約125.827秒、採用native timing modelとの差は最大4.64ms。静かな既存field endpointをloadし、通常Yが原版04:8004へ到達した時だけ1700..1703を01/30/0F/00へ設定、通常Bで閉じる。SPC/port/PCは強制せず、実SPC opcode・pitch・DSP writes・F1 back edgeを観測した。元stateの人工lineageは維持する。

cold titleでは約93秒/frame5603で原版次曲へ移るため2loop不足。そこまでの1loop prefixは一致し、原版上位voice SFXはmusic4声を奪っていない。約62msのtiming差はscene動作として区別。coldと途中field試行は手動停止で完走PASSに含めない。初期180frame API探索はexit0/診断3060、主要fieldは0であり原因修正を主張しない。

正本：既存confirmedのplayback追記、`research/evidence/UNIT9_SONG30_PLAYBACK_2026-10-04.json`、`tools/run_song30_playback.py`、`tools/unit9_song30_playback.lua`、`tools/check_song30_playback.py`。新たな聴感承認/PCM一致、自然battle routing、全ゲーム回帰の主張はない。この後の最小選曲接続は下記の範囲で確認済み。Unit10境界は不変。

## 最新：自然なシェラハ開始/lifecycle（2026-10-04）

自然なシェラハ開始選曲/lifecycleを限定確認（診断例外1件あり）。通常A→承諾で曲30、勝利1D→field10とE4一個、通常ID7D逃走→field10/非報酬、敗北12→init/title18、逃走後再承諾で30再始動。新296-byte wrapper/newRAM0、original追加差分call先bank1byte＋checksum4。2MiB候補SHA-256 `737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248`。

original VM call1D:D39Cのtarget04:8004→24:8004。nativepending-origin/所有event/scope5A04/VM top80BC/start request一致時だけ1701の02→30を行い原版serviceへ委譲。前置8C/top8085とfield復帰/top807Bは不変。元1703の4F/6Fを保持。原版VMがA上位にtarget address上位を残すため80xx配置を使いfull-width ABIを保つ。24:8004は検証済み空きpocketの一時PoC配置で最終配置採用ではない。

59完了実行、57native services、21候補/前段guard対照、decline/idle66artifact完全一致。7 modeltest methods/645cases、18 evidence negatives、normal/-O saved検査。主要17実行は診断0。scope不一致guard（FF11=05）の候補1本だけ1377診断、前段0。初発00126F等でPC/timestampは現logにない。機能境界のCPU/live stack/保護WRAM一致と区別し、未解決として残す。victory/escape/defeat/revisit最終WRAM残値差は全件列挙、転送時間による可能性と因果確定は区別する。

初期mapAA stateは既存native06CD warp＋approachのlineage。新warp/長い歩行なし。勝利は非zeroHP50/max40000、逃走は初期耐久/stats/RNGの明示fixture。主経路music request/PC/結果/B8/E4は強制しない。通常曲02対照は同dispatchからcontextを除いた限定比較で、自然な通常敵接触ではない。歴史的parent backup/全story/他party入口/中断/全体回帰/production未確認は維持。

正本 `research/confirmed/SFC_UNIT9_SHERAHA_MUSIC_ROUTING_2026-10-04.md` と3 evidence JSON（BUILD/CASES/RUNTIME）。新source4＋独立test1。その後の単一guard診断追跡は下記で区切った。広い診断掃討やUnit10には進まない。

## 診断追跡の区切りと次工程

単一scope不一致guardの診断追跡は3組/6fresh実行で区切り、全て0件。候補34/前段29個の比較可能な過去境界artifactがbyte一致。過去1377件の全address/orderはoriginal VM読取り3、wrapper6、保存境界/非同期stop後1368へ対応。診断access metadataはLua state復元を跨いでも0のまま、debugger初期化clock依存のenable条件をsource/局所binaryで確認した。ただし過去runの初期clock/enable flagは未観測で原因未確定、wrapper欠陥/修正/診断解消は主張しない。ROM変更0、元1377例外を保持。 300artifact hashes/8negative controls、normal/-O検査済み。正本追記と`research/evidence/UNIT9_SHERAHA_GUARD_DIAGNOSTIC_2026-10-04.json`を参照。

その後、曲30が自然開始したSheraha戦中のconsole reset→既存保存のtitle/file/Yes LOADを下記の限定範囲で確認した。保存field BGM復帰、旧context非復活、報酬なしをACとし、保存dataの新規改変・全slot/B8全段の繰返しはしない。初期state/既存SRAM lineageとactual LOADを明示する。自然fullstory、他party/入口、Magic連続map/全演出、production/最終回帰の未確認範囲は変えない。

## 最新：曲30中reset→既存保存LOAD

曲30実戦中のreset→既存slot1のnative title/file/Yes LOADを候補/前段一組で限定PASS。各638frames/exit0、3preview＋actualLOAD1回、曲30/02→boot21→title18→保存field10、map02/42:56・B8/B9=0/D・所持品装備を復元。旧contextはLOAD前に消去し、その後180frames非復活。SAVE/SRAMwrite/報酬/storage/新戦闘0。 ROM/savedata変更0。原版入力と既存SRAM130f5942…をそのまま使用し、以前の位置/checksum修正とmapAA warp初期lineageは維持。378artifact hashes/26paired boundaries/14semantic negatives/全14audio return ABI、normal/-O検査済み。LOAD4回の差はusedstackだけ、最終差usedstack50bytes＋nativecall bank16B5。両実行16診断を保持し全体cleanとしない。正本追記と`UNIT9_SONG30_RESET_LOAD_2026-10-04.json`参照。

次は既存Unit9の未確認入口/中断/保護条件をsourceと現在証拠で照合し、自然に必要な未検証経路を一つ選ぶ。failed LOADからlive overlayへ戻る条件はrequired-path到達性が前提であり、到達性未確認の人工経路を無条件に新ACへしない。既存SAVE全slot/B8全段や曲2loopを反復せず、Unit9完了基準は変えない。Unit10別途承認は維持。

## 最新：真正な2人partyの第2member石gate

2人partyの第2member装備石による通常入口を限定PASS。原版ホーク加入が全128-byte member2 recordと人数1→2を初期化。その後の明示fixtureでE0だけをbagから合法な第2member指slot00CFへ移し、通常シェリルA→classifier1→二択→中止を確認。E0だけ欠く対照はclassifier0→原版会話。 scan X008Aで00CFのE0を発見。候補/原版＋counter-helper対照はnative00:980C CPU/live stack/保護WRAM一致、usedstack15bytes差のみ。主要3実行exit0/診断0、both128-byte members/bag128/人数2/B8B9/42:56保持、battle/storage0、context/scope/FF41閉鎖。cancelのqualification helper entry1は報酬付与ではなく、bag不変/storage0で非付与を確認。normal/-O/8semantic negatives、172artifact hashes確認。ROM不変737e6f…。

初期LOAD位置fixtureのlineageとbag7石は継承。加入は原版0204→0232→0230、00:C3A7 record初期化/00:C3E4人数更新。準備の拒否development runを成功加入に数えない。E0の装備移動は明示初期setupで、native装備menu/recalculationやitem取得の証明ではない。E9は指class不適合で実試験には使っていない。加入と3主要casesを合わせ6 retained runs、全exit0/診断0だが過去例外は不変。

正本 `research/confirmed/SFC_UNIT9_SECOND_MEMBER_GATE_2026-10-04.md`、evidence `UNIT9_SECOND_MEMBER_GATE_2026-10-04.json`、toolsは既存run_probeを上書きしない`tools/unit9_second_member/`。このcaseは閉じ、全party/全map/戦闘/SAVEへ拡張せず、次は残る実required-pathと証拠を小さく照合する。Unit9全体PASS/Unit10承認はしていない。

## 最新：Emerald E8の公式装備定義・native転送

Emerald E8の公式定義08→18を補完し、通常head装備→原版再計算8000→native battle actor転送を限定確認。前段737e6f…からE8/file0EE108とchecksum007FDC/007FDEの3bytesだけ変更、2MiB/追加allocation0。新SHA-256 `2f6ae88efc1bdc399c0520022aeb2f69e1e210b47aca4466c0a8fa4bde1f631f`。 WSC0x1D5098の1800800000と一致し、原版BE定義とも一致。class08は原版00:A837のBIT08/AND07/selected armor indexでheadと確認、fingerではない。初期bag128bytesだけを明示設定し、装備/耐性/進行は注入しない。実menuが0045へE8を移し、原版1D:D60F→00:E0F3が0069=80を書込み、通常A/承諾のbattle入口が16069へ転送。

6menu＋4battleの10実行exit0、独立build一致、normal/-O/180artifact hashes/8semantic＋3builder negatives。E8 menu全WRAM差は0069と13C9、battle差は0069と16069のみ。BE menu/battleとbag-onlyは全WRAM一致。BE修正側battle1本に24,152未初期化診断、他9本0。診断原因不明を保持し追加掃討run/全体clean主張なし。

正本 `research/confirmed/SFC_UNIT9_EMERALD_E8_2026-10-04.md`、JSON `UNIT9_EMERALD_E8_2026-10-04.json`、tools `tools/unit9_emerald_e8/`。初期所持fixture/1member/mapAA歴史的warpを維持し、native取得/効果名/damage同等/全効果は未証明。音楽/helper/他装備byteは全て前段不変。

残るE0/E2/E3/E5/E6/E7も公式WSCに対する0x10差分を確認したが、technical factsと変更採用を区別し未変更。READMEの対象カテゴリだけから6件一括の細部採用は推定しない。次は既存Unit9のrequired-path結果と残リスクを整理し、この6件の採用判断を確認する材料を示す。Magic通常map連続性/actor演出、その他入口/中断、診断、production変換/最終回帰は未確認のまま。Unit9全体PASS、Unit10開始承認はしていない。

## 最新：既定方針に沿う残6石の公式定義補完

既定のWSC石正常化方針をユーザーが再確認し、残6定義E0/E2/E3/E5/E6/E7へ公式controlbit0x10を補完。bit shiftではなくenablebit追加で低位class/他4bytes不変。全10定義E0..E9が公式WSCと5bytes一致。新2MiB SHA-256 `06ce7fe00e74321ffb7df2ccd0947494e4caf4d11dfd10fc9650ee18eb43e574`、前段2f6ae88e…から6bytes＋checksum2だけ変更、allocation0。 2026-10-04ユーザーは『補完する想定。repoに書いてなかったかな。』と既存目的を明確化。以前の採用未確認記述は当時の確認状態であり、現在の停止理由ではない。取得eventや独自性能を追加しない。E7定義とevent武器26も同一視しない。

Ruby指/classD=8044、Topaz首/classC=8010、Moonstone腕/classA=9000をnative menu→原版OR→battle actorで前後比較。class8はE8既存180hash/11negativesを再確認し共通VMbyte一致で再利用。E3/E5/E7は全5byte/mask静的proofで、新たな個別runtimeは主張しない。18新規実行exit0/今回診断0、独立build一致、324hash/12semantic＋3builder negatives、normal/-O PASS。既存E9menu/battleと全6石bag-onlyは全WRAM一致。targetbattle差は意図したmaskbytesだけ。Rubyのmenu作業値1396/1649/164C差も列挙し原因を推測しない。原版weapon region/music/helpers/E4/E8不変。

正本 `research/confirmed/SFC_UNIT9_REMAINING_STONES_2026-10-04.md`、evidence `UNIT9_REMAINING_STONES_2026-10-04.json`、tools `tools/unit9_remaining_stones/`。初期bag明示setup/1member/mapAA歴史的warp、incoming damage/status/免疫名称/WSC live-effect未確認は維持。旧E8診断24,152等を消した主張ではない。Unit9全体PASS/Unit10承認はしない。

## 石定義工程時点の残差：Magic追加actor/表示（actor06後続結果は下記）

Magic承諾のWSC0407 actor06（0A2560/0A25C1）、07..12（0A25EE..0A264D/0A2667..0A26C9）、041F call0A264Eは現text-focused fixtureで省略。041F/0420/0421はCE依存の30/13/46 13表示で詳細意味未確定。帰路040B等の追加actor列も未移植。現在承諾endpointの1133/1134=75/49、116B=01は保持されており、古いSAVE normalizationの7F/7F・04への変化は別の原版02D0会話終了で生じたものなので、この承諾演出証拠に使わない。

原版02D0/03FA/0072本文と帰還処理は保持され、boat hookはactorを書かない。一方Unit6 required graphは0407→041F等を含むため、省略を任意演出へ格下げしない。WSC RAM/code逐語copyも仕様ではない。次はactor06と起床表示の局所対応からSFCで保持すべき最小視覚結果をsourceで特定する。CE/人物名を推測せず、通常F9→F4伝播は別の未検証事項、長距離徒歩探索は停止のまま。新runtime/matrix/Unit10開始はこの静的整理だけでは承認しない。

## 最新：actor06最終退場の局所補完

Magic追加承諾内のactor06最終退場を限定PASS。石8種消去後・喪失台詞前へ原版と同一の4A0603027F7F＋0174同期を接続。同じ会話の原版01:C43Dが術士座標1133/1134を7F/7Fへ書き、後続喪失/起床/B8=2/通常終了を保持。新2MiB SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`。 script198→207bytes、end operand2bytes、checksum4bytes、newRAM0、独立build一致。他music/stone/boat/原版actor handlers不変。準備済みnear-mageから通常承諾し、795石消去→802hide→8160174復帰/喪失→855起床→885B8=2→897NPC_RETURN→60idleでrequest/context閉鎖。116Bはcommandcursor、player同期buffer変更は原版0174の既知処理。

loss/wake/NPC_RETURN時はmage3bytes以外のactor領域を保持、拒否pairは全WRAM一致。idle後actor12wander差114C/1450は原版writerと時点を2本のread-only再開で確認し、原因を推測せず残す。主要4＋idle2本exit0/診断0、156hash/14negatives、normal/-O PASS。全138accept最終WRAM差を列挙。初期setup130writes/9changed、別02D0会話/actor試験書込み/新warpなし。

正本 `research/confirmed/SFC_UNIT9_MAGIC_MAGE_HIDE_2026-10-04.md`、evidence `UNIT9_MAGIC_MAGE_HIDE_2026-10-04.json`、tools `tools/unit9_magic_mage_hide/`。これでfinalhideだけを閉じる。初期animation/party/帰路actor/CE表示・通常map連続性は残す。次はCE接触方向（WSC left3/right1/up0/down2、SFC15FA→128A）の寿命と表示offset対応をsourceで絞る。46 13逐語copyやCEをSFC永続flagへ書くことはしない。Unit9全体/Unit10承認境界は不変。

## 実表示観測での訂正・次の6 map NPC工程

起床本文の実表示を方向0で180frames無入力観測し、exit0/診断0、ROM/試験RAM書込み0。本文10が原版00:BED7で128Eを消去するため、実際は128Aを読む自動00:98BCで描画される。以前の『13/30が現在wakeの方向を迂回する』静的結論は、介在10を見落としたため撤回。 実geometry1280..128E=200001004C00880058000000000000、anchor136/88、shape32。128Aは0を保持。normal/-O保存検証でrestore/source/pixels/hashes確認、現在ROM4f091f…不変。固定13/30だけの仮定計算は実scene結果ではない。表示本文のF6はdecoder表と実glyphが不一致、実表示は長音でありsharedcharset未変更。正本追記と`UNIT9_MAGIC_WAKE_DISPLAY_2026-10-04.json`参照。

WSC mapF9定義で07..0C→0D..12は左右各3体のmap NPC置換と確認。player partyとは呼ばない。入替後に起床台詞、続いて10/0E/12/0F/11/0Dが動く。未移植NPC列を無視して本文のtailだけを主人公へ向ける根拠はない。ユーザーが6人起床/列退出の相違を指摘したので、次はその記憶も仮説としてWSC実event/dataと照合し、SFC人物record/原版commandへの最小対応を確定してから補完する。起床/本文/退出の実可視timingはscript順だけで断定しない。

WSC固有eventは公式WSCへ整合させ、ユーザーの攻略記憶/説明も一次根拠で検証するという2026-10-04指示を適用する。既に明示採用されたSFC逃走差や承認境界をこの原則で無断上書きしない。新UI機構/全pixel一致/長距離歩行/Unit10はこの工程の対象外。

## 最新：6 map NPC source契約で区切った段階

6 map NPCのWSC source契約を確定し、SFCとの差を記録（実装/runtime0）。WSCは6体を順次入替後に起床台詞、6queueを時間差で中央x75へ合流/下方退出させ、全体待ちの後C0=2。SFC0D..12は別の既存NPCなので逐語ID移植不可、24byte追記/WSC00/E待機もSFC16byte上書き/停止/未実装と非互換。 WSC入替順0A→10、09→0F、0C→12、08→0E、0B→11、07→0D、開始delay順10/0E/12/0F/11/0D。E6=54/E4=36 eligible service passesはnative解析値でvideoframesとはしない。SFC0F01/0174をWSC全actor完了待ちと同一視しない。

素材set18/type0Aだけdescriptor WSC06B5/SFC0000。他23一致。06B5は原版16箇所で使用し、01:D18Eがbank0D:EA00/file06EA00の512bytesへ解決する。既存asset参照を追加する2bytes候補で、新規画像生成は不要。ただしpreparedstateの旧VRAMへROM2byteだけでは届かない。実表示/WSCpixel同一性は未検証。

最小候補は既存07..0Cをin-placeで立姿へ変え、SFC0D..12を保護する方法。native47が設定fieldへ書けるだけではmovement/OAM/gfx初期化の正しさを証明しない。WSC睡眠recordはC0=0..1、SFC原版は無条件なので、完了後再maploadの条件保持も明示残件。B8対応は候補であり未実装。

次の限定調査①安全なnative gfx再ロード＋in-place47初期化。判定証拠は原版writer/描画資材/実PNG/他NPC不変、VRAM/actorの試験側注入なし。広いstate rebuildが必要なら止めて要求を戻す。②SFCscheduler/playerE/同期predicateが同じroutes/時間差/全退出後完了を表せるか。native-onlyで閉じなければ最小content-scoped hook要件までで止め、共通opcode/newRAM/flag architectureを追加しない。素材/待機の重複調査をせず、map条件変更も黙って含めない。

正本 `SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md`、JSON `UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.json`、checker `tools/unit9_magic_six_npc/check_contract.py`。normal/-O出力一致。ROMは4f091f…のまま、6人scene未完成を維持。台詞だけsubsetへ格下げせず、WSC整合の原則とUnit10別承認を保つ。

## 最新：立姿material proofと待機の設計境界

素材/zero-transient初期化の限定probeがPASS。通常Y→Bで既存06B5をnative再ロードし、原版4A/47で07..0Cを立姿へ変換。0D..12を含む他NPC/全座標/queue/移動状態を保持。stable4f091f…は不変、probeは完成sceneへ未採用。 descriptor-only pairは409WRAM差がtype0Astaging7F:C000..C1FF内だけ、原版source512bytesと一致。立姿/対照はpre-transform全WRAM一致、30native47writesを観測、6体が実表示。最終78差（24定義＋48対象OAM＋2scratch＋4NMIphase stack）。同一PC補足では保存PC1byteだけが原版893B/893E waitloop相違として残り、live stack完全一致とはしない。normal/-O・10negative初期条件検査。portablewrapperは同observer/configから組み立てsyntax確認、追加4runを再実行したとはしない。

WSC0F01は全actor work/motionを待ち、well-formed queuesではC0=2が全退出後となる。SFC0F01はplayerbuffer/phase回数制限、playerEnは17-iteration位相。NPCservice4体ずつ/00..1E巡回、高E未実装、00停止。native02は補間を待たない。調べた4A/playerE/0Fだけでは公式のstagger/hide/completion契約は成立しない。7anchors/17countermodel normal/-O一致、runtimeなし。全native施設の不可能証明とはしない。

退出queue最大14payloadはSFC15内に収まるので容量拡張必須ではない。未使用tailの所有権/寿命/非到達性は未証明で配置未選定。FF00..11は空きではない。次はMagic専用の正確な接続点、participant所有権、eligibleclock、移動後hide/全6完了predicate、abort/reset/load清掃、非対象fallbackを設計候補として示す。新RAM/共通opcode/全体driver/既存契約変更が必要なら実装停止して具体的判断事項にする。目先のplayer待機で見かけを合わせず、退出・mapreload条件は未完として保持。

正本 `SFC_UNIT9_MAGIC_STANDING_MATERIAL_2026-10-04.md` と `SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md`追記。証拠 `UNIT9_MAGIC_STANDING_MATERIAL_2026-10-04.json`、`UNIT9_MAGIC_WAIT_CONTRACT_2026-10-04.json`。scene完成/Unit9PASS/Unit10承認はしない。

## 最新：候補Aの限定ABI結果と停止境界

Magic専用stack-local候補Aの第1入口だけで、4 pumpからの正常復帰・live-frame reset・8 guard拒否を限定確認。stable4f091f…は不変。36 native service呼出（32 thunk＋00:8003 4回）、C38D16回、NMI4回を観測し、元CPU/live stackと40-byte局所frameの契約を保持。対象07..0Cのservice、後半入口、IRQ重複、stack下限所有権、非reset unwindは未確認で、Aの全体安全性は未確定。

4frameの互換入口state再開で正常復帰。locals38固定bytes＋counter4→0、idleSP1ED8、観測下限1EB5（push後1EB4の可能性）。全stack安全性とはしない。Resetは原版TXS→1F1F、180frame後旧runner/SAVE0、scope/B8B9=0だが001760/001761診断2件。8人工helper guard対照はCPU/live stack/他WRAM一致、解放済stack3byte差のみ。v1 M幅bugとv2全接近90秒timeoutはFAILとして保持。短縮runのみ正常結果、対象NPC動作の証拠にはしない。

証拠 `UNIT9_MAGIC_STACK_ABI_2026-10-04.json`、tools `tools/unit9_magic_stack_abi/`、既存六NPC confirmed追記に入力hash/互換性/再現手順あり。normal/-O/親側checker一致。Aを正式sceneへ採用せず、stack所有/IRQ最大・非reset離脱の安全契約が閉じない理由を次の判断事項として停止。Bへ自動移行しない。立姿probeと今回ABIを合成した全sceneは未実装、stable4f091f…不変、Unit10別承認を保持。

## 最新：inactive入口の限定寿命確認、active経路へ

追加のsource条件付き短測定で、第1入口のinactive4-pumpについて実H/V IRQ無効・4200全mirror書込0・NMI非重複・既存接触予約不変を確認。これで前段のIRQ/NMI不明をこの条件内だけで閉じる。active6人/standing/movement/後半入口は未確認、stable4f091f…不変。

IRQ実13境界/全128mirror ledger、NMI4回entry→RTI→実復帰/重複0、DMA544bytesのみ・最大7448master clocks vs最短次entry357356。source合成native36＋単一NMI18=54/SP≥1EA2は現在のinactive/描画条件内だけ。pending9bytes writer0。一般のF-family contactは単一予約slotを上書きするため、active sceneの不変性/消費時点は未確認。

集約証拠22615b…、IRQ_PENDING/NMI_DMA個別JSON、六NPCconfirmed追記・portable2observer/checkerを保存。normal/-Oと親側一致。次はnative立姿と公式route最小動作のactive probe設計。自然なscheduler位相を再確認し、旧pump数/stack上限を持ち越さない。正式sceneは未採用、新hook/RAM/Unit10承認なし。

## 最新：active6人のfirst-step pair

6人のnative立姿初期化後、公式routeの最初の通常歩行1stepと停止対照を3pumpで比較し、原版writerによる6座標更新・正常ABI復帰・対象外RAM保護を限定確認。補間は残り、可視移動/全退出の完了ではない。

各ROMでnative Y/B再ロード・4A6/47 30回を通り985frameで自然cursor02に到達。sourceC342/resumeC344/endC367、3pumpで各6人を一度service。candidate右列79→78/左列71→72、control停止。各3frame/診断0、全RAM差60byteはtarget coord/settings/interpolation/queue/OAMのみ。他NPC/pending予約不変、B8=1。補間0F/10残存、両PNG同じ立姿なので可視移動の完成証拠にしない。native STAはC57A/C5EC、callbackは次PC C57D/C5EF。

実IRQ/NMI条件を再観測。54byte source上限はquiet fieldsのcall中専用telemetry未実施のためconditional。source29spans/21anchors、normal/-O/親側checker一致。証拠8b45a1ff…、sourcebounde509ff8b…、tools/unit9_magic_active_walk。stable4f091f…不変、一時ROMは未採用。

次は0A公式firstleg71→73のqueue完了と補間drainの分離。より長いwindowで必ず動くEF61/F425・他0E..12を抑止せずsource条件を限定してから試験。eligible wait/fullroute/hide/全6完了/mapreloadは未確認。Unit9全体/Unit10承認に昇格しない。

## 最新：0A motion drainと公式scene clock境界

0A一人の公式first leg（71:4A→73:4A）で、native queue終端後も補間が残ることを観測し、補間4bytesが0となったpositive predicate後だけ復帰する限定probeを確認。全6退出・待機clock・scene採用ではない。

candidate35pumpでpositive predicate、control同35。26でcursor02/補間150D09、35で4byte0。全WRAM差23＝対象状態4＋OAM16＋閉じたlocal3、他全一致。各35NMI/RTI、原版EF61を抑止せずDMA672の新条件も確認、最長9128master clocks、予約writer0。実PNGは0A一人の2tile移動を示す。normal/-O、62hash、20offline negatives＋2実negative、親側一致。stable4f091f不変。source公開copyはpath-redacted metadata export、元rawhashと区別。再現詳細は既存六NPC confirmed末尾。

待機はR=9×unit＋timer、E4=36/次37、E6=54/次55をsource確認。ただしWSCはVBlank-paced game updateごとに全actor sweep、SFCの4actor巡回数とは違う。scene共通update機会＋各actor eligibilityの接続を次に設計し、巡回回数をそのままdelayへ採用しない。表示frame/実秒換算、正式clock algorithm未採用。全6退出/後続route/hide/mapreload/Unit9全体/Unit10は未完。

## 最新：2 shared updates（機能確認・guard診断例外）

scene共通updateの接続候補を固定2updateで機能確認。原版の背景4体巡回を維持した後、6人を各1回追加serviceし、2回目の重複でも二重stepなし。候補の自然接近に診断21,341件を保持し、工程全体cleanとはしない。

CPU10＋scratch11の自sweep前後復元、40locals全不変、背景02..05→06..09を維持、owned07..0C各1/update。第2sweep非stack差0、最終117byteは対象/OAM・通常DP18CA・dead stackへ全帰属。normal/-O/78hash/親checker一致。active2本は診断0、自然接近candidate21341/control0は未解決として保持。source15anchors/21spans、conditional48/54byteを記録。stable4f091f不変。

次はofficial08 prefix00,E4,34の38共有update、37のR0では動かさず38で初step。commonhook/newRAMなしの候補、任意loop/待機/terminal/全sceneは本結果で証明しない。正本/再現手順は六NPCconfirmed末尾。

## 最新：official E4 prefix

公式08 prefix00,E4,34を38共有updateで限定確認。1で00、2〜37で36待機、37のR0では動かず、38だけでnative初step79:4B→78:4B。全6退出やE6の証明ではない。

各152通常/228追加service、38NMI、全RAM差10は対象4/dead stack5/local1のみ。新4process診断0だが旧21341は未解決。owned queue1byteのCPU公開→native初歩行、37/38境界と68offline semantic casesを確認。normal/-O/親checker一致、stable不変。sourcegate・再現手順は六NPC confirmed末尾。

次はfirst wakeのみ、publication1＋E6 54＋empty1=56update。原版4A/47を挟む2sentinelと対象一人/五人sleepers保持を検証。E4結果をE6/全scene/Unit10へ外挿しない。

## 最新：最初の一人の起床

最初の0Aだけの順次起床を56updateで限定確認。update1後に原版4A/47で立姿を公開し、E6のR0到達55では終わらず、56の別phase後に復帰。5人は寝たまま、次の人/台詞は未実行。

Canonical4process診断0、16byte差を全帰属、両serial frame/原版fragment/55→56 phaseを確認。native queueは01/00を保持しlogical empty認識を別phaseで対応。observer PC typoによる旧timeoutをFAIL保持、ROM不変の1回訂正再試験で閉じた。normal/-O/親checker一致、738offline cases。正本とJSON5079a5ae…に再現情報。

次は公式6人順へ拡張して台詞直前まで。background x67の32tile cutがgeometryを条件付きで保護できるsource結果を追加。後続runtimeで32bytes/hero/table不変を観測し、短い歩数boundを無断継承しない。全6/退出/mapreload/Unit10は未完。

## 2026-10-04：全6人の順次起床・336 update限定pair

6人の公式順次起床を336 updateまで限定確認。4 canonical process exit0/診断0、12caller閉鎖、最終WRAM差97bytesは全帰属、normal/-O/親検査一致。C354未fetchで止め、337/041F/text/退出/B8=2へは未接続。観測timeout2件をFAIL保持し、終端重複captureだけ訂正。stable4f091f…不変。

詳細・再現・条件は `research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md` 最終節と `UNIT9_MAGIC_ALL_WAKES_2026-10-04.json`。次候補は0Aの公式全routeを、各区間補間drain・80:80非表示・尾部empty条件で限定検証する。6人並列退出、041F/台詞、stage2/mapreload・自然storyは別残件。Unit10別承認は不変。

## 2026-10-04：0A単体の公式全route・非表示・caller復帰

0Aの公式42,12,42,14,02 80 80,00を164updateの候補/holding対照で限定確認。全区間drain、native10歩、80:80とOAM/NMI配送、18byte差全帰属、両本体exit0/診断0。未実行tail/miss枝に限定したcross-ROM互換seamと、各自ROM finalからの0frame caller復帰を別々に検査。seam各8 before誤読はraw保持/derived再生、初回補助closure exit124はFAIL保持。normal/-O/親側出力一致、stable不変。

詳細と再現は `research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md` 最終節と `UNIT9_MAGIC_ONE_DEPARTURE_2026-10-04.json`。次は6人公式E4時間差/全routeの共有update設計。041F/台詞・全6並列退出・stage2/mapreload・自然storyは未完、Unit10別承認不変。

## 2026-10-04：6人の公式時間差退出・344 update限定pair

各自ROMの起床336更新から入った6人時間差退出pairを限定確認。344/344update、公式順のdelay・計60歩・全区間drain・6人の80:80/OAM/NMI、両本体/0frame epilogueはexit0/診断0。全WRAM write再生と99byte差のsource/writer帰属、normal/-O/親側検査一致。18B0と非表示OAM attribute残値は原版renderer寿命で閉じ、scratch/RAM契約は不変。初期observer準備FAIL3件を保持、native pairは一組。

正本と再現は `research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md` 最終節、`UNIT9_MAGIC_PROCESSION_2026-10-04.json`。次は既存13/30による台詞配置を最初10後・一度だけwindow生成・2行目維持で限定検証。337/041F/text→退出接続、B8=2/mapreload、自然story/full sceneは未完。stable4f091f…不変、Unit10別承認。

## 2026-10-05：native台詞配置・点滅onの可視tail

最初10後のnative30/C7・13/0Cで、固定6人起床stateの2行18glyph・一回だけ窓生成・second10非再生成を確認。候補11/対照9frames、差488bytesを原版writerと時間差へ帰属。12待機の点滅offを欠陥とせず、同ROM/stateから4pumpのon補助で実tail/NMI配送を確認（各95pxのみ変化、本文保持）。両pair exit0/診断0、normal/-O/親検査一致、stable不変。

詳細・再現は `research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md` 最終節とSPEECH_LAYOUT/BLINK_ON/SOURCEの2026-10-05 JSON。337/一連の台詞→退出→B8・再訪は未接続。次は公式拒否C0=1の可視/再訪consumerと既存B8契約の対応を比較し判断へ戻す。値追加/flag流用/出現filterは判断前に実装しない。Unit10別承認を維持。

## 2026-10-05：承諾側wake・台詞・退出・既存B8更新の接続

人工B8=1/eight-stone endpointからのfresh own-ROM一本で、6人起床336→337機会→2行/通常A/15閉鎖→全6退出344→原版B8=2一回→元caller01:C0DAを確認。1695frames/exit0/診断0、14自然非対象gate対照、normal/-O/親check一致。元pending02D0は保持し、callerのPLD/PLB/18F6後処理前で止めている。全field静止や自然storyは主張しない。stable不変。

正本はMAGIC_SIX_NPC confirmed最終節と `UNIT9_MAGIC_ACCEPTANCE_SCENE_2026-10-05.json`。承諾側接続と、未移植の冒頭particle・拒否/再訪/B8契約判断を分ける。値追加/flag流用/filterは依然未実装・判断待ち。Unit10別承認。

## 2026-10-05：元caller後処理の19命令だけを継続

同じ承諾finalから、原版PLD/PLB・向き更新・flags clear・RTSを19命令/64cycles/0frameで確認し、01:BEC9直前へ到達。全WRAM差18FD C0→0だけ、4native writes、B8/B9と他状態は保持。18F0=02D0はID残値、18F6は既に0だったことを分離して記録。normal/-O/親check PASS、追加body run/ROM変更なし。正本はSIX_NPC confirmed最終節と `UNIT9_MAGIC_CALLER_CLEANUP_2026-10-05.json`。field全体静止/拒否/再訪へ外挿せず、B8契約/冒頭effectの判断待ちは維持。

## 2026-10-05：次の作業は拒否契約とeffectの具体scene入力待ち

source照合のみを保存。F9のC0/00 consumerにより、提案前/拒否後を共にB8=1とする現Unit7契約では公式再訪条件をそのまま表せない。AAは02D0選択前にOR2されることまで確認し、既存状態の流用可否は未確定。decline endpointを最終可視結果とせず、event ID残値とvalid flagも区別する。新state/flag/filterは実装せず、契約見直しへの回答を待つ。

WSC冒頭spriteはplayer画面座標起点・resource C8:F69C・単一tile1F6とsource確認。SFC F9の周期tile/palette familyと既知02D0/03F9/03FAからは対応する独立短命spriteの足場が得られなかった。全ROM不存在とはしない。原版SFCの具体scene/操作/直前stateまたは映像位置を待ち、漫然と探索を広げない。既存SIX_NPC confirmed最終節とREVISIT_SOURCE/INITIAL_EFFECT_SOURCEの2026-10-05 JSONを参照。stable・承諾probe・Unit10境界は不変。

## 2026-10-05：動画確認後、授受演出を明示簡略化して再開

添付WSC動画の剥奪57〜59秒と回収104.5〜111.5秒を実frame観測。青い光自体が授受を示し、石本体との二層は確認できない。ユーザーの新指定で、剥奪は台詞/効果音/明滅、回収は台詞/効果音/鳥へ簡略化し、青いparticle描画追加は行わない。旧particle承認待ちを置き換える。Unit7拒否/再訪は引き続き別回答待ち。

原版SFC F4に鳥の画像と普通6鳥は存在し、offline native合成で羽上げ/下げを確認。一方9鳥の回収構成は未実装で、普通23actorとの一時所有/終了時復帰が必要。現返却subsetは入口grant/台詞/0072だけで、公式の鳥列/返却時点/後段配置・移動の証拠ではない。正本SIX_NPC confirmed最終節とVIDEO_OBSERVATION/RETURN_VISUAL_SOURCE JSON参照。次は既存音/明滅機構の対応と一つの限定回収scene設計へ進む。新common hook/恒久RAM/状態契約変更が要る場合は停止し具体化。stable4f091f…/Unit10境界不変。

## 2026-10-05：原版の一往復暗転primitiveを限定確認

未fetch tail互換入口でnative0FF1/1401/0FF0を確認。表示配送まで候補39/対照40機会、実黒画面→元の画面へ復帰、CGRAM全保持/write0、11AD保持、正常return。native14前処理を見落とした初回observer FAILを残し、修正版一組はnormal/-O/親checker一致。WSC白背景flashと同等ではなく、ユーザー簡略化向けのdark pulse候補。剥奪scene未接続、音要求0。

SFC EE/EFのeffect rowsは空なので直訳不可。既存83/86はメニュー等の候補で、別の短い実試聴へ進める。正本SIX_NPC confirmed最終節、NATIVE_BLINK/NATIVE_SOUND_BLINK_SOURCE JSONとportable tools参照。鳥は互換legacy船入口から一体のnative表示/動作→0072移動先再構築の限定準備中。stable4f091f…不変、全scene/Unit9/Unit10の完了ではない。

## 2026-10-05：一体鳥の機能境界と帰還後の再構築

互換legacy船入口からnative4A/47で一体07を構成し、右一歩/補間drain/32共有更新を観測。候補・停止対照の非対象WRAM一致。各自body_returnから通常入力で0072を継続し、map15で原版NPCへ再構築、returnと30idle後の全WRAM/PNG一致。早期9個grantは据置、9鳥全体の証拠ではない。

両body processの後段timeout、endFrame最終保存のtimeout、candidateのload前7083診断をFAIL/未解決として保存。0frame補助はexec内共通helperでexit0/診断0・保存/停止成功だが、SPC176fieldの全device一致検査はFAIL。機能証拠とprocess失敗を混同しない。以後のobserverは共通helper＋exec限定guard、endFrameは終了要求だけに修正（本体再走なし）。正本SIX_NPC confirmed最終節、RETURN_BIRD metadata/portable tools参照。

次はこの一体の根拠を使い、scene限定の9鳥構成/公式relative routeと時間差/完了後返却を設計する。stack/所有/通常map復帰は拡張範囲に合わせて検証し、一体のguardを無条件に流用しない。音は用途未確定の既存候補試聴を準備済み、未採用。stable4f091f…/Unit7拒否判断/Unit10境界不変。

## 2026-10-05：既存83/86の短い試聴、用途は未確定

各18frameでnative0B→原版driver→SPC受理を確認し、各2秒の試聴出力を作成。メニュー系の既存音であり、魔術/取得音としての用途根拠は小範囲で未特定、採用保留。実初期voice割当に合わせた試聴でも終了後にBGMが戻り得るため、純粋なSFX分離/実行bit同一録音とはしない。KON3/4は初期maskに一致する数へ表現訂正（効果音専用数未証明）。回収EC/index6Cも原版table空。正本SIX_NPC confirmedとNATIVE_SFX/AUDITION JSON、portable toolsに再現情報を保存。音源/曲変更0、stable不変。9鳥scene設計は独立継続。

## 2026-10-05：回収86採用・乗船入口の機能境界

ユーザーは試聴2つ目86を回収SEに選択、剥奪83は不採用。元音を変えずpacket01/86/11/F8を接続して時点/BGM/復帰を検証する。原版0F93による乗船は30frameで座標/BF=3/所持品不変を確認し、同finalからの9frame表示継続で船だけの実画面を確認。元の表示前終了FAILと、船アニメのtile差を誤拒否したOAM FAILを保持し、全scene PASSにはしない。normal/-O/親checker一致、stable不変。

WSC前移動をX≤30→左、X>30→右へ訂正。BFと1684の誤読、write callbackの次PCと実writer、F4後段kind14とF9魔道士kind09の区別も正本SIX_NPC confirmed/RETURN_BOARDING JSONへ保存。次はgrant前の互換legacy入口で乗船→前移動→9鳥/86→全完了後grant→既存帰還の限定接続。後段actor06の演出・剥奪SE/明滅接続・拒否/再訪・自然storyは未完、Unit10は別承認。

## 2026-10-05：9鳥・回収86・遅延返却・帰還の限定pair

互換legacy grant前入口から原版乗船/terrain後処理/左前移動、9鳥の全175歩と時間差、選択済み86、全退場後の9個返却、既存0072帰還を接続。候補/無音対照とも480更新・frame516返却・frame708帰還、exit0/診断0、final PNG一致。候補の音要求/受理9、対照0、scene中BGM/低声部継続。SE用parameter残留の旧2byte差も、native ack後の元pair復元で解消し、最終の全128KiB WRAM/PNG/OAMが両側一致。音callの外側P保存不足による旧FAILは残し、原版driverを変えずPHP/PLPを加えた修正版でexact ABI確認。詳細・入力hash・失敗・再現はSIX_NPC confirmedとRETURN_NINE証拠へ。

stable4f091f…への採用はしていない。次の残差はF4後段actor06の公式配置/話者/player移動をこの限定sceneへ接続すること。剥奪SE/明滅接続、Unit7拒否/再訪、自然story、Unit10は別の未完境界。今回を回収scene全体やUnit9のPASSに昇格しない。

## 2026-10-05：西側回収後の人物・台詞・船の一歩

検証済み9鳥ROMを一度だけframe516の未fetch tailまで進め、同版中間stateを採取。将来tailだけの互換入口から人物06(kind14/既存graphic11)を右岸へ置き、13更新、後段台詞、船の外側への一歩、原版0072/港再構築を436frame・exit0/診断0で確認した。初回の吹き出し位置不良は保持し、既知のnative10→13/30順とscreen-cell座標B8で修正、実画像の話者方向/可読性を確認。追加EF/明滅は未採用、86は9鳥側だけ。

normal/-O/親checker一致。SIX_NPC confirmed、RETURN_SPEAKER/SOURCE JSON、tools/unit9_magic_return_speaker/へ入力・hash・source・失敗・再現を保存。右側はsource/offlineのみ、新ROM全prefix/自然storyの証明ではなくstableも不変。残る剥奪SE/明滅接続、必要な中断/右側/再訪、Unit7拒否判断とUnit10別承認を維持する。

## 2026-10-05：最新ROMで西入口から後段まで連続確認

最新回収ROM5bf9ac…を変更せず、元のgrant前legacy入力からstate load一回で952frameを連続実行。乗船→9鳥/86→frame516返却→06/台詞→船の一歩→元帰還がexit0/診断0。final全WRAM/OAMと人物/台詞/港画像は後段componentと一致。現在のprivate gatewayの前後段接続を閉じたが、人工初期条件・西側限定。CONTINUOUS JSON/既存directoryの追加tools2本とSIX_NPC confirmedへ再現情報を保存。

次の主要残差は承諾6人fixtureとの統合。read-only比較では共通変更位置7229bytes中6775が異なり、private領域が重なるため単純結合不可。一時配置/dispatchの整理が必要で、まだ統合実装/採用していない。FIXTURE_OVERLAP JSON参照。剥奪SEの選択/明滅接続、Unit7拒否判断、右側/必要中断と自然story、Unit10別承認は維持。

## 2026-10-05：承諾6人と西回収を同じ一時candidateへ共存

source再buildで承諾側8ブロックを確認済みFFのbank23へ移し、bank21回収との衝突を解消。2 MiB candidate2096b6b1…で承諾1695frame/西回収952frameを別々に実行し、両exit0/診断0。15件の新しい不一致委譲と既存14gateでframe/slot保持、回収全WRAM/OAM・両sceneの画像は先行版と一致。scope marker5A20/5A21、DB01、既存RAM/common hookを維持した。

COEXISTENCE JSON、tools/unit9_magic_coexistence/、SIX_NPC confirmedへ参照再構築と入力条件を保存。normal/-O/親checker一致。承諾130write初期化とY/B刷新、西側legacy B8=2入力、別々の実行という限界を維持し、stable採用/自然story/Unit9全体完了にはしない。残件はordinary mapload/右側/必要中断・再訪、剥奪SE/明滅、Unit7拒否判断とUnit10別承認。

## 2026-10-05：移設されたactive人物frameからreset→LOAD

共存candidateの23:EFA1、起床2更新/40byte frame/scope5A20の最中にconsole reset一回。既存SRAMのslot1をnative LOADし、1615frameで保存field/所持品/装備/B8/B9/BGMへ戻り、180frameの旧scene非復活・SAVE/報酬なしを確認。正常dispatcher6回を旧controllerと分け、初回の広すぎる監視FAILは保持。exit0だが過去と同じ16診断を残し、全体cleanとはしない。

ACTIVE_RESET_LOAD JSON、SIX_NPC confirmed、tools/unit9_magic_reset_load/へ再現とobserver訂正を保存。normal/-O/親checker一致、SRAM/ROM不変。将来用error-stop guardはpure-Lua検査のみでnative再走なし。これは一つの実到達active境界からの中断証拠で、全scene/全slot/右側/再訪/自然storyへ一般化しない。

## 2026-10-05：剥奪SEの別候補96を用意（未採用）

原版Dark Webのcaster EF→DBB9→EA0F→22 96をsource確認し、既存詠唱音96のpacket01960F2Fを短く試聴化。元field packetから2parameterだけを明示setupし、原版driverで一要求/一受理・18frame/診断0。2秒clipは準備済みだが、共用声部/BGMとSPC exportの限界があり、聴感・採用・scene接続は未確定。回収86は維持。

SFX96 SOURCE/AUDITION JSON、tools/unit9_magic_sfx96/、SIX_NPC confirmedへ根拠と再現を保存。剥奪SEはこの候補の人間判断が必要。Unit7拒否/再訪判断は別に保留し、候補の技術試聴成功を仕様承認へ変換しない。

同日追記：候補96の試聴にユーザーが「良いね。これで進めて」と回答（Slack1791197190.830809）。剥奪用96/packet01960F2Fを採用し、原版音源を変えず既存明滅との一時PoC接続へ進む。CPU/status・request parameter・BGM復帰をACとする。音の人間選択待ちは解消、Unit7拒否/再訪の判断待ちは別に維持する。

## 2026-10-05：剥奪96/暗転を共存candidateへ限定接続

選択済み01960F2Fを八種消去後・Mage hide前へ一度接続し、39frameのnative暗転とその後の承諾sceneを確認。候補d14ee70a…/無音同暗転controlとも1725frame、337wake/344departure/late B8/caller復帰、exit0/診断0。CPU/P/live stack/音parameter/cacheを保持、BGM10継続、終端SPC8F=0。pair8画像一致、最終WRAM差はinactive ID一byteだけ。旧版との5画像/50byte差は列挙し、原因を全て時間差と断定せず、保護対象一致と区別した。

CONFISCATION_CUE JSON、tools/unit9_magic_confiscation_cue/とSIX_NPC confirmedへ再現情報を保存。normal/-O/親checker一致。これは人工承諾endpointからの限定接続で、WSC白flash完全再現・stable採用・Unit9全体PASSではない。次は未確認右側回収入口/ordinary mapload等の有効な残差を優先し、Unit7拒否/再訪は別回答待ち、Unit10は別承認。回収86/鳥は前段共存版の結果を維持し、今回全matrix再実行はしていない。

## 2026-10-05：右側接触を通常入力で取得し、同版で回収完走

d14ee70…上で旧人工B8=2乗船stateのnative frame復帰を確認し、海路80tile→空いた東岸42:30へ通常上陸→船43:30へ右向きAを738frame/exit0/診断0で取得。次にその同版native contact stateから969frameの右側回収を一回実行。9鳥480更新/86各9回、全退場後の9件追加、左岸人物06/13更新/話者方向、船の右一歩、原版港復帰を確認した。両実行とも初期RAM/ROM書換え0。

元袋7recordsは保持した人工入力なので、結果の合計16recordsを通常storyの仕様とはしない。最終音parameter/cache0F4F・BGM10・B8/B9=3D・scope0、exit0/診断0。RIGHT_CONTACT/RIGHT_RETURN JSON、portable tools計5本とSIX_NPC confirmedへ入力・画像hash・再現を保存、親保存checker一致。入口取得と本体は同版stateを挟む別実行であり、全story連続走行ではない。残るordinary F9 mapload/再訪・自然story・必要中断/最終回帰とUnit7拒否状態の判断待ち、Unit10別承認を維持する。

## 2026-10-05：既存保存のnative F9再構築でstanding素材を確認

現候補d14ee70…をcold bootし、旧native SAVEのSRAM c229ae82…を変更せずLOAD。638frame/exit0/診断0、preview3/actual1、map側loader1/menu刷新0。正しいD1C0 MVNから512bytesがstaging RAMとVRAMへ届き、原版素材と一致した。SRAM不変、試験側RAM/VRAM/PC操作・新warp・旧MSS復元なし。旧D1C1 watchの訂正と35artifact/normal/-O/親checker一致をF9_NATIVE_LOAD JSON・既存confirmed・portable tools3本へ保存。

画像供給の必要条件は閉じたが、入力は6人演出実装前の人工B8=2保存なので人物の再訪表示PASSではない。最新の実承諾・6人退出後stateから通常field/menu/SAVE/LOADへ人物状態がどう伝播するかを次に切り分ける。新flag/filterは実装せず、Unit7の判断待ちとUnit10別承認、自然story/最終回帰は維持する。

## 2026-10-05：現sceneの退出済み人物はnative SAVE/LOADでも非表示

実承諾・6人退出後の同版endpointから、通常field→native SAVE→menu帰還→reset/title LOADを一回実行。1537frame/exit0で8080座標・B8/B9=2D・空袋・scope0が維持され、最終field画像でも6人は不在。旧prototype保存の寝た6人とは入力来歴が異なる。新SRAM3a98683e…はSAVE後から不変、slot2/3も保持。30診断は旧stage2 target/originalログと全byte一致し、診断なし/原因解消とはしない。

LOADは原版kind68/event02A8へ戻してもrestore条件で座標を保持するため、このPASSはfresh-map filterの成立ではない。raw record-loaderラベルと途中fieldラベルの誤解をsource照合で訂正し、ACCEPTED_SAVE JSON/既存confirmed/toolsへ入力・再現・限界を記録する。環境固定pathを除いた公開sourceは実行後のportable整理で、native再走を意味しない。次の中心課題はUnit7拒否/再訪条件と人物filterの保留判断。自然map間story・必要な最終回帰・stable採用/Unit10は未完として保持する。

## 2026-10-05：拒否・再訪の判断待ちを解消、既存B8とsaveを維持

ユーザーの裁量委任を受け、石の再消去/重複返還/進行リスクを優先してsourceと最小2例を確認した。再拒否639frameとB8=3・九石の明示setupでの原版03FA595frameは両exit0/診断0、石/進行値不変でfield復帰。原版common16は条件付きcatch-upで、今回50<64は不成立。追加剥奪はB8=1、返還はB8=2のgateで一回性を保つ。

新拒否flag/filterは作らず0〜3の意味とsave互換を維持する。拒否後に提案を受け直せることと再訪時の人物表示差を既知差として残す。REVISIT_RISK JSON/既存confirmed/portable tools4本へ保存し、normal/-O/親checker一致。fresh-map移動自体は未走行、限定二例を一般化しない。任意B9/接近位置への承諾は固定1D/75:4Aという別のPoC統合制約であり、自然story/最終回帰/Unit10別承認と併せて残す。

最新ROMは残存入力と正本sourceからd14ee70…へoffline再構築できた。欠けた過去private runtime成果まで復旧したものではない。今回の新規2実行の証拠は別に保存した。

## 2026-10-05：通常接触で石だけ失う経路を防ぐ限定修正

候補dffec46b…で、承諾後段5箇所の全byte1D比較をB8 high nibbleへ戻し、独立B9を保持。追加提案の前にhero75:4Aを検査し、対応外の接近は授受前に原版会話へ委譲する。6人frameの520bytesを4bytes移し、追加32bytesは既存FFを確認、common hook/RAM/save形式は不変。

既存拒否後fieldを使うB9=D/0の承諾は各1603frames・exit0/診断0、8石消去→96一回/暗転39→起床337→退出344→late B8→field60まで保存検査PASS。0だけ初期1byteを1D→10とし、終値2D/20を確認した。側面は通常6歩で74:49へ進み、702framesで原版03FAへ委譲、授受/B8変更0・field復帰の局所条件を確認したが、初期PNG0byteと2824診断を残すため保存FAIL。診断はアドレスのみで時点/原因未確定、再実行していない。

ENTRY_BOUNDS証拠と既存SIX_NPC confirmedへ初回の入力待ちobserver FAIL、setup前RESTOREDのchecker訂正を含め保存。今回を全方向対応や統合採用にしない。次は側面観測の欠損を解消する必要性と方法を判断し、正式採用前の入口範囲/必要回帰を閉じる。拒否flag/filterを追加しない決定、stable不変、自然story未完とUnit10別承認を維持する。

### 側面初動の短い診断切り分け

同候補・同stateで最初の下1歩までを一回だけ実行し、26frames/5.45秒・診断0、75:4Bの移動drainへ到達。restore/capture/描画/input前後を同streamへ記録したが、旧2824診断と空PNGは再現しなかった。旧ログ先頭の対象readは今回のframe0復帰中、最初のdown入力はframe9である。これは旧診断の時点・原因の確定ではない。旧側面702frameの保存FAILは維持し、全経路再走・追加runは行わない。ENTRY_BOUNDSの追記へ入力・hash・観測限界を保存。入口全方向対応と正式採用前の必要回帰は残る。

## 2026-10-05：接触方位に合わせた承諾sceneを正面・左右で確認

一時候補4a77a19e…で、提案前と後段5箇所の固定75:4A条件を原版selected06/接触方位15FA/対応XYへ一般化。主人公を自動移動せず、6人経路・本文・待機・回収は維持し、台詞位置だけ既存30形式へ方位別に渡す。新RAM/stack/common hookなし、容量guardとFF確認を保持。

同じ旧state来歴＋B9=0の初期1byte/YB刷新から、正面1586frames、左/右は通常各6歩を含む1722framesで完走。全3例exit0/診断0、337起床/344退出、layout handler一回、遅いB8 10→20、方位/XY/camera保持と原版field帰還。normal/-O/親保存checker一致。台詞の正面C7は従来画像と一致、左右は原版の上下自動配置で下側boxとなる。

上側は近道の松明/壁をsource確認して未実行。WSC CE2 fallbackに沿うC7を静的候補に残すが、4方向全体PASSではない。旧側面2824診断/空PNGのFAILも別履歴として保持。FOUR_DIRECTIONS証拠・既存confirmedへsource前提/再現/限界を保存する。次は上側の通常到達条件と必要な統合回帰を判断し、stable/Unit10採用へは進めない。

### 上側入口の部屋内source境界を確定

保持mapのx6E..7C/y41..55（315tile）では、Mage在席の正面成分46tileと上側成分32tileは非接続。中央の上側通路は右外周へ続き、両成分が別々に南境界へ出るため、map全体で到達不能とは断定しない。部屋外での合流/通常入口は未確定のまま、追加の歩行実験・座標注入は行わず停止した。raw高bitの後続処理は地形BFSだけでは証明していない。FOUR_DIRECTIONSの追記参照。

現4a77候補のE0〜E9定義は公式WSCと全byte一致し、採用済み7件の有効化bitも保持。静的な残存確認だけで、新しい装備効果runtimeを意味しない。次の統合回帰は共有入口の原版委譲/シェラハ側など実用上の未確認条件を選び、同じsceneの反復を目的にしない。

## 2026-10-05：新しいprivate dispatcherの原版/シェリル委譲を比較

前候補dffe…と現候補4a77…で、実際に変更chainを通る2条件だけを比較した。原版actor0B/event0206は47f接触→137f帰還→197f終了、各3chain/26境界と7個の全WRAMが一致。シェリルは今回自然到達した選択待ちから通常Aだけを入力し、22fで0403→共有chain→既存21:BC00の命令実行前へ停止。各境界と3個の全WRAMが一致した。両pairとも診断0、bridge PCの移設以外のABI差0、観測側RAM/CPU write0。

初回の原版選択肢禁止は観測器FAILとして保持。シェリル拒否は共有chainを通らないため終端条件FAILを保持し、現候補での同じ拒否再走を省いた。置換した短い上段pairは戦闘/報酬の実行0で、戦闘全体の回帰PASSにはしない。SHARED_ENTRY_REGRESSION証拠と既存confirmedへ入力来歴・source・訂正・比較・限界を保存し、追加caseは行わない。上側到達、自然story、必要な残回帰、stable/Unit10の境界は維持する。

## Current resume decision — 2026-10-05：帰路入力の確認まで実走停止

Unit9の必須ACは承認済み計画の「実入口から会話/条件/flag/戦闘/結果/報酬/終了/原版復帰を一経路、save、関連中断、原版保護」。全map/全party/全中断を新たな網羅条件にはしない。今回変更した共有入口の保護は上記2pairで閉じており、従前の戦闘/鳥/装備/SAVEを総再演する新しい根拠はない。一方、計画が明記するMagic承諾後の通常map伝播は別fixtureや17項目endpoint一致で置き換えず、Unit9全体PASSへ進めない。

次の最大価値の一工程は、同じ承諾後状態から通常操作で魔の島の船へ戻り、B8=2・空袋・船記録を保ったまま既存回収→一度の返却→原版帰還/B8=3/context閉鎖へ接続すること。経路全体の入力を現在画像付きで確認してから再開する。逐次tile質問、新warp、座標/flag/船記録の移植、追加の経路探索は今は行わない。

保存済みの現候補4a77a19e…の正面finalはF9/75:4A、B8/B9=20、AA/AB=2D、空袋、scope0。船記録1015..18=E5061D30と1099..9C=FFFFFFFFを入力から保持しており、追加移植は不要。private MSS SHA `9547021871d0039186af178b5b271f32ea4c610086b0de6bc0db3bbf91d24004`、RAM SHA `982c3887b49de3e1d2d370439e3a42b3f879d137f481a8ac5b09af350896b36b`。FOUR_DIRECTIONSのfront/final証拠と同じ実退出後状態で、元の準備state来歴は保持する。実画面も確認済み。

上側接触は通常到達/runtime未証明の留保であり、到達不能とも4方向完了ともしていない。拒否後再提案/再訪表示、particle省略、採用96/86は決定済みの既知差/仕様として維持。旧診断/observer FAILは履歴のまま。production RAM/hook変換、stable採用、production ROM/BPSはUnit10の別途明示承認事項であり、先に行わないとUnit9を評価できないという循環条件にはしない。現在は経路入力の確認を待つ境界で実走を停止する。

### 2026-10-05 UTC：本人の帰路指示を受けて同じ保存状態から再開

本人から「そのまま上にまっすぐ進むとトンネルのようなところにでるのでそのトンネルをたどって進むこと」と回答を受領（Slack1791235485.115519）。直前の経路入力待ちを解消し、上記4a77…/95470218…/982c3887…のROM・MSS・RAMを再照合して通常操作での帰路確認を再開した。魔術師退出後の状態であり、在席時の部屋内非接続と混同しない。

新warp、座標/flag/船記録の書換えは行わず、トンネルの原版強制移動と遷移を区間ごとに観測する。予期しない戦闘/接触/進路不明は現在状態と画像を保持して停止する。回収・原版帰還までの連続伝播はなお確認中で、Unit9全体PASS/Unit10開始にしない。

### 2026-10-05 UTC：通常帰路で海岸へ到達、回収入口の制約を検出

同じ4a77…/95470218…/982c3887…から、通常上入力で75:42のトンネルへ入り、右折後は原版の強制移動でF9→F4へ遷移した。階段の通常操作で原版の高planeから地表へ戻り、現在は海岸F4/22:31。追加の座標/flag/船記録書換え0、B8/B9=20、空袋、船記録、scope0を保持。元の承諾入力の準備来歴は引き継ぎ、ゲーム開始からの自然storyを意味しない。

途中の通常敵接触では原版「にげる」を選んで2回帰還した。最初の逃走後に観測側が要求したfield60待機中、敵が再接触した履歴を保持する。2回目は最初のfield復帰直後に保存し、その後は生きた敵占有を入力前に検査。2区間とも敵が次のマスへ入った時点で停止し、追加接触/船接触は未実行。11番目の区間は未初期化読出し3094件（最初は方向入力前の原版field処理）、12番目は0。前者の原因を既知/修正済みとはせず、診断0の連続PASSを主張しない。

回収sceneにはactor06..1Cの移動残量0を要求する取得前guardがあり、不成立は21:DA94自己loopとなる。現在の自然mapでは11体に残量があり、人工的に静止した旧fixtureの成功を自然帰路へ外挿できない。演出開始後に新しい人物移動を止める原版bit40処理は既存だが、guardとの順序が課題。単に原版帰港へ委譲して石未返却を固定しない解決をsourceで検討する。新たな静止注入・実装・回収実走はまだ行っていない。

最新private MSS SHA `153e9e986fb724e506b4ac6ff36f52a4f54b03c2c5185d23d87787543128ac71`、RAM SHA `4f46cd5ae0541d4f42859292e445f8b40478c364762b254162a7a240b4c758bd`。通常map伝播の帰路部分と未完の回収接続を分け、Unit9全体PASS/Unit10開始にしない。証拠は `research/evidence/UNIT9_NATIVE_RETURN_TUNNEL_2026-10-05.json`。

船不可視の原因も原版sourceで確定した。01:ECB6..ECD1は入口1009==船入口1015、またはmap資源15E6==船所属11B2でbit40を解除する。現056F≠06E5、ED10≠DC67の両方が不一致。11B2=DC67は最初の承諾後stateから存在し、全12区間で保持されているため、今回の通常歩行が壊した値ではない。raw map1000差は表示判定の原因ではない。

旧endpoint比較のboat recordは1015..1018の4byteだけで、11B2の2byteを含まなかった。整合参照は既存の通常離船clear_green_landで、原版の乗船中map更新01:BD6E..BD95により船入口/位置と11B2=ED10が揃う。元B8=2Dの人工setup来歴は保持する。現在の連鎖を途中補正せず、この試験は海岸までの伝播確認で停止。次は承諾前に全6byteをこの正常上陸資料へ整合させる明示setup一回の別試験とし、以後は同state通常操作で確認する方針を親へ提示し、継続範囲として確認した。新入力・局所drain helperの安全性と有限ACが揃うまでは実走しない。完全な自然story、回収完了、stable採用とはしない。


### 2026-10-05 UTC：整合した別入力で船描画まで確認、追尾敵への対応を変更

局所drain候補ROM `0f11ff9606b5c502491519055787cbcaf8fd606e84ba7b711d922780a10c5393`を用いた別試験を開始。現4a77の承諾前field_readyから、実行中code/slot/live stack不変を確認して復元し、開始時だけ船6byteを通常上陸資料へ整合（実差11B2/B3の2byte）。以後の10区間は同ROM・直前MSS/RAMからの通常操作で、追加setup0。承諾は1385f/診断0、337起床・344退出・八石消去・B8/B9=10→20・scope閉鎖を確認した。トンネル/階段の原版移動で11B2=ED10を保持し、船C0→80、海岸で実際の船描画まで確認。元の12区間は上書きしていない。

05_exit_drainの未初期化読出し3422件、08_escape_pendingの21535件は未解決として保持。04の056F/0F41停止は観測条件がdelay高byteを狭く扱った境界で、同じ保存点から無入力継続した。逃走2回は原版action7D/一回Aとcleanup後field2fで保存し、同じ追尾敵が短い迂回中に再接触した。現在22:2F/HP83、B8/B9=20・空袋・船所属ED10・scope0。船接触/new helper/回収/港帰還はまだ未実行。保存証拠checkerは連鎖と初期差分だけを検査し、全経路replayerや診断0の総合PASSではない。

本人から「敵シンボルはこちらが逃走しても残る」「戦って勝利するほうがいい」「ステータスや武器をMAXにして戦ったら」と回答（Slack1791243343.455959）。以後は元stateを保持した別の明示戦闘強化fixtureを作る方針。必要なHP/物理能力/原版武器の有効範囲をsourceで確認し、最小強化から通常操作で倒す。敵HP/勝利flag/進行/B8B9/DS袋/船を直接変えず、原版の戦闘回数/報酬等の自然変化を記録する。まだ強化書換え/勝利実走は行っていない。無改変自然storyと呼ばず、Unit9全体PASS/Unit10/stable採用は保留。

### 回収drainの局所実装はofflineまで（履歴：2026-10-06に不採用）

scope設定前21:E473へcaller139/147byte、既存FF域21:DA96へhelper357/362byteを配置。元bit40の23bit bitmap3byte＋予算2byteをCPU stackへ退避し、新NPC命令を止めて原版D836の補間DECだけを最大M回行う。Mは実入口の各actor4byte合計の最大（0..1020）。失敗時は元cursorを復元してscope未設定の中立00FFへ戻し、未返却の0072帰港へ委譲しない。common hook/恒久RAM/原版code変更0（checksumのみ更新）、旧全静止guardは残す。

生成命令列94例・native描画sourceの有限CFG/stack・normal/-O一致を確認。旧93例のzero-requestモデルは正規lookupの180A=0004/18F6=0041に適合しておらず、未実行履歴として保存して訂正した。native call/割込みはofflineモデルとsource前提であり、実機PASSではない。真正接触→helper_returnの一度capture、そこから同ROMの九鳥/86/一回九石/話者/0072へ継続するobserverを準備済み、実input未bind。正本は `UNIT9_MAGIC_RETURN_DRAIN_ENTRY_2026-10-05.json` と `UNIT9_PREPARED_NATIVE_RETURN_2026-10-05.json`、sourceはtools/unit9_return_drain_entry/と保存checker。

## 最新 2026-10-06：準備済み承諾から通常帰路・九石返却・原版帰港まで確認

船所属6byteを承諾前に整合させた別試験を継続し、本人の提案に沿う戦闘強化10byteを一度だけ設定した。原版の上限を確認したHP999、力/器用さ99、Iron Sword04/熟練度0Fで通常攻撃を行い、追尾する3体に勝利。敵HP・勝利flag・B8/B9・石袋・船記録の直接変更は0。自然報酬8/7/15金、合計105→135を保持し、真正な船event0072入口へ到達した。STR/DEXはbase/currentの両方を整合し、武器はactor装備内だけを変更した。無改変storyではない。

船接触前の敵の移動残量から入口自己loopを予測した旧説明は撤回する。実際の原版pending待機後の接触入口では残量M=0だった。新drain helperは一度も実行せず不採用とし、変更2領域＋checksum以外の同一性、実行PC/slot/live stackの互換性を確認して、その入口で0f11…から前候補4a77…へ戻した。帰路全体が単一ROMとは呼ばない。原版待機のsourceと未実証の普遍条件はSIX_NPC confirmedへ記録する。

その同じstateから乗船→九鳥/SE86各9回→全退場後の九石各1→台詞への通常A一回→actor06/後段台詞→船の一歩→原版0072の港再構築を計937framesで確認。港0015/42:4E、B8/B9=30、scope/context/pendingは0、強化10byteは保持。途中の3観測器FAILを保存し、本文待ち位置CB1E、通常AのDD16経路、実入力音parameter6F0Fを原版sourceと照合した。音parameter/cacheは真正船入口から帰港まで6F0Fのまま。九石授受や入力を再実行せず、保存証拠checkerで終端を確認した。

最後の8075診断、途中帰路の3422/21535、戦闘準備の2858などは未解決で残す。結果は `GAMEPLAY_ENDPOINT_CONFIRMED_RUNTIME_DIAGNOSTICS_UNRESOLVED` であり、実行FAILの書換えや全体clean/Unit9全体PASSを意味しない。最終MSS SHA `cd196cf770c7b7ba86680b2d38844280ef91377aa005c3802659afe0e8451b9a`、RAM SHA `81db07b5872c674e78789c2d2447d4cbbc9325346d9386cbc80abc154cd3e98b`。画像も実見した。

正本はSIX_NPC confirmed、`UNIT9_STRENGTHENED_NATIVE_BOAT_ENTRY_2026-10-06.json` と `UNIT9_NATIVE_RETURN_ENDPOINT_2026-10-06.json`、対応する保存checker。次は既存の必須ACと残る留保を照合してUnit9終了評価の可否を判断する。同じ経路や既存componentの総再演は行わず、上側接触の通常到達・未解決診断・人工入力とROM切替の限界を維持。stable4f…不変、Unit10の正式配置/統合採用/BPSは別承認。

## Unit9終了評価の提出状態 — 2026-10-06

**研究・統合結果は評価に提出可能。限定機能の達成と未解決リスクを分け、次は本人の進行判断を待つ。Unit9無条件完了・診断許容・Unit10承認済みとはしない。**

承認計画Unit9の出口に対する対応は次のとおり。別fixtureの成功を単一ROM全経路の証拠へ合成せず、各資料の入力条件と比較範囲を引き継ぐ。

| 既存AC | 実証と正本 | 判定の限界 |
|---|---|---|
| 実入口→会話/条件/flag/戦闘/結果/報酬/終了/原版復帰 | SHERYL_REWARD_CONNECTION、SHERYL_COUNTER_A、SHERYL_MAPAA、SHERAHA_MUSIC_ROUTINGのconfirmed。原版の承諾・勝利/敗北・一回報酬・field復帰、通常入力到達、採用曲30を限定確認 | 準備済み戦闘条件。全HP消耗・バランス・全party/mapの証明ではない |
| Magic承諾後の通常map伝播と回収終了 | SIX_NPC confirmedとNATIVE_RETURN_ENDPOINT証拠。承諾→通常トンネル/階段→通常3勝→真正船接触→九鳥/86→九石各1→台詞/一歩→港/B8=3/context閉鎖 | 船所属の承諾前setup、戦闘能力10byte補助、互換確認済み0f11→4a77切替、区間保存を明示。無改変story/全経路単一ROMではない |
| save behavior | NATIVE_MENU_SAVE、MAGIC_MENU_SAVEのconfirmed、および実退出後ACCEPTED_SAVE証拠 | 原版対照でSAVE/LOAD境界・保存内容一致済み。全slot×全状態、破損LOAD/power-cut SAVEは未実証 |
| 関連中断 | SHERAHA_MUSIC_ROUTINGのreset→LOAD追記、MAGIC_ACTIVE_RESET_LOAD証拠。戦闘中/active人物frameから保存fieldへ復帰し旧context非復活・無報酬 | 実到達した中断境界の限定検査。全命令での中断ではない |
| 原版保護/今回差分の回帰 | SHARED_ENTRY_REGRESSION証拠とSIX_NPC confirmed。原版NPC0206・Sheryl0403の変更chainでCPU/live stack/全WRAM比較一致、診断0。従前のoriginal対照も各正本へ保持 | Sherylは既存handler実行前までの接点比較。全ゲーム/戦闘を最新候補で再演した証明ではない |

### 未解決診断と実行障害を分けた評価

今回の回収3区間はprocess exit0・timeoutなし・Lua例外なしで、最終港/九石/B8=3/context閉鎖へ到達した。元の3FAILは待ちopcode位置・通常Aの分岐・旧fixtureの音parameter固定期待という観測条件の誤りをsource/保存stateで照合できる。元FAIL自体は改変しない。

最終8075件は未初期化readのaddressだけを持ち、PC/frameが記録されていない。**同じ今回入力での原版対照は未実行であり、原因・無害性・新コードとの因果は未解決。** 原版対照が一致したSAVE境界や共有入口の結果を、この8075件へ外挿しない。従前の原版/候補両側診断、件数非対称、単一候補例外も各資料の未解決記録を維持する。限定機能の達成は認められるが、メモリ初期化安全性/診断cleanの保証ではない。

上側接触はsource fallbackのみで通常到達/runtime未実証。拒否後再提案/再訪表示、particle省略、採用96/86、通常逃走と4声曲30は決定済みの仕様/既知差で、追加の全story・全方向・全party網羅を新しい必須ACにはしない。drain helperは未実行・不採用。

### 次の本人判断と停止境界

選択肢は、(1) Unit9内で8075診断の最初の発生境界と原版対照可否を限定切り分けする、または (2) 診断・入力来歴・上側未実証を残リスクとして明示したUnit10計画の検討へ進むこと。推奨は(2)の計画判断へ資料を提出し、必要な追加切り分けを採用判断と併せて決めること。これは残リスクの許容を本人に代わって確定するものではない。

判断までは新runtime、production RAM/hook変換、stable採用、統合production ROM/BPSを開始しない。Unit10の実装開始は具体的変更範囲・残リスクを示した別途明示承認が必要。現stable4f…は不変。

## 2026-10-06：Unit10の計画作成のみ承認、PLAN提出

本人は終了評価の選択肢2「留保を明示したUnit10計画を作って判断する」へ「進めてね」と回答した（Slack1791250725.316089）。計画を `docs/plans/SFC_UNIT10_PLAN_2026-10-06.md` に作成。未解決8075診断の因果/比較条件、固定Unit6/7契約への変換、単一候補の必要接続・保護、人工入力と上側未実証を採用前にどう扱うか、進める/止める条件を定めた。新実験・実装・stable採用は今回0。

直前の「どちらを選ぶか」の待ちは計画作成許可で解消したが、診断許容やUnit9無条件完了には変更しない。現在はPLAN提出済みで、対象工程と残リスクを示した実行開始の明示承認待ち。承認済みの計画作成を繰り返し尋ねず、実装開始・正式採用・配布を区別する。

## 2026-10-06：Unit10計画実行を承認、工程1開始

本人はPLANの順序/停止条件と8075件の内訳説明を受け「わかったので進めて」と回答した（Slack1791251456.295419）。計画作成だけの旧待機状態を解除し、Unit10 PLAN工程1の限定診断調査から開始。まず既存ログの大半のread元、loggerの重複抑制/初期化追跡、state復元との関係、互換な原版比較区間を絞る。少数の根拠ある観測に限定し、原因不明・比較不能・未説明差では採用を進めない。条件を満たせば承認された計画内の後続工程へ進める。正式採用・配布は別判断。

開始時点では8075件は同種CPU未初期化readのログ件数、raw address8075個/重複0。PC/frame/原因/同条件原版対照は未確認。旧結果・失敗・人工入力・ROM切替の来歴はそのまま保持する。承認記録自体を技術的PASSとしない。

## Unit10工程1：初期化追跡と原版転送の限定対照 — 2026-10-06

同じ台詞待ちstate/4a77から一回だけ405frame観測し、9代表read・DMA/HDMA・state復元前後のcounterを取得。今回診断0だが旧8075runと最終全RAM/全取得state/OAM/3画像がbyte一致。固定coreは初期化履歴のないphysical byteの初回readだけ警告し、Lua state復元はゲーム値と一緒にaccess-counterを復元しないことをsource/実測で確認した。0件をゲーム修正成功にしない。

大半の領域は原版HDMA表/VRAM tilemap DMA/graphics転送と対応。自然取得D169入口からBD35実行前まで、候補・原版を各一回比較し、両5frames/exit0/診断0。16KiB読列、全WRAM/VRAM/全取得state/NMI履歴が一致し、NMI→RTI→実復帰各5回。保存元でnative writeCount>0の4点は、両復元先で同値保持・counter0となることを実証。A800の保存前writeは未観測と分ける。観測側RAM/CPU書換え/入力0、ROM/core修正0。

正本は `research/confirmed/SFC_UNIT10_RETURN_DIAGNOSTIC_2026-10-06.md`、LOGGER_SEMANTICS/RETURN_DIAGNOSTIC_SOURCE/RETURN_READ_COMPARISON証拠とportable checker。旧8075全件のPC/frame/value・保存前write履歴・検出有効化時点は過去ログから回復不能。原版比較は5frame区間だけで、全件無害/全ゲーム安全とはしない。

工程1の限定結果を提出して区切り、工程2は未着手。次の推奨は、旧観測の遡及完全証明を繰り返す代わりに、この留保を保ち工程2の単一候補構築と工程3/4の前向き検証へ進む扱いを判断すること。新候補では正常boot/実LOADからの初期化writerと必要read、原版保護/保存/中断を検証し、未初期化依存・未説明差なら修正/判断へ戻す。後続着手を旧8075無害認定や正式採用と混同しない。正式採用・配布は別判断。

## Unit10工程2へ進行 — 2026-10-06

本人が「その方針で進めて」（Slack1791254960.483539）と回答し、旧8075件の回復不能な過去観測を留保したまま、単一の正式版候補を組み立て正常boot/実LOADから前向きに検証する方針を承認した。工程2を開始し、条件を満たせばPLAN工程3/4を継続する。正式採用・配布は別判断。

最初の局所作業は、現在4a77の到達可能な旧RAM/parent backup依存とsource build入力の整理。Unit6の原版slot/ABI/lifetime、Unit7のB8/B9/FF00..FF11、2MiB/原版差分許可表を固定する。新ROMの実装・build・正常起動確認はこの着手記録時点では未実行。失われた過去のPC等を取り戻す同条件反復は行わず、新候補の未初期化依存・未説明差を前向きに判定する。

## Unit10工程2の現在地：source入力とbattle復帰案の判断待ち

読取専用棚卸しで45個のrepo source identity、原版92変更byte/31範囲、識別済み素材のbyte一致を確認。新ROM/build/runtimeは0。9/23 builder入りcheckpointはLibraryに存在するがHTTP502、repo ZIPのfallbackもdecode/空contentで取得できず、再添付を依頼済み。正確なfilename/hashと再開条件はUnit10 PLANおよびPRODUCTION_INPUT_INVENTORY証拠に保存した。

FF20..FF41は通常event親の保存だけでなく、Sheryl battleメッセージが原版slot0を上書きする間の33byte保存に実依存する。既存固定18byteへ機械的に置換しない。案は承諾会話の通常root終了後に、外側の登録private callerから同期battleを開始し、正規復帰後に報酬/fresh会話へ進む内容限定adapter。新RAMは提案しないが、battle所有根拠・NPC保持・報酬資格の三責務を変更するため、Unit6の一般call/native結論とは分けた設計判断が必要。具体案/対象block/停止条件はPLAN末尾へ集約。

現在は必要sourceの取得と、この局所責務移動案の判断待ち。旧8075の遡及再走、契約の無断変更、新adapter実装、正式採用/配布はしていない。入力が届けばhash確認から再開し、原版＋source/素材のbuildを行う前に採用案の境界を確認する。


## 後続：Unit10 source候補とSheryl局所変換（2026-10-06）

9/23 source ZIPを同一hashで回復し、原版＋source/assetsから単一2MiB候補 `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b` を再生成した。Sheryl承諾会話の正常終了→外側同期battle→勝利一回報酬/新会話、通常逃走/敗北非報酬、pending/battle reset→実LOAD、同候補勝利後再会話を限定検証。旧FF20..41依存は生成codeから外した。詳細と人工fixture・観測欠損・0/16診断の留保は [Unit10 checkpoint](UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md)。

Unit9の履歴やstableを上書きしない。次はUnit10 PLANの同一候補Magic経路と、移行の影響を受ける必要な保護/保存代表例。正式採用・配布は未承認。

