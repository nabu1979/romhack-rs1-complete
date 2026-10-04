# Unit9 checkpoint — Native boat return — 2026-10-04

**通常A接触→石返還→既存0072脱出の限定PASS。Unit9継続中、Unit10別途明示承認。**

- 最新fixture：2 MiB、SHA-256 `2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`。
- predecessor：`4164eb27a9e0dbd8c9deff64db52aeb052580602c5ddae7c57b7118a9d7d6a9b`。
- native21実行、guard6組12実行、既存26ケース回帰、最終verify-only PASS。対象外7組＋guard6組はCPU/live stack/他WRAM一致、used stack6bytesのみ差。
- 01:98CBの5-byte hook＋201-byte helper。新RAM0、original追加変更はhook5＋checksum4。native schedulerへrequestを渡し、event0072/結果を試験側から強制しない。
- 空き8はevent／乗船／付与なし。空き9/count0/A保持は1回の帰路、9石count1、map15/42:4E、到着後B8=3/B9保持/AD08/scope0。拒否後と帰還後の歩行も確認。

## 結論の境界

開始stateは、旧magic_v3／人工B8=2のboat探索stateから通常上陸して作ったもの。最終fixtureの承諾後accepted_fieldからの通しstoryではない。所持品・B8・対象外条件は初期setupで明示し、map/vehicle表を変更した対照を通常world到達と混同しない。

native21の診断0に対し、guard scope10 target/control=1387/1379、26-case回帰stage2/3/15各6603とmissing26=6682の未初期化読込み診断が残る。機能上の限定PASSであり診断ゼロ／全体回帰PASSではない。

通常上陸の操作はユーザー確認済み：茶色は岸壁、赤い松明は障害物。海を迂回し、空いた緑のtileに向けてA。試験地点は船1D:30→陸1E:30、次に1F:30へ歩行。1D:31の松明前を接岸可能と扱わない。

## 正本

- `research/confirmed/SFC_UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.json`
- `tools/unit9_magic_boat_fixture.py`
- `tools/unit9_magic_boat_replay.py`／`unit9_magic_boat_probe.lua`
- `tools/unit9_magic_boat_guard_replay.py`／`unit9_magic_boat_guard_probe.lua`
- `tools/unit9_magic_boat_landing_replay.py`

旧26ケースの根拠、基準ROM/core/runner、分割private bundleのidentityは `checkpoints/UNIT9_MAGIC_CONNECTION_2026-10-04.md` に保持する。旧sandbox停止は終了済み履歴で、現行の明示継続委任を取り消さない。

## 再現

既存private bundleを復元し、runtime3ファイルをそのroot内のruntime/へ配置する。以下のHは既存bundle root、Rは最新repo、Wは新しい出力root。ROM/state/runtimeを公開repoへ追加しない。

### 1. 試験用着岸stateを再生成

```bash
python R/tools/unit9_magic_boat_landing_replay.py \
  --rom H/research/roms/magic_v3_no_font.sfc \
  --state H/states/boat/south_shore.mss \
  --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner \
  --work W/landing
```

歴史的探索入力のhashを検査し、5区間の通常入力から `W/landing/clear_green_land/final.mss` を作る。実際に独立再実行しSHA-256 `7164eedc8f7280707d232022a2bcd4e0f56a03132ed60cb6a0e32a9b4db889c5` が一致した。上陸の通常操作は確認済みだが、初期B8は人工条件のまま。

### 2. native接触と対象外対照

```bash
python R/tools/unit9_magic_boat_replay.py \
  --poc H/private/connection_probe_2026-09-23.sfc --wsc H/private/original.wsc \
  --state W/landing/clear_green_land/final.mss \
  --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner \
  --work W/native
```

21ケースと7組のfallback比較。保存済み結果の照合は同じ引数に `--verify-only` を加える。`--resume` は既存job/source/input identityを照合して再利用する。

### 3. authentic matched-contact stateでguard対照

```bash
python R/tools/unit9_magic_boat_guard_replay.py \
  --target W/native/target.sfc --predecessor W/native/predecessor.sfc \
  --state W/native/return9/boat_match.mss \
  --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner \
  --work W/guards
```

6組／12実行。CPU/PCを変えず、実接触で保存した98CB stateの初期guard bytesだけを変える限定比較。`--verify-only` 対応。

### 4. 既存26ケースを新builderで回帰

```bash
PYTHONPATH=R/tools python -c 'import unit9_magic_connection_replay as r; from unit9_magic_boat_fixture import build; r.build=build; r.main()' \
  --poc H/private/connection_probe_2026-09-23.sfc --wsc H/private/original.wsc \
  --choice-state H/states/magic/choice_1.mss --return-state H/states/magic/return_input.mss \
  --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner \
  --work W/regression26
```

同じ引数に `--verify-only` で保存結果と再生成fixtureを照合する。回帰側の帰路caseは従来通りevent0072明示setupであり、native入口の証拠は手順2に分ける。

## 次の作業

まずB8=2の承諾後field、B8=3のnative帰還後fieldから、通常メニューSAVE→reset→title LOADを原版対照と明示した初期条件付きで検証する。過去 `magic_save1_target/original` のsaves=0は成功として再利用しない。タイトルLOADと実SAVEを区別し、選択slot/checksum/CDCD、B8/B9、所持品、追加付与0、context終了を確認する。

推奨：GPT-6.1 Sol / High（既存native SAVE観測器の限定再利用と新状態の境界比較）。委任中の実行モデル選択はorchestratorが判断する。操作上の新しい不明点が実際に出た場合だけ画像・状況・目的を示して早期相談する。

その他：accepted_fieldから船までの通し導線、全actor演出、他入口/party/中断保護、曲30のゲーム内接続、production変換・全体回帰。Unit10は別途明示承認。font拡張、採用済み逃走方針の再調査、曲30の音調整を再開しない。

## 後続のSAVE/LOAD限定確認（2026-10-04）

上記のB8=2/3通常slot1 SAVE/reset/title LOADは、後続の `checkpoints/UNIT9_MAGIC_MENU_SAVE_2026-10-04.md` で原版対照付きbounded PASS。技術的な現在地点はそちら。native船接触／入力identity／診断と人工boat系統の境界は本書の記録を維持する。accepted_fieldのpending02D0 requestと通常会話normalizationについては後続checkpointを必ず確認する。
