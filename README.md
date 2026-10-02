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

**現在は Unit 7「RAM / flags / save impact table」に移行。**

Unit 0〜6は、それぞれの承認済み研究・検証範囲でPASSしている。Unit 5の曲30はSFC原版driverによる4声版をユーザー試聴済みで、現行4声を採用版として固定している。

Unit 6は2026-10-02、既存の確認済み証拠をminimal overlay contractへ統合し、approved planの限定exit条件を満たしたためPASSとした。新しいエミュレータ実行は追加していない。

Unit 6で確定した最小契約：

- 原版由来のeventは数値IDやbankだけでoverlayへ奪わず、原版resolver/semanticsを維持する。
- overlayはapproved entryまたは登録済みoverlay sourceからだけ認証する。WSCの`04xx` IDをSFCのglobal namespaceとして予約しない。
- requiredな一段callは、原版opcode1Bのcontext生成後に`A01A`でsourceを認証してchild slotを設定し、ordinary returnは原版`A154/A168`へ任せる。独立B385-side hookやordinary-return hookは不要。
- overlay→原版childも同じ親contextへ復帰する。reviewed公式経路は追加の任意depth nesting／複数段unwindを要求しない。
- direct jumpは低い原版targetを原版resolverへ通し、overlay targetだけsource metadataで同depthのlogical identityを置換する。
- tested native excursionではprovenanceを保持し、whole-conversation abortでは破棄する。loadではtransient contextを無効化する。
- 実際のcall/jumpの5-store windowに対するNMI、countdown expiry、限定した実戦闘IRQ ownershipから、現契約にshared token・interrupt mask・追加return hookを導入する根拠は得られなかった。
- unobserved IRQ caller、failed-load後のlive overlay caller、generic interrupt safetyは一般的な未確認事項として残るが、現時点でrequired公式経路に結び付かないためUnit 6のblockerにはしない。
- final RAM/flag placement、persistent official event state、production hook layoutはUnit 6では確定しない。

Unit 6の正本：

- `research/confirmed/SFC_UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md`
- `checkpoints/UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md`

現在の次作業はUnit 7。transient metadataと、シェリル完了／再訪・魔の島進行／完了などのpersistent official stateを分離し、SFC側のsave/reload・初期化・再訪を必要状態で確認してから最終RAM/flag配置を決める。

Unit 7の入口：

- `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md`
- `checkpoints/UNIT6_MINIMAL_OVERLAY_CONTRACT_2026-10-02.md`
- `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md`
- `research/confirmed/SFC_BATTLE_ORIGIN_HANDOFF_2026-09-15.md`
- `research/confirmed/WSC_SHERYL_DIALOGUE_STATE_MAPPING_2026-09-09.md`
- `research/confirmed/WSC_SHERYL_POSTBATTLE_REVISIT_2026-09-09.md`
- `research/confirmed/WSC_MAGIC_ISLAND_DIALOGUE_STATE_MAPPING_2026-09-09.md`
- `research/confirmed/WSC_MAGIC_ISLAND_COMPLETION_FLAG_2026-09-09.md`

Unit 7の静的なstate mapping開始にはprivate handoff bundleやROMは不要。具体的なsave/reload、collision、runtime reachability確認が必要になった時点で、記録済みidentityに一致するprivate入力を使う。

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
- `docs/work-briefs/README.md` — Chat-first / work brief / Issue軽量化運用
- `docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md` — HP40000方針と判断基準
- `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md` — 曲30のSFCアップコンバート承認方針
- `docs/reference/SFC_MANUAL_ANALYSIS.md` — SFC取扱説明書の構造化リファレンス
- `research/confirmed/` — 確認済み技術事実・動的検証
- `checkpoints/` — checkpoint identity・再現情報
- `docs/review/REVIEWED_SOURCES.md` — 旧Workレビュー監査台帳
- `archive/source-logs/README.md` — ChatExport等の一次ログ識別情報
