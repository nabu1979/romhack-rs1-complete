# rs1-complete

SFC版『ロマンシング サ・ガ』Rev.1を基準に、WSC版で公式に追加・補完された要素を必要最小限の差分で統合する「完全版」プロジェクト。

## 目的

SFC版の既存ストーリー、会話、イベント、ゲーム性、映像・音響上の雰囲気を可能な限り維持しながら、WSC版で公式に補完された不足要素をSFC版へ戻す。

主要対象：

- シェラハ戦と前後イベント
- 光のダイアモンド
- 魔のエメラルド
- WSC版で正常化されたデステニィストーン関連機能
- それらを成立させるイベント、敵、画像、音楽、状態管理

G&S 6.5等は技術資料・比較対象として利用するが実装基盤そのものとはしない。独自ストーリー、独自バランス調整、既存要素の無関係な改変は原則対象外。

## 現在の作業地点

**現在は Unit 9「integration PoC / protection / regression report」。**

Unit 0〜8は、それぞれの承認済み範囲でPASSしている。

### 再開時に最初に確認する状態（2026-10-04）

- 技術的な最新checkpointは [UNIT9_SONG30_TRANSFER_2026-10-04](checkpoints/UNIT9_SONG30_TRANSFER_2026-10-04.md)。以降の各工程の記述・hashは、その工程時点の履歴として読む。
- 最新の限定fixtureは2 MiB、SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`。Magic追加承諾のactor06最終退場を原版hide/同期で補完済み。前段06ce7fe…のmusic/石結果は各hashの履歴として維持し、新fixture全体回帰とはしない。既定scopeの確認により残6石の公式0x10補完と合法class代表のnative計算/actor転送も限定確認。前段2f6ae88e…から6定義byte＋checksum2だけ変更。直前737e6f…からE8公式定義1byte＋checksum2bytesを補完し、通常装備/actor転送を限定確認。以降のmusic/party結果は各旧fixtureの履歴であり、新fixture全体回帰ではない。前段8d2bb18c…では曲0x30のdata-only登録と原版65816による明示request seam転送/選曲がbounded PASS。前段Magic/通常SAVEの結果は2cc40a…fixtureの履歴であり、新fixtureの全ゲーム回帰ではない。固定payloadの4声・pitch/control・KON/KOFF・2loop再生も限定PASS。後続の自然なシェラハ選曲と勝利/逃走/敗北/再入lifecycleも限定確認。scope guard一件の診断1377は未解決。
- 上陸操作はユーザー確認とnative入力で解決済み。茶色の岸壁と赤い松明を避け、海を迂回して空いた緑へ向けてA。ユーザーの指摘により長いdungeonの逐次徒歩探索は停止し、追加処理の入口/出口契約へ検証対象を絞った。通常map間伝播・連続storyは未検証のまま保持する。曲30の原版65816転送/request seam選曲は限定PASSとなり、固定payloadのnative再生観測も完了し、自然なシェラハ戦開始と終了時の選曲も限定確認。単一guard診断差分は3組freshで未再現、過去enable状態不明として区切った。曲30実行中reset→既存保存title LOADも候補/前段一組で確認済み。後続で真正な原版加入2人partyの第2member装備石gateも限定確認。E8通常装備/戦闘転送も限定確認。残6石もユーザーが既存の補完想定を明確化し反映済み。actor06最終退場は限定確認。起床の実表示は本文10で自動配置へ戻ることを確認し、明示配置という静的推定を訂正。6 map NPCのWSC入替/時間差退出とSFCのID/queue非互換を静的に確定。素材native再ロードとzero-transient in-place立姿probeは限定確認。一方、調べたnative待機施設だけではWSC時間差/全退出待ちを保証できない。候補Aの第1入口で限定ABI/reset/guardとinactive経路のIRQ/NMI/stack条件を確認。active6人のfirst-step pairまで限定確認。0Aのfirst-leg補間drainまで限定確認。scene共有update adapterを固定2回で機能確認（自然接近診断例外あり）。公式E4 prefixを38共有updateで限定確認。最初の一人のE6/順次起床を56updateで限定確認。全6人の順次起床を336updateで限定確認（4process診断0・97byte差を全帰属）。台詞前C354で停止し、041F/台詞接続・全退出・一般の接触予約は未確認でscene未採用。共通interpreter/RAM変更が必要なら実装前に判断する。ユーザーの記憶も仮説として照合し、現text/magehide subsetを完成画面としない。accepted_fieldは原版02D0の保留requestがあり、clear画像とscope0だけではquiescentと判定しない。位置推測の反復、font拡張、採用済み逃走方針の再調査へ戻らない。
- Unit 7のB8と`7F:FF00..FF11`は配置契約として確定済み。ただし現行Unit 9 fixtureは歴史的PoCを継承しており、FF20..FF41を使う旧機構の除去・契約への変換まで検証済みという意味ではない。Unit 10の最終実装開始は別途明示承認が必要。
- 状態復元・整合性整理だけのsandbox委任は報告・停止済みの履歴。2026-10-04のユーザーの明示指示「では、エージェントガバナンスのrs1-complateを有効化し、作業を引き継いで進めよ」により、`rs1-complete` の案件運営・継続実行を再委任された。現行Unit 9の承認済み範囲で進める。南岸画像に対し、ユーザーから「前方の茶色は岸壁であり、海を迂回して側面の緑が露出した場所から上陸する」と操作回答を得た。その回答に沿った上陸・native帰路接続の限定検証まで完了。Unit 10の別途明示承認と既存確定仕様は変更しない。

固定payloadのnative再生もbounded PASS（2026-10-04）。8,000frames/exit0/診断0、4声の5,107segments・812controls・2,278 DSP KON・1,997 ties・368 rest releasesが一致し、各声の原版F1 loop returnを2回確認。21 semantic negativesとnormal/optimized verify-only PASS。ROM変更0、9bootstrap blocks/sequence/sample不変。準備済みfield＋明示request seamであり、自然なシェラハ戦選曲は次工程。

自然なシェラハ開始選曲/lifecycleを限定確認（診断例外1件あり）。通常A→承諾で曲30、勝利1D→field10とE4一個、通常ID7D逃走→field10/非報酬、敗北12→init/title18、逃走後再承諾で30再始動。新296-byte wrapper/newRAM0、original追加差分call先bank1byte＋checksum4。2MiB候補SHA-256 `737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248`。 59完了実行、21厳密guard対照、645 opcode-model cases、18 evidence negativesとnormal/-O検査済み。guard一件の1377診断と終了時WRAM残値差を保持し、全体clean/PASSとはしない。正本：[自然選曲](research/confirmed/SFC_UNIT9_SHERAHA_MUSIC_ROUTING_2026-10-04.md)。

曲30実戦中のreset→既存slot1のnative title/file/Yes LOADを候補/前段一組で限定PASS。各638frames/exit0、3preview＋actualLOAD1回、曲30/02→boot21→title18→保存field10、map02/42:56・B8/B9=0/D・所持品装備を復元。旧contextはLOAD前に消去し、その後180frames非復活。SAVE/SRAMwrite/報酬/storage/新戦闘0。 両実行16診断は保持。新たな保存data変更や全slot反復なし。

2人partyの第2member装備石による通常入口を限定PASS。原版ホーク加入が全128-byte member2 recordと人数1→2を初期化。その後の明示fixtureでE0だけをbagから合法な第2member指slot00CFへ移し、通常シェリルA→classifier1→二択→中止を確認。E0だけ欠く対照はclassifier0→原版会話。 3主要実行exit0/診断0、両128-byte character records/所持品/進行/位置を保持。正本：[第2member gate](research/confirmed/SFC_UNIT9_SECOND_MEMBER_GATE_2026-10-04.md)。

Emerald E8の公式定義08→18を補完し、通常head装備→原版再計算8000→native battle actor転送を限定確認。前段737e6f…からE8/file0EE108とchecksum007FDC/007FDEの3bytesだけ変更、2MiB/追加allocation0。新SHA-256 `2f6ae88efc1bdc399c0520022aeb2f69e1e210b47aca4466c0a8fa4bde1f631f`。 独立build一致、10実行exit0、normal/-O/180artifact hashes/11negative controls。BE/bag-only全WRAM一致。BE固定側battleの24,152診断を保持し全体cleanとはしない。正本：[E8装備/転送](research/confirmed/SFC_UNIT9_EMERALD_E8_2026-10-04.md)。

既定のWSC石正常化方針をユーザーが再確認し、残6定義E0/E2/E3/E5/E6/E7へ公式controlbit0x10を補完。bit shiftではなくenablebit追加で低位class/他4bytes不変。全10定義E0..E9が公式WSCと5bytes一致。新2MiB SHA-256 `06ce7fe00e74321ffb7df2ccd0947494e4caf4d11dfd10fc9650ee18eb43e574`、前段2f6ae88e…から6bytes＋checksum2だけ変更、allocation0。 18新規実行exit0/今回診断0、324artifact hashes/15negatives/normal/-O PASS。Ruby8044・Topaz8010・Moonstone9000の通常装備/actor転送、既存E9/所持のみの全WRAM一致を確認。旧診断残差や他fixtureの未確認範囲は維持。正本：[残6石の正常化](research/confirmed/SFC_UNIT9_REMAINING_STONES_2026-10-04.md)。

Magic追加承諾内のactor06最終退場を限定PASS。石8種消去後・喪失台詞前へ原版と同一の4A0603027F7F＋0174同期を接続。同じ会話の原版01:C43Dが術士座標1133/1134を7F/7Fへ書き、後続喪失/起床/B8=2/通常終了を保持。新2MiB SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`。 6実行exit0/診断0、normal/-O/156hash/14negatives。拒否は全WRAM一致、承諾後idleの別NPCwander差は明記。正本：[actor06最終退場](research/confirmed/SFC_UNIT9_MAGIC_MAGE_HIDE_2026-10-04.md)。

