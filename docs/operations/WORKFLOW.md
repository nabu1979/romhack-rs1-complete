# GitHub中心の運用方針

2026-09-26 作成  
2026-10-01 Issueによる作業計画・引き継ぎ運用を追記  
2026-10-01 GitHub外private handoff bundle運用を追記  
2026-10-02 実行モデルによる自己検証・成果昇格運用を追記  
2026-10-02 Chat-first / work brief / Issue軽量化運用を追記  
2026-10-02 直接実行 / 委任実行のモデル選択と前処理担当を整理

2026-10-02 引継ぎ資料の作成をユーザーの明示指示時に限定

このリポジトリは、SFC版『ロマンシング サ・ガ』完全版プロジェクトの確認済み成果を共有・継承するための基盤とする。

## 役割

- **Chat**：要件整理、仕様検討、設計判断、作業分解に加え、現在のChat環境で可能な静的解析・比較・既存証拠の統合・再現・検証設計を先に行う。work briefの作成はユーザーが明示的に指示した場合に限る。成果レビューは必要時に行うが、確認済み成果への昇格の必須工程とはしない。
- **Work**：Chatで閉じられなかった未知、長時間・大量の実行、private/runtime依存、複雑な探索等を担当する。work briefまたはユーザー指示を出発点とし、中心判断に必要な証拠が得られれば、brief内の想定手順をすべて消化する必要はない。
- **Codex**：Chatで前処理したうえで残る実装、ビルダー、反復デバッグ、静的検証、自動化可能な検査、多数ファイルの継続編集等を担当する。work briefまたはユーザー指示を基準に作業する。
- **GitHub**：確定仕様、確認済み調査結果、実装、検証記録、checkpoint、work briefを共有・継承する場所。Issueは未解決テーマ・backlog・担当・状態・関連資料へのリンクを追跡する軽量な入口として利用する。
- **ユーザー + Mesen**：明示的に人間確認が必要な試聴・操作感・エミュレータ最終確認。

## 実行経路と案件の独立性

ユーザーが直接Chat / Work / Codexへ依頼する **Direct path** と、ユーザーが案件運営を明示的に委任したDots等のorchestratorを経由する **Orchestrated path** の両方を扱う。どちらも、このrepoの最新main、README、本書、approved plan、checkpoint、confirmedを正本として再開する。

委任実行では、orchestratorが委任された目的・範囲内で次の作業と実行先を判断する。モデル・environment・reasoningの選択主体は、後述の「作業停止時のモデル提案」に従う。委譲先に必要な目的・範囲・承認境界は、このrepoの既存資料と必要時のwork briefに明示し、上位repoやorchestratorのmemoryの読込を要求しない。

この規則の整備や上位repoへの案件登録だけでは、案件運営の委任・自律実行の開始とは扱わない。委任によって、ユーザー確定仕様、Unit別の技術条件、confirmed昇格条件、人間の試聴・操作による確認、最終実装開始の別途承認（Unit 10）を変更・省略しない。

## GitHubへ登録する基準

main には原則として次のいずれかに該当する内容だけを置く。例外として、`archive/source-logs/` には下記の一次ログを未レビュー原資料のまま隔離保管できる。

- ユーザーが確定した仕様・運用方針
- 根拠を確認し、Acceptance conditionまたは明示された検証条件を満たした技術資料
- 検証済みの実装・検証記録
- 既知正常状態を特定するためのハッシュ、manifest、再現情報

次のものは、確認済み資料として main へ入れない。

- 推論・仮説
- 検討途中の案
- 中断したWork/Codexの未検証状態
- AIが提案しただけで採用されていない仕様
- 動作確認前の実装を、完成・検証済みとして扱った資料

探索中・製造中の内容は、検証条件を満たすまではローカル作業状態として扱う。実行モデル自身がAcceptance conditionを満たしたことを確認し、再現可能な証拠・hash・自動検査結果等を残せる場合は、別のChatやモデルによる再レビューを待たずに確認済み成果へ昇格してよい。

### 実行モデルによる自己検証と成果昇格

Work、Codex、Chatその他の実行モデルは、担当した作業について自ら検証し、次を満たす場合はその結果を確認済み成果としてGitHubへ反映してよい。

