# Unit 6 部分成果・再開地点（2026-09-28）

基準main: `dc4c6231b83850c51177662d7a64c0679c6a7c8d`。今回の結果は `research/confirmed/SFC_UNIT6_OVERLAY_BOUNDARY_REVIEW_2026-09-28.md`、再検査用scriptと要約JSONに保存する。

## 今回の範囲と判断

曲30はユーザーの2026-09-28指示「現状の4声で固定して進めて」により、試聴で受容済みの現行4声の音楽的結果を採用版として固定。8声の推定復元・別アレンジ・追加調整は行わない。曲のゲーム内転送・選択・シェラハ戦接続・最終ROMは依然として未検証であり、この指示をUnit 10承認とは扱わない。

Unit 6では、9/11の論理契約候補を9/12自然復帰、9/15 battle context、9/23の実フィールド往復に照らした。9/23 checkpoint ZIP、原版ROM、builder/manifest、最終trace/RAM/対象外画面を限定監査し、既知経路の下記境界を再確認した。

1. 原版由来を数値IDだけで奪わず、対象NPCと会話入口のguardで追加文脈を開始する。
2. 追加側の子呼出しとnative移行で親の実行状態を保持し、戦闘メッセージのdepth/slotを分離する。
3. 戦闘由来requestは一致時に一度消費し、active contextはbattle startup復帰後まで保持する。
4. 戦闘前の会話を終え、勝利後は新しい原版会話開始処理から台詞を表示する。終了・load時に試作の有効印を消す。
5. 通常の子returnと会話全体の終了を異なる境界として扱う。

**Unit 6の出口は未PASS。** 今回は既存試作の独立した静的照合で、新しい動的試作はない。最小接続の**限定実証**と、本実装に使える**一般化済み最終契約**を区別する。残りを現時点で安全に閉じられる根拠がないため、製造を拡大せず停止する。

## 未確認・次の実験に必要な条件

| 論点 | 現在 | 次の安全な検査 |
|---|---|---|
| 原版/追加のactivationとroot再利用 | 9/11 root観測はsavestate callback例外があり未成立。9/23のscope印だけで全root/modalを保証しない | 元conversation終了→次のroot、途中のmenu/abort/loadから復帰を、識別印と原版execution slotの両方で観測し、古い印が元eventを奪わないことを確認 |
| call/jump/returnの拡張範囲 | 自然な原版call/returnと試作の子0800は確認。overlay→元eventのnested call、overlay jump、繰返しunwindは最終動作未立証 | 必要なWSCイベント経路だけ抽出し、親子・jump・全体終了について元/追加domainと実slotを記録。不要な経路の総当たりはしない |
| hook ABI | 9/15局所PoCはA/X/Y/DP/DB/Pの入出力を一部検査。9/23のguardは限定fixtureで動作 | 最終候補の各hookでdisplaced bytes、Aのupper、X/Y、P、DB、DP、stack、JSL/RTL・JML/RTS対応をcallerごとに検査。割込みと再入が未対応なら範囲を限定した停止条件を設ける |
| context寿命 | 9/23は親slot退避・復元と終了時有効印0を観測。load/reset/cleanupは一部PoCのみ | 通常ロード成功/失敗、戦闘勝利/敗北/中断、map移動、root再生成と標的外経路でstale印が残らないことを確認。元のAなどの正当な副作用は維持 |
| RAMと許容差分 | `7F:FF00..FF41` は試作で使用。FF00..0Fのglobal free、FF10..41の衝突未証明。過去戦闘PoCの残差18 bytesのreaderと影響も未確定 | Unit 7の正式なRAM/flag/save表を前に配置を固定しない。元対象外の制御・RAM・演出に不必要な差がないか比較し、差分ごとに理由と読者を特定 |
| 正式な接続対象 | シェリルmap02で通し、mapAAはguardのみ。魔の島・報酬・再訪・公式条件は未接続 | WSC一次資料で対象と必要遷移のみ確定し、同じprovenance契約が足りるか検証。Unit 9統合やUnit 10本実装へ前倒ししない |

## 再現・引き継ぎ

- 作業対象はGitHubの最新main。`README.md`、`docs/operations/WORKFLOW.md`、`docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` を先に読み、古いresume文より現在statusを優先する。
- 9/23 ZIPの識別は `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md`。ZIP/ROM/savestateはGitHubへ追加しない。添付一次SFC Rev.1 ROM SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`。
- 証拠要約 `research/evidence/UNIT6_CONNECTION_REVIEW_2026-09-28.json` は既存最終走行の静的監査。`tools/check_unit6_connection_checkpoint.py` で同一ZIP/ROMから再生成できる。以前の `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md` とそのcheckpointのdynamic resultを新runとして数え直さない。
- 次回はroot再利用/終了・標的外fallbackの一経路を優先し、必要なら9/23ビルダーの局所補助を使う。Unit 6のprovenance/ABI/context寿命/差分を全部満たすまでPASSにしない。

次回推奨: **GPT-6 Astra / High**。rootとnested経路の未確定条件が相互依存し、hook ABIと元挙動を同時に比較する逆解析が必要。最終選択は次Work開始前にユーザーが行う。

## 後続の限定実行確認

2026-09-28の継続Workで、次rootの対象再会話と、原版IDを一度だけ渡すfixtureの原版解決・終了を動的確認した。本文の「新しい動的試作はない」「次回はroot再利用を確認」は本書作成時点の履歴。現在の再開地点は `checkpoints/UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md`。Unit 6全体は引き続き未PASSで、9/11 root未完了試験や全root一般解を遡って完了扱いしない。