6 map NPCのWSC source契約を確定し、SFCとの差を記録（実装/runtime0）。WSCは6体を順次入替後に起床台詞、6queueを時間差で中央x75へ合流/下方退出させ、全体待ちの後C0=2。SFC0D..12は別の既存NPCなので逐語ID移植不可、24byte追記/WSC00/E待機もSFC16byte上書き/停止/未実装と非互換。 立姿descriptor06B5は原版他16箇所の既存素材、F9 table2bytes補完は候補に留める。normal/-O静的JSON一致。正本：[6 NPC source契約](research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md)。

素材/zero-transient初期化の限定probeがPASS。通常Y→Bで既存06B5をnative再ロードし、原版4A/47で07..0Cを立姿へ変換。0D..12を含む他NPC/全座標/queue/移動状態を保持。stable4f091f…は不変、probeは完成sceneへ未採用。 NMI比較の保存PC1byte例外は明記。待機側は7source anchors/17counter modelの静的検証で不足契約を固定。正本：[立姿probe](research/confirmed/SFC_UNIT9_MAGIC_STANDING_MATERIAL_2026-10-04.md)、[待機契約追記](research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md)。

Magic専用stack-local候補Aの第1入口だけで、4 pumpからの正常復帰・live-frame reset・8 guard拒否を限定確認。stable4f091f…は不変。36 native service呼出（32 thunk＋00:8003 4回）、C38D16回、NMI4回を観測し、元CPU/live stackと40-byte局所frameの契約を保持。対象07..0Cのservice、後半入口、IRQ重複、stack下限所有権、非reset unwindは未確認で、Aの全体安全性は未確定。 詳細は[六NPC契約のABI追記](research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md)。旧timeout/width-bugはFAIL、reset診断2件を保持。

