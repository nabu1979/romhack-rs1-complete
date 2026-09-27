# シェリルの会話からシェラハ戦・戦闘後の会話への接続

2026-09-23

## 結果

**SFCのフィールド上のシェリルとの会話からシェラハ戦へ入り、勝利後に酒場へ戻り、WSC由来の戦闘後台詞を表示して会話を終了する経路を、限定試作で確認した。**

戦闘後のフィールド復帰がなかった従来の人工起動と異なり、今回は実際のフィールドエンジンを呼出元として往復した。シェリルのNPCを保持し、会話終了後に追加処理の識別情報が消え、方向入力による向き変更が行われた。

これは接続方式の確認であり、公式イベント全体の移植完了ではない。7石所持・空き枠・選択肢・報酬付与・完了状態・再訪分岐は未実装。

## 接続した内容

| 部分 | 実装と根拠 |
|---|---|
| 入口 | SFCのmap02/AA、元の会話ID00FF、対象NPCの画像ID48を照合して分岐。元の配置・会話参照は保持 |
| 戦闘前の台詞 | WSCイベント0418「この指輪ですか‥‥」。ROM位置とバイト列を直接照合 |
| 戦闘起動 | 追加側の子イベント0800から既存の専用戦闘文脈を渡し、ROM側の定義でF5を生成 |
| 戦闘メッセージ | 親イベントの実行段数・スロットを退避し、戦闘のメッセージ処理を独立して開始 |
| フィールド復帰 | 原版の戦闘終了と酒場の再描画を使用。追加戦闘のときだけ通常敵シンボルの消去を回避 |
| 戦闘後の台詞 | 戦闘前の会話評価を終了し、原版の会話開始処理を新たに呼んでWSC041Aを表示 |
| 終了 | 戦闘文脈と会話文脈をそれぞれの終了時に消去。通常ロード入口にも新しい有効印の消去を追加 |

WSCの台詞を要約・改作していない。文字コードの空白FEをSFCのFFへ変換した。WSCのイベント命令全体をそのままコピーしたものではない。

今回追加した分岐・処理の範囲を検査し、比較元のマップ、イベント本文・ポインタ、原版敵データの保持を確認した。mapAAは入口条件の実装と静的照合までで、通し動作はmap02の1例。

## 動作確認の条件と結果

開始点は、以前に通常入力で作成したグレイのフィールド保存状態。原版のwarp0609で酒場を読み込み、検証用に座標を一度設定した。通常の徒歩導線・イベント解禁過程を通した試験ではない。

最終の勝利例では、戦闘前に人数を1人へ設定。戦闘開始後の初期設定として、味方HP999・能力99（速さ4）・武器熟練15、敵残HP50／最大HP40000、追加AIの乱数53:09を一度だけ設定した。その後は通常入力で進め、敵HP0や戦闘結果を直接設定していない。

| 観測点 | 結果 |
|---|---|
| 会話開始 | シェリルから「この指輪ですか‥‥」を表示 |
| 敵生成 | シェラハの名称・画像・HP40000、専用戦闘文脈を確認 |
| 敵の行動 | 吹雪で味方HP999→472 |
| 味方の攻撃 | アイアンソードで敵残HP50→0 |
| 戦闘終了 | 原版cleanup 02:C001 → フィールド復帰側01:C139 → 再描画01:C164を観測 |
| 戦闘後 | 酒場で「光のダイヤモンド‥‥」「わたしの 力と きおく‥‥」と、残る石についての台詞を表示 |
| 会話終了 | 実行段数0、通常フィールド状態、追加の有効印0。シェリルNPCは存在 |
| 通常入力 | 方向入力で向きが変化。検証配置では座標移動せず、戦闘前の比較状態でも同じ結果。歩行成功とは扱わない |
| 対象外NPC | 同じ開始状態・入力列による既存会話の画面が、変更前と画素単位で一致 |

HP40000を全量削り切る試験、3人以上での勝利、全行動・全イベント条件の網羅は行っていない。3人編成では生成とコマンド受付まで確認したが、最終の勝利根拠には使用していない。

## 接続中に修正した問題

- 原版の会話入口は高いIDを03FFでマスクするため、追加IDを直接渡す方式を修正。元の00FFを保ち、対象NPCの文脈でだけ解決先を変更した。
- 戦闘メッセージが親イベントのスロットを再利用し、戦闘後台詞を早く実行する問題を、実行状態の退避・復元で修正した。
- 戦闘後に同じ会話評価を続行すると台詞のバイト列は読まれるが表示されなかった。原版の会話開始処理で表示状態を初期化する方式へ修正した。

失敗した試行も記録に残した。最終結果は `ui_fixed_intro`、`ui_fixed_start_v2`、`ui_fixed_attack`、`ui_fixed_victory`、`ui_fixed_return`、`ui_fixed_dialogue`、`ui_fixed_walk` の系列を根拠とする。

## 残件

次はこの接続へWSCの正式な条件・分岐を載せる。

- 個別7石所持、初回の空き1枠、承諾／中止。
- 勝利後のE4付与、完了状態の保存先、再訪時の分岐。
- WSCの方向別・接触配置と、SFCでの通常の接近・会話導線。

C2等のWSC状態番号をSFCでそのまま使用できるとはまだ判断していない。原版との衝突を確認してから対応付ける。光のダイアモンドの装備定義、魔のエメラルド、専用BGMは別の残件。

## 再現資料

チェックポイントに、ビルダー、WSC抽出根拠、走行スクリプト、ログ、画面、保存状態、検査結果、前段の生成資料を同梱した。ROM本体は含めない。

- 継続用状態：`analysis/work/sheryl_event/ui_fixed_dialogue/state.mss`（会話終了後）
- 戦闘後台詞画面：`analysis/work/sheryl_event/ui_fixed_return/screen.png`
- 生成・再現手順：`analysis/work/sheryl_event/README.md`
- 検査：`analysis/work/sheryl_event/verify_connection.py` / `validation.json`
- 試作ROM SHA-256：`b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`
- エミュレータcore SHA-256：`15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`

## 2026-09-27 consolidated review note

Later chronological review completed the HP-processing work that had not yet been reviewed when this file was first registered.

Confirmed elsewhere:
- `research/confirmed/SFC_HP_ARITHMETIC_PATH_2026-09-12.md` maps current/max HP, damage floor-to-zero, heal-to-max and HP0 branch behavior.
- `research/confirmed/SFC_HP_BOUNDARY_RUNTIME_2026-09-12.md` executes the reviewed original arithmetic path across 32767/32768/40000 boundary cases and finds no need for an HP40000 arithmetic patch in that reviewed path.

This field->battle->field prototype still used maxHP40000 with remaining HP reduced to50 for the final victory sequence. It remains **not** a full natural 40000-HP depletion battle.

The correct limitation is therefore not "HP40000 arithmetic is unproven", but that this integrated victory example did not consume all40000 HP through ordinary battle damage.
