# SFC 第2工程：イベント呼出しと識別情報の保持 — 2026-09-11

初回解析日: 2026-09-11  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`SFC第2工程_イベント呼出しと識別情報の保持_2026-09-11.md`

SHA-256:

`01cce91c58f7524b19d0738b63eb1ac1910d212dc532398e11e4262aad33c116`

サイズ:

`5,665 bytes`

この成果物は、第2工程の前単位で第一候補とした

> 追加側由来と識別できた要求だけ追加resolverへ送る

という契約について、原版event engineの呼出し・復帰構造を静的に追い、識別情報をどの単位へ結びつけるのが自然かを絞ったもの。

ROM変更、新PoC、CPU動的試験、G&S追加解析は行っていない。

## 今回確定した重要制約

### 04xx直接ジャンプは追加会話IDとして流用できない

原版SFCのevent bytecodeでは、file `0x0020A5` 以降で次byteを読み、値に応じて処理を分ける。

`00:A172` の判定:

`C9 04 90 1A`

により:

- 先頭値 `00–03`: 会話/event jump側
- 先頭値 `04` 以上: 別のnative処理側

へ分岐する。

`04` 以上では2byte値を `15F1/15F0` へ設定し、register保存後に `JSL 01:8005` を呼ぶ。

`00–03` 側は2byte値をDP `1F/20` へ組み、左シフトしたindexで `00:A01A` resolverを呼ぶ。

したがって、WSCの `0400 / 0404 / 0405` をSFC event bytecodeへそのまま書いても、追加会話resolverへは入らない。

**原版の04xx native呼出し領域を、追加event namespaceとして一括で奪う方式は採用しない。**

これはevent bytecode上の直接jump解釈についての確認であり、subroutine命令の引数や外部からresolverへ渡される値が同じ判定を通ると一般化しない。

## subroutine呼出しと実行深さ

原版opcode table:

- `00:A1AB` のopcode `1B` entry
- file `0x0021C1`
- LE16 `B385`

から、opcode1B処理は `00:B385`（file `0x003385`）。

静的に追った処理:

1. `A16B` で2byte argumentを読む
2. `A3D3` で親cursorを進める
3. 値をDP `1C/1D` へ組む
4. `INC $9B`
5. `00:9FF7` を呼ぶ
6. `9FF7` はDP+`$9B`を3回左シフトしてYを作る
7. resolverが `129C+Y` 以降のslotへ解決pointer等を設定する

したがって、**呼出し深さに相当する9Bと、8byte間隔の実行状態slotが接続している**。

## 復帰側

終了処理 `A154` 以降では:

- depth相当値を減算
- `9B` へ戻す
- 8倍した値をXにする
- `A3E4` の終端比較
- event実行loopへ復帰

という流れを持つ。

静的構造上、子eventが親cursorそのものを上書きして使い続けるのではなく、**depthごとの別slotを選び、終了時に親slotへ戻る**構造と読める。

## 識別単位への示唆

前単位で「単一global flagではなく追加側contextを識別する」方向を第一候補とした。

今回の構造からは、追加側識別も:

- current event call depth
- そのdepthに対応するexecution slot

へ結びつける方式が有力。

これなら親が追加event、子が原版event、その後親の追加eventへ復帰するケースで、単一global flagをON/OFFするより自然にcontextを保存・復元できる可能性がある。

ただし、これは**設計候補**。

今回未確認:

- slot数
- 最大call depth
- overflow / underflow
- abort / error時の巻戻し
- 例外的な強制終了
- 実際に追加識別bit/fieldをどこへ置くか
- 既存slot内に安全な空きがあるか
- 別RAM tableを要するか

したがって「9B slotへ識別を置く」とまでは確定しない。

## fetch / cursor更新

`A3C6`:

- DP+`$9E,X` からdata bankを選択
- `($9C,X)` 経由で次byteをfetch

`A3D3`:

- pointer increment
- 境界条件に応じて上位byte bit80を設定
- bankを増加

`A3E4`:

- cursorをend 2byteと比較

このため、resolver側の `129C+Y` 等とfetch側の `9C+X` 等を同一execution slotとして最終的に説明するには、**通常event実行時のDPを動的に確認する必要がある**。

旧resolver単体PoCで使用したDP=0を、そのまま通常event実行のDPとしてASMへ固定しない。

## bank境界の制約

end比較にはbank値が直接含まれていない。

原版にbankを進めるcursor処理があることだけから:

> 任意の追加segmentを複数bankへ跨いで安全に配置できる

とは判断しない。

第2工程の当面の候補として、追加event dataは**1 event / segmentでbankを跨がない配置**を優先し、実行試験で確認する。

これも最終仕様ではない。

## 識別設計への具体的制約

| 場面 | 制約 / 候補 |
|---|---|
| 原版→追加系列の入口 | 明示的な追加入口が必要。原版04xxを一般に奪わない |
| 追加event内jump | SFC原版04xx native領域との衝突を避ける追加側専用解釈が必要 |
| 追加event内subroutine | depthごとのexecution slotを識別単位に利用する候補 |
| 追加→原版common event | childを原版と明示できる必要がある。parentが追加だからchildも追加、とはしない |
| 原版child→追加parentへ復帰 | parent slotに保存された追加contextへ戻る方式が候補 |
| pointer bankだけで識別 | 原版異常参照が追加領域へ入った場合を識別できるとは未確認 |

したがって:

- 「overlay実行中」の単一global flagを1byte追加すれば十分
- 識別用RAMは不要

のどちらも、この段階では確定しない。

## 前単位からの更新

`research/confirmed/SFC_PHASE2_EVENT_ID_DISCRIMINATION_BOUNDARY_2026-09-11.md` では:

- 数値だけで識別しない
- 追加側由来をcontextで識別する
- 追加→原版→追加のnested callを扱える必要がある

ところまでを第一候補としていた。

今回、そのcontext候補として**原版自身のcall depth + 8byte execution slot構造**を具体的に特定した。

一方で、直接jumpの04xxはnative領域なので、WSCのevent IDをそのままSFC bytecode IDとして使用する方式は、resolver hook以前の段階で成立しないことが明確になった。

## 後方基準との関係

2026-09-23の既知正常状態では:

- 高い追加IDを原版会話入口へ直接渡す方式を撤回
- 原版00FFを保持し、対象NPC contextで解決先を変更
- 戦闘message処理とのslot競合を避けるため親eventの実行状態を退避・復元

している。

これは今回の:

- ID数値だけでなくcontextを使う
- execution state / slotを明示して扱う

という方向と整合する。

ただし9/23の後続実装を使って、この9/11時点の具体的なslot識別方式を遡って確定したとは扱わない。

## 今回の停止位置

第2工程は未完了。

今回、静的に確認した主な点:

- SFC event bytecodeの直接jumpで04xx以降はnative処理側
- WSC0400/0404/0405をSFC追加event IDとしてそのまま置けない
- opcode1B subroutineは9Bをdepthとして進める
- resolver / execution stateは8byte間隔slotと接続
- 終了時は親depth / slotへ戻る構造
- 識別をslot単位へ結びつける方式が有力

未確定:

- 通常event実行時DP
- 親子cursorの動的実値
- depth上限
- error/abort時挙動
- 識別情報の具体的格納方法
- multi-bank追加segmentの安全性

次の単位は、**短い原版subroutine呼出しを動的観測し、DP / 9B / X-Y / 親子cursor / 復帰を確認すること**。

全1024 eventの解析は行わない。本番event、完成ROM、BPSはまだ作成していない。


## 回収した直接証拠と未完了試行

2026-09-11 resume checkpointの軽量版から以下を回収した。