追加のsource条件付き短測定で、第1入口のinactive4-pumpについて実H/V IRQ無効・4200全mirror書込0・NMI非重複・既存接触予約不変を確認。これで前段のIRQ/NMI不明をこの条件内だけで閉じる。active6人/standing/movement/後半入口は未確認、stable4f091f…不変。 詳細と条件は六NPC confirmedの末尾を参照。

6人のnative立姿初期化後、公式routeの最初の通常歩行1stepと停止対照を3pumpで比較し、原版writerによる6座標更新・正常ABI復帰・対象外RAM保護を限定確認。補間は残り、可視移動/全退出の完了ではない。 stable不変、正本は[六NPC契約のactive追記](research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md)。

0A一人の公式first leg（71:4A→73:4A）で、native queue終端後も補間が残ることを観測し、補間4bytesが0となったpositive predicate後だけ復帰する限定probeを確認。全6退出・待機clock・scene採用ではない。 公式WSCは全actor共通のVBlank-paced updateで待機を数え、SFC巡回数の単純転用は未採用。詳細は六NPC confirmed末尾。

scene共通updateの接続候補を固定2updateで機能確認。原版の背景4体巡回を維持した後、6人を各1回追加serviceし、2回目の重複でも二重stepなし。候補の自然接近に診断21,341件を保持し、工程全体cleanとはしない。 source/再現/限定範囲は六NPC confirmed末尾。

公式08 prefix00,E4,34を38共有updateで限定確認。1で00、2〜37で36待機、37のR0では動かず、38だけでnative初step79:4B→78:4B。全6退出やE6の証明ではない。 新pair4process診断0、過去診断は未解決。詳細は六NPC confirmed末尾。

最初の0Aだけの順次起床を56updateで限定確認。update1後に原版4A/47で立姿を公開し、E6のR0到達55では終わらず、56の別phase後に復帰。5人は寝たまま、次の人/台詞は未実行。 詳細は六NPC confirmed末尾。stableは未変更。

### Unit 8完了結果

2 MiB capacity/reproducibility specimenを2回独立生成し、byte一致を確認した。

- 追加1 MiBの予約量: **33,500 bytes**
- 残余: **1,015,076 bytes**
- 使用率: **3.1948%**
- 空き: **96.8052%**
- reproducible output SHA-256: `c494e5baac7ffe414de6b8a7bfc6db02c74de67bcda0c7063d6a82a84f75a311`

原版1 MiB側の変更は、2 MiB化に必要なROM-size byte `007FD7` とchecksum/complement `007FDC..007FDF` の5 bytesだけ。承認外original-byte変更は0。

9/23統合PoCのexpansion領域は、古いPoC機構も含めた**保守的superset**として容量計測に使っている。最終hook配置や最終production architectureへそのまま採用したわけではない。

Unit 8正本：

- `research/confirmed/SFC_UNIT8_CAPACITY_BUILD_2026-10-03.md`
- `research/evidence/UNIT8_CAPACITY_BUILD_2026-10-03.json`
- `checkpoints/UNIT8_CAPACITY_BUILD_2026-10-03.md`
- `tools/unit8_capacity_build.py`

**ROMサイズ方針は2 MiBを維持する。** Unit 9で必要な統合実装は、残余1,015,076 bytesの範囲で収める。具体的なrequired implementationがこの残余を超える場合だけcapacityを再オープンする。

### Unit 9の現在地点

既存の既知正常skeletonでは、

Sheryl field dialogue → Sheraha battle → victory → field redraw → post-battle dialogue → conversation end

まで接続済み。

さらにSheryl側のgate/reward componentはbounded runtime PASS。

確認済み：

- 7石条件は `26/E0/E1/E2/E3/E6/E9`。party装備＋原版common inventory 62 recordsを対象に判定する。
- B8=0の初回側では、原版common inventoryに1枠以上の空きが必要。
- B8>=1は完了／再訪側として分類し、再戦・重複報酬へ進めない。
- 報酬成功時は最初の空きcommon inventory recordへ `E4,count01` を追加し、B8を `0→1` へ更新、隣接B9を保持する。
- common inventory 62 records満杯時は報酬を書かず、B8も更新しない。
- B8>=1ではDiamondを重複付与しない。

Confirmed:

- `research/confirmed/SFC_UNIT9_SHERYL_GATE_REWARD_RUNTIME_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_GATE_REWARD_RUNTIME_2026-10-03.json`

二択のnative-input接続もbounded PASS（2026-10-03）。既存map02位置から通常入力で会話・公式説明・二択へ入り、上段承諾と「下→上→承諾」は原版戦闘初期化入口 `02:8000` へ、下段中止は両窓を閉じてfieldへ戻る。無入力90 framesは待機を維持する。選択値・CPU entry・event cursorの強制は行っていない。

中止時は所持品とB8/B9を保持し、古い勝利bitが残っていてもpostbattle textへ進まない。6組の対象外比較はCPU/live stack一致、その他WRAM一致。使用済みstack5 bytesの差はNMI復帰先とhelper push/popの証拠を記録した。

このchoice単独の確認範囲は会話／選択からbattle **入口まで**。続く戦闘・報酬・postbattle往復は後述のreward connectionで限定確認した。歴史的PoCのFF20..FF41をproduction配置へ採用したものではない。

- `research/confirmed/SFC_UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.json`
- `checkpoints/UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.md`

初回gateの実会話への接続もbounded PASS（実行UTC日2026-10-02）。7石＋原版common inventoryの空き1枠＋B8=0のときだけ既存二択へ進む。装備／共通所持品／混在、7石の各欠落、原版62枠満杯、count0の空き、B8=1/2/3/15を含む17ケースと3組の原版会話対照を確認した。所持品・装備・B8/B9は保持し、caller DP scratchを復元。原版会話入口のCPU/stack位置も対照一致。

