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

## 方法変更と追加endpoint確認（2026-10-04）

当初は承諾前からの連続徒歩導線を試したが、魔術師までの通常経路は長く、この進め方では到達できないとのユーザー指摘を受け、長いdungeonの逐次探索を停止した。西岸から24:30までの観測と敵遭遇直前/current stateは保存し、route PASSにはしていない。新warpによる短縮実験も行っていない。

既存証拠で追加処理の入口/出口契約を整理し、未確認だったAA8非依存と実駐船recordの保持だけを1endpointで確認した。魔術師近傍の既存saved stateへ、初期化時だけAA0・B8=1/B9=D・8石・実上陸由来E5 06 1D 30を明示設定（変化9bytes）。通常Up→原版第2選択→追加承諾でAA0→2、8石消去、B8=2、B9/船record/reserved4/装備保持を確認。NPC_RETURN後60framesは自動入力を止め、scope/context/depth/modeとrequest有効値0、会話窓なし。新規runtime1本exit0、診断0、ROM変更0。

既存空bag native帰路入力との17項目契約は一致するが、AA2対0、F9対F4など全stateは異なる。船record移植は人工setupであり、通常map間伝播・連続play・この新endpoint自身のSAVE/帰還を証明しない。既存SAVE証拠もstage2は歴史的F4003056、stage3は53filler+9stones/E5061D30という別component。既にPASSの帰路/SAVEを再実行すること自体を目的にしない。

- `research/confirmed/SFC_UNIT9_MAGIC_ENDPOINT_CONTRACT_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_ENDPOINT_CONTRACT_2026-10-04.json`
- `tools/unit9_magic_endpoint_contract_replay.py` / `tools/unit9_magic_endpoint_probe.lua`

portable wrapperは元native実行の後に整備し、生成observer/jobのbyte一致と保存payloadのverify-onlyを確認した。portable化で新たにnative実行したとは扱わない。初期条件、全hash、再現引数、照合範囲はconfirmed/JSONへ記録。

## 次の限定作業

採用済み4声曲30の原版65816によるpayload転送とゲーム内選曲を、Unit9のbounded integration PoCとして進める。まず原版loader/未使用曲slot/accepted SPCの静的照合、次にnative転送・論理sample/tuning/ADSRの一致、既存driver/既存曲と対象外選曲の保護を確認する。音そのものの追加調整、8声化、既存曲置換はしない。シェラハ戦への選曲接続はtransfer/selectionの限定結果の後に扱う。

通常map間伝播・長い連続story・全actor演出・他入口/party/中断・production変換・全体回帰は未検証残件として維持し、完了基準を緩めたりUnit9全体PASSとしない。Unit10の最終実装は別途明示承認。font拡張・採用済み逃走方針再調査・曲30音調整は再開しない。

推奨：GPT-6.1 Sol / High。既存loaderと固定payloadの限定接続・保護比較。最終production配置の選択が必要になった場合は境界を示して停止する。

## 後続の曲30転送確認（2026-10-04）

上記の曲30原版65816転送/request seam選曲は、後続の `checkpoints/UNIT9_SONG30_TRANSFER_2026-10-04.md` でbounded PASS。現在地点はそちら。Magicの契約・人工endpoint・通常map伝播の未確認、長い逐次徒歩探索の停止は本書の通り維持する。新しい8d2bb…fixtureでMagic全体の再回帰を行った意味ではない。
