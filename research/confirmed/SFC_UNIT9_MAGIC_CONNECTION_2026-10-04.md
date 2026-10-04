# Unit9 魔の島 — 承諾・拒否・直接帰路接続の限定確認（2026-10-04）

## 確認範囲

ベースmainは `cec528e39053548ad3c0daf2f28a91b90a18a4a9`。mapAA predecessorを継承した2 MiBの限定fixture。魔の島イベント全体／Unit9全体／productionの完了とはしない。

ユーザー確定方針：SFCにない「救」の新規字形は作らず「すく」とする。フォント拡張・ドット字形検証は打ち切り、既存字形だけを使う。同じ未収録字形「帰」も「かえ」に置換し、起床台詞は「かえる」とする。フォント領域は変更しない。

## 実行結果

最終fixtureの26プロセスでexit0、期待条件PASS。入力はnative A／方向入力で、選択値・CPU・event cursor・結果の途中書換えはしない。開始時のstate復元、B8／所持品／装備の条件設定、帰路試験のevent0072要求は明示的なfixture setup。

| 系列 | 確認結果 |
|---|---|
| 承諾 | 共通所持品の8種を消去、喪失・起床台詞の後にB8 1→2、B9=D保持、scope解除、field復帰 |
| 拒否 | 8種・party領域・B8/B9保持、scope解除、field復帰 |
| 装備中8種 | 同じnative消去命令で消去しB8 1→2 |
| 提案gate | 空き9枠／個数0の空き9枠は通過。空き8枠、各8石の欠落、B8=0/2/3/4/15は既存03FA側へ委譲 |
| 無入力 | 追加二択で90 frames待機し、石・進行段階を保持 |
| 直接帰路 | mapF4でevent0072を要求。9種返還→説明→Emerald返還要求→元の0072をdepth1で実行→map15座標42:4E→AD bit08→B8 2→3→scope解除 |
| 帰路空き境界 | 空き9枠、個数0の9枠は返還。8枠は付与せずmapF4/B8=2を保持 |
| 帰路対象外 | B8=1/3では原版0072へ委譲し、石の付与・B8更新なし |

返還順は `26,E0,E1,E2,E3,E4,E6,E8,E9`。共通62枠の直後4 bytes `1099..109C` は全ケースで不変。

## 接続と最小変更

既存02D0の二択選択元 `1B:CF5D`、end `CFD2`、mapF9、depth0、B8=1、8石＋空き9枠の組で追加提案を許可。拒否はinline終了、承諾は22:C200へ。

消去はSFC原版の `40 19 <id> 00 FF / 1E 15` を使う。40/19が所持recordのpointerを13FEへ設定し、common15が当該recordをFFFFへ消去する。WSCのparameter位置をSFCの1308へ直訳した旧試行は消去できなかったため破棄した。

返還は既存の検証済み `find_free` helperを使い、62 records内の最初の空き（idFFまたはcount0）へ順にid/count1を書く。元の `1F B7 <id> / 1E04` ではcount0の境界試験で62枠の外へ書込みが出たため採用しない。失敗試験は私有証拠へ隔離し、PASSと混ぜない。

帰路resolverはevent0072・depth0・mapF4・B8=2・scope未使用だけを対象とする。9枠不足は空eventで終了。対象外と帰路内depth1の0072はpredecessor resolverへ委譲する。原版0072と03FAの本文、original font、既存音声領域は変更していない。

追加scopeは既存の `7F:FF10=5A / FF11=20（提案）または21（帰路）` を限定的に使用。production RAM/hook配置の承認ではない。

fixture SHA-256: `4164eb27a9e0dbd8c9deff64db52aeb052580602c5ddae7c57b7118a9d7d6a9b`

predecessorからのoriginal領域差分は、既存hookの宛先byte `00201C` と `002174`、checksum4 bytesの計6 bytes。新規配置はexpansion内のみ。二回buildのbyte一致を検査。

## 未確認・残件

- 通常の船への接触から今回の帰路entryまでの接続。帰路試験はevent0072の明示要求であり、native boat contactのPASSではない。
- 渡航後mapF4/30:56から船を上へ進めると30:45南岸で止まる。上・A・B、隣の2F:45からの上入力では上陸できなかった。位置・操作を推測して試行を増やさず、画像を示してユーザーへ確認する。
- WSCの041F–0421等のactor演出・位置別帰路演出の全移植。今回は台詞／所持品／進行段階のsubset。
- 今回のB8=2/3での通常SAVE/LOAD、他party／他入口の回帰、再入／中断保護、production統合。
- 先行メニューSAVE試行はtarget・originalともsaves=0であり、SAVE成功の証拠には使わない。

Unit10の開始には別途明示承認が必要。採用済みのSFC ID7D逃走方針は維持し、WSC逃走抑止の調査は再開しない。

## 再現

`tools/unit9_magic_connection_replay.py` に `--poc --wsc --choice-state --return-state --core --runner --work` を渡す。既存workを上書きせず新規directoryで実行する。`--verify-only` は保存済み26ケースのRAM/trace/identityを再照合する。入力hashと各case設定はevidence JSONと私有ZIPに保持。