このgate単独の段階では条件不成立／取得済み時を原版SFC会話へ戻していた。公式の満杯時終了・7石条件付き再訪は後述の追加connectionで確認した。return02は完了状態の分類であり、無条件の再訪台詞表示許可ではない。このgate単独では戦闘結果／報酬まで確認せず、後続connectionで限定確認した。

追加配置270 bytes、2 MiBを維持。直前choice fixtureに対する原版領域の追加変更はchecksum4 bytesのみ。

- `research/confirmed/SFC_UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md`
- `research/evidence/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.json`
- `checkpoints/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md`（gate単独の履歴・再現）

勝利時限定のDiamond接続もbounded PASS（2026-10-03）。記録済みの通常承諾入口から原版初期化・native combat・勝利cleanup・field redrawを経て、E4/count01を1個付与、B8を0→1へ更新しB9を保持、既存戦闘後会話からfieldへ戻った。敗北は原版00:818Aの初期化／タイトル経路で報酬呼出なし、中止も非付与。満杯・取得済み・資格なし・cleanup前・消費済み・勝利bitなし等8条件のhelper対照でも非付与。この報酬接続工程では実際のLOAD／逃走／中断を検証していない（後続のLOAD結果は下記）。勝利例は最大HP40000を保ち残HP50からnative戦闘した限定fixtureである。

追加配置291 bytes、2 MiBを維持。gate predecessorに対する原版領域の追加変更はchecksum4 bytesのみ。Unit 9全体の完了・production RAM配置への採用とは扱わない。

- `research/confirmed/SFC_UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.json`
- `checkpoints/UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.md`（勝利報酬接続の履歴・再現）

満杯時の公式終了と7石条件付き再訪もbounded PASS（2026-10-03）。**訂正：WSC045Aは台詞を持たず、3F=1を設定して終了する5-byte event。** 初回7石＋B8=0＋原版62枠満杯では、台詞を追加せず無言でfieldへ戻す。B8=1..3＋7石なら公式「おきをつけて‥‥」を表示し、native入力で終了する。再訪に空き枠は不要。石欠落／B8予約値は原版会話へ戻し、再戦・重複報酬・所持品／B8/B9変更なし。

22条件＋3原版会話対照、待機・close・従来の承諾／中止を確認。追加配置400 bytes、2 MiB維持、原版領域の追加変更はchecksum4 bytesのみ。勝利helpers・storage・choice等を維持しており、今回新しいcombat結果を確認したとは扱わない。

- `research/confirmed/SFC_UNIT9_SHERYL_REVISIT_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_REVISIT_2026-10-03.json`
- `checkpoints/UNIT9_SHERYL_REVISIT_2026-10-03.md`（満杯・再訪の履歴／再現）

光のダイアモンドE4の定義・native装備・限定効果もbounded PASS（2026-10-03）。公式WSC定義との差分は先頭byteの`0D→1D`だけで、原版の耐性OR分岐を有効にする。原版装備メニューで指へ装着し、defense7と耐性`8001`を計算・native battle actorへ転送した。既存D3と所持のみの対照は不変。原版ダークウェブ`85:06`は739→0 damage、非該当光術`84:00`は359→359、original mana cost9/1も確認。14 runtime exits0、最終verify-only PASS。値は限定fixtureの測定値であり、WSC damage magnitudeや全効果の一致とは扱わない。

2 MiB維持、追加配置0 bytes。revisit predecessorからの変更はE4 definition1 byteとchecksum2 bytesだけで、共通driver・他装備・既存helpers・expansion payloadは全て同一。新しい統合fixtureのSHA-256は`597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e`。

- `research/confirmed/SFC_UNIT9_DIAMOND_E4_2026-10-03.md`
- `research/evidence/UNIT9_DIAMOND_E4_2026-10-03.json`
- `checkpoints/UNIT9_DIAMOND_E4_2026-10-03.md`（E4工程の履歴・再現）

実際のリセット→タイトルLOADによる放棄・復帰もbounded PASS（2026-10-03）。追加二択待ちと初期化済みシェラハ戦からconsole resetし、通常入力でLOAD・セーブ1・「はい」を選び、フィールドへ復帰した。保存一覧の3枠読込みと確認後の実際のLOADを区別し、B8=0..3／B9=D、所持品・装備・SRAMの保持、放棄した旧contextからの報酬・storage呼出なしを原版対照付きで確認した。LOAD後の新しい初回会話の中止／公式再訪も、読み込んだ進行状態を使い重複付与なしで終了した。

この経路では原版resetがLOADより前に追加contextを消す。リセットなしのLOAD-only消去や、存続するoverlay callerへの失敗LOAD復帰を証明したものではない。既存FF41消去hookの書込みは記録したが、旧親退避payloadを読む継続経路は今回通らない。ROM変更・追加配置は0、E4統合fixtureのhashと2 MiBを維持する。このLOAD工程時点ではgameplay/menu SAVE・逃走は未検証だった（後続結果は下記）。その他中断とproduction変換は残る。

- `research/confirmed/SFC_UNIT9_NATIVE_LOAD_2026-10-03.md`
- `research/evidence/UNIT9_NATIVE_LOAD_2026-10-03.json`
- `checkpoints/UNIT9_NATIVE_LOAD_2026-10-03.md`（LOAD工程の履歴・再現）

