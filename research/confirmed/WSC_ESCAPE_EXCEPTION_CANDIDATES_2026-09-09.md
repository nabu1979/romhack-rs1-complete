# WSC 逃走例外候補の切り分け — 2026-09-09

初回解析日: 2026-09-09  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`WSC第1工程_逃走例外候補の切分け_2026-09-09.md`

SHA-256:

`f03d137f031081f60eb0bd09769ecf6e9d9732e1365f3aa59394cadf98db2239`

サイズ:

`4,647 bytes`

解析対象は既存の基準WSC ROM:

`82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

この成果物は、前工程で残したF7の結果02到達例外候補である

- ID55「マジカルシェルター」
- state `0x0008`

を、通常playで結果02へつながる経路と判断できるか切り分けたもの。

## ID55「マジカルシェルター」

ID55:

- data record: `0x1D4C8C`
- 12-byte record先頭: `0x40`
- effect index: record+09 = `05`

通常battle command選択資格の処理 `0x3938D1–0x39395C` は、actor+45以降の所持slotを参照し、item data先頭bit7（`0x80`）を使って選択可能性を判定する。

ID55の先頭byteは `0x40` で `0x80` が立っていない。

さらに:

- `0x392ECC–0x392EDC`
- `0x393364–0x39336B`

の選択側では判定AL=0の場合、次slotまたは選択loopへ戻る。

したがって、**ID55は通常のbattle command選択経路では選択対象にならない**。

これは静的なcall/data関係による確認。

今回確認していないもの:

- 実battle画面での動的選択試験
- 異常command注入
- 別のaction selection経路
- bug技等による実行可能性

したがって「どのような方法でも使用不能」とは一般化しない。

## state 0x0008 の例外分岐

前工程で確認したF7逃走抑止では、通常stateではaction typeが03へ変更され、ID7D「にげる」のeffect index5取得へ進まない。

一方、対象state wordに `0x0008` がある場合:

- `0x39124D–0x39127A` ではAL=00を保つ
- AH=7Dのまま `0x3929F4` からeffect index5を取得
- 保存command領域は `7F/00` へ更新されるが、実行時register AHは7Dのままなので、保存領域の更新とeffect取得は区別する必要がある

effect05側 `0x39C57D–0x39C594` では:

- state0008なし → `0x0800` をOR
- state0008あり → `0x39C659` を呼ぶ

と分岐する。

後者は `0x39C659 → 0x39D2B4` へ進み、対象data+0Aの値に応じて `0x392891` または `0x3928BD` を呼ぶ。

味方側の `0x392891 → 0x392C19` では、保存indexがFFでなければ:

- indexをFFへ変更
- 6C bytes
- 12 bytes

の保存dataをcopyして戻す。

したがって、**state0008時のeffect05は、通常の0x0800付与とは別の保存data復帰処理へ分岐する**。

## state0008の意味

`0x39B3B2–0x39B485` には、読込値へ `0x0008` をORし、能力data読込等を経てactor+0Cへ書く生成例がある。

ただし、この成果物で正式なstate名は確定していない。

保存data復帰処理の構造から、変身等からの復帰に相当する可能性は強いが、これは**推定**であり確認済み仕様として採用しない。

また、保存data復帰はstate全体へ影響し得るため、「state0008経路は絶対に0x0800を生まない」とまでは証明していない。

## F7の結果02・報酬との関係

前工程の確認結果:

- 結果02がC000=2のままfieldへ戻ればpost-event0404へ進み得る
- F7では通常の味方「にげる」からeffect index5へ進む直接経路は抑止される

今回さらに:

- ID55は通常battle操作では選択できない
- state0008側のeffect05は通常の0x0800付与ではなく保存data復帰処理へ進む

ことを確認した。

したがって、この2候補を根拠に

> Sheraha戦から逃走してDiamondを取得できる

とは判断できない。

一方で、敵側・特殊状態・異常入力・その他の生成元まで含む結果02の全到達不能を証明したわけでもない。

**結果02→報酬の条件付き静的接続は維持し、F7での通常play到達性は未確認として残す。**

## 従来理解への補足

- ID55とID7Dが同じeffect index5を持つだけでは、ID55をbattle中の逃走手段とは扱えない。
- state0008が逃走抑止の例外であることと、battle離脱成功は同義ではない。
- 保存command領域のID更新と、実行時registerのeffect取得元を混同しない。

## 確認水準

今回の内容はROMの静的なcode/data接続確認。

実battleで:

- ID55選択可否
- state0008例外
- Sheraha戦result02
- Diamond報酬

を通した動的試験は実施していない。

証拠抽出script `escape_exception_evidence.py` は元Work記録上、WSC ROM SHA-256を確認して対象命令列とitem dataをJSONへ抽出するものだったが、今回script/JSON本体は取得していないため、その実体は別途レビュー済みとはしない。

## checkpoint ZIP

ChatExportには `WSC_escape_exception_checkpoint.zip` を作成した記録がある。

今回のChatからZIP本体を取得できなかったため、ZIP内部はレビュー済み資料として扱わない。
