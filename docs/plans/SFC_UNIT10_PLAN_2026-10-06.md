# Unit10 PLAN — 正式統合の準備・採用判定 — 2026-10-06

**状態：計画の実行開始を承認済み（2026-10-06）。工程1の限定診断調査から開始し、進行条件を満たす場合のみ計画内の後続工程へ進む。正式採用・配布は別判断。**

## 今回の指示と出発点

ユーザーは「留保を明示したうえで、正式版へまとめるUnit10の計画を作って判断する。診断を無害と認めたり正式版を採用する判断ではない」という質問に「進めてね」と回答した（Slack1791250725.316089、質問1791248997.831549）。これは当初の計画作成許可。その後、計画の工程1から実行してよいかという質問と8075診断の内訳説明を受け、本人は「わかったので進めて」と回答した（Slack1791251456.295419、質問1791251113.341599）。この後続指示により計画の実行を開始する。診断の原因不明/比較不能/未説明差を自動許容せず、各工程の停止条件を守る。

基点はrs1-complete main `e1ffd5ec340a2127784d0f9b93b101963ad064e8`。上位agent-governance main `bdd4cec5d62e61f49c92aaa885e3f0bace4f043c` の権限/運用とproject-local WORKFLOWを照合した。上位repoを直接実行者の必須入力にはしない。

Unit9は研究・統合結果を評価用に提出可能な段階。準備済み入力から通常帰路・戦闘・船接触・九石一回返却・原版帰港を確認したが、最後の8,075件の診断は原因・同条件原版比較とも未確認。開始前の船所属整合、戦闘強化、途中ROM切替、上側接触未実証を残す。無条件完了や診断許容へ変更しない。

## 固定入力と維持する仕様

- [Unit9終了評価/AC対応](../../checkpoints/UNIT9_SONG30_TRANSFER_2026-10-04.md)、[Magic実装と訂正](../../research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md)、[最新帰港証拠](../../research/evidence/UNIT9_NATIVE_RETURN_ENDPOINT_2026-10-06.json)、[ROM切替receipt](../../research/evidence/UNIT9_NATIVE_RETURN_ROM_TRANSITION_2026-10-06.json)。
- [Unit6接続契約](../../research/confirmed/SFC_UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md)：原版provenance、登録sourceだけのoverlay、必要な一段call/return・jump・abort。数値IDだけで横取りしない。
- [Unit7配置](../../research/confirmed/SFC_UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md)：B8=0..3、B9独立、transient `7F:FF00..FF11`。旧parent backup `FF20..FF41`を正式契約に復活させない。
- [Unit8容量](../../research/confirmed/SFC_UNIT8_CAPACITY_BUILD_2026-10-03.md)：2 MiB。旧33,500byte予約は容量見本で、最新productionの実配置表ではない。新規build時に全使用範囲と余裕を再計測する。
- SFC Rev.1を基準に公式WSC補完のみ。原版保護、石の公式定義、採用済み4声曲30、通常逃走/非報酬、拒否後再提案と再訪表示の既知差、剥奪96/暗転、回収86/鳥を維持。新particle、音調整、独自balance、font拡張は含めない。
- stableは `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`、後続機能比較候補は `4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0`。どちらも正式版と呼ばない。未実行drain helperは不採用。

private入力はWORKFLOWの既存取得/hash手順に従う。ROM/state/raw RAM/runtimeはrepoへ置かず、欠損は具体的に報告する。別ROMのsavestateを互換性未確認で使わない。

## 承認後の工程と進行条件

計画作成時点では全工程未実行。後続承認により工程1から実行し、各結果はcheckpointへ更新する。結果が判断を十分に変えれば不要な手順は省くが、未検証条件をPASSへ読み替えない。

### 1. 8,075診断の採用前評価

保存された最終tailと前段receiptから、追加scene・元caller・港再構築の境界を限定する。既存ログはaddressのみでPC/frameなしのため、それだけで発生命令や無害性を確定しない。承認後、同じROM/core/runner・入力来歴をpinし、必要な短区間で最初の対象readのPC/frame、アドレス、値、直前writer/初期化状態、復元前後の観測metadataを取得する。正式版のゲームRAMを初期化して診断を隠さない。