通常メニューからの実際の逃走・非付与・context寿命はbounded PASS（2026-10-03）。現在のSFC fixtureでは「にげる」ID7Dが実行され、味方state0800、敵HP40000のままnative cleanup・fieldへ復帰する。報酬判定helperは非勝利phase07で0を返し、格納0回、E4なし、B8/B9・所持品・装備を保持。最終contextとscopeは消去され、LOADを介さない新しい初回会話の中止も正常終了した。7実行すべてexit0、保存証拠のverify-onlyもPASS。原版のmenu対照は全WRAM一致、cleanup対照は指定したtransient13 byteだけの差でCPU/live stack一致。ROM変更・追加配置0。

2026-10-03のユーザー確定仕様として、このSFC fixtureの通常「にげる」ID7Dを採用する。シェラハ戦でも逃走でき、逃走後は非勝利として報酬非付与・context終了・field復帰する。WSC F7の通常逃走抑止はSFCへ接続せず、SFC版らしい挙動として意図的に残す。WSC側の静的解析事実は維持するが、この差異を未解決の修正課題とは扱わない。歴史的FF20..FF41の親context復元も今回使っており、Unit7 production配置の検証ではない。

- `research/confirmed/SFC_UNIT9_NATIVE_ESCAPE_2026-10-03.md`
- `research/evidence/UNIT9_NATIVE_ESCAPE_2026-10-03.json`
- `checkpoints/UNIT9_NATIVE_ESCAPE_2026-10-03.md`（逃走工程・採用仕様）

旧checkpointの逃走抑止機構の追加調査・WSC F7接続工程は、ユーザー指示により実施しない。続く通常メニューSAVEの結果は下記。

通常のY→セーブ→保存枠→「はい」からのSAVEと、リセット→タイトルLOADもbounded PASS（2026-10-03）。実際の逃走後B8=0は保存1/2/3、native勝利・E4付与後B8=1は保存1を確認し、各ケースを原版SFCと対照した。保存枠のchecksum/CDCD、B8/B9、所持品・装備・field位置・保存SRAMの保持、追加報酬/storage0、field/context終了を確認。4組44 return境界はCPU/live stack・その他WRAM一致で、差は記録済みの使用済みstackだけ。保存枠でのB中止・確認「いいえ」もSAVE/SRAM書込み0。LOAD後の新しい初回中止／公式再訪は重複付与なし。

14実行exit0、最終complete report/payload verify-onlyと構文・証拠ZIP検査PASS。保存画面の前後6プレビューとタイトル側3プレビュー＋実LOADを区別している。タイトルLOADは各入力状態で唯一有効な保存枠を初期選択する。勝利元は既存の残HP50／最大HP40000の限定fixtureからnative処理で用意し、B8・E4・勝利結果の直接注入はしていない。ROM変更・追加配置0、2 MiB/E4 fixture hashを維持。通常の接近導線・他中断・production変換・全体回帰は残る。

- `research/confirmed/SFC_UNIT9_NATIVE_MENU_SAVE_2026-10-03.md`
- `research/evidence/UNIT9_NATIVE_MENU_SAVE_2026-10-03.json`
- `checkpoints/UNIT9_NATIVE_MENU_SAVE_2026-10-03.md`（SAVE/LOAD工程の履歴・再現）

map02のカウンター越しA会話・勝利後の同じ位置への復帰・歩行もbounded PASS（2026-10-03）。ユーザー確定の操作は、左右に動くシェリルに対し、カウンター外のホークの隣で上を向き、1マスのカウンターを挟んで正面に来た時にA。旧fixtureの主人公43:54はカウンター内で歩行成功を確認していなかったため、今回の開始位置は実SAVEの位置/checksumだけを一度補正し、通常のリセット→タイトルLOADで42:56へ復帰させた。以後は位置・CPU entry・cursor・choice・結果・B8/E4を強制せず、42:57へ歩いて離れ、42:56へ戻って会話・二択へ入った。

直前fixtureはこの正面Aから会話を始められず、原版NPC照合が1マス先のカウンターまでしか調べなかった。map02の上向きA・主人公row56・現在の同じcolumnのactive画像48/event00FFに限り、既存の1マス先照合を優先したうえでカウンター越しのシェリルを選ぶ249-byte helperを接続。人物の位置やquery座標を変えず、新規RAM0。追加original変更はhook4 bytes＋checksum4 bytes、2MiB維持。このmap02工程のfixture SHA-256は`66aa8c57cec8dff7dd8662fa7a09db442d43a5f4aa95df4667ce9683622b76d9`。

18 native実行exit0、complete report/payload verify-only PASS。承諾／中止／待機、正面不一致A／方向だけの非起動、7石欠落とホークの原版会話委譲対照を確認。勝利後は42:56へ戻り、E4/count1を1個・B8=1/B9=D・context終了、そこから42:57へ歩けた。正面Aによる再訪も再戦・重複報酬なし。原版会話対照は同じcounter helperを載せたcontrolとCPU/live stack/その他WRAMが一致し、使用済みstack差15/6 bytesを記録。純粋な原版とは実LOAD後の歩行・画面を別途比較した。診断はLOAD各16、原版walk2769、target accept2805で原因未解決、他14実行0。機能上の限定PASSであり全体回帰PASSではない。

- `research/confirmed/SFC_UNIT9_SHERYL_COUNTER_A_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_COUNTER_A_2026-10-03.json`
- `checkpoints/UNIT9_SHERYL_COUNTER_A_2026-10-03.md`

**mapAAの通常接近・カウンターA・勝利復帰・歩行も限定PASS（2026-10-03）。** 原版warp06CDで5E:08を構築後、通常歩行で62:05へ進み、下を向いてシェリル62:07の正面到来時にAを押す。間はカウンター62:06。原版/map02-only predecessorのAは届かず、既存helperへmapAA/down/row05→07条件だけを追加した。helper249→311 bytes、追加62 bytes、新RAM0、2MiB保持、原版領域追加変更はchecksum4のみ。map02の上向き条件は保持。このmapAA工程のfixture SHA-256は893aedc65da13209fe42df3b2289333d32dc5034245fa043b1e6a16f6b5c1608。

