# Unit 6 次root実行確認・再開地点

検証単位: 2026-09-28。成果保存継続: 2026-09-29 JST。

## 現在の到達点

`research/confirmed/SFC_UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md` の限定試験がPASS。

- 9/23の試作ROMを同一hashで再生成し、既存のMesenCoreを復元。
- 保存状態のCPU・全WRAM往復一致、通常入力による次の対象root生成を確認。
- IDを一度だけ `0204` へ差し替えるfixtureで、試作ROMと未改変原版ROMを比較。原版 `0204→0232→0230→00FF` と会話終了が共通hookのCPU/文脈、会話中・終了後の全WRAM、画面RGBで一致。
- 原版側の `00FF` は `1A:E04E..E04F` へ解決し、追加会話を再び選ばない。
- 最終の再現script一括実行は7 processすべてexit0。Lua例外なし。coreの未初期化read診断を一部runで記録しており、その原因は未確定。

**Unit 6全体は未PASS。** 今回は新しいROM patchを加えていない。曲30は試聴採用済み4声版のまま固定。

## 成果物とprivate証拠

- `tools/unit6_lifecycle_probe.lua`: 文脈・CPUの観測。任意のfixture指定時のみ最初のNPC呼出しでXを変更し記録。
- `tools/unit6_lifecycle_replay.py`: 既知ROM/core/stateのhash gate、job生成、7 processの実行、比較、結果JSON生成。
- `research/evidence/UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.json`: PASS範囲、比較結果、診断件数、入力およびrunごとのファイルhash。

再開用ZIP（GitHubへは登録しない）:

- 名前: `UNIT6_next_root_runtime_checkpoint_2026-09-28.zip`
- Library file ID: `libfile_eab9146a5f9081919a121cb340c42c96`
- サイズ: 1,280,492 bytes
- SHA-256: `b0c7ef6ded225f5d0960ef337e06c87b3ccff38d6e35b08555cc6fce8989a910`
- 47 entries、CRC検査PASS。
- 内容: 最終7 runのtrace・RAM・state・画面・job・runner log、execution/environment JSON、manifest、除外した初回loggerエラーのlog。
- ROM・MesenCore・楽曲データ・新しい配布パッチは含めない。実装sourceと正式な報告はGitHubを参照する。

## 環境復元と再現

1. `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md` で同定した元ZIPを使用。その内包 `dependencies/SFC_Sheraha_display_checkpoint_2026-09-22.zip` をprivate作業ディレクトリへ先に展開し、9/23 ZIPの `analysis/`、`recovery/` 等を重ねる。既存の今回runは上書きしない。
2. 同定済み一次ROMを `analysis/input_rom/Romancing Sa-Ga (Japan) (Rev 1).sfc` と `analysis/input_wsc_restored/Romancing Saga (J) [!].wsc` に配置する。hashは確認済み報告の表に一致させる。
3. Mesen依存は元の `RS1_resume_checkpoint_2026-09-11.zip`（112,329,256 bytes、Library ID `libfile_0ba21a9444c48191aefe1820e2d4c730`）からtool部分だけ復元する。同名1,772,875-byte軽量版にはcoreがない。この9/11 ZIPは実行環境の依存資料であり、プロジェクトの再開地点ではない。
4. `analysis/work/runtime_restored/runner.cpp` のhome絶対パスを今回のprivate作業ディレクトリへ合わせる。Port1 `SnesController` と他設定は既存sourceのまま。private作業ディレクトリで `python3 analysis/work/runtime_restored/restore_runtime.py <元の112MB ZIP>` を実行。core hashが報告の値へ一致することを確認する。
5. 同じ場所で `python3 analysis/work/sheraha_display/build_probe.py`、続けて `python3 analysis/work/sheryl_event/build_connection_probe.py`。結果が既知試作hash `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749` と一致することを確認。
6. Pillowを使用できるPythonで、`python3 <repo>/tools/unit6_lifecycle_replay.py <private-workspace> --runs <新しい出力先> --output <結果JSON>`。同じ出力先の再利用は拒否する。ROM・state・画像・logはprivate出力先に留める。
7. 同一実行環境と出力が残っている場合、同コマンドに `--verify-only` を付けて再比較できる。`environment.json` と照合し、異なるrunner/observerを古い走行の実行物として記録しない。

保存された `runs/*/job.lua` は歴史的な絶対パスを含む。新環境ではreplay scriptで新jobを生成する。`leave_target` の名前は移動成功を意味しない。実際は座標が動かず向き変更から対象会話が始まった。

## 次に残るUnit 6の範囲

今回で閉じたのは「終了後の有効印0→新対象root」と「終了後の原版root→同ID原版解決→終了」の一例。次は**resolverの原版通過ABIを、必要な入力条件で比較する限定試験**を優先する。

- 原版由来の正常/範囲外IDが追加領域へ奪われず、原版入口へ同じCPU入力・stackで渡るか。
- 原版/追加切替でA上位、P、X/Y、DP、DB、JSL/RTL・JML/RTS対応を壊さないか。
- scope有効中のnative子・通常load成功/失敗・abortで、owner/会話/退避印が誤って持ち越されないかは、その後の必要経路として残す。
- overlay→原版子→overlay親、jump・繰返しunwind、魔の島の必要接続、割込み/再入、最終RAM配置は未確認。

Unit 7のRAM/flags/save確認より前に配置を固定しない。今回の差分0を、別の過去戦闘PoCで残った18-byte差分の解決とみなさない。Unit 9の全面統合やUnit 10の本実装には進めていない。

次回推奨: **GPT-6 Sol / High**。実行環境・hash gate・原版との比較方法が再現可能になったため、次の限定ABI比較は既知手法に沿って進められる。最終的なモデル選択はユーザーが行う。

## 後続確認

2026-09-29に上記「次に残るUnit 6」のうち、原版resolver入口への通過ABIを10条件×2で比較した。結果、dead-stack 1 byte差を含む限定結果と新しい再開地点は `checkpoints/UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md` を参照。本checkpointの再開指示より後続を優先する。
