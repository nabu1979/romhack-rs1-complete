# Unit9 — Magic B8=2/3 native menu SAVE / reset / title LOAD

2026-10-04。**限定機能PASS。Unit9継続中、Unit10の最終実装開始は別途明示承認。**

## 結論

B8=2の承諾後系統とB8=3のnative船帰還後系統について、それぞれ原版SFC対照を置き、通常Yメニュー→セーブ1→「はい」→console reset→タイトルLOAD→セーブ1→「はい」を確認した。

- persistence本試験4実行：stage2/3 × target/original、各1回の実SAVEと実LOAD。
- 保存メニューの前後6 preview LOAD、タイトルの3 preview LOAD、選択確認後の実LOADを区別。各実行のLOAD_ENTRYは計10回、reset後4回。
- target/original 2組、SAVE_RETURN1＋LOAD_RETURN10の計22境界でCPU/live stack/その他WRAMとSRAM一致。差は列挙した使用済みstack12〜18bytesのみ。
- checksumはstage2=`392C`、stage3=`01DF`、両方`CDCD`。各SAVEのSRAM write callbackは5094回で、全てreset前の原版SAVEコード。
- B8/B9=`2D`/`3D`、common inventory62records＋reserved4bytes、1名party全装備、論理map/位置、AD/BF、vehicle recordsを保持。WRAM`1000:11FC`全体が保存slotへserializeされ、実LOAD_RETURNで完全復元された。
- 非選択slot2/3は不変。SAVE_RETURN時SRAM＝実LOAD_RETURN時SRAM＝最終field時SRAM。
- stage2/3それぞれfile-list B中止と確認「いいえ」、計4実行でSAVE0・SRAM書込み0。
- 実LOAD後のfield/scope/context終了と、通常Yによるmenu再開→B終了を両stageで確認。stage2の早いY入力は無視されたため、同じLOAD結果から待機を延ばした1回の対照で確認した。
- discovery/normalization/controlを含む計22 native processesはexit0。最終complete report/payload verify-onlyとPython構文検査PASS。

ROM変更・追加allocationは0。2MiB、SHA-256 `2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7` を維持する。未初期化読込み診断は残り、診断ゼロ／全体回帰PASSではない。

## 正本と入力identity

- base commit：`8bc8472e01ea08d03080cac01747c3a9b5d6cd56`
- checker/replay：`tools/unit9_magic_menu_save_replay.py`
- 既存read-only観測器：`tools/unit9_native_menu_save_probe.lua`
- machine evidence：`research/evidence/UNIT9_MAGIC_MENU_SAVE_2026-10-04.json`
- checkpoint：`checkpoints/UNIT9_MAGIC_MENU_SAVE_2026-10-04.md`

識別値：

- SFC Rev.1：`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`
- target：`2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`
- source2 accepted_field：`fd5d1ddb48b13f96486ab589bd879c0263011fcfd60bfc270a6a148013791638`
- source3 native return9 final：`32225d10a182429006be63ac849ed53b3e52b81afade01360148acc05e6b2951`
- source2通常会話終了後field：`0981735086c80ab98f54641d4c495c0c82fc976770ed95a788a1f1da3f5badc9`
- MesenCore：`177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7`
- runner：`024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96`

既存観測器upstream Git blobは`bba9c7b2f85fdccdb979e3dfab7f975eb5d70bd2`、SHA-256は`eca3f57c6c5fb66693c6a42b331d749a1eb2c0ec507f21822e73b7e7a790df14`。実行copyは末尾LFを1個追加しただけで、SHA-256 `d2cc9638bbd8abdce9a8e995a509ec5b6221ed15bb2ed8ee00f6f2036a407bf8`。repo側の既存観測器を変更する必要はない。新replayはこの差を明示して同じ実行bytesを生成する。

取得したtool群はpartial dependency snapshotであり、完全cloneではない。ROM/runtime/savestate/raw RAM/SRAM/screenshotsはprivate execution outputのまま保持し、公開資材へ含めない。

## source2の重要な訂正：clear pixelsはquiescenceではない

source2はpredecessor `4164eb...` 上の実承諾由来で、B8/B9=`2D`、62records空、AD/BF=0、mapF9/75:4A。restore直後は画像がclearでscope/depth/mode=0だったが、次が残っていた。

- `180A=0004`
- `18F0=02D0`
- `18F6=C1`
- `18F7=03`

Yより前のframe20で原版魔術師会話が始まる。したがって旧`magic_save1_target/original`のsaves0をmenu SAVE失敗・成功の証拠に流用せず、このstateをquiescent fieldとも扱わない。

今回のnormalizationはmemory/PC/cursorの変更ではなく通常入力だけ。

1. 初回preflight75frames（Y30–31）で、既に原版会話に入ることを記録。
2. B30–31/B90–91、Y210–211を含む300frameの限定観測でも原版会話が続く。
3. 原版会話のBページ送りを960framesで停止。3択ではBで閉じず、選択を強制しない。
4. 既存stage2回帰で確認済みの第2選択「めざめさせるほうほうは？」へ通常Down30–31/A90–91。以後Bでreplyを進め、native `01:C0DA` NPC_RETURN frame210の後60frames無入力で終了。
5. `180A=0`、`18F6/F7=0/0`。通常Yでnative menu表示を確認してからSAVE本試験へ進む。

空のcommon inventory、装備、B8/B9、AD/BF、論理map/位置は不変。一方、原版会話・経過時間による次の永続領域差は隠さず保持した。

- `7E:1133`：`75→7F`
- `7E:1134`：`49→7F`
- `7E:116B`：`01→04`
- `7E:119E`：`01→02`

