# シェラハ：顔領域だけを初期WSC移植版へ戻す — 2026-10-07 JST

## 今回の範囲

本人はB案のROMを確認後、「やはり顔に違和感がある。顔は最初に出してくれたWSCをそのまま移植したバージョンに戻してほしい」と指示した。Bの胴体・全体の縦補正を保ち、顔の12×13画素だけを初期版の配列・寸法へ戻す。頭全体、兜や髪全体を初期寸法へ戻すものではない。

新候補SHA256は `6a8caedbcdf551e7cdb6c0e76574f32384b8f5f18517637ffc49d5e94267970c`、2MiB。基点Bは `3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b`、初期WSC移植版の比較対象は `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b`。

## 正確な復元矩形と接続

座標は右端・下端を含まない。原画とBの座標は87px幅の不透明外形を切り出した領域、canvasは96×144の転送枠。

- 原画顔領域 `(35,20)-(47,33)` の12×13色番号を、B領域 `(35,24)-(47,37)` へ1:1コピー。
- 転送canvas上では `(35,37)-(47,50)`。最初の試遊ROMを独立にdecodeした同じ12×13矩形と全156色番号一致。
- 接続用の最小窓はB座標 `(35,22)-(47,40)`、12×18。原画row `19,19,20..32,33,33,33` を使用する。
- 顔の中にあった重複3行を、隣接する暗い髪row19と首のrow33へ移す。顔そのものは原画13行を各1回だけ使う。新たに描いた画素や色はない。
- 変更は86色番号、実変化bbox `(35,23)-(47,39)`。12×18の窓外は全てBと同一。顔領域以外のbody・輪郭・配色・canvas寸法・配置は維持。
- 元WSCの9657画素は列ごとの逆写像で全数復元できる。顔領域の画素を削って似せたものでも、生成し直したものでもない。

初期版/B/顔復元後を同じ4:3・同じ表示倍率で比較し、顔拡大も確認した。旧版の顔全体・頭全体が位置まで同一とは主張せず、復元する矩形と周辺接続を上記の通り限定する。

## SourceとROM差分

- `sheraha_wsc_facefix_sprite.py` が、既存Bの原版WSCデコード/胴体を用い、上記の区間だけを決定的に置換する。通常buildは原版SFC/WSC・採用SPC・sourceのみ。PNG、前候補ROM、画像生成、外部画像libraryへの依存はない。
- BからROM全体で58byte変更。内訳は画像56byteとchecksum/complementの変化2byte。全ての実行code、display loader、palette、event、stat/AI、音楽は全byte不変。
- 画像以外102owner blockを全数比較し一致。拡張予約37508byte、103範囲、画像6912byte/216tiles、palette112B00、canvas96×144は不変。
- 画像SHA256 `3efee760de2751ea4f7b6d4f9a1928e59c6d7b8b2e0b72ace1bfb2171ebe71f1`。
- 独立3build（通常/最適化を含む）が同じROMを生成。6個の顔専用testは通常/-OでPASS。独立decode、初期ROMの顔一致、全窓外のB一致、全原画画素の逆写像、異常入力guardを検査した。
- 既存source emission検査、138opcode caseも正常終了。旧Bや生成画像のcheckerは各歴史的candidate用であり、今回のFaceFix判定は専用checkerで行う。

## 検証範囲と限界

同じSaveFix v2 SRAMから正常起動→シェリル会話→新規戦闘、および新しいFaceFix-ROM自身で作った会話前MSSの同ROM再読込を確認する。旧ROM用MSSのcross-ROM復元で代用しない。

今回新たに確認するのは顔画素と初期戦闘描画・state保持。Bのloader/DMA/確保領域は実行byteまで不変で、その既存DMA証拠を構造上の基準とする。全戦闘、勝利/報酬、Magic全経路、全編回帰をFaceFixで再実行したとはしない。既存Unit10の留保や全体正式採用判断は変更しない。

## 実行結果

cold通常LOAD→会話→戦闘と、新FaceFix-ROMの会話前MSSからの同ROM再読込→戦闘の2走行は診断0。全216tile/6912byteの転送と、全8588不透明画素の実画面一致を確認した。Bの画面との相違は復元対象86画素だけで、それ以外の画面全画素は同じ。元の12×13顔配列は実画面でも原寸・原配色で一致する。

canvas原点(56,39)、全体の不透明bbox `(56,52)-(143,182)` はBと同じ。face12×13矩形は画面 `(91,76)-(103,89)`。元の初期版の同じ顔矩形は `(91,75)-(103,88)` で、今回の配置は画面上1px下だが画素の拡縮・改変はない。画面外への欠けなし、味方列まで9pxの空き。party/UI、pub、save、音楽state、bossのgeometryも保持した。

新paired MSSはSHA256 `fe0bbf8bfe04cb1a9d9a8ca861e7651781b0d93f653f7df75f88470e43fedc6b`。通常SRAMは従来v2と同じ `035ad6b5b61991499def8c7e66a3a60d4268cf20e631cc0bbaa44888b2db8292`。復元直後の全WRAM一致、SRAM全byte不変、cold/復元の戦闘画面一致を確認した。

私的trial ZIP `RS1_Complete_Sheraha_WSC_B_FaceFix_2026-10-07.zip` は822143byte、SHA256 `9ff1e564a516f2b827f932898579d72838e565b0e5e298668f4be6c40180e9a5`。ROM/新MSS/同一SRAM/README/checksumsを含み、展開readbackで全member一致。旧archiveは保持し、binaryをrepoへ追加しない。

[元顔・窓外一致・build・runtime証拠](../evidence/SHERAHA_ORIGINAL_FACE_2026-10-07.json)。[再現手順](../../tools/unit10_production/README.md)。
