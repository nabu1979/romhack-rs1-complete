# WSC 結果02と報酬条件 — 2026-09-09

初回解析日: 2026-09-09  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`WSC第1工程_結果02と報酬条件_2026-09-09.md`

SHA-256:

`92880cb317040968c052060a7be42787554f717b25cb2e8b4bb06b68736f16fc`

サイズ:

`2,499 bytes`

解析対象は既存の基準WSC ROM:

`82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

この成果物は、state wordへ `0x0800` を書く効果処理とdispatcher tableを確認し、battle結果 `02` がfield側post-event dispatchで結果 `00` と異なる扱いを受けていないことを静的に確認したもの。

## 0x0800の書込元

ROM `0x39C545` の効果処理に、対象record+0Cのstate wordへ `0x0800` を書く経路がある。

- `0x39C56A–0x39C56D`: state wordを `0x0800` へ設定
- `0x39C58C–0x39C58F`: 既存state wordへ `0x0800` をOR
- 後者では関連record+06へ `0x04` も設定

効果dispatcher `0x39E5B0–0x39E5CE` は `CS:E611` のLE16 tableを参照する。

- table base: `0x39E611`
- index 5 entry: `0x39E61B`
- target: `0x39C545`

したがって、効果index5からstate word `0x0800` の実書込処理まで接続できる。

ただし、この成果物時点では:

- 効果index5のgame内名称
- 対応command / item
- `0x0800` の正式state名

は未確定。

別用途の数値 `0800` と同一視しない。

## 結果02のfield側合流

前工程で確認した結果 `02` は、field側 `0x3E1B6F–0x3E1B78` でstate31=2を設定した後、共通post-processingへ合流する。

この分岐は `C000` を変更しない。

post-event dispatch `0x3E1BAF` 以降の条件は:

- `F0C0 != FFFF`
- `C000 = 2`

であり、**state31=1、すなわち結果00であることを要求していない**。

F7のpost-eventは既確認どおり `0404`。

event `0404` の命令列にもstate31=1を要求する条件はない。

したがって、**結果02がF7で実際に発生し、かつC000=2を保ったままfield側へ戻るなら、0404のE4処理へ進み得る**。

これはcode/data上の条件付き結論。

## 実装仕様への制約

設計・実装時に、

> 結果00のときだけ0404を呼び、E4を付与する

と勝手に狭めてはならない。

WSC ROM側のpost-event dispatch条件には、結果00だけを限定する検査がないため。

一方で、

> 結果02でもSheraha戦から実際に報酬を取得できる

というgameplay仕様も、この成果物だけでは確定しない。

必要なのは結果02のF7での到達可能性と、その生成経路の確認。

## この成果物で未確認

- 効果index5の呼出データは後続レビューで確認済み。ID55「マジカルシェルター」とID7D「にげる」がindex5を参照する。詳細は `research/confirmed/WSC_ESCAPE_EFFECT_F7_CONSTRAINT_2026-09-09.md` を参照する。
- `0x0800` は少なくともROM上の「にげる」が使用する離脱系stateと接続するが、正式な内部state名は未確定
- 結果02の正式名称
- Sheraha固定戦闘F7で結果02に到達可能か。通常「にげる」はF7設定で抑止され、後続レビューではID55が通常battle操作で選べず、state0008側も通常の0x0800付与とは別の保存data復帰処理へ進むことを確認した。ただし他の特殊経路まで含む全到達不能は未証明
- 結果02→0404の実動作
- 「逃走でDiamond取得」等のgameplay上の解釈

## checkpoint ZIP

ChatExportには `WSC_result02_checkpoint.zip` を作成・Libraryへ保存した記録がある。

元Work記録上は本reportと `analysis_wsc/work/result02_dependency.json` を含む。

今回のChatからZIP本体を取得できなかったため、ZIP内部はレビュー済み資料として扱わない。
