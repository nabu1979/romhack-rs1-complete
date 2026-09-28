# Unit 6: 会話終了後の次rootと原版fallbackの限定実行確認

2026-09-28。基準main: `2e77c3c67e5588a7fb4e17de3fc9ea9eb050108f`。

## 結果

9/23の既知正常試作を同一hashで再生成し、**追加会話終了後の次rootが古い追加文脈を誤用しないことを、対象再会話1例と原版会話IDを渡す限定fixture1例で実行確認**した。

原版経路では `0204→0232→0230→00FF` と進み、最後の `00FF` は原版 `1A:E04E..E04F` へ解決された。追加シェリル入口にも使う同じID `00FF` が、文脈消去後には元の意味で動作した。`A0DE→9FB0` を経て通常field状態へ戻った。

比較した共通hookのCPU/文脈、会話途中と終了後の全WRAM 131,072 bytes、両地点の画面RGBは、試作ROMと未改変SFC Rev.1 ROMで一致した。**これは明示したfixtureの比較結果であり、全会話・全割込み・全RAM用途の保証ではない。Unit 6全体は未PASS。**

## 同定と復元

| 入力 | SHA-256 |
|---|---|
| SFC Rev.1 / 1,048,576 bytes | `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` |
| WSC / 4,194,304 bytes | `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` |
| 再生成9/23試作 / 2,097,152 bytes | `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749` |
| MesenCore.so | `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57` |
| 起点 `ui_fixed_dialogue/state.mss` / 143,062 bytes | `f79889cef6f4f9ee99aa9b20040ff501831534801e51ee6b3eb4a19964215e74` |

既存の `SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.zip` と、その内包9/22 checkpointのbuilderを使用した。音楽・イベント・敵を作り直したものではない。9/11復旧ZIPはMesenCoreとrunnerのビルド依存だけに限定利用し、旧会話や旧進行状態は参照していない。

runnerは既存sourceのhome絶対パスだけを今回の作業場所へ合わせて再ビルドした。Port1は `SnesController`、速度は無制限。coreを再コンパイルしていない。runner・各trace/state/画面のhashは `research/evidence/UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.json`。

## 共通実行gate

会話終了済みstateをmain CPU exec callback内でrestoreし、その場で再保存して停止。別processで再読込みした。

- 復元点: `00:8488`、DP=`1200`、depth=0、field=0。
- CPU観測値と全WRAMが再保存前後で一致。
- 両processともexit 0。正しいmain CPU callbackから非空stateを保存。
- 後続の通常方向入力で向き変化と次会話開始を観測し、入力がゲームへ届いたことを確認。

最初のobserver試行はCPUキーを `cpu.db` と誤記しLuaのformat例外でtimeoutした。`cpu.dbr` へ訂正後、gateをやり直した。失敗試行はPASS根拠に含めない。

## 対象の次root（CPU/RAM注入なし）

起点の会話有効印 `7F:FF10/FF11` と退避有効印 `FF41` は0。slot領域には終了した追加会話のbank22の値が残っていた。

down 30 frames、45..74 framesにleftという入力列を実行した。座標 `43:54` は動かず、向きが変わり、frame62にシェリルの会話入口へ到達した。ディレクトリ名 `leave_target` は試験開始時の名称で、移動成功を意味しない。

| 観測点 | frame | 会話有効印 | 解釈 |
|---|---:|---|---|
| `01:C0D6` 対象NPC入口 | 62 | `0000` | 前会話の印はない |
| `00:980C` 原版会話開始 | 62 | `5A00` | guardが新しい追加文脈を作成 |
| `00:A070` root解決 | 67 | `5A01` | 新しい追加台詞 `22:B000..B015` を選択 |

同じdepth0やbank22の残留バイトそのものを、新rootの由来判定にしていないことがこの例で確認できる。再戦の正式な条件/制限の試験ではなく、9/23試作の入口再利用試験である。

## 原版の次root（明示ID fixture）

上と同じ終了state・入力列を、試作ROMと**未改変の原版ROM**へ適用した。最初の `01:C0D6` 到達時だけ、CPU Xを `00FF→0204` へ変更した。`0204` は9/23対象外NPC比較で実際に使われた原版会話ID。以後CPU/RAM値の注入はしていない。

これは自然な徒歩で別NPCに到達した試験ではない。また原版側も試作由来のstateから再開する局所比較であり、原版の通常プレイ全体の代表とはしない。

- 最初の180 framesに `0204→0232→0230` を観測。原版開始 `980C`、resolver `A01A/A070` など共通の9 hook行がframe・A全16bit・X/Y・P・DP・DB・SP・文脈を含め一致。
- 次processはそのstateからAを45 frames間隔で2 framesずつ入力。frame102に元の `00FF` が `1A:E04E..E04F` へ解決、frame104に `A0DE`、frame145に `9FB0`、frame175で通常field状態を保存。共通4 hook行が一致。
- 両区間とも追加owner16 bytes、会話印、退避有効印は0のまま。
- 180-frame地点と終了175-frame地点の各全WRAMと画面RGBがbyte/pixel単位で一致。

再現一括実行のgate_saveと原版controlにはMesenの `Uninitialized memory read` 診断が出た。Lua例外はなくexit0、比較対象のCPU/WRAM/画面は一致したが、診断原因を今回の試験で確定していない。診断ゼロや全メモリの初期化安全性は主張しない。各runの件数は結果JSONに保持する。

## 成果と限界

今回、新しいROM patchは追加していない。既存の原版通過経路・終了時印消去が上記条件で機能するため、この経路に修正を加える根拠は得られなかった。

確認できたことは、1つの終了stateからの新しい追加root、原版rootへのfallback、同数値IDの原版解決、原版会話の終了まで。9/11の未完了root試験や全root一般解を遡ってPASSにしない。

未確認: overlay→original子→overlay親、overlay jump・連続unwind、途中load/abort/敗北の会話印、割込み/再入、魔の島の必要接続、最終RAM/flag配置。過去の別戦闘PoCのWRAM残差18 bytesは、今回の差分0によって解決したとは扱わない。

曲30の現行4声固定とUnit 5研究PASSは維持。曲30のゲーム内転送・選曲・統合、およびUnit 10には進んでいない。

## 再現

環境復元・手順・今回の停止点は `checkpoints/UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md`。観測と比較の実行コードは `tools/unit6_lifecycle_probe.lua` と `tools/unit6_lifecycle_replay.py`。
