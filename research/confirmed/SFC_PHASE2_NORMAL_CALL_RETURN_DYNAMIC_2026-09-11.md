# SFC 第2工程：通常会話tableの子呼出し・親復帰 — 2026-09-11

初回検証日: 2026-09-11  
再レビュー日: 2026-09-27

## 位置付け

元成果物:

`SFC第2工程_通常会話の呼出し復帰確認_2026-09-11.md`

元報告 SHA-256:

`41ada8f789737f93e6c9c2c7ec0a92b865ab4179d0cc37167ce7f6265fd7561a`

対応checkpoint ZIP:

- file: `SFC_normal_call_verified_checkpoint_2026-09-11.zip`
- size: `647,635 bytes`
- SHA-256: `7d8ab5ff9b622fa4196222fac2c7852261e6beb35c8ad67151d1e73b039160ae`
- entries: `15`
- expanded total: `869,939 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 14 listed files, 14/14 match

これは通常会話table `1684 bit0=0` の原版call/return機構を、**入口IDを一度だけ差し替える限定fixture**で確認した成果。

通常プレイでevent0046へ自然到達したこと、本番追加eventを実装したこと、第2工程全体を完了したことは意味しない。

## Fixture

開始状態:

`analysis/work/sfc_call_v10/last.mss`

- size: `160,993 bytes`
- SHA-256: `68a1daebca8908bb47138f00a94a1ffb72961fc5d1dbec4cedbebd5fe2112b62`

最初の通常resolver `00:A01A` 到達時に、以下を検査:

- X=`0100`
- DP=`1200`
- Y=`0000`
- `1684 bit0=0`
- DP+1F/20 = `0200`

この1回だけ:

- CPU X: `0100 -> 0046`
- WRAM `121F`: `00 -> 8C`
- WRAM `1220`: `02 -> 00`

へ変更し、原版resolverへevent0046 / index008Cを渡した。

その後:

- child ID
- parent/child pointer
- depth
- return target
- mode1684

は人工的に変更していない。

ROMとMesenCoreも変更していない。

## 動的確認

全主要観測点:

- DP=`1200`
- mode1684=`00`

### 親0046

fixture後に原版resolverから親0046へ入り、opcode1B handler `00:B385`へ到達。

B385時:

- depth=0
- parent current=`1A:97CD`
- parent end=`1A:97D2`

B399時:

- depth=1
- parent current=`1A:97D0`
- parent end=`1A:97D2`

親slot0は:

`D0 97 1A D2 97 00 00 00`

となり、子実行中もこの値を保持した。

### 子002E

9FF7:

- X=`002E`
- depth=1

A01A:

- X=`002E`
- Y=`0008`
- depth=1
- mode1684=00

A070後のchild slot1:

- current=`1A:90B8`
- end=`1A:90E1`

子は親とは別の8byte contextで進行した。

### 子終了 -> 親復帰

A154:

- depth=1
- child current=end=`1A:90E1`

A168:

- depth=0
- X=`0000`

A0A5:

- depth=0
- parent current=`1A:97D0`
- parent end=`1A:97D2`

`PARENT_DISPATCH_RESUMED` を記録して停止。

したがって限定fixtureでは:

`0046 -> 002E -> 0046`

に対応してdepthが:

`0 -> 1 -> 0`

と変化し、子実行中に親の実行位置/endを別slotに保持し、子終了後に親slotを再選択して親dispatchを再開した。

## checker

`check_sfc_normal_call_fixture.py` はtraceから以下を検査してPASS:

- B385でdepth0 / parent slot初期値
- B399でdepth1 / parent cursor進行
- child slotの開始/end
- child終了時current=end
- return後depth0
- returnまで親slotが不変
- 対象区間でDP=1200
- 対象区間でmode1684=00
- 基準SFC ROM SHA-256一致

結果JSON:

`PASS: normal-table original call/return under explicit ID-redirection fixture`

## alternate-table結果との関係

先行 `research/confirmed/SFC_PHASE2_ORIGINAL_CALL_RETURN_DYNAMIC_2026-09-11.md` では、`1684 bit0=1` のalternate table routeで:

`1 -> 2 -> 3 -> 2 -> 1`

のnested call-returnを確認済み。

今回、`1684 bit0=0` の通常tableでも、限定fixtureながら:

- 9B depth
- depth×8のcontext選択
- 子用別slot
- 親cursor/end保持
- A154/A168後の親slot再選択
- A0A5親dispatch再開

を確認した。

したがって、**原版event call/returnのcontextモデルが両table routeで共通に使われる**ことを、この確認範囲では動的に支持する。

ただし任意event・任意depth・異常経路への一般化はしない。

## 保存状態の注意

ZIPには:

- `before_redirect.mss` — 158,318 bytes / SHA-256 `2764ad3fa0c17c205591996a258482cab51a242b66c078b710eefaee72a732c8`
- `call_entry.mss` — 158,299 bytes / SHA-256 `799596f4dd8e2e14e2877fc2d1e54959c923892fede3a79c00f8a36b40e0f558`
- `last.mss` — 158,922 bytes / SHA-256 `2f67d86d264f73f0c19aa73869c055b94279c96999c0fb1c9a02dbea2bf56165`

が有効な保存状態として存在する。

一方:

`after_redirect.mss`

は **0 bytes** / SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`。

したがって元報告の「変更前後の保存状態を保持」という記述のうち、after_redirect savestate本体については成立していない。

ただしfixture前後のregister/WRAM値はtraceの `FIXTURE_BEFORE` / `FIXTURE_AFTER` に記録され、その後のcall_entry/last savestateも有効。この0-byte artifactだけを理由に動的call-return観測を無効とはしない。

## 限界

未確認:

- 通常playで0046へ自然到達するNPC / 条件 / call source
- 0046全文の通常表示
- 親0046の残り2byteを実行した後のfield return
- 任意depth
- abnormal unwind
- interrupt
- invalid ID / bug path
- added -> original -> added
- original -> added -> original
- 本番provenance RAM / marker
- WSC追加event本体
- final ROM / BPS

今回の人工変更は入口ID/indexの1回だけであり、その範囲を越えて「通常プレイ動作確認済み」としない。

## 設計上の意味

前段で有力候補だった:

> 追加event provenanceをcall-depth / execution-slot単位へ対応させる

という方向は、alternate tableと通常tableの両方で原版call-return機構がdepth別slotを使うことから、さらに支持された。

ただし、**識別情報をどこへ置くか、いつ設定・継承・解除するかはまだ未確定**。

次に確認するのは、追加側識別を扱う境界候補を:

1. 外部/原版から追加eventへ入る入口
2. opcode1B子event呼出し
3. event終了と親context復帰

の3系統へ絞り、各地点で原版stateの何を壊さず利用できるか整理すること。

この段階では本番hook、RAM割当、追加ID encodingを実装しない。
