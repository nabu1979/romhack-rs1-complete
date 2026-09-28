# 曲30：原版SFC driverによる最初の4声試聴版

Manufactured: 2026-09-27 (UTC); documented/published: 2026-09-28  
Starting main: `9a38499d83de41774c459983e21a610fbb3fe852`  
Publication base: `8eba487f1c5ab3ae09626ec336bd196c433d58ab`（中断中の別作業更新を保持）

## 到達点と停止境界

**承認済み4声baselineを原版SPC700 driver・BRR・DSP経路で128秒再生し、WAVとSPCを作成した。暫定版・ユーザー試聴待ち。** 今回の製造目標は達成したが、Unit 5全体の最終PASS、最終採用、ゲーム内統合を意味しない。ユーザー試聴前の追加調整・8ch化・イベント統合・Unit 10へは進まない。

方針は `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md` に従う。WSC waveform/envelopeを直接逆変換する旧方向を採用せず、既存のWSC parser・音符/休符・loop・duration分割・ROM同定・容量確認を再利用した。共通曲比較の全面的なやり直しはしていない。

以下の数値は再現試験の確認事項、音色以外のcontrol選択は今回Workの技術的選択であり、恒久仕様の追加承認ではない。

## 実装設計

| 項目 | 今回の選択 |
|---|---|
| 4声 | 元のWSC ch0–3のみ。追加音符・追加声部なし |
| program | ch0=`06`, ch1=`21`, ch2/ch3=`20`（16進） |
| pitch | WSC code + `14/38/2/2` を `octave*12+key` に符号化 |
| duration | source tick ×2。原版音長表の最少token分割を再利用 |
| tempo | `AE 3962/4015/4069/4096` → `D2 168/170/173/174` |
| volume | 基準 `120/165/105/115`。WSC `9F` 値を各声の基準 `7/8/9/9` に対する比率で反映・整数丸め |
| pan | `64/80/32/100`、原版Battle 2のlead/ostinato/harmonic役割を参照 |
| echo | ch0/2/3有効、ch1無効。volume60、feedback70、FIR0。Battle 2由来 |
| ADSR / tuning | program06はbootstrap、20/21は原版sample tableを変更せず使用 |
| articulation | 原版volume envelope `F4 00`。duration分割はtie、明示的WSC `A1` の同音同音量継続もtie |
| loop | 導入2106 SFC ticks、loop8424 ticks、全4声同じ。`F1`で原版のback edgeを実行 |
| 試聴 | 原版driverを起動し、発音前の状態をSPCへ保存。保存SPCを再読込してWAV化 |

WSCのwaveform番号、envelope/pitch-table番号をSFCのprogram/ADSRへ機械的に転記しない。`82/8F/94/95/9D/9E/AB`のハードウェア制御は今回の音色復元先では直接再現せず、上記の原版SFC音色・ADSR・articulationを使う。相対音量`9F`、相対tempo`AE`、確認できた持続`A1`は保持した。この音響選択の聴感上の採否は未確認。

`A1`の次がrestの場合は持続させない。原版WSC処理もrestでenvelope stateを消す。連続同音を一律に結合せず、確認済み`A1`境界に限定した。公式noteの順序・長さは変えていない。

## 今回訂正した原版符号とpitch解釈

旧構造試作とそのconsumerは、rest/tieを逆に扱う同じ誤りを含んでいた。

- 正しいRS1のnote codeは`00..B3`、**rest `B4..C2`、tie `C3..D1`**。
- SPC `$0CC4`の先読みが次の`C3..`でgate保持flagを設定する。
- 原版driverで人工列「note192→tie192→rest192→note192」を実行し、発音2回、tie前のKOFFなし、rest前のreleaseを確認。
- 旧byte consumer同士の一致だけではこの取り違えを検出できなかった。SFC部分の旧「原版符号確認済み」主張を訂正する。WSC parserの確認事項は影響しない。
- `song30_representability.py`を訂正して再実行。構造試作は同じ3,487 bytesだがhashは `202e1b8984a35140b5c03beaf85d37309a7bba84a2d107d00b35f5a24f9064a8`。
- 旧hash `59283603569c409822bf9d1dd1eee30988cb41ed5abdb28956fa6f166688614d` は誤った符号の歴史的試作を指す。現在の再生入力に使用しない。