同じ開始状態・同じ通常入力の原版SFC controlsで全`1000:11FC`最終bytesが一致した。read-only write observationsでは前2bytesのwriterは原版`01:C43D`、116Bは`01:C455`。native actor-table coordinates/flagsの処理であり、callbackが返すbus addresses `01:1133/1134/116B` はWRAM mirrorとして記録する。119Eのwriterは`00:857E`、原版elapsed-time field。静的にはF5 countdownの`0E10` reloadと`3C`での119F carryを確認したが、本報告では表示単位を断定しない。

source2-normalizedを両ROMの共通開始条件とし、上のnormalizationを「SAVEそのものが変えた状態」と混同しない。

## source3の系統と限定条件

source3は今回のnative船A接触→9石返還→0072帰還で得たstate。ただしその試験は歴史的人工B8=2の船探索stateから始まり、初期inventoryは53recordsの`01,count1`＋9空きと明示設定されている。

SAVE開始時はB8/B9=`3D`、map15/42:4E、AD=8/BF=0、inventoryは53filler＋`26/E0/E1/E2/E3/E4/E6/E8/E9,count1`。空bagではない。source2承諾からsource3帰還までの通しstoryを証明するものではない。

## SAVE/LOAD手順と比較条件

mainの通常入力：Y30–31、Right180–181、A240–241、file選択A420–421、Yes A480–481、完了dismiss A540–541、B600–601/B660–661、reset750。タイトル側は既存観測器の通常入力のみ。

両sourceのSRAMは、SAVE前にslot1だけがchecksum/CDCDとも有効。従ってタイトル初期選択はslot1であり、`cfg.slot=0`は追加Rightを0回という意味。保存先番号を表すものではない。SAVE_ENTRY A low=0、最終LOAD_ENTRY A low=0、実LOAD_RETURN A low=FFを別々に確認する。

native SAVEは`00:8652`。targetのSAVE bytes `00:8652..8796` は原版と一致。LOAD先頭`00:8797..879B`には既存の`JML20:8600+NOP`があり、その5bytesを「原版と同一」と誤記しない。続く`00:879C..8878`は原版一致。

slotは各A00bytes、base0000/0A00/1400。checksumは`0000:09FC`のlittle-endian word sum、保存値`09FC:09FE`、終端`09FE:0A00=CDCD`。

強いserialization条件：

`slot1[0800:09FC] = SAVE_ENTRY.WRAM[1000:11FC] = actual LOAD_RETURN.WRAM[1000:11FC]`

この中にB8/B9、AD/BF、全inventory、vehicle records/coordinates/flagsを含む。論理mapはraw15E0ではなく`word(15E0)&0FFF`、位置は100B:100D。装備はparty count119Dに対して各memberの45+80n:63+80nを比較し、今回は1名。

各境界のCPUはPC/A/X/Y/P/D/DB/SPを比較、live stackはSP+1:2000、その他全WRAMは一致。許容差を広いunexplained transient領域へ拡張せず、使用済みstack各address/target/original値をJSONへ列挙した。

## cancelとLOAD後操作

各stageでfile-list B中止、確認画面Down→A「いいえ」を実行。前者LOAD previews3、後者6、どちらもSAVE_ENTRYなし・SRAM write callbackなし・SRAM/所持品/進行保持。

LOAD後のstage3はY30–31→menu frame160→B210–211→closed field。stage2の同じ早いYはmenuを開かず、closed fieldのままだった。この試行を成功と数えず、同じ実LOAD結果からY150–151まで待ち、menu frame280→B360–361→closed fieldを確認した。これは1回の理由付きsettle対照で、Y/Aの無差別反復ではない。

## 診断とclaim境界

22実行の未初期化読込み診断数：

- stage2_slot1_target/original：30/30
- stage3_slot1_target/original：25705/25704
- stage2_confirm_no：25298
- stage2_close_choice_original：6628
- その他16実行：0

read-only writer観測を加えた原版normalization controlsでは0だったが、この違いから診断の原因や無害性を推定しない。機能上の限定PASSであり、全体回帰／診断cleanの宣言ではない。

既存観測器のawards/stores=0はSheryl helpersの観測。Magicのinline grant-start `21:E473`のcall countを測ったものではない。今回の「追加付与なし」は、demonstrated complete inventory/progress equalityに限定する。全ての未観測経路でgrant codeが呼ばれないとの一般化はしない。

未確認：accepted_field→船→帰還の連続story、全actor演出、他party/入口/中断、failed/corrupt LOAD、power-cut SAVE、曲30のゲーム内接続、production RAM/hook変換、全体回帰。font拡張、採用済み逃走方針再調査、曲30音調整を再開しない。

## 再現

既存private入力とruntimeを復元し、最新repoをR、既存bundleをH、今回native boat出力をN、新しい出力rootをWとする。

```bash
python R/tools/unit9_magic_menu_save_replay.py \
 --target N/target.sfc --sfc H/private/original.sfc \
 --source2 H/states/magic/accepted_field.mss --source3 N/return9/final.mss \
 --core H/runtime/MesenCore.so --runner H/runtime/mesen_sfc_input_runner \
 --work W
```

`--resume`は保存済みjob/source/observer/ROM/runtime identityを照合して再利用する。`--verify-only`は全reportとprivate payload hashesを再検査する。新replayは既存native observerからread-only normalizer/write-observer variantsを生成する。新ROMやhandoff bundleを作らない。

## 次の作業

この結果をproject正本へ反映した後、accepted_fieldから船帰還までの連続story導線を次の限定Unit9候補とする。直近の重要点は、source2ではscope/depth/modeだけでquiescenceを判定せず、pending original requestと実menu/歩行で確認すること。

推奨：GPT-6.1 Sol / High。既存fixtureと通常入力に基づくbounded route検証が中心で、未知の操作箇所だけ早期にユーザーへ画像付きで確認する。Unit10は別途明示承認。