- work brief、plan、ユーザー指示、または明示された検証条件に対して、中心判断に必要なAcceptance condition / PASS条件を満たしている。
- 実行したfixture、script、入力identity、主要hash、比較条件、結果を後続環境で追跡できる。
- 必要なcontrol、回帰確認、境界比較等を実施し、PASS判定の根拠を機械的または再現可能な形で残している。
- 既存の確認済み資料と矛盾しない。矛盾する場合は、どの旧結果を何の証拠で訂正するかを明示する。
- 個別作業のPASSとUnit全体・production全体のPASSを混同しない。

これらを満たす場合、**Chatレビュー、別モデルレビュー、人間による証拠監査は必須としない**。実行モデル自身が `research/confirmed/`、checkpoint、README、plan等を更新してよい。Issueのopen / closeは成果昇格とは別の追跡状態であり、未達項目をcheckpoint / work brief / backlogへ残したうえでユーザー指示によりcloseしてよい。

Chatまたはユーザーへ判断を戻すのは、主に次の場合とする。

- Acceptance condition自体が曖昧、欠落、または相互矛盾している。
- 複数の設計案から、技術的PASS/FAILでは決められない方針選択が必要。
- 既存のユーザー確定仕様を変更する必要がある。
- 検証結果が既存confirmed資料と重大に矛盾し、訂正関係を一意に決められない。
- 明示的にユーザー確認・試聴・操作感評価等を要求している作業。
- ユーザーがレビューを明示的に要求した場合。

モデルが自分の実行結果を別モデルへ機械的に回して監査させることを、標準工程にはしない。必要な品質保証は、Acceptance condition、control、再現手順、hash、保存証拠、自動checker等を中心に構成する。


## 一次ログのアーカイブ

ChatExportなどの会話履歴は、確認済み成果とは別の**一次ログ**として扱う。

- 保管場所は `archive/source-logs/` とする。
- 一次ログは正規仕様でも確認済み技術事実でもない。
- GitHubに存在するだけで、その記述を採用・確定しない。
- 元Work成果物のレビュー時に、前後関係、訂正、失敗理由、後続での否定・維持を検索する補助資料として使う。
- 巨大ログは毎回全読込せず、日付、成果物名、offset、hash、固有語などで必要箇所だけ検索する。
- 実装入力へ使う事実は、成果物・ROM解析・検証記録と照合してから `research/confirmed/` 等へ昇格させる。
- 後続成果物で訂正された場合も一次ログ自体は書き換えず、レビュー済み資料側で訂正関係を示す。
- 会話履歴をWork/Codexへの常時コンテキストや、プロジェクト状態の正本にはしない。

## 情報の区別

常に次を分けて扱う。

- ユーザーが確定した仕様
- 確認済みの技術事実
- 推論・仮説
- 実装上の選択
- 実装済みだが未検証の状態
- 検証済みの状態

実装したことと、動作確認できたことを同一視しない。

## Chat-firstとwork briefによる委譲

直接実行では、まとまった作業をWork / Codexへ渡す前に、**現在のChatで実際に可能なところまで先に済ませる**。

委任実行では、以下の「Chatで可能な前処理」を、orchestrator自身または利用可能な実行主体が担ってよい。通常Chatの新規起動を必須工程にはしない。前処理で可能なことを済ませ、残差だけを委譲する原則と、成果の検証条件は維持する。役割説明やwork briefの「Chatで実施済み」もこの区別で読み、実際の担当主体と実施済み内容を記録する。

対象とするのは、要件整理だけではない。

- 最新main、README、WORKFLOW、plan、checkpoint、confirmed資料の確認
- source / script / evidenceの読解
- 静的解析、比較、検索
- 既存証拠の統合
- 不要な仮説・経路の除外
- fixture / observer / checker / PASS条件の設計
- Chat環境で実行可能な再現・検証
- 結果がどの設計判断を変えるかの整理

**Chatで完了できる事項を、Work / Codexの未実施タスクとして残さない。**

Work / Codexへ渡すのは、Chatでは閉じられなかった残差を原則とする。例:

- private state / runtime / GUI / OS固有環境が必要
- 長時間・大量の実行や反復が必要
- 多数ファイルを継続編集しながらbuild/debugする必要がある
- agenticな操作をまとめて行う方が適切
- 静的解析だけでは最後のruntime evidenceを取得できない