承認済みpitch補正は**sequence側のoctave/key値**。原版driver `$0A8D` はそこから10を引いて内部indexを作る。従ってCPU実行時の比較値は `WSC pitch + approved offset - 10`。Battle 2の原版実行を限定的に確認してこの座標系を切り分けた。+10を余計に加えない。

## 実時間

WSC原版song開始処理 file `$340647..$34064A` はtiming word `$0474`を4096に初期化する。VBlank handler設定 `$3F1B95`、handler `$3F1C40`、music call `$3F1CB7` とscheduler `$340F78..$340FA4`を確認した。

名目frame周期は `159*256/3072000 = 0.01325 s`。このclock定義の補助資料は [libretro beetle-wswan](https://github.com/libretro/beetle-wswan-libretro/blob/master/libretro.c) および [Wonderful system definitions](https://wonderful.asie.pl/doc/libws/group__system.html)。今回WSC通常ゲームの実測音声を新規取得したわけではない。

SFC原版はtimer0 target `$24`、timer周期4.5 ms。tempo accumulatorのoverflowで音楽tickを進めるため、tickの平均は `0.0045*256/tempo` 秒。source durationを2倍するので、tempoは `round(2*0.0045*256/0.01325*AE/4096)` とした。音長を切り捨てず、tempoだけ整数量子化する。

| 境界 | 原版SFC実行（ch0・先頭から） | WSC連続時間換算 |
|---|---:|---:|
| 導入終了 | 14.025259 s | 14.025087 s |
| 初回loop復帰 | 69.924435 s | 69.948868 s |
| 2回目loop復帰 | 125.827923 s | 125.872649 s |

全発音境界のSFC計算値との差は最大4.67 ms、WSC連続時間換算との差は最大51.15 ms。WSCのframe単位の量子化と開始phaseはこの連続時間基準とは別であり、実機間のsample精度一致を主張しない。今回のtempo整数化の量子化誤差は128秒の試聴範囲で上記の範囲に収まった。

## sequence / SPC RAM / 転送条件

| 範囲（終端含む） | 用途 | bytes |
|---|---|---:|
| `$2000..$2DEB` | 曲header + sequence + controls | 3,564 |
| `$2DEC..$2FFF` | 未使用の曲領域残余 | 532 |
| `$3000..$47FF` | 原版bootstrap固定sampleブロック | 6,144 |
| `$4800..$587C` | program20、原版sample ID1 | 4,221 |
| `$587D..$6599` | program21、原版sample ID8 | 3,357 |
| `$C000..$E7FF` | 原版echo buffer、EDL5 | 10,240 |

3,564 bytesには16-byte headerとすべての今回controlを含む。trackごとのbytesは480 / 1376 / 697 / 995。追加の繰返し圧縮は不要だった。

sequence SHA-256: `ca6dc9015cdeb2b1a45e3d0a1aa275e0d59c3da68d17ef44bea167d128bc25fe`

原版音色のdynamic directory `$1F80`、tuning `$1E60`、ADSR `$1EC0`へ原版tableと同じ形式で登録する。原版Battle 2 sample assignmentの先頭2件を使用し、残りの不要な5 sampleは本試聴版へロードしない。program06はbootstrapに元から存在する。

原版sequence転送先 `$2000` と16-bit lengthで収まる。dynamic BRRは合計7,578 bytes、使用2 entry分は **directory8 + tuning2 + ADSR4 = 14 bytes**。directory/sampleは曲領域の3,564 bytesに含まない。後続の原版bootstrap領域やechoとの重複はない。

今回の独立再生は、ROMからbootstrap/sample/sequenceをSPC RAMへ事前配置し、原版のport command開始経路を実行する。start commandには既存music ID`15`（16進）をfixture内部で用い、転送要求をzeroで終了する。原版RS1 driverの音符・control・loop処理は変更していないが、**65816による全payload転送・ゲーム内曲ID30選択は試験していない**。このSPC fixtureをゲーム統合済みROMと呼ばない。

## 実再生検証

再生環境は [libgme](https://github.com/libgme/game-music-emu/tree/f68963b1de0633149b05732113d3c3113c6f63a1) のSnes_Spc CPUとfast DSP。pin済みsourceから外部ディレクトリにbuildする。original RS1 machine code、BRR、ADSR、pitch、pan、echoの処理を通す。CPU/DSP instrumentationは観測用で、game driver bytesを書き換えない。

fast DSPは実機の全cycle特性を保証するものではない。原版CPU/DSP経路の独立再生と、SNES全体/Mesen/実機でのゲーム統合検証は区別する。

- 保存SPCを再読込して128秒再生。全4声で2回のloop復帰後まで到達。
- 原版CPUのduration/opcode/cursorと期待列: **4,933 segments、差異0**。
- 原版CPUの内部pitchと期待値: **2,201 attacks、差異0**。
- DSP KONは期待attack数と一致。**1,927 tie境界**について先行KONから境界まで不要なKOFFなし。人工duration分割と`A1`継続で再アタックを増やさない。
- DSP source number `06/21/20/20`、ADSR `FF E0 / FF EF / FF E0 / FF E0`、echo mask`0D`を確認。pitch wordは14-bit範囲内（各声最大10268/8160/3976/2978）。
- 原版共通driver `$0800..$1B02`、固定sample `$3000..$47FF`、dynamic sample `$4800..$6599`は再生後もbyte一致。
- WAV: 32 kHz、16-bit stereo、128秒、peak13402、clip sample 0。追加normalize/fadeなし。
- 別のsystem libgme C APIでも保存SPCを読み込み128秒発音。独立したcontainer利用の確認であり、異なるDSP設計との比較ではない。プレイヤーのfilter/gainによりPCMは異なる。
- 原版Battle 2を変更なしで32秒起動し、8ch発音を確認（12秒では休符中のch6が未発音のため32秒へ延長）。
- 改変したpitch opcodeをnative trace検査が拒否。人工tie/rest試験を含む追加4検査PASS。
- pinned backendを再download/buildして再生成したsequence/SPC/WAVはbyte一致。
- 訂正した従来probeも4ch / 2624 WSC音符/休符一致、negative checks6件PASS。

音切れの機械的検査は上記KON/KOFF境界の範囲。人間の聴感評価、音量バランス、実機の出音はユーザー試聴待ち。未聴取の音質を「問題なし」と認定しない。

## 既存曲への影響と保存範囲

入力ROM、既存曲、共通driver、sample本体を変更しない。統合済み9/23 ROM状態も更新していない。この独立SPC製造方式には既存ゲームへの変更箇所がない。将来の統合hook・転送・曲選択の回帰試験は別工程。

GitHubへ保存するのはbuilder、検査、aggregate evidence、hash、再現手順、状態。ROM、完全IR、sequence binary、raw trace、SPC、WAVはcommitしない。試聴WAV/SPCはユーザー向け成果物として別途提供した。hashは今回の暫定成果の同定であり、恒久仕様ではない。

再現手順と次回境界: `checkpoints/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md`。

## 保存した再現証拠

- `research/evidence/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.json`: 音声/sequence hash、配置、全4声のCPU/DSP・tempo比較。
- `research/evidence/SONG30_NATIVE_BACKEND_2026-09-27.json`: libgme revision、依存source hash、compiler、bridge hash。
- `research/evidence/SONG30_NATIVE_CHECKS_2026-09-27.json`: 人工gate試験、原版Battle 2、異常入力、別APIによるSPC再生。
- `research/evidence/SONG30_REPRESENTABILITY_CORRECTED_2026-09-28.json` / `SONG30_NEGATIVE_CHECKS_CORRECTED_2026-09-28.json`: rest/tie訂正後の従来probe。旧JSONは歴史的記録として保持する。

現在のWORKFLOWでは常設GitHub Actionsは廃止済み。今回の検証はWork内で明示実行し、workflowは追加しない。

## 試聴結果の後続判断（2026-09-28）

ユーザーがこの4声曲の現行試聴結果を「曲は完璧、これ以上はない」と明示評価し、音楽的結果を採用した。User decision and Unit 5 exit scope are documented in `checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md`. The native replay observations above remain independent technical facts; no full-game test is implied.
