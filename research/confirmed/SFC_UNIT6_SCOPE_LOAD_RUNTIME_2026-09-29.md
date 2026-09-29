# Unit 6 — scope有効時のload消去処理・限定実行比較

検証日: 2026-09-29 JST。基準main: `533a7ddce57fb8e5177950e7a6cd5d266047666b`。

状態: **原版save/loadルーチンと既存9/23 PoCの4条件×2実行を確認済み**。Unit 6全体のPASS、ゲーム内メニューload、scope lifetime全体の正当性や最終RAM予約を意味しない。

前提: `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md`、`research/confirmed/SFC_UNIT6_OVERLAY_BOUNDARY_REVIEW_2026-09-28.md`、`checkpoints/UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md`。過去の会話ログは使用せず、GitHubと再現済みPoC builder・同定済みROMを参照した。

## 確認した処理

9/23 PoCの既存load hookは次の順で動く。今回はこの実装を変更していない。

1. 原版load入口 `00:8797` から `20:8600` へ移る。
2. `21:B800` が `20:8700` を呼び、戦闘文脈候補 `7F:FF00..FF0F` を0へ消去する。
3. `21:B800` が会話印 `7F:FF10/FF11` と退避有効印 `7F:FF41` を0へ消去する。
4. `20:8604` で入口の A/X/Y/P/DP/DB/SPを回復した状態を観測。原版の置換された5 bytesを実行し、`00:879C` から原版loadへ続く。

消去はslot/checksum/終端印の検査より前に実行される。そのため失敗するloadでも有効印が消える。`FF20..FF40` の退避payloadは消さず、`FF41=0` で無効化していることを今回の実行で確認した。

## 入力・fixture

| 入力 | SHA-256 |
| --- | --- |
| 未改変SFC Rev.1 ROM / 1,048,576 bytes | `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` |
| 9/23 connection PoC / 2,097,152 bytes | `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749` |
| 開始state | `f79889cef6f4f9ee99aa9b20040ff501831534801e51ee6b3eb4a19964215e74` |
| MesenCore | `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57` |
| headless runner | `9f35e5637858df451bd2115144faa1facf9c1332596c0860c292fbd72d325aed` |

各processで同じstateをrestoreし、エミュレータ内の試験用SRAM 8,192 bytesを0にしてから、**原版save `00:8652`**を直接実行する。生成されたslotのchecksumと`CD CD`終端印を検査する。save後に非0の戦闘文脈・会話印・退避印/データ・隣接sentinelを注入し、**原版load入口 `00:8797`**へ直接入れる。失敗条件ではSRAMのchecksum低byteを1 bit反転、または終端印の最初のbyteだけ0にする。

CPU入口はA=`B700 + slot`、X/Y/DP/DB=`0`、P=`04`、SP=`1EFF`。native modeを既知stateから継承し、IRQ/NMI・DMA/HDMAを無効化する。stack上に人工RTS戻り先 `00:8FFF` を置き、そこで実行を停止する。自然なメニュー操作や会話中のload到達ではない。

会話印 `FF10=5A`、phase `FF11=01`（pre）または`03`（post）、`FF41=5A`は制御した入力であり、この組合せ全ての自然な到達可能性は主張しない。saveはこの人工印の注入前に実行するので、今回単独では「active scope中のsave画像が同じ」とは証明しない。

## 結果

| 条件 | slot / scope phase | 原版・PoCの戻りA | 戻りP | PoCの有効印 | その他のWRAM差 |
| --- | --- | --- | --- | --- | --- |
| load成功・pre | 0 / `01` | `FFFF` | `A4` | 対象19 bytesが0 | なし |
| load成功・post | 1 / `03` | `FFFF` | `A4` | 対象19 bytesが0 | なし |
| checksum不一致 | 0 / `01` | `0001` | `25` | 対象19 bytesが0 | 使用済みstack 3 bytes |
| 終端印不一致 | 0 / `03` | `0000` | `26` | 対象19 bytesが0 | 使用済みstack 3 bytes |

全4対で以下を確認した。

- native saveの8,192-byte SRAM出力は原版とPoCでbyte-identical。slot0画像SHA-256 `21ad021fc69dc6d4f3ec0d1bbd2bbdaf90945f1f263ddf45946b07dcde2ac36a`、slot1画像 `38955c7eca003e3cc6213a8151b16563152c55cde33cd818030c14404895a39b`。
- load入口の全WRAMとCPU fixtureが両側で一致。load後もSRAMはload入力と一致し、書換えなし。
- loadの戻りPC/A/X/Y/P/DP/DB/SPが原版とPoCで一致。SP=`1F01`、DP/DB=`0`。成功時Y=`11FC`、Xはslot0=`0000` / slot1=`0A00`。失敗時X/Y=`0`。
- 原版では注入した文脈・scope・退避印が残る。PoCでは `FF00..FF11` と`FF41`のみ0となり、`FF12..FF40`のpayload等、隣接sentinel `FEFF=69` / `FF42=96`は保持。
- 全WRAMを比較。成功2件は19 bytesの意図した消去以外に差なし。失敗2件はそれに加え `7E:1EF5` 原版`0E`→PoC`00`、`1EF6` `B4`→`00`、`1EF7` `07`→`00`。これらは入口SP=`1EFF`より下の使用済みstack領域。戻りSPより上のlive stackは一致する。差はJSONへ列挙し、全WRAM一致とは扱わない。
- checksum失敗は`00:885A`、終端印失敗は`00:8860`を実際に通る。PoCの消去はそれらより前の`20:8604`ですでに完了している。

8 processすべてexit0。Lua例外なし。Python構文検査と、保存した全8実行への`--verify-only`再照合も成功。一部原版runでcoreの`Uninitialized memory read`診断2,956件を記録しており、原因は未確定。診断数も保存した。GitHub Actionsはリポジトリ運用どおり追加・実行していない。

## 結果の意味と未確認事項

**確認事実:** 現行PoCのload hookは成功・checksum失敗・終端印失敗のいずれでも指定の文脈を無効化し、今回の原版routine戻り値・CPU・live stackを保持する。

**まだ確定しないこと:** load失敗後に生きているoverlay親へ戻る実経路で、この一律無効化が正しいか。親slotやwrapperの制御flowが存続するなら、消去だけでは親の続行・中断方針を決められない。今回のfixtureはRTS直後で止めており、続行の安全性は証明していない。この結果を恒久仕様や「全load lifetimeが解決済み」として扱わない。

scope有効中のnative子、abort、overlay→原版子→overlay親、失敗load後の呼出元復帰、interrupt/reentry、最終RAM予約は未確認。過去の別PoCで残るWRAM差や診断原因も今回で解決したとは扱わない。

新しいROM patch・楽曲変更・production統合は実施していない。Unit 5の採用済み4声を維持し、Unit 6全体はin progress。

再現: `tools/unit6_scope_load_probe.lua`、`tools/unit6_scope_load_replay.py`（既存`unit6_resolver_abi_replay.py`のhash定数・共通utilityを再利用）。機械判定・hash: `research/evidence/UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.json`。現在checkpoint: `checkpoints/UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.md`。
