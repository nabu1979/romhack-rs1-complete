# rs1-complete

SFC版『ロマンシング サ・ガ』Rev.1を基準に、WSC版で公式に追加・補完された要素を必要最小限の差分で統合する「完全版」プロジェクト。

## 目的と対象

SFC版の既存ストーリー、会話、イベント、ゲーム性、映像・音響上の雰囲気を可能な限り維持しながら、WSC版で公式に補完された不足要素をSFC版へ戻す。

- シェラハ戦と前後イベント
- 光のダイアモンド、魔のエメラルド
- WSC版で正常化されたデステニィストーン関連機能
- それらを成立させるイベント、敵、画像、音楽、状態管理

G&S 6.5等は技術資料・比較対象として利用し、実装基盤にはしない。独自ストーリー、独自バランス調整、既存要素の無関係な改変は原則対象外。

## 現在の状態

本人の試遊確認後、生成画像版の顔・脚周辺の変更を退け、WSC原画の全画素を残すB案を採用した。**現在のB候補は2 MiB、SHA256 `3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b`。87×111の原画へ19行を複製した87×130を用い、strict 4:3表示で元の比率へ近づける。正常起動・新ROM用stateからの通常会話→戦闘開始、全216tile/8588不透明画素を限定確認済み。** [B画像反映の記録](research/confirmed/SFC_SHERAHA_WSC_B_4TO3_2026-10-07.md)と[checkpoint末尾](checkpoints/UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md#シェラハ画像をwsc全画素保持b案へ変更2026-10-07-jst)を参照。旧生成画像候補 `13d3e2f1…` は現行採用版ではなく、当時の記録として保持する。旧Unit10回帰をB候補で全面再実行した意味ではない。全体の正式採用・公開配布は引き続き別判断。

**画像変更前のUnit10基点候補 `ed4365c6…` ではSheryl同期戦闘と、承認済み開始前強化入力によるMagicの原版港への帰還を限定確認済み。原版/候補の同条件SAVE/reset/LOADと別の描画完了追試は一致し、連続対照の診断は同じ16件ずつ。旧MSS復元付き試験の25,700件全体は未説明。Sheryl割込み窓は13模擬NMI例・4自然対照・1no-opとsource上の非再入性で限定確認済み。Magic上側等の留保と本人の最終確認・正式採用/配布判断を残す。** Unit 0〜8は各承認範囲でPASSしている。ROMサイズ方針は2 MiB。

- シェリル会話・シェラハ戦・報酬、石定義と装備、魔の島の追加処理、SAVE/LOAD、曲30の再生・選曲は、それぞれ記録されたfixtureと条件の範囲で確認済み。異なる工程の結果を合わせて、最新fixtureの全体回帰PASSとはしない。
- 画像反映後の候補、画像変更前の各検証identity、現在の限界は[Unit10 source/Sheryl checkpoint](checkpoints/UNIT10_SHERYL_SOURCE_BUILD_2026-10-06.md)。次の判断資料は[Unit10 PLAN](docs/plans/SFC_UNIT10_PLAN_2026-10-06.md)、証拠と終了評価は[Unit9 checkpoint](checkpoints/UNIT9_SONG30_TRANSFER_2026-10-04.md)。工程別の入力identity・hash・検証条件・診断・訂正・残件を参照する。
- 安定基準fixtureは[actor06最終退場までの限定成果](research/confirmed/SFC_UNIT9_MAGIC_MAGE_HIDE_2026-10-04.md)（2 MiB、SHA-256 `4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0`）。後続checkpointの更新やprobeのPASSは、このfixtureへの採用を意味しない。
- 最新の[魔の島の限定probe](research/confirmed/SFC_UNIT9_MAGIC_SIX_NPC_CONTRACT_2026-10-04.md)では、6人起床・台詞・退出、採用された剥奪SE/明滅、左右の鳥による回収・帰還を、記録された人工入力から確認。拒否後の再提案と再訪表示には既知差を残す方針。準備済み入力から通常帰路・船回収・帰港まで確認したが、診断8,075件全体の原因、途中ROM切替などの留保があり、完成sceneとしては未採用。

Unit 6の接続契約、Unit 7のRAM/flag配置、Unit 8の容量条件を固定入力とする。過去PoCのPASSをproduction変換の証拠へ代用せず、Unit10 checkpointの候補と確認範囲を区別する。残件と終了条件は[承認済み計画](docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md)に従い、**Unit10はPLANの進行/停止条件に従い、正式採用・配布には別途明示判断が必要**。

## 資料の入口

- [承認済み残作業計画](docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md) — 作業範囲、固定入力、終了条件、承認境界
- [運用方針](docs/operations/WORKFLOW.md) — 再開・委任・検証・成果昇格、資料の優先順位、private入力の扱い
- [確認済み技術資料](research/confirmed/) — 根拠、限定PASSの条件、訂正、再現方法
- [checkpoint](checkpoints/) — 各工程の状態・入力identity・残件。古いcheckpointは当時の履歴
- [HP40000方針](docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md) — シェラハのHP方針と判断基準
- [曲30の承認方針](docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md)／[試聴承認](checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md) — 採用済み4声を固定。推定8声化・別アレンジ・追加の音調整は行わない
- [SFC取扱説明書](docs/reference/SFC_MANUAL_ANALYSIS.md) — 原版仕様の構造化リファレンス
- [旧Workレビュー台帳](docs/review/REVIEWED_SOURCES.md)／[一次ログ](archive/source-logs/README.md) — 過去成果の採否・訂正・provenance。一次ログ自体は確定仕様ではない

仕様判断はユーザーの最新の明示指示と正本に従う。WSC固有イベントは公式資料へ照合し、採用済みのSFC固有差を無断で変更しない。詳しい操作・実行手順と工程履歴は、上記の各資料に記録する。


