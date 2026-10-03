# Unit9 — map02 シェリルのカウンター越しA会話・戦闘復帰

2026-10-03。Base main: `d6dd3c79e42237e67c6b0a5b523bf27072f28b0b`。

## 結果

**map02のカウンター外から、動くシェリルが正面に来た時のA入力で会話・二択・シェラハ戦へ入り、勝利後も同じ会話位置へ戻り、通常入力で歩けることを限定PoCで確認した。** 承諾／中止／待機／正面不一致／方向だけ／原版会話への委譲／勝利後の再訪も確認。18 native processesすべてexit0、complete report/payload `--verify-only` PASS。Unit9全体・production全体の完了ではない。

## ユーザー確定の位置・操作

2026-10-03のユーザー説明を仕様として採用する。

- シェリルはパブのカウンター内を左右に動く。
- 主人公はカウンター外、今回の画面では中央の青いキャプテンホークの隣から話しかける。
- シェリルとの間にカウンターの1マスを挟み、上を向いて待ち、正面に来た時にAを押す。
- 戦闘後も主人公をそのカウンター外の会話位置へ復帰させ、移動可能でなければならない。
- 主人公をカウンター内へ戻す配置は採用しない。

通常「にげる」ID7Dの採用仕様は維持する。WSC F7抑止の追加調査・接続は行わない。

## 旧fixtureの限界と今回の開始点

9/23資料は、original warp0609で酒場を読み込み、検証用に座標を一度設定していた。旧継続状態の主人公座標 `43:54` はカウンター内で、歩行成功を確認していなかった。方向入力がSFCへ届いても移動しない旧状態を、通常の接近導線の証拠とは扱わない。従来のchoice/gate/reward/SAVE/LOAD限定結果は保持するが、通行できる会話位置の証明は今回の結果を用いる。

今回も物語全体の徒歩試験ではなく、開始位置fixtureを明示する。前工程の実際のnative-menu SAVEで作られたslot1の位置2 bytesとchecksum2 bytesだけを一度変更し、そのSRAMをconsole reset→タイトルLOADで実際に読み込んだ。以後の接近・会話・戦闘・復帰・歩行では、CPU entry、event cursor、choice、主人公座標、結果、B8/E4を直接設定していない。

| 対象 | native field座標 |
|---|---|
| 旧主人公位置 | `43:54`（今回の通常導線へ使用しない） |
| 今回の会話位置 | `42:56`（ホークの左隣、カウンター外） |
| ホーク | `43:56` |
| シェリル | row`54`、native左右移動のcolumn`42/43`を観測 |
| カウンター | 主人公とシェリルの間のrow`55` |
| 歩行確認位置 | `42:57` |

元SAVE SHA-256 `5393391e79e5c4391e75dd8a99d2b1f802caf70b2be312e8167d5936d28cc1bf`、位置fixture SRAM SHA-256 `130f59429e83052c02eb10e7f6ef0192eddce77df59f2b5807b4784c5065b1f1`。変更はslot内`080B/080C/09FC/09FD`だけ。原版SFCと今回fixtureの実LOAD後に、方向入力で`42:56→42:57`へ移動し、最終画面PNGも一致した。

## 今回の限定接続

直前E4 fixtureでは、上を向いてシェリルが正面に来た時にAを押しても会話が始まらなかった。原版のA処理`01:9902`は通るが、NPC照合`01:94CC`が1マス先`42:55`だけを調べ、row54のシェリルを選ばないことをtraceで確認した。今回のformal predecessor controlでも同じ入力からwrapper/battle0だった。

そこでNPC照合入口の4 bytesだけを`JML21:D000`へ置き換えた。helperは原版の1マス先照合を先に実行し、その結果を優先する。不一致の場合だけ、native DP1800、map02、主人公row56、上向き、A入力、直前1マス先のqueryという条件を確認し、さらに1マス先の**現在のnative NPC位置**を調べる。activeな画像ID48／event00FFのシェリルだけを既存のNPC会話処理へ渡す。

主人公やシェリルを移動させず、NPCの左右移動・元の位置・元のeventを保持する。正面にいない時、方向入力だけ、別NPC、別map等は原版の照合結果へ戻す。helperは新しいRAM領域を使わず、query座標も書き換えない。mapAAをこの限定hookで新たに対応済みとは扱わない。