役割名だけで機械的に振り分けず、その時点のChat能力と利用可能なtoolを基準にする。

### Work brief

ユーザーが引継ぎ資料の作成を明示的に指示し、委譲前の事前分析がWork / Codexの開始コストを有意に下げる場合、`docs/work-briefs/` にwork briefを作る。

詳細運用とtemplateは `docs/work-briefs/README.md` を基準とする。

work briefは、Issueのような未完了チェックリストではなく、**Chatが先に行った分析を圧縮し、残った実行部分へすぐ入れるようにするhandoff資料**である。

work briefには必要に応じて次を含める。

- Executive summary
- authoritative inputs
- Chatで実施済みの分析・検証
- confirmed facts
- hypotheses / inference
- 除外済みの経路
- remaining unknown
- high-value starting points
- decision-changing evidence
- freedom / non-goals
- result promotion先

work briefに書かれた調査順序や未確認項目を、すべて消化すること自体を目的にしない。より直接的な証拠で中心判断ができれば、残りは省略してよい。

work briefはconfirmed資料ではない。推論・仮説はその位置付けを保ち、後続の実証結果を優先する。

## Issueの運用

GitHub Issueは原則として次の軽量な用途に使う。

- 未解決テーマの一覧
- backlog
- 担当・状態の追跡
- work brief、checkpoint、confirmed成果へのリンク
- 人間が後から作業単位を見つけるための入口

Issue本文を詳細な実行仕様、長い事前分析、または「書かれた未確認事項を全部消化するまで閉じられない契約書」として使わない。

**open Issueが存在することは、作業継続、Unit完了、次工程への移行を妨げない。**

IssueのAcceptance conditionは、ユーザーが明示的にそのIssue完遂を要求した場合を除き、最新の実証結果、approved plan、confirmed evidence、checkpoint、work briefより上位の拘束条件にはしない。

ユーザー指示または後続証拠により、

- Issueをopenのまま別作業へ進む
- 未達項目をcheckpoint / work brief / backlogへ残してIssueをcloseする
- Issue本文の想定手順を省略する

ことができる。

Issueは作業開始の必須条件ではない。ユーザー、Chat、またはユーザーの委任範囲内のorchestratorから明示的な指示があれば、Issueなしで作業を開始・継続してよい。

### 情報の優先順位

矛盾する場合は原則として次を優先する。

1. ユーザーの最新の明示指示
2. 最新main上の確定仕様・approved plan・confirmed evidence
3. 最新checkpoint
4. 現在のwork brief
5. Issue
6. 過去の会話・古いhandoff

work briefやIssueが古い場合は、最新mainへ追従して解釈する。

### Issueと成果の関係

Issueのcloseは、そのIssueが一覧上の追跡対象ではなくなったことを意味する。未達技術課題が必ずゼロになったこと、Unit全体がPASSしたこと、production実装が承認されたことを自動的には意味しない。

Work / Codexの途中結果や完了報告はIssueコメントへ残してよいが、確認済み技術資料への昇格は「実行モデルによる自己検証と成果昇格」と「GitHubへ登録する基準」に従う。

Issueの有無やopen / closed状態はmain変更の許可条件そのものではない。

## 引継ぎ資料の作成方針

2026-10-02のユーザー指示により、**引継ぎ資料の作成・更新は、ユーザーが明示的に指示した場合に限る**。対象は引継ぎZIP、private handoff bundle、`HANDOFF.md`、引継ぎ用work briefなど、別環境へ作業を渡すために整備する資料とする。

別環境への移行は主に現環境の使用量が枯渇したときに必要となり、その時点では資料を作成できない可能性がある。ただし、備えとして毎回資料を整備して使用量を消費することを避けるため、この可能性を理由に自動作成しない。通常の作業指示、作業の区切り、Issueのclose、private資材の存在、案件運営の一般的な委任だけでは、引継ぎ資料の作成指示と扱わない。

通常の成果・証拠保存、confirmed、checkpoint、README、planの必要な更新は継続する。現在地点と未解決事項はこれらの正本に簡潔に記録し、既存の引継ぎ資料は必要時に参照する。引継ぎ準備だけを目的とする再梱包、manifest/hashの再整備、復元検査、追加検証は、明示指示のない通常作業へ加えない。

