# SFC 第2工程：追加イベントIDの識別境界 — 2026-09-11

初回解析日: 2026-09-11  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`SFC第2工程_追加イベントIDの識別境界_2026-09-11.md`

SHA-256:

`c8d969cd95a0fc66150bae54b178a9436085565a71bc8c9d1f90960b374fab54`

サイズ:

`4,995 bytes`

この成果物は、第2工程「SFC上での表現可能性と局所制約の確定」の最初の単位として、追加eventを原版resolverへどう接続するか、その**識別境界**を整理したもの。

ROM変更、新しいPoC build、本実装は行っていない。

## 今回の結論

分岐dispatch / segment overlayの方向は候補として維持する。

ただし、本番の振分け条件を **IDまたは2倍indexの数値だけで決めない**。

第一候補の契約は:

- 原版由来の要求は、正常値・範囲外値を問わず原版resolverへ渡す
- 追加側由来と識別できた要求だけ追加resolverへ送る
- 追加側で未登録値を受けた場合は追加処理内で拒否し、原版領域や任意addressを追加dataとして解釈しない

というもの。

これは**設計方針の候補**であり、識別に使うhook / RAM / 命令 / contextはまだ確定していない。

## 原版resolverと直接呼出し候補

基準SFC Rev.1 SHA-256:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

resolver:

- file offset `0x00201A`
- CPU `00:A01A`
- 入口: `PHX` + `LDA.l 1C:A61E`

既存PoCはこの先頭5 bytesをJML+NOPへ置換している。

元成果物で記録された原ROM全体の `20 1A A0`（JSR A01A）直接呼出しbyte列は3か所:

| file offset | CPU | 前処理 |
|---|---|---|
| `0x002015` | `00:A015` | STX $1F → ASL $1F → ROL $20 → JSR A01A |
| `0x0021A4` | `00:A1A4` | LDX $1F → ASL $1F → ROL $20 → JSR A01A |
| `0x00334A` | `00:B34A` | scan後のSTY $1F → DEX → SEP #20 → PLY → JSR A01A |

3件は**直接呼出しbyte列のscan結果**。

この結果だけでは:

- indirect call
- 誤った命令境界として見える同一byte列
- bugで生成されるcontrol transfer
- resolverへ到達する全経路

の網羅を証明しない。

3番目の呼出元用途もこの成果物では未確定。

## PoCの0x0800の意味

既存PoCの比較は:

- `LDX $1F`
- `CPX #$0800`

だった。

したがってPoC上の `index 0x0800` は、名目上のevent ID `0x0400` に対応する。

**event IDと2倍されたresolver indexを同じ番号として扱わない。**

## 既存3072ケースから引き継げる範囲

既レビュー済み `research/confirmed/OVERLAY_RESOLVER_POC_2026-09-08.md` の:

- ID 0–1023
- 3入力条件
- 合計3072ケース
- 観測差分0 / stack failure 0

は維持する。

今回再実行はしていない。

この結果は:

- 原版範囲外IDの安全性
- 追加IDとの衝突安全性
- A high byte
- 全RAM
- interrupt
- 実event終了
- 任意追加IDを解決する本番table

を証明しない。

PoC追加側のpayloadも単一の不活性test payloadであり、WSC event IDをそのままSFCへ割り当てられる根拠ではない。

## 数値境界だけを採用しない理由

既存PoCの `index >= 0x0800` を本番条件にすると、原版から生じる範囲外indexも追加側へ捕捉する。

特定値allowlistへ狭めても、原版が同じ値を生成した場合は由来を区別できない。

また、resolver直前の3呼出元だけで識別する方式も、追加処理と原版処理が同じ共通call siteを通れば区別にならない。

既知の原作bugが具体的にどの範囲外値を使うかを、この成果物で立証したわけではない。

したがってこれは:

> 未監査の原版挙動を追加領域として奪わない

という原作保存要件に基づく設計制約。

## 次に検証する契約

| 要求の由来 | 値 | 処理 |
|---|---|---|
| 原版 | 正常値 / 範囲外値 | 原版resolverへ渡す |
| 追加側と識別済み | 登録済み追加ID | 追加resolver / segment tableへ |
| 追加側と識別済み | 未登録値 | 追加側で異常として検出 |

追加eventはmanifest上の名前と局所番号で管理する候補。

WSC側のIDは出典情報として保持し、SFC global IDの予約とは扱わない。

例:

- WSC0404 = Diamond付与処理の出典
- SFC全体のevent0404を追加側に予約した、という意味ではない

## 未確定の識別方式

候補:

- 追加専用call entry
- 現在実行中のevent segment/contextに結びつく識別

未確定:

- RAM flagの割当
- 識別情報の保持場所
- 解除時点
- 追加→原版→追加のnested call
- interrupt中の状態
- original/added context切替の具体命令

したがって、この成果物時点では追加context用RAMを予約しない。

