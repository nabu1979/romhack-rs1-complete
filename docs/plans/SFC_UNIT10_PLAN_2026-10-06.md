# Unit10 PLAN — 正式統合の準備・採用判定 — 2026-10-06

**状態：計画作成・repo反映のみ承認済み。以下は実装開始前の提案計画であり、実験・production実装・stable採用・配布は未承認。**

## 今回の指示と出発点

ユーザーは「留保を明示したうえで、正式版へまとめるUnit10の計画を作って判断する。診断を無害と認めたり正式版を採用する判断ではない」という質問に「進めてね」と回答した（Slack1791250725.316089、質問1791248997.831549）。本PLANの作成許可と、ここに書いた将来作業の実行許可を区別する。計画を提出した後は、対象工程を示した明示承認を待つ。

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

各工程は将来の作業案。今回の計画作成では実行していない。結果が判断を十分に変えれば不要な手順は省くが、未検証条件をPASSへ読み替えない。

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

**現在の次の一手：本PLANを提出し、まず工程1の診断切り分けと工程2のproduction設計/実装をどこまで開始するか本人に確認する。承認があるまで全工程は未実行。**
