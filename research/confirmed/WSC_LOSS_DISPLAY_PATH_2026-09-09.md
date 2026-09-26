# WSC 敗北後表示経路とstate4内部経路 — 2026-09-09

初回解析日: 2026-09-09  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`WSC第1工程_敗北後表示経路_2026-09-09.md`

SHA-256:

`b97106535b29a9c74c5557f2e7193c7e40286f3df1aed7e4c514981c986f07ef`

サイズ:

`2,526 bytes`

解析対象は既存の基準WSC ROM:

`82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

この成果物は、前工程で静的に接続した敗北側 `C000=0` の後続について、限定的な動的試験とstate4内部経路の静的確認を行ったもの。

## 限定動的試験

通常fieldのevent処理中にRAM `C000` だけを0へ変更した。

- CPU registersは変更しない
- ROMは変更しない
- 注入後は入力を止める
- 実際のSheraha戦敗北から開始した試験ではない

観測:

- frame578: `C000=0` を注入
- frame579: state0 / previous state2
- frame581: state4 / previous state0 / `1FCA=1`
- 注入後240 frames: SQUARESOFT logo
- 600 frames: 背景画面
- 1000 frames: 「まだ人間が、この世に生まれて間もないころ」のopening scene

したがって、前工程で確認した `C000=0 → state0 → state4` の後続は、限定試験では少なくとも**起動logoとopeningを再生する経路**へ進む。

## 「起動時と同じstate4」の明確化

state4入口:

- `5000:0000`
- ROM `0x350000`

`0x3500B7` 以降は `1FCA` を判定する。

- `1FCA=0` → internal path 5
- `1FCA=1` → internal path 4

internal table:

- `0x35025C`: path4 = processing IDs 8 / 9 / 10
- `0x350262`: path5 = processing IDs 11 / 12 / 13

したがって、**game state番号が同じ4でも、通常起動時と敗北後では内部経路が異なる**。

前工程の「起動時にも使われるstate4へ戻る」という記述はstate番号について正しいが、表示経路まで同一という意味ではない。

## 表示について確定できる範囲

今回動的に確認したのは:

- SQUARESOFT logo
- 背景画面
- opening scene開始

まで。

以下は確認していない:

- title screenまでの全再生
- title screenへの直接復帰
- 専用game-over screen
- 実際のSheraha戦敗北から同じ表示へ到達する通し動作

したがって、「敗北後はタイトルへ直接戻る」「game-over専用画面を確認済み」とは記述しない。

## 結果01 / 02を分けるstate word

前工程の通常結果生成条件を維持する。

- `294C`: party各recordのstate wordについて `E800` maskに該当しない人数を数える
- `29A5`: `E000` に該当しない者のうち `0800` が立つ人数を返す
- 継続可能人数が0のとき、後者が0なら結果01、正なら結果02

ただし:

- `E000` は複数bitのmaskであり、単独の状態名ではない
- `E000` の各bit内訳
- `0800` の正式な状態名

は、この成果物では未確定。

他用途のregister値 `0800` を見つけただけでstate名を割り当てない。

## この成果物で未確認

- state word `E000 / 0800` の正式な意味
- 結果01 / 02を分ける意味上の状態
- 実際のSheraha戦敗北からopeningまでの通し確認
- titleまでの全表示経路
- 結果02の正式名称

したがって第1工程の敗北処理全体はまだ完全確定ではない。

## checkpoint ZIP

ChatExportには `WSC_loss_display_checkpoint.zip` を作成・Libraryへ保存した記録がある。

元Work記録上、このZIPにはreport、表示確認用Lua、TSV、evidence JSON、PNG群が含まれていた。

今回のChatからZIP本体を取得できなかったため、ZIP内部はレビュー済み資料として扱わない。
