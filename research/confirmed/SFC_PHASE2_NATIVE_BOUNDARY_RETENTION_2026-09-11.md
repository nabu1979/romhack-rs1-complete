# SFC 第2工程：event→native→event復帰の限定動的確認 — 2026-09-11

初回検証日: 2026-09-11  
再レビュー日: 2026-09-27

## 位置付け

元成果物:

`SFCイベントから別処理への移行・復帰：一経路の確認`

元報告 SHA-256:

`68b64d0d6b246c7c2f322e2caed591b4ff28ced383f9d7ebc65a874f2dfbdf91`

対応checkpoint ZIP:

- file: `SFC_native_boundary_checkpoint.zip`
- size: `839,566 bytes`
- SHA-256: `d6a3c7c4123a611b65ff85d094127a8fcc547fe82a3fbd48dcc637c8e3822ffc`
- entries: `24`
- expanded total: `1,152,865 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 23/23 listed files match

ROM変更、CPU/RAM値注入、BPS生成は行っていない。

開始は保存済みSFC stateからで、今回のrunではAボタン入力のみ。

## 対象経路

原版event0100内のnative command `08 00`。

原版control flow:

- `00:A172` 以降: high byte >= 04 ならnative側
- `00:A17F..A183`: X/Y/DP/DBR/Pをstackへ退避
- `00:A184`: `JSL 01:8005`
- `01:8005`: `BRL 01:BEAC`
- native側でDPを1800へ変更
- command0800はdispatch後 `01:BAD6` 系へ進む
- native側から `PLD / PLB / RTL`
- `00:A188..A18C`: P/DBR/DP/Y/Xを復元
- `00:A18D`: `JMP 00:A0D2`
- `00:A0D2`: event側のcurrent-position更新処理へ継続

## 動的確認

主要観測:

| point | frame | DP | X | Y | A | SP | DBR |
|---|---:|---:|---:|---:|---:|---:|---:|
| A17F native begin | 4390 | 1200 | 0000 | 0000 | 8000 | 1F1B | 00 |
| A184 JSL entry | 4390 | 1200 | 0000 | 0000 | 8000 | 1F13 | 00 |
| native internal BEB7 | 4390 | 1800 | - | - | - | - | 01 |
| A188 matched return | 4473 | 1200 | 0000 | 0009 | 8802 | 1F13 | 00 |
| A18D restored | 4473 | 1200 | 0000 | 0000 | 8802 | 1F1B | 00 |
| A0D2 continuation | 4473 | 1200 | 0000 | 0000 | 8802 | 1F1B | 00 |

native beginからmatched returnまで **83 frames**。

checkerで次を確認:

- begin command = 0008
- mode1684 = 00
- A17F/A184/A188/A18D/A0D2の対応
- A184 entry SPとA188 return SPが一致
- outer save/restore区間のstack差は今回条件で8 bytes
- D/X/Y/P/SP/DB/mode/contextはbeginとrestoredで一致
- Aは一致しない
- source ROM SHA-256一致
- 対象ROM byte列一致

## event context保持

`129B..12BB` の33 bytesをbegin / restoredで比較し、完全一致。

この中には今回観測した:

- depth 0
- current `1A:E05A`
- end `1A:E162`
- depth別slot相当領域

が含まれる。

したがって、このnative移行では**event execution contextを破棄せず、同一eventへ戻る**。

ただし33 bytesが全context容量であるとは証明しない。

## WRAM比較

`1200..13FF` の512 bytesをentry/returnで比較。

差分は1 byte:

- `12F5: DA -> 87`

この意味は未確定。

重要なのは、native往復後にevent contextが戻っている一方、**周辺WRAM全体がbit-exactに元へ戻るわけではない**こと。

したがってoverlay側で広いRAM範囲をsnapshot→restoreする設計は採用根拠がない。

## A registerの扱い

Aは:

- begin: `8000`
- return/restored/continuation: `8802`

へ変化したまま。

外側の原版save/restore対象はX/Y/DP/DBR/Pで、Aは元値へ戻していない。

したがって追加実装がnative境界を跨ぐために:

> CPU register stateを全部begin値へ戻す

という処理を入れると、原版native処理が意図して残したAの値を破壊し得る。

**provenance保存とCPU状態巻戻しは分離する必要がある。**

## provenance設計への帰結

今回の1経路では:

1. DPが1200から1800へ変わることはevent終了を意味しない。
2. native/modal実行中も呼出元event contextは生きている。
3. 追加event provenanceはこの境界で破棄してはいけない。
4. 必要ならnative中は参照を一時停止しても、対応returnで同じevent provenanceへ戻せる必要がある。
5. candidate lifecycle boundaryは `A184` entry と `A188..A18D` return付近へ絞れる。
6. ただしhook位置・命令長・ABI・interrupt safetyは未確定。

この結果は `docs/design/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.md` の:

- event contextはnative処理だけでは消えない
- stale global tokenではなくcontext ownershipを追う

という方向を支持する。

## 限界

確認したのは**native command0800の1経路だけ**。

未確認:

- 他native command
- menu全般
- battle
- interruption
- IRQ/NMIとprovenance transport
- abort
- load/reset
- root event終了
- 次root event開始
- overlay stateを実際に保持した動的試験

A0D2到達で停止しており、その先のevent終了/field復帰は今回範囲外。

## 次の限定単位

この停止地点から、**root event終了と次のroot event開始を1回だけ追う**。

確認目的:

- どこで旧event contextが終了したと判断できるか
- 129B周辺がどこで初期化/再利用されるか
- provenanceを破棄すべき地点
- 次rootで新しいprovenance generation/contextを作るべき地点

画像・曲・敵・本番overlay実装へはまだ進まない。
