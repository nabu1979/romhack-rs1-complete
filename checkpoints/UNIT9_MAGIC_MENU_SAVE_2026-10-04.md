# Unit9 checkpoint — Magic menu SAVE / LOAD — 2026-10-04

**B8=2/3の通常menu SAVE→console reset→title LOADが原版対照付きで限定PASS。Unit9継続中。**

- fixtureは2MiB、`2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`を維持。ROM変更・allocation追加0。
- stage2/3 × target/original、計4本試験。各SAVE1、preview LOAD9＋実LOAD1。選択slot1/checksum/CDCD、全62records＋reserved4、装備、B8/B9、論理map/位置、AD/BF/vehicle persistenceを保持。
- 保存slotの0800:09FCとSAVE_ENTRY/実LOAD_RETURNのWRAM1000:11FCが完全一致。非選択slot不変、保存後SRAMは最終fieldまで不変。
- 2組22 return境界はCPU/live stack/他WRAM/SRAM一致、使用済みstack12〜18bytesだけの差を列挙。
- file-list B／確認Noを両stage、計4controlsでSAVE0/SRAMwrites0。LOAD後Yメニュー再開→B終了を両stageで確認。
- 22 native processes exit0。complete report/payload verify-only、Python構文検査PASS。

## 重要なsource2訂正

accepted_field source `fd5d1ddb48b13f96486ab589bd879c0263011fcfd60bfc270a6a148013791638` は実承諾由来だが、restore画像clear/scope0/depth0/mode0でもquiescentではない。`180A=0004,18F0=02D0,18F6=C1,18F7=03`が残り、Y前に原版魔術師会話が始まる。

Bページ送りと、既存回帰で確認済みの原版第2選択「めざめさせるほうほうは？」への通常Down/Aで終了。nativeNPC_RETURN+60frames後、180Aと18F6/F7が0、Y menu表示を確認した。normalized state SHA-256：`0981735086c80ab98f54641d4c495c0c82fc976770ed95a788a1f1da3f5badc9`。

空bag/B8B9=2D/AD0/BF0/mapF9/75:4Aは不変。1133/1134:75/49→7F/7F、116B:01→04、elapsed-time field119E:01→02は原版対照でも一致するnormalization effects。writers01:C43D/01:C455/00:857Eを記録。旧magic_save1のsaves0を成功例に再利用しない。

stage3 source `32225d10a182429006be63ac849ed53b3e52b81afade01360148acc05e6b2951` はnative帰還だが、初期条件は歴史的人工B8=2＋53filler。SAVE時は53filler＋9stones、map15/42:4E、B8B9=3D/AD8/BF0。source2からの連続storyではない。

## 診断と限界

診断：stage2SAVE target/original30/30、stage3SAVE25705/25704、stage2No25298、original choice control6628。他16実行0。原因未解決、診断ゼロ／全体回帰PASSではない。

追加付与なしはinventory/progress equalityで示した限定結果。既存observerのaward/store countersはSheryl用で、Magic21:E473のentry countではない。既存LOAD entry hook／historical PoC RAMを保持、production変換ではない。stage2のLOAD直後Y30は無視され、待機を延ばしたY150でnative menuを確認した。

## 正本・再現

- `research/confirmed/SFC_UNIT9_MAGIC_MENU_SAVE_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_MENU_SAVE_2026-10-04.json`
- `tools/unit9_magic_menu_save_replay.py`
- 既存 `tools/unit9_native_menu_save_probe.lua` を使用

基準ROM/core/runner/source identitiesと全手順はconfirmedとJSONに保持。前checkpoint `UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md` の通常上陸・native接触結果、既存private bundleへの参照も継続して利用する。ROM/runtime/stateを公開repoへ置かない。

```bash
python R/tools/unit9_magic_menu_save_replay.py \
 --target N/target.sfc --sfc H/private/original.sfc \
 --source2 H/states/magic/accepted_field.mss --source3 N/return9/final.mss \
 --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner --work W
```

保存済み証拠の再検査は同じ引数＋`--verify-only`。`--resume`は全source/observer/job/runtime identityを照合する。

## 次の候補

accepted_fieldから船帰還までの連続story導線。pending original requestを無視せず、native操作でのquiescenceを確認する。全actor演出・他入口/party/中断・曲30ゲーム内接続・production変換・全体回帰も残る。Unit10は別途明示承認。font拡張・採用済み逃走方針再調査・曲30音調整は再開しない。

推奨：GPT-6.1 Sol / High。既知fixtureの通常操作と状態遷移の限定検証。操作不明点が実際に出た場合だけ画像・状況・目的を示して早期相談する。