## GitHub外private handoff bundle

ユーザーが引継ぎZIPの作成を明示的に指示し、**GitHubだけでは必要なprivate state / raw evidence /実験入力を再取得できない場合に限り**、ダウンロード可能な引き継ぎZIPを作成する。

このbundleはGitHubの代替や正本ではない。設計、確認済み事実、再現script、checkpoint、Issue等は可能な限りGitHubへ残し、bundleはGitHubへ置かない実験資材を補完する。

### bundleを作る条件

ユーザーの明示的な作成指示を前提とし、次のようなGitHub外資材へ後続作業が依存するときに作成する。

- savestate
- raw trace / snapshot / capture
- private fixtureや中間生成物
- 再生成不能、または再生成コストが高い比較データ
- GitHubへ置かないその他のprivate evidence

GitHub外資材が必要でも、作成指示がなければbundleを自動作成しない。GitHubだけで再構築できる場合は、bundleを作る必要はない。

### bundleの基本構成

必要に応じて次を含める。

- `HANDOFF.md`
  - repository名
  - 基準main commit
  - 対象Issueまたは作業目的
  - 最新checkpoint
  - bundleが必要な理由
  - 各private fileの用途
  - 新環境での再開手順
- file manifest
- 各fileのSHA-256
- 必要なprivate state / raw evidence / fixture
- GitHub上の再現scriptや資料との対応関係

GitHubで取得できるsource、script、documentをbundleへ大量に複製しない。新環境では原則として最新mainを取得し、bundleは不足するprivate資材だけを補う。

### ROMと実行環境

原版ROMはhandoff bundleへ原則として含めない。必要な基準ROMの種類、サイズ、SHA-256を記録し、ユーザーが新しい実行環境へ別途供給する。

probe ROMや派生binaryは、GitHub上のbuilderと基準ROMから再生成できる場合は、完成binaryを持ち回るより再生成を優先する。再生成できない、または検証済み実行物そのものが証拠として必要な場合だけprivate bundleへ含める。

MesenCore等の実行基盤binaryもbundleへ原則として含めない。新しい環境側で構築する。再現性のため、既知であれば当時使用したversion / commit / binary hash / build条件 / runner設定を記録する。

過去のMesenCoreと同一binaryでの再現と、新環境で構築したMesenCoreによる再検証は区別して記録する。

### 引き継ぎの優先順位

新しい実行環境では原則として次の順で再開する。

1. GitHubの最新main、README、WORKFLOWを確認する。
2. 現在のwork briefが指定されている場合はそれを入口にし、記載されたplan、latest checkpoint、confirmed資料が最新mainと整合することを確認する。work briefがない場合はREADME記載のplan / checkpoint / confirmedから再開する。
3. Issueがリンクされている場合はtracking情報として確認するが、open状態や旧Acceptanceを作業ゲートにしない。
4. 必要なprivate handoff bundleを展開し、manifest/hashを検証する。
5. ユーザー管理の基準ROM等、bundleへ含めないbinary inputを指定hashで供給する。
6. MesenCoreその他の実行基盤を新環境で構築する。
7. GitHub記載の再現手順とbundle内のprivate stateを使って残作業を継続する。

bundle内の資料やraw evidenceも、存在するだけで確認済み技術事実へ昇格しない。採否はGitHub上の確認済み資料と同じ検証基準で判断する。

## Work → Codex

Workは、work briefまたはユーザー指示に残された未知を調査し、再現可能でAcceptance conditionまたは明示された検証条件を満たしたものを、自身で確認済み成果としてGitHubへ残してよい。中心判断が成立した時点で、brief内の想定調査をすべて実行する必要はない。

Codexは、GitHub上の確定仕様・確認済み技術資料と、Chatまたは委任されたorchestrator等が前処理したwork briefを実装の入力とする。必要な前提が未確定なら推測で仕様化せず、未解決事項として切り分ける。

AI同士の長い会話履歴を、引き継ぎの必須条件にしない。

## Codex → Human + Mesen

エミュレータ確認が必要な実装では、Codexは必要に応じて以下を用意する。

