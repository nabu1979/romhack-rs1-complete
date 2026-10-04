# Unit9 — prepared mage endpoint / component contract — 2026-10-04

**魔術師近傍の人工準備endpointからの承諾と、既存native帰路入力とのcomponent契約照合が限定PASS。通常の連続storyは未証明。**

基準mainは `a1a34692c104a25ec0db17c0df3aef2548209e5d`。fixtureは2MiB、SHA-256 `2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7` を維持。ROM変更・追加配置0。長いdungeon歩行は再開せず、新規native実行はこの1本だけ。帰路・SAVEの再実行0。

## 初期条件と限定範囲

既存private bundleの `states/magic/mage_approach.mss` と同名RAM/PNGを確認した。mapF9 / 75:55、階段の接近位置。source RAMはrestore直後の全128KiBと完全一致した。これは通常storyでの到達証明ではない。

初期化時のみ次を指定した。

- AAの上位nibbleを0にし、隣接AB=Dを保持。
- B8=1/B9=D。
- common inventory62recordsを、26/E0/E1/E2/E3/E4/E6/E9各count1と残り54空recordにする。
- 保存乗物record `1015..1018` を、既存native上陸証拠 `clear_green_land/final.ram` 由来の `E5 06 1D 30` にする。

130回の明示setup書込みをbefore/after付きで記録。実際に変わったのは9bytesだけ。`1015..1018`の4bytes、bagの`1027/1029/102B/102C`、`10F2:8D→0D`。reserved4・装備は変更しない。主人公/map座標、PC、event cursor/request、選択結果を変更せず、初期化後のobserver書込みはassertで禁止した。新しいwarpはない。

## 実測

既存の近傍traceと同じUp入力30–208から、75:55→75:4Aまで11マスだけ移動した。

- frame223: native NPC02D0。
- 625: 原版3択。Down633–635、A653–655で原版第2選択。
- 653: `1B:CF5D→21:E000`の追加gate。AAは原版02D0のOR2で既に2。
- 715: 追加二択。A743–745で承諾。
- 795: native common15を8回実行、pointer101D..102Bの8石を消去。
- 855: 原版flag writer00:C7DEでB8を1→2、B9=D保持。
- 867: NPC_RETURN。以降の自動入力は停止。
- 927: 60frames待機後に終了。bag全62records空、AA=2、B8/B9=2/D、BF0、駐船record・reserved4・装備保持。

finalのscope/context/depth/mode、180A、18F6/F7は0。18F0には古い02D0が残るが、有効requestではない。60frames中に2回目のNPC_CALLはない。source、原版3択、追加二択、finalの実pixelsを確認し、finalは魔術師の部屋が描画され、会話窓が閉じている。runtime exit0、Uninitialized memory read診断0。

## 既存componentとの照合

`native-suite-v1/return_held_a/setup.ram` と、新しい承諾出力の17項目がbyte/value一致した。bag62、B8/B9、BF/BEBF、scope/context、駐船record、reserved4、party数/装備、AD、depth/mode、request mode/flags。

全state一致ではない。新しい承諾出力はAA2・mapF9/75:4A、旧native帰路入力はAA0・mapF4/1F:30。原版全体のAA使用、正常なF9→F4伝播、乗物actor再構築、連続帰路は未確認。

追加の承諾gate・native boat gate・return resolverは、前のsource照合済みpayloadとtarget上のbyte hashが一致する。これらの追加条件はAAを判定しないが、この局所事実をglobal AAの証明へ広げない。

既存SAVE証拠も別componentとしてのみ参照する。stage2は空bagと歴史的record `F4 00 30 56`、stage3は53filler+9stonesと `E5 06 1D 30` を保存した。この新しいAA2・空bag・authentic parked-record endpoint自身のSAVEや帰還は実行していない。

## 再現とportable化のprovenance

- `tools/unit9_magic_endpoint_contract_replay.py`
- `tools/unit9_magic_endpoint_probe.lua`
- `research/evidence/UNIT9_MAGIC_ENDPOINT_CONTRACT_2026-10-04.json`

**portable wrapperはnative実行後に作成した。これを使って新たなnative実行をしたという主張ではない。** 元の実行scriptとidentityは変更せず、portable toolの `--verify-only` で保存済みpayloadを検査した。同じpathsなら生成observerとjobの全bytesが実行済みのものと一致する。移動した証拠directoryでは記録済みjobのpath2項目だけを照合用に再束縛し、CLI入力のbytesをSHA-256で確認する。job、state、RAM、runtime等を書き換えない。

実行済みwrapper SHA-256: `de3e1fbb402bcc08b5403e1e876858b40dc0aeb985787916903f7be401eb665f`。
observer SHA-256: `a39620baa1bd92936b62c54db18c835b15612b8907afdec30d8a34224a80f641`。
実行済みjob SHA-256: `1251c08ebc349dcc75c1922b597a23d50ce5eedab9d86bab6eae7be91e11b88b`。
final state SHA-256: `2c5d7a1c638786836556b25a6a46a77c9526d28fdd0817e77315fd595909b7ac`。
final PNG SHA-256: `81c50053506eb7c645929d773dd1dedf5cbb8ee46afdbf8188cf637d5ee65484`。

Rはrepo、Hは既存private bundle、Nはnative-suite-v1、Lはclear_green_land、Pは既存Magic SAVE証拠、Wは今回の保存証拠root（`acceptance/`を含む）とする。

```bash
python R/tools/unit9_magic_endpoint_contract_replay.py --verify-only \
 --rom N/target.sfc \
 --mage-state H/states/magic/mage_approach.mss \
 --mage-ram H/states/magic/mage_approach.ram \
 --parked-ram L/final.ram \
 --return-input-ram N/return_held_a/setup.ram \
 --return-final-ram N/return_held_a/final.ram \
 --return-trace N/return_held_a/trace.tsv \
 --save-evidence P/report.json \
 --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner \
 --work W
```

`--return-final-ram`と`--return-trace`は対で省略可能、`--save-evidence`も省略可能。省略した旧証拠は再検査されない。新規再現は`--verify-only`を外して空のWを指定すると、この同じ1本だけを実行する。今回portable化では実行していない。public JSONには論理ファイル名とhashのみを記録し、private絶対path・ROM/state/runtimeのbytesは公開しない。

## 限界

限定fixture1本の承諾確認であり、通常到達・通しstory・全actor演出・他入口/party/中断・production配置・Unit9全体PASSではない。既存SAVEの非ゼロ診断は元checkpointのまま残る。Unit10は別途明示承認。font、音楽、採用済み逃走方針を変更しない。