原版対照は、原版と候補双方でcode/ABI/live stack・入力データの意味が一致するnative境界だけで行う。追加sceneそのものには原版同一経路がないため、無理に旧MSSを原版へloadせず、原版港再構築等の比較可能区間と候補固有区間を分ける。同じ診断件数、終了成功、再実行で0件という理由だけでは解決扱いにしない。

- **進める根拠**：対象readの実際の定義/所有者と値の由来を説明でき、候補変更が未初期化値へ依存せず、比較可能な原版境界でCPU/live stack/保護RAM・保存内容に未説明差がない。観測metadata由来ならその因果を検証した証拠を残す。
- **修正へ戻す条件**：候補固有の未初期化読取、stack/IRQ寿命違反、保存破損、授受重複/欠落、進行停止、原版保護差が確認された場合。影響する最小codeと回帰だけを再設計し、既存契約変更なら再承認。
- **判断へ戻す条件**：比較入口の互換性が成立しない、必要metadataを取得できない、原因未確定。取得できた局所証拠と未閉鎖範囲を示し、採用は保留。原因のある一度の条件変更以外は同条件反復/上限継ぎ足しをしない。残リスク採用は本人の明示判断であり自動許容しない。

### 2. 固定契約に沿う単一production候補の設計・build

機能比較候補4a77をopaqueなROMとして積み重ねず、原版Rev.1とrepo source/識別済み変換素材から再生成する。採用block・entry hook・原版変更byteの目的/旧値/新値・ROM所有範囲・依存sourceを一つの実配置表へ整理する。Unit6の原版slot復帰とUnit7の18byte transientへ旧PoC機構を変換し、旧FF20..FF41依存・到達不能probe・未採用helperをproductionから除く。

- **進める根拠**：独立build2回byte一致、2 MiB内/非重複、許可表外の原版差分0、header/checksum正当、原版source前提をassert、必要call/jump/abort/native returnのABIとcontext寿命成立。旧RAM依存が実際の到達codeからなくなったことをsourceと対象runtimeで確認する。
- **止める条件**：新persistent RAM/flag、共通機構追加、保存形式変更、2 MiB超過、確定仕様変更が必要。既定配置を黙って広げず具体案を本人へ返す。
- 失敗候補はstableへ昇格しない。修正は局所commitで追跡し、直前の検証済み基点へ戻せるようにする。

### 3. 人工入力とROM切替に依存した不足を最小範囲で閉じる

同一production候補で、通常の乗船/map更新/上陸から船の6byte（1015..1018、11B2..11B3）が生成・保持されることを確認する。承諾前の保存データからでも、来歴と原版setterを証明できれば使用可。途中の船値移植・座標/進行/石/結果注入はしない。正常な通常セーブを開始点にできなければ、必要な入力だけ本人に求める。

承諾→通常map帰路→真正船接触→九石一回返却→港/B8=3を**途中ROM切替なし**で接続する。保存による区間分割は同ROM/hash/直前state連鎖を守り、最初のsetupと後続書換え0を区別する。戦闘強化を製品へ組み込まない。原版で成立する通常装備/能力の入力を使い、必要なら本人が用意する到達済みsaveを使う。全story踏破やゲームbalance再調整を新ACにしない。

- **進める根拠**：原版生成の船情報、授受前後B8/B9/石/装備、一回性、通常戦闘後の進行、人物/台詞/音設定、原版港/field操作復帰を連鎖した証拠で確認。強化fixtureでしか確認できなければ非強化の証明とはせず採用時の明示留保にする。
- **上側接触**：既存sourceの到達条件と固定fallbackをまず照合。通常到達できると分かれば一例だけ通常入力で確認し、授受開始前guard・向き/XY/camera・本文/終了を検査。短い調査で到達性を決められなければ4方向完了とせず本人へ留保を提示する。無断の座標注入、長い探索、位置制限の正式採用で埋めない。
- **止める条件**：石だけ消える、船所属を失う、返却の重複/欠落、既存actorを壊す、帰還不能。再現可能な最小入口を保存し、その不具合だけ修正する。