21 native実行exit0とcomplete report/payload verify-only PASS。原版/targetのwarp・歩行PNG一致、承諾388、中止347、待機/不一致A/方向-only/原版A/predecessor A対照、原版会話のCPU/live stack/他WRAM一致（使用済みstack差15/6）、map02回帰を確認。承認済み残HP50/max40000の勝利1294で62:05へ戻り、E4を1個/B8=1/B9=D/context0、上入力で62:04へ歩行、158-frame再訪で再戦・重複報酬なし。純粋な原版warp3800/A2440の診断は原因未解決、他19実行0。全体回帰PASSではない。

- `research/confirmed/SFC_UNIT9_SHERYL_MAPAA_2026-10-03.md`
- `research/evidence/UNIT9_SHERYL_MAPAA_2026-10-03.json`
- **mapAAのcheckpoint:** `checkpoints/UNIT9_SHERYL_MAPAA_2026-10-03.md`

魔の島の承諾・拒否と直接帰路eventの限定接続もPASS（2026-10-04、26ケース）。承諾の8種消去→B8=2、拒否の保持、帰路の9種返還→既存0072脱出→到着後B8=3、空き9/8・count0・石欠落等を確認した。ユーザー指示により「救」は「すく」とし、font拡張は中止。SFC fontは変更していない。

**この4164eb…前工程時点では通常の船への接触からの接続と全actor演出は未確認だった。** 帰路試験はmapF4でのevent0072明示要求であり、通常play通しPASSではない。当時は南岸で船が止まっていたが、操作確認とnative入口の後続結果は下記。逃走抑止の調査は再開しない。

- **前工程checkpoint:** `checkpoints/UNIT9_MAGIC_CONNECTION_2026-10-04.md`
- `research/confirmed/SFC_UNIT9_MAGIC_CONNECTION_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_CONNECTION_2026-10-04.json`

通常A船接触からの帰路もbounded PASS（2026-10-04）。parked vehicle番号3の原版照合後にmapF4/B8=2等だけを対象とする201-byte helperを接続し、空き9枠ならnative schedulerから0072を起動、9石返還→map15/42:4E→B8=3/AD08/scope0へ進む。8枠はeventも乗船も行わず、右へ歩行できる。新RAM0、original追加変更はhook5＋checksum4bytes、2MiB保持。

native21ケース、guard6組12実行、既存26ケース回帰とverify-only PASS。対象外7組／guard6組はCPU/live stack/他WRAM一致、used stack6bytes差のみ。旧magic_v3/B8人工setup由来の着岸stateを用い、所持品・境界条件を初期設定した限定fixture。通常の承諾後からの全story導線ではない。guard1組と既存回帰4ケースの未初期化読込み診断を残し、全体回帰PASSとしない。

- **船接触工程checkpoint:** `checkpoints/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md`
- `research/confirmed/SFC_UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.json`

B8=2/3の通常menu SAVE→reset→title LOADも原版対照付きbounded PASS（2026-10-04）。各stageのslot1を実SAVEし、9回のpreviewと確認後の実LOADを区別して、全62records＋reserved4、装備、B8/B9、AD/BF、map/位置・vehicle保存状態、checksum/CDCDとSRAMを保持。2組22 return境界はCPU/live stack/他WRAM/SRAM一致、used stack12〜18bytes差だけ。両stageのB中止／「いいえ」はSAVE/SRAM書込み0、LOAD後menu再開・終了も確認した。記録22実行exit0、complete report/payload verify-only PASS、ROM変更0。

accepted_fieldは見た目のfield／scope0でも原版02D0 requestが保留中だったため、通常会話・確認済み第2選択で閉じてから検証。actor/tableとelapsed-timeの4bytes変化は原版対照でも一致。source2の承諾系とsource3の人工boat条件由来native帰還系は別で、連続storyではない。診断残件、slot1／1名party／既存PoC構造という範囲は最新checkpointに保持する。

- **Magic SAVE工程checkpoint:** `checkpoints/UNIT9_MAGIC_MENU_SAVE_2026-10-04.md`
- `research/confirmed/SFC_UNIT9_MAGIC_MENU_SAVE_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_MENU_SAVE_2026-10-04.json`

長距離踏破に代えて、既存の魔術師近傍stateからAA0・B8=1/8石・実測船recordを明示初期設定した1endpointを確認（2026-10-04）。通常接近・第2選択・追加承諾からAA0→2、8石消去、B8=2/B9保持、船record E5:06/1D:30保持。NPC_RETURN後60framesの無入力で実行requestも閉じた。runtime1本exit0/診断0、ROM変更0。既存の空bag native帰路入力と17項目のcomponent契約は一致するが、AA・map/位置は異なり、初期船recordは人工移植。通常map間伝播／連続play、この新endpoint自身のSAVE/帰還を証明しない。

- `research/confirmed/SFC_UNIT9_MAGIC_ENDPOINT_CONTRACT_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_ENDPOINT_CONTRACT_2026-10-04.json`
- Magicの方法変更：`checkpoints/UNIT9_MAGIC_MENU_SAVE_2026-10-04.md`

採用済み4声曲0x30の原版65816転送・request seam選曲もbounded PASS（2026-10-04）。未使用slotのdata-only登録で、既存loader/driverの変更0。追加3566bytes、original登録3bytes＋checksum4bytes、2MiB保持。主要4process/17requestsはexit0・診断0、cold/warm/same-song/他曲復帰とBRR/loop/tuning/ADSRを確認。既存00/15/23/0Dの72 complete artifactsはmask0でbyte一致。音の追加調整や既存曲の置換はしていない。自然なシェラハ戦選曲と4声/pitch/KON/KOFF/2-loop全再生観測は今回PASSの外。