- 試験用ROMまたは再生成手順
- 開始用ステートセーブ
- 操作手順
- 確認項目
- 期待結果
- PASS / FAIL の判定条件

エミュレータ上の最終確認をAI自身が実行できないことだけを理由に、実装を停止しない。

ユーザーがMesenで確認した結果を、検証済み状態へ進める根拠とする。

## 自動検証の運用

このリポジトリでは、通常の push や Pull Request を契機に GitHub Actions を常時自動実行しない。

- 検証スクリプト、セルフテスト、確認手順そのものはリポジトリに残す。
- 静的検査・ブラウザ検証・ROM検証等は、作業単位の節目でローカル、Work、Codex等から明示的に実行する。
- 検証結果のうち、再現性がありAcceptance conditionまたは明示された検証条件を満たしたものは、実行モデル自身がGitHubへ記録してよい。
- GitHub Actions の workflow は常設しない。
- GitHub-hosted runnerを使う必要がある場合は、ユーザーが明示的に了承した作業に限り、一時的に使用し、完了後に削除する。
- CIの成功を、人間による実ブラウザ試聴やMesen等での最終確認の代替にはしない。

## 状態管理

### 作業停止時のモデル提案

2026-09-27のユーザー指示により、各Workの作業停止時には、次に行う作業、推奨モデル、推奨reasoning effort、短い選定理由を必ず提示する。直接実行ではユーザーへ、委任実行ではorchestratorへ引き継ぎ、モデル選択だけのために毎回ユーザー確認へ戻さない。

2026-09-30以降の新規推奨では、**GPT-6.1 Sol / GPT-6 Astra** を候補とし、reasoningは **Low / Medium / High** から選ぶ。GPT-6.1 Solは、従来GPT-6 Solを割り当てていたcoding・agentic work・professional technical workの標準候補とする。過去checkpointに記録済みのGPT-6 Sol推奨は当時の判断履歴なので書き換えない。

選定基準は次の通り。

- **GPT-6.1 Sol**：対象と方法が概ね明確な実装、逆解析、比較検証、デバッグ、ログ・checkpoint整理、既知PoCを基にした収束作業。複数の技術判断が必要でも、探索空間と評価方法がある程度定まっている場合はまずこちらを選ぶ。
- **GPT-6 Astra**：高度な未知探索、複数仮説や証拠の統合、根本設計、ABI・context lifetime・割込み/再入など誤判断の影響が大きい判断、既存方法では解けない難所。最難関の研究単位に限定して使う。
- **Low**：確認対象と手順が明確で、局所的な照合・軽微な変更・単純な再実行が中心。
- **Medium**：複数資料や複数条件の整合、実装判断、通常のデバッグや比較検証が必要。
- **High**：未知経路の探索、複数仮説の比較、高影響な設計判断、複雑な状態遷移・逆解析が必要。

モデル名や世代だけで機械的に決めず、その作業の未知量、判断の影響、既知手法の有無、過去の実行結果を基準に、**十分な品質で完遂できる最も軽いモデルとreasoning** を選ぶ。

**Direct path — ユーザーからの直接実行：** 次回の実作業開始前にユーザーが最終選択する。モデル選択のために必要な現在状態の確認は行ってよい。

**Orchestrated path — 明示的な委任による実行：** ユーザーがDots等へ案件運営を明示的に委任している間は、その委任範囲と本repoの承認境界内で、orchestratorが実行モデル・environment・reasoningを選択してよい。上記の選定基準に従い、実際に選択可能な機能を使う。指定できない項目を指定済みとは報告しない。委任範囲内の通常作業では、作業単位ごとのモデル最終選択をユーザーへ戻す必要はない。

この切替はモデル等の選択主体を変えるものであり、人間に残す判断・承認をorchestratorへ移すものではない。委任されていない直接実行は、従来のユーザー最終選択に従う。

### 状態の正本

AIセッションや会話履歴そのものをプロジェクトの正本にしない。

確認済みの仕様、根拠、実装、検証結果はGitHubへ外部化し、別のChat・Work・Codexでもリポジトリから再開できる状態を維持する。

ただし、GitHubに存在するという理由だけで内容を自動的に確定仕様とはみなさない。各資料の位置付けを明確にする。