### 4. production変換で影響する保護・保存・中断を確認

必要な一連経路はSherylの実入口→条件/二択→戦闘/採用曲→勝利一回報酬/field、および上記Magic。敗北・採用通常逃走は非報酬/context閉鎖を保つ。旧componentの全matrix再演ではなく、変換したresolver/一段call/jump/abort、active人物、battle/audio、SAVE/LOADに接する既存代表例を再利用する。

B8=0..3の既存save互換・B9独立・石/装備/船の保持、actual LOADとpreviewの区別、root end/reset/LOAD後の旧context非復活を確認。少なくとも変更したlifetimeが実行中の中断と非対象原版委譲を比較する。native前提が成立しない旧stateはcold boot/通常LOADから作り直し、state移植で合わせない。

- **進める根拠**：新候補の必要経路完走、原版対照可能な境界のCPU/live stack/保護RAM・SRAM一致、許容差はアドレスとwriter/理由を列挙。音源/payload不変、各効果後のparameter/cache復元。新規diagnosticは工程1の分類へ戻す。
- **止める条件**：既存save破損、原版NPC/通常敵/既存曲の変更、旧scene復活、報酬の誤付与、未説明差、Lua例外/timeout。環境観測不備とゲーム不具合を分け、失敗を保存したまま局所再検証する。

## 正式採用の判断材料と承認境界

各工程の結果は既存confirmed/checkpointへ限定記録し、必要なcompact JSON・builder/checkerのみ追加する。新しい管理基盤/常設CI/引継ぎbundleは作らない。

採用前に、一つの候補hash・再生成手順・原版差分/容量表、上記ACのPASS/FAIL/未実行、未解決診断、入力の人工性と上側留保、既知の採用差をまとめる。本人のMesen最終確認には、実際の候補と必要な操作/期待結果を示し、台詞・人物・音・帰還の見え方を確認してもらう。新しい音の再設計やpixel完全一致は要求しない。

判断は分ける：
1. このPLANに基づく**限定調査/実装・検証の開始**を明示承認する。
2. 結果と残リスクを見て**正式候補の採用**を判断する。未解決を受け入れるなら対象と影響範囲を具体的に記録する。重大な実行不具合を「既知差」として隠さない。
3. ROMそのものはrepoへ公開しない。BPS等の配布物の生成/公開先と公開範囲は、その段階で明示指示を確認する。

**現在：同一候補Magicの帰港に続き、同一新SRAMによる原版/候補の通常SAVE/reset/実LOADを各1940framesで比較し、同じ16診断・保存内容・native ABIを確認。別の46frame描画継続も一致。25,700件全体の遡及説明は未達。上側は限定source領域で通常到達根拠がなくruntime未確認を維持。Sheryl割込み窓は13模擬例/4自然対照/1no-opとsource合成で限定確認した。自然な対象窓hitは0、任意IRQ/全timingの証明ではない。既定の有限検査を終え、本人のMesen最終確認と留保を含む採用判断へ渡す。正式採用・配布は別判断。**

## 工程1の限定結果と残留判断（2026-10-06）

[診断調査の正本](../../research/confirmed/SFC_UNIT10_RETURN_DIAGNOSTIC_2026-10-06.md)で、固定coreの初回警告/metadata仕様、同じゲーム出力の8075件→0件、復元で失われる4点の実write履歴、原版graphics転送5frameの比較一致を確認した。旧8075全件の過去PC/frame/保存前履歴と有効化時点は回復できず、全件無害ではない。工程2は未着手。

工程1の原因未確定による採用保留は維持する。推奨する次の扱いは、遡及不能な旧観測を留保したまま、工程2で構築する単一候補を正常boot/実LOADから前向きに評価し、工程3/4の初期化・原版保護・save/中断の結果で採用可否を判断すること。新しい未初期化依存/未説明差なら局所修正または本人判断へ戻す。これは工程1の条件を自動緩和した決定ではなく、限定成果と残留判断を分けた提案。正式採用・配布は別判断に残す。

## 工程2への進行方針の承認（2026-10-06）