- **現在のcheckpoint:** `checkpoints/UNIT9_SONG30_TRANSFER_2026-10-04.md`
- `research/confirmed/SFC_UNIT9_SONG30_TRANSFER_2026-10-04.md`
- `research/evidence/UNIT9_SONG30_TRANSFER_RUNTIME_2026-10-04.json`

Unit 9で残る主対象：

- その他中断時の非付与・状態寿命・保護確認（通常逃走は上記の採用仕様で完了）
- 通常の接近・会話導線の他pub／party範囲（map02/mapAAの上記経路は限定PASS）
- 魔の島／魔のエメラルド統合
- 曲30のnative再生観測と自然なシェラハ戦選曲・lifecycle接続（転送/request seam選曲は限定PASS）
- 他のsave interruption/protection（通常メニューSAVEとタイトルLOADは上記範囲でPASS）
- required interruption/protection
- 原版回帰・保護確認

Unit 6のconnection contract、Unit 7のRAM/flag配置、Unit 8の2 MiB budgetを固定入力として使う。具体的なrequired-path evidenceが出た場合だけ、該当する限定範囲を再オープンする。

Unit 10の最終実装開始には引き続き別途明示承認が必要。

現在の作業順・終了条件・承認境界は `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` を基準とする。

## 現在の確認済み到達点

WSC側ではシェリル／シェラハ系列、魔の島系列、台詞・条件・戦闘結果・報酬依存などを一次資料から追跡し、第1工程A/B/Cは完了。

SFC側では少なくとも次を確認済み。

- 通常イベントのcall/return構造と追加event provenance境界
- HP current/max、damage/heal/HP0経路、32767/32768/40000境界の原版演算
- WSCシェラハ通常AIの復元とSFC原版AIとの差分
- 追加戦闘contextによる専用AI分岐と原版effectへの復帰
- ROM定義からHP40000、能力値8項目、法力・習得術・Drainを初期化
- ROM処理で敵F5を生成し、原版F5データ・既存編成表を一律置換しない限定分岐
- 防御180とWSC防具5組由来の耐性合成値の対応
- WSC由来のシェラハ名称・画像・パレットのSFC表示
- 代表例で術実行から敗北終了、別代表例で敵HP0・敵消去・battle cleanup
- シェリルのフィールド会話からシェラハ戦へ入り、勝利後に酒場へ復帰し、WSC由来の戦闘後台詞を表示して会話終了する往復

最新のシェラハ統合上の既知正常状態：

- `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md`
- `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md`

この統合勝利例は最大HP40000を維持し、検証のため残HPだけを50へ下げている。HP40000の全量を通常戦闘で削り切った試験ではない。一方、HP40000を含む原版演算経路の境界試験は別資料で確認済みで、reviewed pathにHP arithmetic patchは不要としている。

## 曲30

Unit 5の研究・変換出口は **PASS**。

WSC原版の4トラック・2,624音符/休符、loop構造を解析し、SFC/WSC双方に存在する Battle 1、Battle 2、決戦！サルーインの比較から、WSC側で4ch・waveform `1/3`へ縮退した構造を確認した。

WSC waveform番号から元のSFC楽器を一意に逆引きできないため、曲30は **WSCの公式楽曲内容を保持し、SFC版RS1の戦闘曲音源・役割へ戻す** 方針を採用。

固定した4声baseline：

- WSC ch0 → SFC program `06`, pitch +14
- WSC ch1 → SFC program `21`, pitch +38
- WSC ch2/ch3 → SFC program `20`, pitch +2
- 新規旋律・対旋律・構成変更は加えない

SFC原版SPC700 driver・BRR・DSP経路で128秒、2回のloop復帰を検証。sequence/controlは3,564 bytes、曲領域残余532 bytes。原版driver/sample bytesと入力ROMは変更していない。

ユーザーが実際に試聴し、「曲は完璧、これ以上はない」と評価。その後の明示指示により **現行4声で固定**し、推定8声化、別アレンジ、追加の音調整は行わない。

- `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md`
- `research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md`
- `checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md`
- builder: `tools/song30_native_preview.py`

旧SFC構造試作のrest/tie符号は逆だったため訂正済み。正しくは rest=`B4..C2`、tie=`C3..D1`。

採用音の追加調整は行わない。原版65816転送/request seam選曲と代表既存曲との共存は後続の限定PASS。native全再生観測、自然なシェラハ戦への接続とlifecycle、広い共存/最終ROM回帰は未確認。

## 現在の主な残作業

シェラハ戦の骨格は接続したが、公式イベント全体と最終統合は未完成。

- その他中断時の非付与・保護確認（通常逃走はユーザー採用仕様で完了）
- 通常の接近・会話導線の他pub／party範囲（map02/mapAAの上記経路は限定PASS）
- 光のダイアモンドは定義・native装備・限定効果対照がbounded PASS。未実行の状態効果／他術の網羅確認やWSC実測比較は未確認事項として保持する。
- 魔の島／魔のエメラルドのSFC統合
- 曲30のnative再生観測と自然なシェラハ戦選曲・lifecycle接続（転送/request seam選曲は限定PASS）
- 統合回帰・save/reload・原版保護確認

## 新しいChat / Work / Codexから再開する方法

1. この `README.md` と `docs/operations/WORKFLOW.md` を読む。
2. current work briefが指定されている場合は `docs/work-briefs/` の該当briefを入口にする。briefがない場合はREADME記載のplan / checkpoint / confirmedから再開する。
3. briefまたはREADMEが参照する `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md`、最新checkpoint、必要な `research/confirmed/` が最新mainと整合することを確認する。
4. Issueがリンクされている場合はtracking情報として確認するが、open状態や旧Acceptanceを作業ゲートにしない。
5. GitHubだけでは不足するprivate state / raw evidenceが必要と明記されている場合だけ、対応するprivate handoff bundleを取得してmanifest/hashを確認する。
6. 基準ROM等は記録されたSHA-256に一致するユーザー管理binaryを別途供給し、MesenCore等の実行基盤は新環境で構築する。
7. work briefまたは最新checkpointに残された実行部分を継続する。

