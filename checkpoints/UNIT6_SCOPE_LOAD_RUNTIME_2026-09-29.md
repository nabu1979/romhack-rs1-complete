# Unit 6 scope有効時のload — 再開地点

2026-09-29 JST。直前: `checkpoints/UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.md`。

## 現在の到達点

現行9/23 connection PoCと未改変SFC Rev.1を、原版save→人工scope設定→原版loadで4条件×2本比較した。成功（pre/postの2件）、checksum失敗、終端印失敗の全条件で、PoCは `7F:FF00..FF11` と`FF41`の計19 bytesを消し、CPU戻り値・live stackを原版どおり保持する。退避payload本体は残す。

成功2件は上記19 bytes以外のWRAM差なし。失敗2件には使用済みstack領域3 bytesの差もある。coreの未初期化read診断は一部runにあり原因未確定。結果・限界は `research/confirmed/SFC_UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.md`、機械判定は `research/evidence/UNIT6_SCOPE_LOAD_RUNTIME_2026-09-29.json`。

**単独ルーチンの限定試験は完了。Unit 6全体は未PASS。** load失敗後の生きた親eventへの復帰は未実行。無効化を実行したという事実と、それが全callerに正しいという設計判断を分ける。既存PoCと曲30の採用済み4声は変更していない。

## 再現物と生証拠

- `tools/unit6_scope_load_probe.lua`: 元save/loadをCPU直接入口fixtureで実行。IRQ/NMI/DMA停止。CPU、scope、退避印、SRAM、全WRAMを記録。
- `tools/unit6_scope_load_replay.py`: 4条件×原版/PoC、入力hash検査、19-byte消去、戻りCPU、SRAM、全WRAM差分の判定とmanifest生成。
- 共通依存 `tools/unit6_resolver_abi_replay.py`。新規replayのenvironmentに依存scriptのhashも保存。
- GitHub Actionsは使わず、8 processすべてexit0、Python構文検査・`--verify-only`再照合成功。

非公開の生証拠:

- `UNIT6_scope_load_checkpoint_2026-09-29.zip`
- Library file ID `libfile_735044f0849c8191b46c7c5bc499df24`
- 574,595 bytes、SHA-256 `82f4cdc06ce9d5cd1868dc67dd8d7855f3ce1151a6d541ee912e65f614bf9c80`
- 67 entries、CRC PASS。8実行のtrace、before/after全WRAM、試験用SRAM、job、runner log、environment/execution、全ファイルhash manifest。
- ROM、savestate、MesenCoreは含めない。生RAM/SRAMや楽曲データをGitHubへcommitしない。

## 再現手順

1. `checkpoints/UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md` の環境復元1～5で同定済みprivate環境を用意する。今回もその原版ROM、9/23 PoC、`ui_fixed_dialogue/state.mss`、MesenCore/runnerを再利用した。
2. `python3 <repo>/tools/unit6_scope_load_replay.py <private-workspace> --runs <新しいprivate出力先> --output <結果JSON>`。
3. 保存走行を照合する場合は同じコマンドに`--verify-only`。環境hashが一致することを要求する。保存job内の絶対パスは歴史的環境のものなので、新環境では新しいjobを生成する。

loadはエミュレータ内の試験用SRAMを使い、元の利用者saveは入力にしない。save直後に人工scopeを設定するため、active scope中のsaveそのものは今回未試験。実ゲームのメニューload操作・復帰先はこの手順に含まれない。

## 次の範囲と推奨モデル

次はscope有効中の**native→eventへの対応returnと会話全体のabort**を必要経路に絞って追う。今回のload失敗のように有効印を消した後、元の親が実際に続行する経路があるか、親を復元すべきreturnと破棄すべき全体終了を区別できるかを確認する。調査結果から通常loadの呼出元まで必要となる場合も、到達可能性を確認せず親再生の不具合と断定しない。

overlay→原版子→overlay親、必要なjump/unwind、interrupt/reentry、魔の島接続、最終RAM配置は後続。Unit 7前に最終RAM予約を確定せず、Unit 10の本実装は別承認のまま。

次回推奨: **GPT-6 Astra / High**。native/abort/callerの制御flowとcontext lifetimeを突き合わせ、保持・破棄の条件を判断する未知が残るため。ユーザーが次回のモデルを選択して継続する。


## 同日後続のnative/abort確認

このcheckpointの「次の範囲」は後続の `checkpoints/UNIT6_NATIVE_ABORT_RUNTIME_2026-09-29.md` で実行した。scope有効中のnative `0800` 復帰はscope/contextを保持し、会話全体abort `01FF -> B861 -> A0DE` は親を復活させない一方、9/23 PoCにstale `FF10/FF11`を残すことを確認した。guard付きabort-tail PoCはactive時に `FF10/FF11/FF41` だけを無効化し、scope無効controlでは全WRAM一致した。

現在の再開地点は `checkpoints/UNIT6_NATIVE_ABORT_RUNTIME_2026-09-29.md`。本checkpointの旧「次」記述より後続checkpointを優先する。