本人は「過去ログの追跡を区切り、工程2の正式版候補を組み立て、正常起動・実際のロードから検証する。旧診断と正式採用の保留を残す」という質問に「その方針で進めて」と回答した（Slack1791254960.483539、質問1791253933.077779）。上記の提案を採用し、工程2と、進行条件成立後の工程3/4を進める。旧8075全件の遡及証明を反復せず、履歴の限界を保持する。

着手時は、現在4a77候補の到達codeとFF20..FF41依存をUnit6/7契約へ対応付け、原版＋source/識別済み変換素材のbuild入力、原版差分、使用領域を確定する。旧opaque PoC ROMをproductionの唯一のsourceにしない。新候補の未初期化依存/未説明差は切り分け、必要な判断へ戻す。正式採用・配布は別判断。

## 工程2のsource棚卸しとSheryl battle lifetime案（2026-10-06）

**状態：読取専用の棚卸しと設計候補まで。新ROM/build/runtimeは0。source再取得と下記の局所責務変更の判断を待つ。**

### 確認済みの入力・差分

current4a77は原版領域に92変更byte/31論理範囲を持つ。これは現比較候補の棚卸しでありproduction許可表ではない。45個のrepo textをmain5984e4fのblobへ照合し、WSCからの画像5376byte・palette32byte・敵定義30byte・spell cost80byte、採用SPCからの曲30 sequence3564byteが現候補に一致した。これらの素材にopaque PoC ROMを使う必要はない。

一方、現在の復旧buildはstable/return-nine等のprebuilt ROMに依存し、Sheryl/battle基層は9/23のconnection PoCを引き継ぐ。正規sourceを回復してfinal emitterを原版Rev.1＋FF拡張へ直接適用する。歴史的ROMのコピーをsource buildと呼ばず、占有non-FF byte数を最終予約容量へ代用しない。

選択証拠：[UNIT10_PRODUCTION_INPUT_INVENTORY_2026-10-06.json](../../research/evidence/UNIT10_PRODUCTION_INPUT_INVENTORY_2026-10-06.json)。

### source取得の障害

必要な既存artifactは `SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.zip`、13,078,045bytes、SHA256 `9c082ca0ba97583344e93785adf6942f096573c8081766352358fccc36baf3ac`。Library ID `libfile_290c3157c3c481919166cc58e5a31488`。中の `analysis/work/sheryl_event/build_connection_probe.py`、README/verify_connection.py、同梱9/22 display checkpointの依存builderが必要。

Libraryは原本/一回retry/新しい複製でHTTP502。repoのarchived ZIPはUTF-8 decode不可、base64指定でも空内容となりbytesを取得できなかった。アクセス拒否ではなく転送/形式の障害であり、追加retryを止めた。本人へ同じartifactの再添付を依頼済み。読めるコピーが届けばhash/manifestと必要sourceを確認して再開する。ROMだけを抽出して欠けたsourceの代用にはしない。

### なぜ旧parent backupを機械的に削除できないか

4a77にFF20..FF41へのliteral命令13箇所が残る。主なpayloadは21:B400のdepth1byte＋原版slot32byteの保存/復元。残りはstartup、NPC保持、LOAD、reward、musicのvalid判定で、Magicの追加helperには直接legacy operandがない。間接アクセスを全ROMで網羅したという意味ではない。

現21:BC00は承諾後root0を22:B012..B015へ置換し、`1B 08 00` の後に親cursor/endはいずれもB015となる。親の残scriptはない。現方式はnative battle開始時にdepthを0へ戻すため、battleメッセージがslot0を再利用する。既存737e6f世代の実stateではdepth0/slot0=1A:E537..E538、backupにはdepth1/22:B015..B015が残る。この関連codeは4a77にも保持されている。Unit6の通常一段callの原版slot生存だけでは、このbattle excursionを処理できない。

固定18byte内にもpending/active/selector/RNG/scopeの生存用途があり、33byteを単純移設できる根拠はない。別RAM、CPU stack、任意の原版slotへbackupを移す案は採らない。

### 一本化した設計候補：会話終了後の内容限定・同期battle