| 変更 | 範囲 |
|---|---|
| 原版code | `01:94CC..94CF` の4 bytes |
| checksum/complement | `007FDC..007FDF` の4 bytes |
| helper | `21:D000`、249 bytes |
| 新規RAM | 0 bytes |
| ROMサイズ | 2 MiB維持 |
| 直前fixture SHA-256 | `597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e` |
| 今回fixture SHA-256 | `66aa8c57cec8dff7dd8662fa7a09db442d43a5f4aa95df4667ce9683622b76d9` |

既存のbattle/escape/reward/LOAD/SAVE helpers・item定義・event payload等は変更していない。buildは2回独立生成して一致し、原版側の追加変更を上記8 bytesへ限定して検査した。

## Native実行結果

実LOAD後に一度下へ歩いて`42:57`へ離れ、上方向入力で`42:56`へ戻り、シェリルのnative座標が同じcolumnになった時にAを押す。

| ケース | 結果 |
|---|---|
| 承諾 | 293 framesで原版battle入口`02:8000`。位置`42:56`、scope`5A04` |
| 中止 | 252 framesでNPC/field return。位置`42:56`、scope0、battle/storage0、所持品・B8/B9保持 |
| 二択待機 | 無入力90 frames後も待機。280 frames時点scope`5A01`、battle0 |
| シェリルが正面にいない時のA | 500 frames、wrapper/battle0。位置`42:56`保持 |
| 方向入力だけ | 320 frames、wrapper/battle0。シェリルの左右移動を保持 |
| 直前fixtureで同じ正面A | 500 frames、wrapper/battle0。今回の接続が必要だった入口を対照化 |
| 7石欠落 | 原版会話へ委譲して終了。battle/storage0 |
| 隣接ホーク | 元の会話へ委譲して終了。シェラハ戦へ入らない |
| Native勝利・報酬・postbattle終了 | 1294 framesでfield。位置`42:56`、E4/count1を1個、B8=1/B9=D、context/scope終了 |
| 勝利後の方向入力 | `42:56→42:57`へ歩行。追加報酬/storage/battle0 |
| 勝利後の正面A再訪 | 151 framesで公式再訪台詞から終了。位置`42:56`、再戦・重複報酬0 |

勝利は既存の承認済みequipment・残HP50／最大HP40000・能力/RNG fixtureを開始時だけ用い、その後はnative combatで敵HP0・cleanup・報酬・postbattle終了へ進めた。結果・勝利bit・B8・E4・HP0の直接注入ではない。40000全量の自然消費やバランス評価ではない。

## 原版対照と限界

7石欠落とホークの2組は、同じcounter helperだけを原版SFCへ載せたcontrol ROMと比較した。このcontrolは今回のカウンター入口を共通にして、既存eventへの委譲を比較するためのものであり、未改変原版そのものではない。原版会話入口`00:980C`でCPU/live stack・その他WRAMが一致。使用済みstackのみ、欠落対照15 bytes・ホーク対照6 bytesの差を個別記録した。純粋な原版とのLOAD後歩行・画面比較は別の2ケースで実施した。

Uninitialized-read diagnosticsはLOAD両側各16、原版walk2769、target accept2805。他14実行は0。これらは隠さず全件のlogと件数を保存し、原因未解決として扱う。機能上のbounded PASSであり、diagnostic-freeな全体回帰PASSではない。

確認範囲はmap02・1人party・今回のカウンター位置。mapAA、他pub/party、別開始位置、魔の島／魔のエメラルド、曲30のゲーム内接続、その他中断／保護、production RAM/hook変換、全体回帰は残る。歴史的親context退避機構も維持しており、Unit7配置へ変換済みとは扱わない。Unit10の別途明示承認境界は変更しない。

## 証拠・再現

- `research/evidence/UNIT9_SHERYL_COUNTER_A_2026-10-03.json`
- `tools/unit9_sheryl_counter_fixture.py`
- `tools/unit9_native_approach_probe.lua`
- `tools/unit9_sheryl_counter_replay.py`
- `checkpoints/UNIT9_SHERYL_COUNTER_A_2026-10-03.md`

Private証拠ZIP: `RS1_UNIT9_SHERYL_COUNTER_A_EVIDENCE_2026-10-03.zip`、16,348,032 bytes、421 entries。SHA-256 `d01446de71be3d11164f81fbdd640fc4d2f602781b9aa89d572e4a885ea0d459`。manifest SHA-256 `cc773d1e005dc60d3897809f2e161639e129027e73b3b66fc1c99cbf697bc72b`。CRC・全payload bytes/SHA検査PASS。ROM/core/runner・home・探索途中の試行は含めない。
