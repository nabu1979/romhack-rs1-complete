# SFC 第2工程：通常会話resolver到達と残件 — 2026-09-11

初回検証日: 2026-09-11  
再レビュー日: 2026-09-27

## 位置付け

元成果物:

`SFC第2工程_通常会話resolver到達と残件_2026-09-11.md`

元報告 SHA-256:

`f59a0f5b433a6e2ba5328e535062f67d78eb4fb77d1697a2356454f3426cb8cb`

対応checkpoint ZIP:

- file: `SFC_normal_dialogue_progress_2026-09-11.zip`
- size: `1,713,400 bytes`
- SHA-256: `44bf29619f60032faad98f32c96598ac4861ba179a252fa522188d88baca3627`
- entries: `93`
- expanded total: `9,120,645 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 92 listed files, 92/92 match

これは前単位で未確認だった `$1684 bit0=0` の通常会話resolver側へ到達するための進行確認。

**通常会話側のopcode1B子呼出し→親復帰は、この成果物ではまだ確認していない。**

## 今回確定した通常resolver到達

controller設定済みrunnerで主人公作成と開始eventを進め、`$1684 bit0=0` の通常resolverへ到達した。

観測:

| ID | 動的根拠 |
|---|---|
| `0100` | v11 frame4390、PC `00:A01A`、mode1684=00、DP=1200、X=0100、Y=0000、depth=0 |
| `0278` | v11 frame4476、PC `00:A01A`、mode1684=00、DP=1200、X=0278、Y=0000、depth=0 |
| `0174` | v12 frame5465、PC `00:A01A`、mode1684=00、DP=1200、X=0174、Y=0000、depth=0 |

この3件は、通常resolver入口へ実際に到達した動的証拠として採用する。

## 原版pointer tableとの対応

元報告で確認された原版table位置:

| ID | file table position | current / next raw |
|---|---|---|
| `0100` | `0x0E2820` | `4F 60 62 61` |
| `0278` | `0x0E2B10` | `7D B4 16 B5` |
| `0174` | `0x0E2908` | `58 7A 5F 7A` |

resolverによるbank決定・address化と組み合わせると:

- `0174` は `1A:FA58..FA5F`
- `0278` は `1B:B47D..B516`

など、観測後のexecution contextと整合する。

今回各resolver呼出し直後を全instruction単位で記録したわけではないため、動的入口register + 後続context + 原版tableの組合せを根拠とする。

## DPの扱い

通常resolver観測時のDPは `1200`。

ただしv11では:

- frame4441 PC `01:A5B9`
- frame4921 PC `01:A243`

でDP=`1800`も観測した。

したがって:

> SFC実行中のDPは常時1200

とはしない。

本番hook / ASMでDPを固定仮定する場合は、その処理地点での実行条件を個別に確認する必要がある。

## 通常eventの終了側

v13/v14の城内状態では、depth=0でslot0:

- current `1A:FA5F`
- end `1A:FA5F`

となるevent終了付近を観測した。

これは通常会話系eventの終了状態の一例だが、子call-return証拠ではない。

## 道具画面は別table

v15でY入力後に道具画面へ入ったことを画面で確認。

そのとき:

- mode1684=01
- DP=1200
- depth=1
- bank00 context

となった。

したがってv15状態は通常会話table検証の再開点には向かない。

再開は **v14/last.mss** を優先する。

## 未完了

今回まだ観測していない:

- `bit0=0` 通常会話event内のopcode1B
- B385での通常table child call開始
- 9FF7→A01Aでのchild resolver
- child終端
- A154→A168
- A0A5での親dispatch復帰

したがって、前回alternate-tableで確認した:

`depth / 8byte slot / parent cursor retention / parent return`

を通常会話tableにも一般化しない。

第2工程完了とも扱わない。

## literal 1B scanの制限

元報告では原版会話領域 `0D0000..0E261F` にliteral `1B` を526件発見。

これは:

- opcode境界
- argument
- text/data

を未分離のbyte scan。

**526個のsubroutine命令とは扱わない。**

全event decoderを作る方向へ範囲を広げない。

## 試行系列

- v7/v8: 名前入力画面
- v9/v10: 名前入力完了、初期設定へ
- v11: 主人公設定から通常開始eventへ、0100/0278を観測
- v12: 0174を観測し城内へ。90秒runner timeout。RecentGames autosaveを回収
- v13: v12 autosaveのload成功、城内継続
- v14: 城内の再開用stateを保存
- v15: Yで道具画面。通常会話検証の再開stateには使わない

## 保存状態

推奨再開state:

`analysis/work/sfc_call_v14/last.mss`

- size: `130,003 bytes`
- SHA-256: `6f65db1c521d86ee328d0cadd932e447243ea90b3c1bbac3169085c3fd9d2e64`

v15 item-menu state:

- size: `124,206 bytes`
- SHA-256: `b65a29a88038c93bb2beb982d3c5e1c967774cd65b0fa4b288e3dc6e2fc24da0`

v12 timeout autosave:

- size: `129,822 bytes`
- SHA-256: `f27b40febb539d11b53a5b7338b8f891425696bd19625d4198621f79d64a2ca6`
- v13でload成功

## 次の限定単位

無方向な入力試行を続けない。

まず、**通常会話tableで実行可能かつopcode1Bを命令境界として持つ原版eventを1件だけ静的に特定する。**

確認対象:

1. event ID
2. resolver後の開始/end address
3. opcode1Bの命令境界
4. child ID
5. 到達条件
6. v14城内stateから狙って到達可能か

その1件を選定してから、通常table `bit0=0` で:

`B385 -> 9FF7 -> A01A -> child end -> A154 -> A168 -> A0A5`

を動的に観測する。

DP、depth、親子cursor/endを記録し、alternate-table結果との共通点・差異を判断する。

追加ID本実装やWSC event本体はまだ作らない。


## 後続の限定fixtureによるcall-return確認

後続の `research/confirmed/SFC_PHASE2_NORMAL_CALL_RETURN_DYNAMIC_2026-09-11.md` で、本書の未完了事項だった通常table側の子call→親復帰を限定fixtureで確認した。

確認route:

`0046 -> 002E -> 0046`

depth:

`0 -> 1 -> 0`

確認事項:

- mode1684=00
- DP=1200
- opcode1B handler B385へ到達
- child002Eを9FF7→A01Aで解決
- 子は別8byte slotを使用
- 子実行中も親0046のcursor/endを保持
- A154/A168でdepth0へ戻る
- A0A5で親cursor `1A:97D0` を再選択してdispatch再開

ただし開始時の通常resolver ID `0100` を `0046` へ一度だけ差し替えたfixtureであり、通常playで0046へ自然到達した証拠ではない。

したがって本書の「通常tableのcall-return機構未確認」は**機構確認としては閉じる**が、natural reachabilityは別問題として残る。
