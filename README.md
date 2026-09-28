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

## 旧Work成果のレビュー状態

旧GPT Workの開始から最終成果まで、元成果物・checkpoint・必要箇所のChatExportを時系列にレビューし、確認できた内容をGitHubへ反映した。

**2026-09-27時点で、元Work成果物の時系列レビューは2026-09-23の「シェリル会話→シェラハ戦→勝利→酒場復帰→戦闘後会話」まで完了。未レビューの次成果物はない。**

レビュー履歴と訂正関係は `docs/review/REVIEWED_SOURCES.md` を基準とする。

時系列はレビュー順であり、正しさの優先順位ではない。後続成果物で古い結果が訂正された場合は、古い成果を履歴として残しつつ後続資料で訂正・失効範囲を示す。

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

最新の統合上の既知正常状態：
- `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md`
- `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md`

この統合勝利例は最大HP40000を維持し、検証のため残HPだけを50へ下げている。HP40000の全量を通常戦闘で削り切った試験ではない。一方、HP40000を含む原版演算経路の境界試験は別資料で確認済みで、reviewed pathにHP arithmetic patchは不要としている。

### 曲30の調査進捗（2026-09-27）

単位5の研究・変換の出口は2026-09-28にPASS（ゲーム統合は未実施）。以下はその経過。WSC原版パーサー単体で4トラック・2,624音符/休符の読取りとループを確認済み。加えて、SFC/WSC双方に存在する Battle 1、Battle 2、決戦！サルーインを一次ROM/SPC由来データで比較し、WSC移植時の音響劣化・圧縮規則を確認した。

3曲ともSFCでは8ch・program `06,20–26`、WSCでは4ch・waveform `1/3`へ縮退している。WSC waveform番号から元のSFC楽器を一意に逆引きできないため、曲30ではWSC音色を忠実トレースせず、**WSCの公式楽曲内容を保持してSFC版RS1の戦闘曲音源・役割へ戻す**方針をユーザー承認済み。

脚色なし4声baseline:
- WSC ch0 → SFC program `06`, pitch +14
- WSC ch1 → SFC program `21`, pitch +38
- WSC ch2/ch3 → SFC program `20`, pitch +2
- 新規旋律・対旋律・構成変更は加えない

この方針で実RS1 BRR音色を用いたv4試聴版を作成し、ユーザーが「脚色なしでSFC音源に置き換えたもの」としてbaseline方向を承認した。試聴音声そのものやそのhashは正規基準にせず、固定するのは変換方針と4声マッピングである。

- `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md`
- `research/confirmed/SONG30_SFC_UPCONVERSION_EVIDENCE_2026-09-27.md`
- `checkpoints/SONG30_SFC_UPCONVERSION_BASELINE_2026-09-27.md`
- predecessor: `research/confirmed/SONG30_STRUCTURE_AND_SFC_CORE_2026-09-27.md`

G&S 6.5の確認済み原版音楽領域には曲30変換データはなく、今回の変換を既存パッチから流用する方針にはしない。

**2026-09-28更新：曲30の原版SFC driver試聴版をユーザーが実際に聴き、「曲は完璧、これ以上はない」と評価。現行4声の音楽的結果は採用、追加の音調整は不要。Unit 5の研究・変換完了条件はPASS。** 続く指示「現状の4声で固定して進めて」により、曲30はこの4声採用版で固定し、推定8声化・別アレンジは実施しない。 原版SPC700 driver・BRR・DSP経路（libgme）で128秒、2回のloop復帰を検証した。sequence/controlは3,564 bytes、曲領域残余532 bytes。原版driver/sample bytesと入力ROMは変更していない。単位5全体の最終PASS・最終採用・ゲーム内統合とは区別する。

- 現在の再開地点: `checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md`
- 製造・検証・技術的選択: `research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md`
- builder: `tools/song30_native_preview.py`

旧SFC構造試作のrest/tie符号は逆だったため訂正した（正しくはrest=`B4..C2`, tie=`C3..D1`）。WSC parser・note/loop解析は維持。旧試作のhashと確認範囲の訂正は上記reportを参照する。

原版65816による曲転送、ゲーム内選曲・シェラハ戦接続・回帰試験は未確認であり、曲そのものの評価と区別する。次の研究区間はUnit 6の最小overlay契約・provenance/ABIの収束。Unit 10のfinal implementationは別途明示承認が必要。上記9/23の統合済みROM状態は変更していない。

