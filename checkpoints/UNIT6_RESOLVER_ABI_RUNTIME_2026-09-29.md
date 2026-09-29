# Unit 6 原版resolver通過ABI・再開地点

検証単位: 2026-09-29 JST。直前: `checkpoints/UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md`。

## 現在の到達点

`research/confirmed/SFC_UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md` の限定比較を完了。元SFC ROMと9/23試作ROMを10条件×2本で`00:A01F`まで動かした。CPU・有効stackは全条件で一致。通常ID `0204`および境界ID 6件は全WRAM一致。人工的にAを変更した3件では、現在SP=`1F07`の未使用stack 1 byteだけ差が残る。高IDの後続pointer解決までは実行しない。coreの未初期化read診断は原因未確定。

**Unit 6全体は未PASS。** 既存9/23 PoC、曲30の採用済み4声、既存曲、共通driverには変更なし。新たなRAM予約・production hookも行わない。

## GitHub上の再現物

- `tools/unit6_resolver_abi_probe.lua` — 原版とPoCで同一の有限fixtureを適用、CPU/全WRAMを記録。
- `tools/unit6_resolver_abi_replay.py` — ROM/core/state hash gate、20実行、CPU・live stack・全WRAM差分判定、ファイルhash。
- `research/evidence/UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.json` — 条件ごとの結果、未初期化read診断数、trace/RAM/job/logのSHA-256とサイズ。
- `research/confirmed/SFC_UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md` — 確認事実、1 byte差と解釈限界。

非公開の生証拠ZIP（ROM、savestate、MesenCoreを含めずGitHubへ登録しない）:

- `UNIT6_resolver_abi_checkpoint_2026-09-29.zip`
- Library file ID `libfile_71cf8966deb88191a10f631f96a3360d`
- 731,952 bytes / SHA-256 `1bb3afd9126db8764768afec7fbb301c99327c386d12b927e9b029e0c6e8541c`
- 84 entries、ZIP CRC PASS。20実行のtrace、全WRAM snapshot、job、runner log、環境・実行manifest、結果JSONおよび各ファイルhashのmanifest。最終判定は人工条件のdead-stack差を明示的に記録する検証器で`--verify-only`した結果を参照。初回の過度に厳しい全WRAM一致判定は不採用。

## 再現

1. 直前checkpointの環境復元1～5を使用し、同じSHA-256のSFC原版、9/23 PoC、開始state、MesenCore、runnerをprivate作業場所へ配置。
2. `python3 <repo>/tools/unit6_resolver_abi_replay.py <private-workspace> --runs <未使用のprivate出力先> --output <repo>/research/evidence/UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.json`。20回のruntime観測と比較を一括実行。原版/WSC ROMやstateそのものはGitHubへ置かない。
3. 既存結果の再照合は同じ環境で`--verify-only`を指定。保存されたjobの絶対パスは歴史的環境のものなので、新環境では新しい`--runs`先を使う。

## 次に残るUnit 6

scopeが有効な場合のnative子、通常load成功/失敗、abortでowner・会話・退避印が持ち越されないかを必要経路に限定して検証する。続いてoverlay→原版子→overlay親、jump/繰返しunwind、必要なinterrupt/reentryと魔の島接続を範囲ごとに判断する。今回の境界一致から全経路のABIや最終RAM配置は推定しない。Unit 7より前に最終配置を固定せず、Unit 9/10へ進まない。

次回推奨: **GPT-6 Astra / High**。scope有効中の分岐とabortでは未知の経路・状態遷移を比較し、誤った寿命契約を固定する影響が大きい。次回の実作業開始前にユーザーが最終選択する。

## 同日後続のload確認

現在の再開地点は `checkpoints/UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.md`。原版save/loadの直接入口fixtureで成功2件と失敗2件を比較し、現行PoCの文脈消去と戻りCPU保持を確認した。native/abortと失敗load後の親eventへの復帰は依然未確認。本checkpointの残作業一覧より後続checkpointを優先する。