1. 承諾先をbattle子callから既存の通常root終了tailへ変更する（22:BA52/endBA53が候補）。窓の閉鎖と原版root終了を実証する。
2. 最初の原版会話から戻った外側21:B000だけが既存phase04を一度消費し、overlay scope FF10..11を0にする。新choice tokenは作らない。
3. 登録されたprivate callsiteから20:8200→原版01:8005を同期呼出し。既存FF00/02/03/07のowner/pending/selector/liveを使い、架空のevent slotをFF01へ入れない。
4. startupのpending一回消費、active昇格、cleanup/LOAD/reset時の16byte clearを維持する。
5. 正規のprivate復帰点だけで原版結果とB8一回性を判定する。勝利時の既存storageと新しいpostbattle会話は維持し、新scopeで会話を開始してroot終了時に消去する。

責務移動は三点：battle開始の所有根拠をslotから登録callerへ、帰還時NPC保持をFF41から正確なnative return-stack位置へ、報酬資格を旧phase04→05→06/07→08から有効startup/cleanupを経た同期復帰の制御フローへ移す。単なるmarker置換ではない。

書換え対象候補は21:BC00/B000、20:8200/8400、21:B600/B700、既存01:C139 gate、24:8000 music wrapper、21:C000/C100/C200/BD00、B400 backup/旧0800登録、A184のSheryl専用hook、B800のFF41 clear。新しい共通hook/RAMを追加する提案ではない。具体的配置は未採用。

外側の入口DP1800/DB01と、最初の原版会話復帰後DP1200/DB00を区別し、旧native callのX/Y/DP/DB/Pとfull Aの保存責務を新adapterへ明示する。C139のprovenanceは任意stack探索ではなく、原版固定callchainの6,S..8,Sと9,S..11,Sを候補とする。新配置の実証前に安全と断定しない。

### 契約差と必須の判定

Unit6の通常一段call・原版A154/A168 unwind、および§6の試験済みnative0800 excursionの結論は変更しない。本案は一般native opcodeを再定義せず、Sheryl専用battleをlive overlay parentの外へ移す追加adapterの提案。Unit7の18byte/正常root終了のscope消去/cleanup・LOAD無効化は維持するが、上記三責務の新しい根拠は既存証拠から自動的にPASSにならない。ここが実装前の局所設計判断である。

承諾→root終了/scope0/depth0→pending→native startup、拒否/idle/対象外の非起動、caller不一致fallbackとABI、勝利/通常逃走/敗北reset、NPCと元位置復帰、Song30、実LOAD/中断、legacy実アクセス0を変更した経路で確認する。startup未成立・native早期return・古い勝利結果から報酬可能なら案は未成立として止める。原版C11Aの結果zero初期化があるだけで、全てのprivate復帰が有効startup/cleanupを通ると推定しない。変更する短い公開/消去windowのNMI/再入だけを対象とし、全matrixを再演しない。

**再開条件：必要sourceを取得し、このSheryl限定の責務移動案を採るか判断する。現時点は提案のみで、契約変更・新adapter実装・runtimeは未実施。旧8075留保と正式採用/配布の別判断は維持する。**



## 工程2：source回復とSheryl局所変換の限定結果（2026-10-06）

本人のsource再添付と「シェリルとの会話について進めて」（Slack1791256685.251629、提案1791256404.931729）を受け、上記の同期battle案を限定実装した。[Unit10 checkpoint](../../checkpoints/UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md)を現在の再開点とする。source待ち/設計判断待ちは解消。

候補 `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b` は原版SFC/WSC・採用SPC・sourceのみで2MiBへ再生成。独立build2回、最適化実行、公開folder構成がbyte一致、103非重複範囲/拡張35,972bytes/原版変更89bytes。旧backup依存を生成codeから外し、A184を原版へ復元。

Sheryl正常起動・実LOADからの会話終了/depth0→scope0→private pending/startup、既存人工fixtureによる勝利一回E4/新会話/元の位置、通常逃走非報酬、自然敗北、pending/battle reset→再実LOAD、同候補state連結の再会話非重複を確認。新RAM0。138opcode caseと保存evidence1,614検査の限定結果を記録。

