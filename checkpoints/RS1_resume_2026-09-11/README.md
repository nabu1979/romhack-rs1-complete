# RS1 resume checkpoint 2026-09-11 — GitHub回収版

再レビュー日: 2026-09-26

## 位置付け

元ZIP `RS1_resume_checkpoint_2026-09-11.zip` から、GitHub上で長期的に有用な再開情報・第2工程の直接証拠・再現用ソースだけを回収した。

このディレクトリは完成版ROM、完成PoC、現行実装ではない。2026-09-11時点の停止状態を再現・監査するための歴史的checkpoint。

## 現在アップロードされた軽量版ZIPのidentity

- Size: `1,772,875 bytes`
- SHA-256: `7938f4230fd39ce8852c64f427a5723da04f730ec9ae7f6d476b3509281f5c19`
- ZIP entries: `336`
- ZIP CRC test: pass

重要: ZIP内の `README.md`、`FILELIST.tsv`、`SHA256SUMS`、`checkpoint/verify.py` はMesen関連一式を削除する前の約107MiB / 3,041-file版を前提に作成されている。現在の軽量版ZIPに対して `checkpoint/verify.py` を実行すると、意図的に削除されたMesen source/builddeps/home/video等を `MISSING` として報告する。

したがって、古い内部manifestを現在ZIPの完全性証明には使わない。上記のZIP size/SHA-256/entry数/CRCを軽量版のidentityとする。

## 2026-09-11時点の停止位置

第1工程A/B/Cは完了済み。その後、第2工程の静的解析2単位を終えている。

未完了だった次単位は、原版の短いevent subroutine呼出しを動的に観測し、以下を同一call/returnとして対応付けること。

- DP
- call depth `9B`
- X/Y
- 親子cursor / execution slot
- `00:B385 -> 00:B399 -> 00:9FF7 -> 00:A01A -> 00:A070 -> ... -> 00:A154 -> 00:A168` の復帰

`analysis/tools/sfc_call_context_v2.lua` の試行は成功していない。保存ログはframe1560までTICK後TIMEOUT。通常画面側でDP=`1200`は観測したが、目的のsubroutine呼出し時のDPではない。`B385`から復帰までの成功観測はない。

## SFC停止直後のsavestate候補

軽量ZIPには `checkpoint/sfc_recent_recovery/Savestate.mss` が残っているが、GitHubへbinary本体は登録しない。

- Size: `189,509 bytes`
- SHA-256: `2b1b706179ba82cf265b04415eb1f7affa7156dc5c21b2acbffb7e4d8099c3e7`
- ROM: SFC Rev.1 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- Provenance: Mesen RecentGames automatic SaveState
- recorded mtime: `2026-09-11 04:16:30.700667 UTC`
- call-context log end: `2026-09-11 04:16:30.640668 UTC`
- Status: **停止直後状態の強い候補だが、restore未実行・CPU frame一致未検証**

`restore_sfc_recent.lua` は当時作成されたrestore専用scriptの原文を保存している。未実行なので、復元成功済みのtoolとは扱わない。

## WSC savestate identities

binary本体はGitHubへ登録しない。元ZIPに含まれるidentityのみ保持する。

- `sheryl_map_ready.mst`: 25,299 bytes / SHA-256 `b2f3cef75bc1397a7b3e260ff5e01e8bbb1daabd06db79e20dd92a1d045fe502`
- `sheryl_post_dialogue.mst`: 27,221 bytes / SHA-256 `f0020e4261dae0f60c7c3541e2bf662ac4c66c7f3fc2efe713fff6e3f100b3b9`
- `magic_arrival.mst`: 25,568 bytes / SHA-256 `7beab41327b473a86f9e0aebf9674467e72afa1076814c4915745eb57c8806bd`

最初の2件は第1工程の成功系列と対応する。`magic_arrival.mst`は過去の検証用到着状態で、通常play無改変saveとは扱わない。

## ROM identity

ROM本体は元ZIPにもGitHubにも登録しない。

- SFC Rev.1: 1,048,576 bytes / SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` / SHA-1 `6ab826e716869d4065307186a09925dde7cd488d` / CRC32 `9684526D` / copier header 0
- WSC: 4,194,304 bytes / SHA-256 `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` / SHA-1 `06fcc9aad3ae478db6eed27621af4f56a6488a67` / CRC32 `9C98D97D` / external copier header 0

## 当時のruntime identity

Mesen関連binary/sourceは軽量化で削除されている。互換性参照用にhashだけ保持する。

- `mesen_headless_runner`: 23,416 bytes / SHA-256 `2a73052887a03dd111a19f6561c2828ca6f4ee16c94f1e85200e0429d3d6a743`
- `MesenCore.so`: 146,887,344 bytes / SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`
- Mesen source commit recorded by checkpoint: `b9fa69ddc6d0a331fb103fdb5eef6904305703c2`
- local source modification recorded by checkpoint: `ScriptAllowIoOsAccess = true`

このhash情報はsavestate/runtime対応の参考であり、別versionでの互換性を保証しない。

## GitHubへ回収した直接証拠

以下は元ZIPからbyte-exactで回収する。

- `research/evidence/SFC_PHASE2_stage2_id_boundary_2026-09-11.json`
- `research/evidence/SFC_PHASE2_stage2_event_context_2026-09-11.json`
- `research/evidence/SFC_PHASE2_sfc_call_context_v2_2026-09-11.lua`
- `research/evidence/SFC_PHASE2_sfc_call_context_v2_2026-09-11.tsv`

動的v2 TSVは**失敗/TIMEOUT記録**であり、call/return成功証拠ではない。

## 回収したPoC再現ソース

過去のoverlay PoC checkpointで内容の存在はレビュー済みだったが、GitHubにはZIP本体を置いていなかった。今回の軽量ZIPからsource snapshotを回収した。

- `analysis/tools/build_overlay_poc.py`
- `analysis/tools/verify_original_protection.py`
- `analysis/tools/resolver_matrix.py`
- `analysis/tools/rs1_f5_audit.py`
- `analysis_wsc/tools/wsc_music_decode.py`

2026-09-26回収時にPython構文compileは成功。

これらは**歴史的PoC再現用**。特に `build_overlay_poc.py` の `index >= 0x0800` 判定は本番discriminatorとして不採用であり、現在の設計へそのまま流用しない。

`resolver_matrix.py` は当時の外部headless runnerを要求するため、このGitHub回収物単独では動的実行できない。

## 保存しなかっっもの

- ROM本体・派生ROM
- Mesen binary/source/builddeps/home
- savestate binary本体
- 大量の旧ログ・画像・動画・逆アセンブル
- G&S一式
- 削除前3041-file版を前提とする `FILELIST.tsv` / `SHA256SUMS`

確認済み技術結論は既存の `research/confirmed/` を優先し、このcheckpointの古い途中判定を現在仕様へ逆輸入しない。