- `research/evidence/SFC_PHASE2_stage2_event_context_2026-09-11.json` — 静的ROM range / opcode1B / depth field / strideの証拠snapshot。source SHA-256 `ea45380d1823f6f7de3134ea39f3dec35813c2b3439bfcf2349d441c7c338789`
- `research/evidence/SFC_PHASE2_sfc_call_context_v2_2026-09-11.lua` — 次の動的確認を試した当時のLua。source SHA-256 `4b13e6646f4f7d34590f6d8213fc536ca70405a6d8f90ace6ed9d9ce16d04f22`
- `research/evidence/SFC_PHASE2_sfc_call_context_v2_2026-09-11.tsv` — 上記試行log。source SHA-256 `8649f1878d39877ae3765d0e6c704ad999e7c7e479a2ef52f5822a559da845cc`

TSVはframe1560までTICKを記録した後に `TIMEOUT` で終了し、観測中のdepthは0、slot値も目的の親子call状態を捉えていない。

したがってこのv2試行は**失敗/TIMEOUT証拠**であり、本書末尾の「短い原版subroutine呼出しを動的観測する」という未完了事項を閉じない。再開時は同じ出力を上書きせず、別名の試験で入口到達方法を修正する。


## 後続の限定動的確認による更新

後続の `research/confirmed/SFC_PHASE2_ORIGINAL_CALL_RETURN_DYNAMIC_2026-09-11.md` で、本書の次単位だった原版subroutine呼出し・復帰を動的に確認した。

確認した範囲:

- 通常実行時DP=`1200`
- `$1684 bit0=1` の原版alternate table route
- v6でdepth `1 -> 2 -> 3 -> 2 -> 1`
- A01AのYがdepth×8と対応
- A168後のXが親depth×8と対応
- 親/子cursorとendをslot別に保持
- 最終的に `00:A0A5` で親dispatch再開

これにより、本書で静的に読んだ「depthごとの8byte execution slotへ進み、終了時に親slotを再選択する」構造は、少なくともこのalternate-table nested routeで動的に裏付けられた。

同時に旧SFC headless runnerのPort1 controller設定漏れが判明した。旧v2/v3/v4のopening待機を「Lua inputがゲームへ届いた結果」とは扱わない。入力に依存しないresolver 3072-case比較の有効性には直結しない。

未確認は `$1684 bit0=0` の通常会話table route、異常復帰、depth上限、interrupt、具体的な追加context実装。したがってslot単位provenanceは依然として**有力設計候補**であり、最終実装仕様ではない。


## 通常table側の後続確認

さらに `research/confirmed/SFC_PHASE2_NORMAL_CALL_RETURN_DYNAMIC_2026-09-11.md` で、`1684 bit0=0` 通常tableについても限定fixtureで:

`0046 -> 002E -> 0046`

のdepth `0 -> 1 -> 0`、親slot保持、子slot分離、A154/A168後の親slot復帰、A0A5親dispatch再開を動的に確認した。

これにより、原版call-depth / 8byte execution-slotモデルは:

- alternate table `bit0=1`
- normal table `bit0=0`

の両routeで限定動的に確認された。

ただし通常table側は入口ID0100を0046へ一度差し替えるfixtureであり、0046のnatural reachabilityを示さない。また、provenance markerの実装場所・RAM割当・異常復帰・interrupt・任意depthは未確定。

このため次の設計単位では、追加event識別を扱う候補地点を入口・opcode1B call・event終了/親復帰へ絞り込む。


## dispatch contractへの接続

両table routeのcall/return限定動的確認を受け、後続の `docs/design/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.md` では識別情報の責務を:

1. approved entry
2. resolver dispatch
3. call / jump transition
4. return reconciliation

へ整理した。

ここでdepth/slotはprovenanceを結びつける**文脈候補**であり、depth番号そのものを安全なRAM添字として確定したわけではない。

native処理・menu・中断等が同じdepth/context領域を再利用する可能性が残るため、stale overlay markerを防ぐlifecycle確認が次の残件。