正常private09経路と通常caller委譲を対象にし、途中pendingを人工破壊した任意RAM破壊耐性を新ACにしない。原版bit40早期skipは結果を0にし、reset/LOADはprivate continuationを破棄した。未到達のstartup異常を実行済みPASSへ変えず、現実の新経路があれば再評価する。

留保：古いobserver本文/即時equipment captureの欠損、v3入力待ちFRAME_LIMIT、原版no-entry control、人工勝利、reset2例の16診断。他の主要v4走行は診断0だが、全初期化や全件無害ではない。旧8075・Magic上側等の留保も維持。

次は同一候補Magicの通常boat生成/承諾→帰路→回収と、移行に接する必要な原版委譲・保存/中断代表例。まだ全工程PASS、stable昇格、正式採用・配布ではない。既存matrixの全面再演や自然story長時間踏破を追加要件にしない。

## 工程3/4の限定追記：Magic前半・保存・非対象NPC（2026-10-06）

同じ候補ed4365c6…を継続。既存の承諾前aligned fixtureについて、船6byteと歴史的native上陸・原版setterを照合した。そのstate自身のROMで通常SAVEし、得たSRAMを無変更で候補へcold LOADしてから、承諾・8石剥奪/SE96・6人退場・通常map帰路を接続した。初期alignmentの人工性と歴史的出航observer欠損は保持。現在候補によるfreshな乗船→上陸の実証ではない。

候補開始後は11区間/3642frames、途中ROM切替・ゲーム値注入0、診断0。海岸接近31/38waypointで原版敵event0E06へ接触。HP83/max110、武器8record全FFのため行動確定をせず、保存済みmenuで停止した。原版敵HP65は確認したが戦闘勝利・回収・港/B8=3は未達。既存の強化recipeを開始前だけに用いる別入力、または装備済み通常saveのどちらで続けるか判断待ち。追加強化を未実行のまま記録し、現在の無強化連鎖を保持する。

独立の保存代表例はB8B9=1Dの通常SAVE→reset→実LOAD（1302frames、診断16、既存combat-fixture由来）、既存2D/3D saveのcold LOAD（各638frames、診断0）、Driveからの原版00 saveのcold LOAD（639frames、診断0）。bag/船/B8B9/contextを確認し、1DではE4・装備・slot1 checksumも確認。2D/3Dの新SAVEや全slot matrixではない。16診断の同条件原版reset比較は未実施。

非対象NPCは互換性を先に証明した歴史的native入口から、原版/候補各5frames。5共通境界行のCPU/live stack・保護RAM一致。full WRAM差はpop済みstackの6byte/4byteだけでwriterを特定。1回のobserver命令cap失敗を保持し、固定境界観測へ局所修正後は両側診断0。通常会話全体やSRAM比較ではない。

詳細・入力hash・失敗・診断・到達済み/未実行の区別は[Unit10 checkpoint末尾](../../checkpoints/UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md)を正本とする。工程3の残り、上側接触や必要な中断/audioの未閉鎖範囲は既定PLANに従う。正式採用・配布の保留は変わらない。

## 工程3/4の限定追記：承認済み強化入力での同一候補帰港（2026-10-06）

本人は開始前だけの既存HP999/能力99/アイアンソード熟練度15の別入力による再走行を承認した（Slack1791263529.588589、質問1791262275.941279）。実際の変更は既存recipeと同じ10byteだけ。元の無強化連鎖は保持。自身のROMで通常SAVEした後、候補ed4365c6…を正常起動・実LOADし、以後のboat/座標/石/結果/RNG/敵HP変更やROM切替は0。

同一候補13区間/5289framesでMagic承諾、6人退場、通常map帰路、原版敵への通常アイアンソード勝利、真正船接触、九石一回返却、後の人物/台詞、原版港map0015/hero4E42/B8B9=30/context0へ接続した。各区間診断0。帰港部分927frames、9回SE86 acceptance、inventory18write、九石各1、各効果後のaudio parameter/cache復元を確認。初期boat alignmentと強化入力の留保は維持し、通常能力の証明にはしない。

初回承諾のLua key型誤り1375frame停止を保持し、jobだけの1回修正で再確認した。通常戦闘の2Right observer cap202frameも保持し、画面/VMが一致する既存の1Right helperでその同じstateからnative勝利へ続行した。失敗をPASSに書換えたり途中の値注入で通したりしていない。