**Unit 6の2026-09-28実行確認：**9/23の既知正常試作を同一hashで復元し、追加会話終了後の次root生成と、明示ID fixtureによる原版 `0204→0232→0230→00FF→終了` を実行比較した。共通hookのCPU/文脈、会話中・終了後の全WRAM、画面RGBが未改変原版ROMと一致。coreの未初期化read診断は記録しており原因未確定。最終RAM・全hook ABI・割込み/再入・他対象経路は未確認で、Unit 6全体は未PASS。この範囲の報告は `research/confirmed/SFC_UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md`。

**Unit 6の2026-09-29限定ABI比較：**原版イベントresolver入口の5 bytesをPoCから原版処理へ返す経路について、原版ROMと10条件×2実行で`00:A01F`のCPU・有効stackを比較し全条件一致。通常`0204`と人工境界ID6件は全WRAM一致。A等を人工変更した3件は現SPの未使用位置1 byteだけ差が残るため全WRAM一致とは扱わない。高IDの後続pointer処理・scope有効時・割込み/再入・最終RAMは未確認で、Unit 6は未PASS。現在の再開地点は `checkpoints/UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md`、結果は `research/confirmed/SFC_UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md`。

## 現在の主な残作業

シェラハ戦の骨格は接続したが公式イベント全体は未完成。

- 個別7石所持条件
- 初回の空き1枠条件
- 承諾／中止分岐
- 勝利後の光のダイアモンド付与
- 完了状態と再訪／再戦分岐
- 通常の接近・会話導線
- 光のダイアモンドの装備定義と効果
- 魔の島／魔のエメラルドのSFC統合
- 専用BGM
- 最終RAM配置、追加データ配置、容量、再現ビルド、回帰確認

現在の作業順・完了条件・承認境界は `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` を基準とする。

## 9/11 checkpointの位置付け

`RS1_resume_checkpoint_2026-09-11` は旧Work中断時の復旧・provenance資料として保持する。

これは**現在の再開地点ではない**。元Work全体のレビューが完了したため、9/11だけを特別な進行基準として扱わない。

現在も残す価値があるのは、当時のsavestate identity、MesenCore identity、復旧経緯、raw evidence、後続で復元成功した記録などの履歴・環境情報。

- `checkpoints/RS1_resume_checkpoint_2026-09-11.md`
- `docs/operations/RESUME_2026-09-11.md`

## ChatExportの扱い

旧Work会話の一次ログは `archive/source-logs/ChatExport_2026-09-24.zip` として識別情報を管理する。

これは正規仕様でも確認済み技術資料でもない。前後関係、後の訂正、失敗理由、offset/hash/filenameなどを調べる一次ログであり、確認済み成果は `research/confirmed/`、設計・計画・checkpoint台帳へ昇格して管理する。

## Chat / Work / Codex / GitHub / Mesen

- **Chat**: 要件整理、仕様判断、成果レビュー、設計レビュー
- **Work**: 未知の技術事項の探索・調査
- **Codex**: 実装、builder、静的検証、自動化可能なテスト
- **GitHub**: レビュー済み仕様、確認済み調査結果、実装、検証記録の共有基盤
- **ユーザー + Mesen**: エミュレータ上の動的・最終確認

詳細は `docs/operations/WORKFLOW.md`。

## 新しいChat / Work / Codexから再開する方法

1. この `README.md` を読む。
2. `docs/operations/WORKFLOW.md` を読む。
3. `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` で現在の残作業と承認境界を確認する。
4. 対象作業に必要な `research/confirmed/` とcheckpoint台帳を読む。
5. 実装・調査を継続する。

長いHANDOFFや旧Work会話全文を再開の前提にしない。

## GitHubへ登録する基準

mainで確認済み成果として扱うのは原則として次。

- ユーザーが確定した仕様・運用方針
- 根拠を確認しレビュー済みの技術資料
- 検証済みの実装・検証記録
- 既知正常状態を特定するhash、manifest、再現情報

推論、未検証実装、中断状態、検討途中の案を確認済み成果へ昇格させない。一次ログは `archive/source-logs/` に位置付けを明示して隔離できる。

## 主要資料

- `docs/operations/WORKFLOW.md` — GitHub中心運用
- `docs/review/REVIEWED_SOURCES.md` — 元Work全成果の時系列レビュー台帳
- `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` — 現行の残作業計画
- `docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md` — HP40000方針と判断基準
- `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md` — 曲30のSFCアップコンバート承認方針
- `docs/reference/SFC_MANUAL_ANALYSIS.md` — SFC取扱説明書の構造化リファレンス
- `research/confirmed/` — 確認済み技術事実・動的検証
- `checkpoints/` — checkpoint identity・再現情報
- `archive/source-logs/README.md` — ChatExport等の一次ログ識別情報
