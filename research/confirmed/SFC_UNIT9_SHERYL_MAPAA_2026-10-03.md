# Unit9 — mapAAのシェリル会話・戦闘復帰・歩行

2026-10-03。基準main `65a1347c344c41091a22a7fc5053a98a08b245e9`。

**mapAAの原版酒場入口から通常歩行→カウンター越しの正面A→選択→原版戦闘→勝利・報酬・戦闘後会話→同じ外側位置への復帰→歩行・再訪を、限定fixtureでPASSとした。** Unit9全体の完了ではない。

## ユーザー確定条件

シェリルをカウンター内に保ち、主人公は外側から、間のカウンター1マスを越えて正面に来た時に話しかける。戦闘後も外側の会話位置へ戻り、移動できること。map02で指定されたホークの隣・上向きの位置は保持し、mapAAには原版の別配置に合う経路を確認した。

通常の「にげる」ID7Dはシェラハ戦でも許可する既採用仕様を維持。非勝利・報酬なし・context終了・field復帰。逃走仕様の追加調査やWSC F7抑止の接続は実施していない。

操作・配置の不明点で停滞する時は、画像と確認済みの状況を添えて早めにユーザーへ相談する、という今回の運用指示もWORKFLOWへ記録した。

## 原版の配置と実際の経路

原版warp table19:E800は、warp IDから0500を引いた4-byte recordを参照する。`06CD` の原版recordはROM `0CEF34..0CEF37 = AA 10 5E 08`。mapAAには複数の酒場入口があり、シェリルのいる最後の酒場はこの入口だった。最初の調査で使用した06CC/41:08は別室であり、最終根拠には使用しない。

開始fixtureは、既確認のnative title LOAD後のmap02状態を復元し、原版fieldへwarp06CDを一度要求する。fixture書込は18F0..18F1、18F6..18F7、180A..180Bのみ。原版がmapAA/5E:08を構築し、それ以降は方向・A入力を使用する。主人公・NPC座標やCPU/choice/cursor/resultをhostから書き換えていない。全世界の徒歩到達・イベント解禁を通した証拠ではない。

| 観測項目 | mapAAの結果 |
|---|---|
| 原版入口 | warp06CD、map00AA、主人公5E:08 |
| 通常歩行 | 5E:08→5E:07→5E:06→5E:05→5F:05→60:05→61:05→62:05 |
| 会話位置・向き | カウンター外の上側62:05、下向き |
| 間のカウンター | 原版NPC query62:06。下入力で主人公はここへ歩かない |
| シェリル | 原版NPC index24、kind48、event00FF、有効。カウンター内の移動を保持 |
| Aを押す条件 | 同じxでシェリルが62:07に来た時。row08にいる時は待つ |
| 勝利後復帰 | 62:05、context/scope終了 |
| 復帰後歩行 | 上入力で62:04 |
| 再訪 | 下入力で62:05へ戻り、正面A。再戦・重複報酬なし |

map02のindex22/固定観測アドレス1153をmapAAへ流用せず、新observerは現在のnative NPC count/kind/eventから対象を検索する。原版・targetのwarp180-frame画面、および同じ400-frame歩行後の画面はPNG byteで完全一致した。原版map/NPC/移動データはROM上も保持する。

## 必要だった限定変更

純粋な原版SFCとmap02-only predecessorの両方で、62:05/downから正面Aを押しても、原版のnearest queryは62:06となり、シェリルの会話・戦闘に入らなかった。

既存hook01:94CC..94CF→21:D000を保持し、helperを249→311 bytesへ拡張した。原版nearest matchを先に実行し、miss時だけ次を確認する。

- native DP1800、A入力。
- map02は既存の上向き/主人公row56/queryrow55/NPCrow54条件を保持。
- mapAAは下向き/主人公row05/queryrow06/current same-x NPCrow07条件のみ追加。
- 現在のNPC位置に一致する、有効なkind48/event00FFだけを選ぶ。

