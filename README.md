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

**現在は Unit 7「RAM / flags / save impact table」のruntime検証段階。**

Unit 0〜6は、それぞれの承認済み研究・検証範囲でPASSしている。Unit 5の曲30はSFC原版driverによる4声版をユーザー試聴済みで、現行4声を採用版として固定している。

Unit 7は、ユーザー提供の基準SFC Rev.1 ROMをSHA-256照合したうえで静的割当まで進んだ。

### persistent official state

原版event flag **B8**（WRAM `$10F9` high nibble、native save slot `+0x8F9`）を、required graphの順序付き進行値として使う候補を選定した。

- `0 = PRE_SHERYL`
- `1 = SHERYL_DONE`
- `2 = MAGIC_RETURN_READY`
- `3 = MAGIC_DONE`
- `4..15` は未使用／予約

3つの独立flagではなく1 nibbleで足りる。魔の島required pathはDiamond `E4` を明示的に要求するため、確認済み公式経路は Sheryl完了 → Magic Island帰路 → Magic Island完了 の順で進む。拒否側C0=1は進行値を1のまま維持する。

原版初期化は `$10F9` を0にし、原版SAVE/LOADは `$1000..$11FB` を既存SRAM枠へ往復するため、B8のためのSRAM形式拡張は不要。

静的監査では、原版event flag命令、reviewed native condition/table、`$10F9` direct literal access等にB8を使用する衝突は確認されていない。bank02の全indirect data streamを完全列挙したという主張ではないため、runtime実証前に「全ゲームで絶対未使用」とは扱わない。

### transient execution state

最終候補は **`7F:FF00..FF11` の18 bytes**まで縮小した。

- `FF00..FF0F` — added-battle request/active context + Sheraha selector-private state
- `FF10..FF11` — overlay scope / lifetime

9/23 PoCで使った `FF20..FF40` parent backup と `FF41` valid markは、後続Unit 6証拠によりrequired graphには不要。原版execution slotと `A154/A168` ordinary unwindがrequiredな一段callのparentを保持するため、本番候補として予約しない。

Rev.1 ROMのbounded direct-control-flow / block-move監査では、resetの意図したbank7F zero clear以外に `7F:FF00..FF11` へ到達するreviewed original accessは確認されていない。これはindirect dispatchを含む全ゲームの数学的完全証明ではなく、既存runtime evidenceと組み合わせたrequired-path allocation判断。

### supplied private inputs

今回のprivate handoff `RS1_UNIT6_INTERRUPT_BRANCHES_2026-10-02.zip` はmanifest **633/633件のsize/hash一致**を確認済み。必要なPoC ROMとsavestateは再利用可能。

ただしhandoffは設計どおりMesenCore本体を含まない。ROMはすでに供給・照合済みで、現在のexecution blockerはruntime coreだけ。

Unit 7の現在の正本：

- `research/confirmed/SFC_UNIT7_PERSISTENCE_BOUNDARY_2026-10-02.md`
- `research/confirmed/SFC_UNIT7_FLAG_ALLOCATION_STATIC_2026-10-03.md`
- `research/confirmed/SFC_UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.md`
- `checkpoints/UNIT7_STATIC_ALLOCATION_2026-10-03.md`

### 次の限定runtime

既存 `tools/unit6_scope_load_probe.lua` のnative SAVE/LOAD fixtureを再利用し、探索をやり直さない。

1. B8=1/2/3、隣接B9=nonzero sentinelを `$10F9` に設定
2. 原版SAVE
3. SRAM slot `+0x8F9` とchecksum/terminatorを確認
4. live `$10F9` を別値へ変更
5. `7F:FF00..FF11` にnonzero transient stateを設定
6. 原版/PoC LOAD
7. B8復元、B9保持、PoC側transient invalidationを確認
8. Sheryl `B8>=1`、Magic帰路 `B8==2`、Magic完了 `B8==3` のconsumer境界を限定fixtureで確認

full event integrationはUnit 9であり、Unit 7へ前倒ししない。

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

未確認なのは曲そのものではなく、原版65816によるpayload転送、ゲーム内曲選択、シェラハ戦への接続、他曲との共存、最終ROM回帰。

## 現在の主な残作業

シェラハ戦の骨格は接続したが、公式イベント全体と最終統合は未完成。

- 個別7石所持条件
- 初回の空き1枠条件
- 承諾／中止分岐
- 勝利後の光のダイアモンド付与
- 完了状態と再訪／再戦分岐
- 通常の接近・会話導線
- 光のダイアモンドの装備定義と効果
- 魔の島／魔のエメラルドのSFC統合
- 曲30のゲーム内転送・選曲・シェラハ戦接続
- 永続状態と最終RAM/flag配置
- 追加データ配置、容量、再現build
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
- `checkpoints/UNIT7_STATIC_ALLOCATION_2026-10-03.md` — Unit 7 current restart boundary
- `docs/work-briefs/README.md` — Chat-first / work brief / Issue軽量化運用
- `docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md` — HP40000方針と判断基準
- `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md` — 曲30のSFCアップコンバート承認方針
- `docs/reference/SFC_MANUAL_ANALYSIS.md` — SFC取扱説明書の構造化リファレンス
- `research/confirmed/` — 確認済み技術事実・動的検証
- `checkpoints/` — checkpoint identity・再現情報
- `docs/review/REVIEWED_SOURCES.md` — 旧Workレビュー監査台帳
- `archive/source-logs/README.md` — ChatExport等の一次ログ識別情報