## 第1工程仕様との接続要求

Sheryl系列では:

- 原版field/NPC側から追加会話・固定戦闘前後処理へ入る
- 追加処理から原版field/eventへ戻る

必要がある。

Magic Islandでは:

- 既存会話から条件付きで追加処理へ分岐
- 追加/補完処理から既存脱出処理へ接続

が必要。

よって「追加pointerを一度解決できる」だけでは不足し、**追加→原版→追加を含むcontext遷移**を壊さず扱える必要がある。

既存会話/pointer tableの全面移動や敵形式固定長化は、この識別問題の解決策としては採用しない。

## 後方基準との関係

2026-09-23の既知正常状態では、原版会話入口が高いIDを03FFでmaskする問題を受け、追加IDを直接渡す方式をやめ、原版00FFを保持したまま対象NPC contextで解決先を変える方式が採用されている。

これは今回の「数値だけで追加IDを識別しない」という方向と整合する。

ただし9/23の後続実装結果を使って、この9/11成果物の未確定事項を遡って確定したとは扱わない。

## 後続の呼出し・復帰静的解析による具体化

後続の `research/confirmed/SFC_PHASE2_EVENT_CALL_CONTEXT_RETENTION_2026-09-11.md` で、原版event engineの呼出し・復帰構造を必要範囲だけ静的に確認した。

新たに確認した制約:

- event bytecodeの直接jumpでは、先頭値04以上はnative処理側へ進み、WSC0400/0404/0405をそのまま追加会話IDとして置いてもresolverへ届かない。
- opcode1Bのsubroutine呼出しは9Bをdepthとして進め、8byte間隔のexecution slotと接続する。
- 終了側はdepthを戻し、親slotを再選択して実行loopへ復帰する構造。

これにより、本書で未確定だったcontext識別の単位として **call depthに対応するexecution slot** が有力候補になった。

ただし具体的な識別field / RAM / slot拡張方式は未確定。通常event実行時DP、depth上限、abort時復帰も動的確認前なので確定しない。

## 今回の停止位置

第2工程は開始したが未完了。

今回確定したのは:

- PoC `index >= 0x0800` を本番discriminatorにしない
- direct JSR A01A byte列の候補3か所
- event IDと2倍indexを区別する
- 原版由来要求を追加側の範囲検査で奪わない
- 追加側由来だけを識別してdispatchする契約を第一候補とする

まで。

次の単位は、resolver呼出し・復帰経路とcurrent event contextを必要範囲だけ追い、追加側識別情報をどこで保持・解除できるかを具体化する。

全event decoderの作成は目的にしない。


## 回収した直接証拠

2026-09-11 resume checkpointの軽量版から、当時保存されていた静的証拠JSONをbyte-exact snapshotとして回収した。

- `research/evidence/SFC_PHASE2_stage2_id_boundary_2026-09-11.json`
- source SHA-256: `2638f951ece0e8dafa851dd622d85c722e1f3958182b1edeeedc100304464137`

このJSONはdirect JSR候補raw、resolver入口raw、PoC index 0x0800の位置付け、dispatch契約候補を記録する。元ROMを今回再解析した結果ではなく、当時の証拠snapshotとして扱う。


## 後続call-return確認による設計境界の具体化

後続の動的確認で、原版のdepth別8byte execution contextが:

- `1684 bit0=1` alternate table
- `1684 bit0=0` normal table

の両routeでcall/returnに使われることを限定的に確認した。

normal table側は入口IDを0100→0046へ一度だけ差し替えたfixtureだが、その後の `0046 -> 002E -> 0046`、depth `0 -> 1 -> 0`、親slot保持、親dispatch復帰は原版処理による。

この結果から、本書の「追加側由来をcontextで識別する」候補を次の3境界へ絞って検討できる:

1. original/external -> added event entry
2. opcode1B child call
3. event end -> parent context restore

ただし、各境界でprovenanceをどのRAM/fieldへ保持するか、original childとadded childをどう明示するか、abnormal unwindでどう解除するかは未確定。

数値IDだけをproduction discriminatorにしない方針は維持する。


## 後続のdispatch contract整理

後続の `docs/design/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.md` で、本書の「原版由来を数値だけで奪わない」という制約を、入口・resolver・call/jump・returnの遷移規則として整理した。

維持する重要条件:

- original-originはID値に関係なくoriginal path
- overlayは明示されたentryまたはoverlay-origin control transferだけが生成できる
- bank/addressだけをoverlay authorizationにしない
- overlay parentがoriginal childを呼べる
- return時は原版engineの実際のunwind結果に対応するparent provenanceへ戻す

ただしこれは**設計契約候補**であり、RAM layout、hook span、added-ID encoding、native/modal中のcontext寿命は未確定。

次の単位は、native/modalへの遷移を1経路だけ追い、provenanceの保持・退避・破棄境界を確認する。
