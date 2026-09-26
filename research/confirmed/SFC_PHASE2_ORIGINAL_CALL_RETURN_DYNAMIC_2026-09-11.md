# SFC 第2工程：原版サブルーチン呼出し・復帰の動的確認 — 2026-09-11

初回検証日: 2026-09-11  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`SFC第2工程_原版サブルーチン呼出し復帰の動的確認_2026-09-11.md`

元報告 SHA-256:

`5a4779c19d593de4d89f6b5be90d959782bf1d9926152bbe639a94f2423dd314`

対応checkpoint ZIP:

- file: `SFC_call_return_checkpoint_2026-09-11.zip`
- size: `1,095,367 bytes`
- SHA-256: `da1e00bd29dbf0132d266ac9a9d3a0c5e2c05bfb7ade670e12160fe73136b52d`
- entries: `34`
- expanded total: `2,725,113 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 33 listed files, 33/33 match

これは第2工程の限定動的確認であり、完成版ROM・overlay event実装ではない。

## 結論

原版opcode1Bの一つの入れ子経路について、通常実行時DP=`1200`で呼出し深さ別の8byte execution contextを使用し、親cursorを保持したまま子・孫へ進み、終了後に親dispatchへ復帰することを動的に確認した。

v6で観測したdepth遷移:

`1 -> 2 -> 3 -> 2 -> 1`

最終的に `00:A0A5` で親dispatch再開を観測した。

この結果は、前段の静的解析で有力候補としていた「追加側の識別をcall depth対応contextへ結びつける」設計方向を支持する。

ただし、識別field/RAM配置、最大depth、異常復帰、interrupt、追加segment、追加ID encodingは依然未確定。

## 実行環境の訂正

旧headless runnerはSFC Port1 controllerを設定していなかった。

Mesen側のcontroller type初期値はNoneであり、Lua `setInput` は対応controllerがなければゲーム入力として機能しない。

修正版runnerは:

- `SnesConfig.Port1.Type = ControllerType::SnesController`
- `SetSnesConfig(snesConfig)`

を `LoadRom` 前に実行する。

修正版runner:

- source SHA-256: `1e18dc38d006bcc0c7d02c6ccc461c980e83d5d5f71ae970bf5b32ebb95c2b00`
- binary SHA-256: `b0b03326d4d0ec203cddb4dc285e184e1c2d64fb0433e734ce739cd9067be64e`

MesenCore本体と基準SFC ROMは変更していない。

この訂正により、旧v2/v3/v4で「A/Startを送ったがゲームが進まなかった」現象を入力経路の成功証拠には使わない。

一方、入力に依存しない既存resolver 3072-case比較を無効化するものではない。またWSC側の別成功試験を自動的に否定する根拠にもならない。

## v3-v6の区別

| version | 扱い |
|---|---|
| v3 | resume recovery stateをloadし600 frame進行。call未到達。load成功と継続state生成には使用 |
| v4 | 旧runner継続。90秒timeout code124。成功証拠にしない |
| v5 | controller設定済みrunner。depth `0 -> 1 -> 0` を観測。A168で親depthへ戻ったところまで |
| v6 | v5 call-entry stateから継続。depth `1 -> 2 -> 3 -> 2 -> 1`、親dispatch A0A5再開まで観測。今回の主証拠 |

v6 load直後はcallback中に作成したstateから再開しているため、load直後の同じB385再観測を要求せず、その後に完全に観測された入れ子call-returnを根拠とする。

## v6主要観測

全主要観測点でDP=`1200`。

### 親 -> 子

親call:

- ROM `00:F441` / file `0x007441`
- bytes `1B 00 12`

観測:

- B385: depth=1
- B399: depth=2、親cursor `00:F444`
- 9FF7: X=`0012`
- A01A: Y=`0010` = depth2 × 8
- A0A5: child slot cursor `00:F503`, end `F51B`

親slotのcursor/endは `F444/F4A4` として保持される。

### 子 -> 孫

child call:

- ROM `00:F503` / file `0x007503`
- bytes `1B 00 0F`

観測:

- B385: depth=2
- B399: depth=3、child waiting cursor `F506`
- 9FF7: X=`000F`
- A01A: Y=`0018` = depth3 × 8
- grandchild cursor `00:F43A`, end `F441`

### 孫 -> 子復帰

- A154: depth=3、grandchild cursor=end=`F441`
- A168: depth=2、X=`0010`
- A0A5: child cursor `F506` のslotへ復帰

### 子 -> 親復帰

- A154: depth=2、child cursor=end=`F51B`
- A168: depth=1、X=`0008`
- A0A5: depth=1、parent cursor `F444`、end `F4A4`
- `PARENT_DISPATCH_RESUMED` を記録して停止

したがって、観測した経路では:

- 9B depth
- 8byte slot
- A01AのY
- 復帰時A168/A0A5のX
- 親子cursor

が静的解析と対応した。

## alternate tableに限定

今回の主観測では `$1684 bit0 = 1`。

resolverは原版alternate table pathを使用し、bank00 eventへ解決している。

静的対応:

- child index `0012`
- grandchild index `000F`

今回確認したのはこの原版alternate-table nested route。

**`$1684 bit0 = 0` の通常会話table pathで同じcontext管理が成立することは、この成果物では未確認。**

したがって今回の結果を「全SFC event pathの動的確認」と一般化しない。

## resume recovery stateの更新

前checkpointで未検証だった:

`analysis/work/resume_recovery/sfc_stop_candidate.mss`

SHA-256:

`2b1b706179ba82cf265b04415eb1f7affa7156dc5c21b2acbffb7e4d8099c3e7`

はv3で実際にload成功した。

v3のload直後記録:

- frame=1602
- PC=`00:8488`
- DP=`1200`
- depth=0

その後v3 -> v5 -> v6のstate系列を経て今回のcall-return観測へ到達した。

よって「ファイルがload可能か」は確認済みへ更新する。

ただし、RecentGames作成時点の内部CPU状態と元v2停止瞬間が完全に同一であることまで独立検証したものではない。

## 設計上の意味

今回確認できた範囲では、親子eventがdepth別slotを持ち、子終了後に親slotを再選択する。

したがって追加event provenanceを:

- 単一global boolだけで管理する

より、

- call-depth / execution-slot単位のcontextへ対応させる

設計の方が原版呼出しモデルと整合する可能性が高い。

ただしこれは依然**設計候補**であり、具体的実装を確定したものではない。

## 未確認

- `1684 bit0=0` 通常会話table path
- 任意call depth / depth上限
- overflow / underflow
- abort / abnormal unwind
- interrupt lifetime
- added -> original -> added の実装試験
- additional segmentのbank crossing
- 本番RAM割当
- WSC追加event統合
- final ROM / BPS

## 次の限定単位

保存済み地点とcontroller設定済みrunnerを引き継ぎ、**通常会話table側（1684 bit0=0）で同じcall depth / slot / parent return関係を動的確認する**。

完了済みの静的解析や旧opening待機を再実行しない。

この確認が終わるまでは、本番overlay/event実装へ進まない。


## 後続の通常会話resolver進行確認

後続の `research/confirmed/SFC_PHASE2_NORMAL_DIALOGUE_RESOLVER_PROGRESS_2026-09-11.md` で、前節の未確認だった `$1684 bit0=0` 通常会話resolverへ実際に到達した。

確認済み:

- ID `0100`
- ID `0278`
- ID `0174`
- いずれも `00:A01A`、mode1684=00、DP=1200、Y=0000、depth=0で観測
- 原版pointer tableと後続execution contextのaddressが整合

ただし、通常table側でopcode1Bの子callはまだ観測していない。

したがって本書のalternate-table nested call-return結果を、通常tableの親子context管理へ一般化する段階にはまだ達していない。

次は無作為な入力継続ではなく、通常tableで実行可能なopcode1Bを命令境界として持つ原版eventを1件静的に特定し、そのeventを狙って観測する。
