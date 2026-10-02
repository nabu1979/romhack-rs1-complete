# Work brief 運用

2026-10-02 作成  
2026-10-02 委任実行時の前処理担当を補足

2026-10-02 作成・更新をユーザーの明示指示時に限定

## 目的

`docs/work-briefs/` は、Chatで事前に処理できる調査・整理・静的解析・設計判断をできるだけ済ませたうえで、**Work / Codex に残った実行部分だけを渡すための handoff brief** を置く場所とする。

この層の主目的は、Work / Codex の開始時に同じ資料を読み直したり、Chatで可能だった探索を繰り返したりするコストを減らすことにある。

Issueの代替となるタスク管理表ではなく、confirmed資料の代替でもない。

本書の「Chat」を前処理担当とする説明は、直接実行の基準である。ユーザーが案件運営を明示的に委任した場合は、orchestrator自身または利用可能な実行主体が同じ前処理を担ってよく、通常Chatの新規起動を必須にしない。選択権限と承認境界は [WORKFLOW](../operations/WORKFLOW.md) に従う。実際の担当主体と実施済み内容を区別して記録し、briefだけで委譲先が開始できるよう、必要な案件情報をこのrepoへ残す。上位repoやorchestratorのmemoryを読むことは要求しない。

## Chat-first 原則

まとまった作業をWork / Codexへ渡す前に、Chatは利用可能な範囲で次を先に行う。

- 最新main、README、WORKFLOW、plan、checkpoint、confirmed資料の確認
- GitHub上のsource / script / evidenceの読解
- 静的解析、比較、検索、既存証拠の統合
- 現在の問いに不要な仮説・経路の除外
- 必要なfixture / observer / checker / PASS条件の設計
- Chat環境で実行可能な再現・検証
- 作業結果がどの設計判断を変えるかの整理

**Chatで完了できる事項を、Work / Codexの「未実施タスク」として残さない。**

Work / Codexへ委譲するのは、原則として次のような残差である。

- Chat環境では利用できないprivate state / runtime / GUI / OS固有環境が必要
- 長時間・大量の実行や反復が必要
- 多数ファイルの継続的な編集・ビルド・デバッグが必要
- agenticな実装・操作をまとめて行う方が適切
- Chatでの解析だけでは最後のruntime evidenceを取得できない

役割名だけで機械的に分けず、**現在のChatで実際にできるところまで先に済ませる**。

## Work brief を作る条件

**ユーザーが引継ぎ資料の作成・更新を明示的に指示した場合に限る。** そのうえで、Work / Codexへ渡す残作業があり、開始前の事前整理が実行コストを有意に下げる場合に作る。

通常の作業指示や案件運営の一般的な委任、作業の区切り、使用量の枯渇予測を理由に自動作成・更新しない。明示指示がない場合は、必要な成果・証拠保存とconfirmed / checkpoint / README / planの更新で現在地点を残し、既存briefは参照用として扱う。引継ぎZIP等も同じ条件に従う。詳細は [WORKFLOWの引継ぎ資料の作成方針](../operations/WORKFLOW.md#引継ぎ資料の作成方針)。

単純な1ファイル修正や明白な再実行など、briefを作る方が重い作業では不要。

ファイル名の例:

```text
docs/work-briefs/UNIT6_IRQ_REACHABILITY_2026-10-02.md
docs/work-briefs/UNIT7_PERSISTENT_FLAGS_2026-10-xx.md
```

## Work brief に入れるもの

必要に応じて次を入れる。

1. **Executive summary**
   - 何を判断する作業か
   - 現在どこまで終わっているか
   - Work / Codexに残っているものは何か

2. **Authoritative inputs**
   - 基準main commit
   - plan
   - 最新checkpoint
   - relevant confirmed資料
   - private bundle / ROM / state identity

3. **前処理で実施済み**
   - 実施主体（Chat、委任されたorchestrator等）
   - 静的解析
   - 比較
   - 除外済み経路
   - 既存証拠から閉じた論点
   - 実行済み検証

4. **Confirmed facts**
   - 既に再検証不要な事実
   - 出典を明示する

5. **Hypotheses / inference**
   - 未確認の推論はconfirmedと混ぜない
   - 有力仮説と反証条件を示す

6. **Remaining unknown**
   - 前処理では閉じられなかった未知だけを残す

7. **High-value starting points**
   - 最初に見るべきaddress / source / fixture / trace
   - 既知の失敗経路や無駄な再探索を避ける情報

8. **Decision-changing evidence**
   - どの証拠が出れば設計判断が変わるか
   - PASS/FAILを機械的に固定できる場合はその条件

9. **Freedom**
   - 書かれた順序や方法は原則として拘束しない
   - より直接的な証拠で中心判断ができれば、残りの想定調査を省略してよい

10. **Non-goals**
    - 横へ広げない範囲

11. **Result promotion**
    - 成果をどのconfirmed / checkpoint / README / planへ戻すか

## Work brief の読み方

Work briefは、**作業開始コストを下げるための事前分析**であり、記載された未確認事項を上から順にすべて消化するためのチェックリストではない。

- 中心判断に必要な証拠が早く得られたら、残りの想定調査は省略してよい。
- 実証結果によりbrief内の仮説や想定手順が不要になった場合、それらを拘束条件として扱わない。
- brief作成後にmainが更新されている場合は、最新mainを優先して差分を確認する。
- brief内の推論は、存在するだけでconfirmedへ昇格しない。

## Issueとの関係

GitHub Issueは、原則として次の軽量な用途に限定する。

- 未解決テーマの一覧
- backlog / 担当 / 状態の追跡
- relevant work brief、checkpoint、confirmed成果へのリンク
- 人間が後から作業単位を見つけるための入口

Issue本文を詳細な実行仕様や、未確認事項をすべて消化する契約書として使わない。

**open Issueが存在することは、作業継続・Unit完了・次工程への移行を妨げない。**

IssueにAcceptance conditionが書かれていても、ユーザーが明示的にそのIssue完遂を要求した場合を除き、最新の実証結果、checkpoint、work briefより上位の拘束条件にはしない。

ユーザー指示または後続証拠により、そのIssueを残したまま別の作業へ進むことも、未達項目をcheckpoint / work brief / backlogへ残してIssueを閉じることもできる。

## 情報の優先順位

矛盾する場合は原則として次を優先する。

1. ユーザーの最新の明示指示
2. 最新main上の確定仕様・approved plan・confirmed evidence
3. 最新checkpoint
4. 現在のwork brief
5. Issue
6. 過去の会話・古いhandoff

work briefやIssueが古い場合は、最新mainへ追従して解釈する。

## 作業完了後

Work / Codexの結果が検証条件を満たしたら、WORKFLOWの自己検証・成果昇格ルールに従い、confirmed資料、checkpoint、README、plan等へ反映する。

work briefは、その時点の事前分析・委譲境界を示す履歴として残してよい。後続で無効になった仮説がある場合は、書き換えて事実化せず、後続checkpoint / confirmed側で訂正関係を示す。