新しいRAM、actor移動、query座標書換えはない。拒否時には元のmissのCPU結果を復元する。helperの境界外には広げていない。

2MiB維持、追加配置62 bytes。map02 predecessorに対する原版1MiB領域の変更はchecksum/complement4 bytesだけで、新しい原版hookは増えていない。既存choice/gate/reward/E4/escape/SAVE/LOAD payloadは保持。

- 親fixture SHA-256: `66aa8c57cec8dff7dd8662fa7a09db442d43a5f4aa95df4667ce9683622b76d9`
- 現fixture SHA-256: `893aedc65da13209fe42df3b2289333d32dc5034245fa043b1e6a16f6b5c1608`

## 21 native実行の結果

| 実行群 | 結果 |
|---|---|
| 原版/target warp・歩行4実行 | 入口5E:08→会話位置62:05、非起動、画面一致 |
| 承諾 | frame388、原版02:8000、62:05、scope5A04 |
| 中止 | frame347、62:05、scope0、報酬/storage/戦闘なし、inventory/B8B9保持 |
| 待機 | frame375まで、choice90-frame待機、scope5A01 |
| 正面不一致A・方向だけ | 会話/戦闘なし、62:05、scope0 |
| 原版A・map02-only predecessor A | 700 framesでシェリル会話/戦闘なし。query62:06を観測 |
| 7石欠落のtarget/control | frame252で元のSFC会話終了。CPU/live stack/その他WRAM一致 |
| 隣の原版NPCのtarget/control | frame167で元のSFC会話終了。CPU/live stack/その他WRAM一致 |
| map02回帰2実行 | 正面Aはframe293で戦闘入口42:56、不一致Aは非起動 |
| 戦闘準備・勝利 | 原版初期化後、frame1294で62:05へ復帰。E4/count1を1個、B8=1/B9=D、context0 |
| 勝利後歩行・再訪 | 62:04へ歩行、frame158の再訪で62:05へ復帰。再戦・重複付与なし |

原版会話の2対照は、新counter helperだけを同じように載せたoriginal controlとの比較であり、純粋な原版との比較とは区別する。使用済みstack差15/6 bytesを明示し、live stackと他WRAMの一致を確認した。純粋な原版はwarp/歩行/正面Aを別途実行した。

中止のaward observer countは資格判定helperの呼出を含み、報酬を与えたことを意味しない。勝利は既存の承認済みequipment/能力/RNG・敵残HP50/max40000の限定fixtureを使い、HP0/result/B8/E4を直接設定していない。40000全量の通常撃破・balanceの証拠ではない。

21実行exit0、Python syntax、独立2回build一致、complete report/payload verify-only、ZIP CRC/全bytes/hash照合PASS。Mesen診断は純粋な原版warp3800件、純粋な原版A2440件、他19実行0件。原因は未解決でログを保持する。原版側の診断があることをtargetの全体回帰PASSの証拠にせず、旧map02診断の原因解決とも扱わない。

## 証拠と残件

- `tools/unit9_sheryl_mapaa_fixture.py`
- `tools/unit9_native_pub_probe.lua`
- `tools/unit9_sheryl_mapaa_replay.py`
- `research/evidence/UNIT9_SHERYL_MAPAA_2026-10-03.json`
- `checkpoints/UNIT9_SHERYL_MAPAA_2026-10-03.md`

Private evidence `RS1_UNIT9_SHERYL_MAPAA_EVIDENCE_2026-10-03.zip`、13,502,358 bytes/371 entries、SHA-256 `38965f20c365290c912ffbe90e813edbaf0f058accdf66bb001d7c106c56ca08`。native raw evidence、入力state、前段report、tools、verify logを含み、ROM/core/runner/home/exploratory trialsは除外する。

他pub/party/全世界導線、他中断・保護、魔の島/魔のエメラルド、曲30のゲーム内接続、production RAM/hook変換、全体回帰は未完了。歴史的親context退避PoCは維持しており、Unit7最終配置へ変換済みではない。Unit10の最終実装開始には引き続き別途明示承認が必要。