直接実行でまとまった委譲を行う場合は、Chatが可能な静的解析・比較・既存証拠の統合・検証設計を先に済ませ、Work / CodexにはChatで閉じられなかった残差だけを渡す。詳細は `docs/work-briefs/README.md`。

Dots等へ案件運営を明示的に委任した場合も、同じrepo内の資料から再開する。委任時のモデル選択と前処理担当は [WORKFLOW](docs/operations/WORKFLOW.md) に従い、通常Chatの新規起動を必須にしない。直接実行するエージェントや委譲先が、上位repoやDotsのmemoryを読める必要はない。案件の技術条件・確定仕様・人間承認は変えず、この記載だけで自律実行を開始しない。

旧来の長いHANDOFF、旧Work会話全文、9/11時点のresumeを再開の前提にしない。既存のprivate handoff bundleは、GitHubに置かない実験資材が後続作業に必要な場合だけ補助的に使用する。

**引継ぎ専用資料は、ユーザーが明示的に指示した場合のみ作成・更新する。** 通常の再開可能性はconfirmed / checkpoint / README / plan等のproject正本を必要な範囲で更新することで確保する。

## Chat / Work / Codex / GitHub / Mesen

- **Chat**: 要件整理、仕様判断に加え、可能な静的解析・比較・既存証拠の統合・検証設計を先に実施し、ユーザーの明示指示がある場合にwork briefを作る
- **Work**: Chatで閉じられなかった未知、private/runtime依存、長時間・大量の探索を実行し、自己検証して成果を昇格
- **Codex**: Chatで前処理した残差の実装、builder、反復debug、自動検証、多数ファイル編集を実行し、自己検証して成果を昇格
- **GitHub**: 確定仕様、confirmed、checkpoint、work brief、実装・検証記録の共有基盤。Issueは軽量なtracking入口
- **ユーザー + Mesen**: 明示的に人間確認が必要なエミュレータ上の試聴・操作・最終確認

詳細は `docs/operations/WORKFLOW.md`。

## 履歴・provenance

### 旧Work成果

旧GPT Workの開始から最終成果までの時系列レビューとGitHub移行は完了している。

現在の作業は旧Workの再開ではなく、GitHub上の確認済み成果を基準として継続する。

個々の旧Work成果、採否、訂正関係、checkpoint identityは `docs/review/REVIEWED_SOURCES.md` を参照する。

時系列はレビュー順であり、正しさの優先順位ではない。後続成果物で古い結果が訂正された場合は、古い成果を履歴として残しつつ後続資料で訂正・失効範囲を示す。

### 2026-09-11 checkpoint

`RS1_resume_checkpoint_2026-09-11` は旧Work中断時の歴史的な復旧・provenance資料として保持する。

これは現在の再開地点ではなく、9/11だけを特別な進行基準として扱わない。

残す価値があるのは、当時のsavestate identity、MesenCore identity、復旧経緯、raw evidence、後続で復元成功した記録などの履歴・環境情報。

- `checkpoints/RS1_resume_checkpoint_2026-09-11.md`
- `docs/operations/RESUME_2026-09-11.md`

### ChatExport

旧Work会話の一次ログは `archive/source-logs/ChatExport_2026-09-24.zip` として識別情報を管理する。

これは正規仕様でも確認済み技術資料でもない。前後関係、後の訂正、失敗理由、offset/hash/filenameなどを調べる一次ログであり、確認済み成果は `research/confirmed/`、設計・計画・checkpoint台帳へ昇格して管理する。

## GitHubへ登録する基準

mainで確認済み成果として扱うのは原則として次。

- ユーザーが確定した仕様・運用方針
- 根拠を確認し、Acceptance conditionまたは明示された検証条件を満たした技術資料
- 検証済みの実装・検証記録
- 既知正常状態を特定するhash、manifest、再現情報

推論、未検証実装、中断状態、検討途中の案を確認済み成果へ昇格させない。一次ログは `archive/source-logs/` に位置付けを明示して隔離できる。

## 主要資料

- `docs/operations/WORKFLOW.md` — GitHub中心運用
- `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` — 現行の残作業計画
- `checkpoints/UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md` — Unit 6完了checkpoint／Unit 7再開境界
- `research/confirmed/SFC_UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md` — confirmed minimal overlay contract
- `research/confirmed/SFC_UNIT7_PERSISTENCE_BOUNDARY_2026-10-02.md` — persistent/transient state separation and logical state model
- `research/confirmed/SFC_UNIT7_FLAG_ALLOCATION_STATIC_2026-10-03.md` — B8 progress nibble static allocation
- `research/confirmed/SFC_UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.md` — `7F:FF00..FF11` transient allocation
- `research/confirmed/SFC_UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md` — Unit 7 runtime closure
- `checkpoints/UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md` — Unit 7 completion / Unit 8 restart boundary
- `docs/work-briefs/README.md` — Chat-first / work brief / Issue軽量化運用
- `docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md` — HP40000方針と判断基準
- `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md` — 曲30のSFCアップコンバート承認方針
- `docs/reference/SFC_MANUAL_ANALYSIS.md` — SFC取扱説明書の構造化リファレンス
- `research/confirmed/` — 確認済み技術事実・動的検証
- `checkpoints/` — checkpoint identity・再現情報
- `docs/review/REVIEWED_SOURCES.md` — 旧Workレビュー監査台帳
- `archive/source-logs/README.md` — ChatExport等の一次ログ識別情報