新portから通常SAVE→reset→実LOAD（1302frames）は九石/装備/能力/船/B8=3を保存しcontext0へ戻ったが、**25,700診断**を出した。同じ新SRAMを候補と原版で正常起動・実LOADした対照は各638frames/診断0、保存508byte等と港画像が一致。元port MSSの5frame sampleでは12readのwrite history0と原版同一命令を観測したが診断0。検出履歴/enable条件の差を示す限定材料であり、25,700全件の原因・無害性は未確定。旧16/8075の留保と分けて記録する。

次に推奨する最小対照は、同一新SRAMから原版/候補の正常LOAD→通常SAVE→reset→実LOADを各1回、MSS復元なしで揃えるもの。保存・共通境界・選択readのPC/値/履歴を比較し、候補固有差/保存破損/1回のbounded上限で止める。この追加対照は未実行。全story/全Magic再演や過去25,700全件の遡及追跡を新たな条件にしない。

残る採用材料は、この新診断の評価、変更したSheryl publish/consume/clear窓の限定NMI/IRQ・再入確認、上側接触の自然到達性または具体的留保、本人のMesen最終確認。Sherylの現probeと138opcode caseは割込み窓の到達/復帰を網羅した証拠ではない。既定PLANの小さい窓に対象を絞り、全IRQ matrixや任意RAM破壊耐性を追加しない。正式採用・stable昇格・配布は別判断。詳細は[Unit10 checkpoint](../../checkpoints/UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md)と[限定証拠](../../research/evidence/UNIT10_STRENGTHENED_MAGIC_ROUTE_2026-10-06.json)を参照する。

## 工程4のmatched保存/reset結果と上側source評価（2026-10-06）

前節の推奨対照を実行。原版/候補は同じ新SRAMから、途中MSS復元なしで正常LOAD→通常SAVE→reset→実LOADを各1940frames、SAVE1/reset1/LOAD14で完了した。29人分のcharacter圧縮/展開、508byte event block、checksum・他slot、共通native ABIと保護対象、新SRAMが一致。診断は同じ16 address・同じphaseで、reset後2件＋最終実LOAD後14件。選択readの値81個は一致したがcallback PC/X文脈8個と累積counter20個は異なり、16警告そのもののinstruction PCは未取得。全読取・全未使用RAMの一致や25,700件全体の無害性へ拡張しない。

黒い終端はoffline MSS/native sourceで、原版VRAM copyの残り91byte、forcedBlank解除/fadeより前と確認した。元の対照を保持し、各終端から別のMSS復元付き無入力追試を各1回実施。46framesでnative copy復帰→full fade→field-service境界→2描画frameを確認し、元の保存内容と全SRAMを保持、原版/候補の港PNGも一致した。追試の診断0は別の検出履歴であり、連続対照16件を代替しない。先行observer capture-context失敗1回と局所修正1回も保持。上限の延長・追加retryは0。

Magic upper rowはsourceに存在するが、現在の承諾前terrain/actor graphではfront87cellとnorth67cellが分断。native coordinate eventsと0500..08FDのF9入口6個にもnorthへの経路がない。限定領域/現在状態に通常到達根拠はなく、runtime未確認を維持する。別のstory/script配置を全否定せず、人工座標・推測移動・4方向PASSでは埋めない。

現在の直接の次工程は、既定Sheryl割込み窓の条件をsourceと現在候補の限定観測で閉じること。自然な観測と別の明示的な模擬fixtureを混同せず、canonicalなMagic経路/製品codeは変えない。IRQ/DMA/復帰条件を確認できないときは具体的なowner/境界で止める。本人のMesen最終確認、留保を含む正式採用、stable昇格・配布は別判断。

根拠：[matched保存/reset・描画proof](../../research/evidence/UNIT10_MATCHED_SAVE_RESET_RENDER_2026-10-06.json)、[upper source到達性](../../research/evidence/UNIT10_UPPER_CONTACT_REACHABILITY_2026-10-06.json)、[checkpoint](../../checkpoints/UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md)。
