# シェラハ B案：WSC全画素保持の4:3補正 — 2026-10-07 JST

> 顔領域は後続の[初期WSC顔配列の復元](SFC_SHERAHA_ORIGINAL_FACE_2026-10-07.md)で更新済み。Bの胴体・縦補正・転送枠は現行にも保持する。本資料は顔修正前のB候補3e31f5e9…の検証記録。

## 今回の判断

本人は生成画像版の顔・脚周辺の変化を退け、「4:3表示でWSC版と同じ見え方にしたい」と指示した。WSC原画をそのまま使うA/B比較の後、「縮めると欠損だからBを採用する。ロムに反映してくれるかな」とB案を採用した。

生成画像版ROM `13d3e2f1d580733841381f5da7112f814d9e32a6d6d2762ed4e189b30ef1c772` は今回の採用版ではない。その検証記録は過去の観測として保存し、現行の画像選択をBへ更新する。画像以外のゲーム仕様・Unit10全体の採用判断は変えない。

## 元画素と変換

- 元のWSC画像88×112の透明な右端1列と下端1行だけを除いた87×111、9657色番号を原画とする。
- Bは87×130、11310色番号。`source_y=floor((2*y+1)*111/260)`、xは無変換。111行の全てを残し、19行を1回ずつ複製する。
- 原画9657画素はBから全数復元できる。横/縦の削除0、顔・衣装の再描画0、生成画素0、色番号の変更0。
- 承認済みBの色番号fileと全11310byte一致。SHA256 `b26422a1c95460ba1bed0cc6d88130e30509389aa843c02b567ee6ee57fd23c9`。
- strict 4:3（256×224を4:3に表示）の横倍率7/6に対し、縦の理想129.5pxを130pxに丸める。表示時の原画比率との差は約-0.3846%。完全なpixel一致や全く同じ寸法ではなく、全画素を残して全体を約7/6倍へ大きくする補正。
- `sheraha_wsc_b_sprite.py` は識別済み原版WSCの該当画像から直接再生成する。通常buildにPNG、生成画像、Pillow、前候補ROMは不要。既存paletteのWSC RGB444→SNES BGR555変換は不変。

## ROM差分

現行B候補は2MiB、SHA256 `3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b`。

- 転送canvas96×144、12×18tiles、6912byte。Bの不透明画像87×130を(0,13)へ置き、下1px、右9px以上を透明にする。元画像への描画追加ではない。
- 画像file offset `111000..112AFF`、palette `112B00..112B1F`。次の既存event `113100` まで1504byte空き。
- SNES画像SHA256 `ae67e0802e859205310bfe89c362f1929514fa44d9c855ecae1863033e7fdc71`。
- 前候補からの3operand変更：`10A045:10→12`（高さ）、`10A163:18→1B`（転送長）、`10A23F:A8→AB`（palette pointer）。既存guard/入口/制御flowは不変。
- 画像・palette配置・3operand・checksum以外の全byte不変。その他98owner block一致。原版1MiB領域の前候補との差はchecksum4byteのみ。103非重複範囲、拡張予約37508byte（+768）。
- 原版SFC/WSC、採用SPC、sourceから独立3buildが同一。6個のB専用testと比較checkerは通常/-OでPASS。既存source emission検査・138opcode caseもPASS。

## 限定runtime

SaveFix v2の通常SRAMを無変更でB候補へcold LOADし、通常会話→新しい戦闘を観測。別に、その同じROMで新しく作った会話前MSSを同ROMへ復元して確認する。old-ROM MSSからのcross-ROM復元をclean経路の代用にしない。

cold戦闘画面では6912byte read/write、3456word copy、全216VRAM tile、全8588不透明画素を確認。実canvas原点(56,39)、不透明bbox `(56,52)-(143,182)`。画面外への切れなし。4:3画像を実画素で確認した。画像全体をfit目的で縮めたり、顔だけを作り直したりしていない。

通常SRAM・6人party・酒場の重複NPC修正・能力/HP/術/装備・会話・4声戦闘曲は保持する。詳しいpaired-state/境界の結果は機械的証拠と最終追記を参照する。

## 留保

今回の対象はB案の忠実な変換、配置/転送、通常LOAD・同ROM-MSSからの会話と戦闘開始。全編、勝利/報酬、Magic全経路、全SAVE/LOAD・全戦闘の再回帰ではない。既存Unit10の人工入力・上側接触・旧診断等の限界を保持する。全体正式版の採用、公開ROM配布の意味にはしない。ROM、SRAM、MSS、原版WSCやruntimeのbinaryはrepoへ入れない。


## paired state と保持対象

B-ROM自身の会話前MSSからの同ROM再読込も診断0。MSS SHA256 `7f0cb473451f256a1fad17662b457b8b6049845dc5c996161929a2f234122972`。復元直後の全131072byte WRAM一致、SaveFix v2 SRAM全8192byte不変、party/save領域、field VM、private event領域を確認。酒場画面は旧候補/元WSC候補のcold-controlと一致する。動的状態の異なる旧MSSスクリーンショットを同一frame比較とは扱わない。

coldと同ROM再読込の戦闘画面は全pixel一致し、x152以右のparty/UIも旧候補/元WSC候補と一致。boss右端x143とparty OAM左端x152には9pxの空きがある。OAM range/time overflowはfalse。敵recordの差分はgraphic geometry2byteだけ。party battle records・context・musicは両controlと一致する。

native bitmap入口/復帰でsource側allocator終端Y=D700、actorのbuffer=BC00を観測し、必要な1B00byteと一致。全216tileの実VRAMはbyte1000を基点に行stride200hで置かれ、最後の画像byte337Fは次のBG tilemap4000より前に収まる。

専用trial ZIP `RS1_Complete_Sheraha_WSC_B_2026-10-07.zip` は819943byte、SHA256 `180db45cd4c22c022ffdbaf1ac183d1e6dc110512f65bfbf75f30f4d057129cd`。ROM、新しいpaired-MSS、同一SRAM、README、checksumsを含み、展開readbackで全member一致。過去archiveは変更していない。

### 実DMAの読取専用追試

追加の同ROM復元1走行でnative channel4開始を読取専用で観測した。18transfer×384byte＝6912byte、各12tile行を1回ずつ、WRAM `7F:BC00..D6FF` からVRAM `1000 + row×200h` へ転送した。最終byte337F。frame211..214でuploadが終わり、staging bufferの次用途への再利用はframe215からで、転送と競合しない。診断0、元のclean画面と全pixel一致。製品code・controller/gameplay条件の変更はない。

[元画素・build・3走行・DMAの証拠](../evidence/SHERAHA_WSC_B_4TO3_2026-10-07.json)。[再現手順](../../tools/unit10_production/README.md)。

