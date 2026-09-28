# 曲30：一次ROMの構造確認とSFC音符列の表現試験

Date: 2026-09-27  

> **Successor note (2026-09-27):** The WSC parser evidence remains valid. A later native-driver test found the SFC rest/tie inversion described in the correction below; do not treat the original SFC byte-consumer agreement as native validation. Its final resume guidance about directly continuing WSC waveform/envelope/pitch mapping is superseded by `docs/design/SONG30_SFC_UPCONVERSION_POLICY_APPROVED_2026-09-27.md` and `checkpoints/SONG30_SFC_UPCONVERSION_BASELINE_2026-09-27.md`. Shared SFC/WSC battle-track comparison established that WSC waveform numbers are not invertible SFC instrument identities.

Starting main: `09b30a345bf3e89f530412138d647a85f3f8b5c7`

> **訂正（2026-09-28）:** 原版RS1ではrest=`B4..C2`、tie=`C3..D1`。旧builderとconsumerの共通誤りにより逆の符号を確認済みと記した。toolを訂正し、人工列の原版CPU/DSP試験と従来probe再実行で検証した。WSC側は影響なし。旧core hashは歴史的誤符号の試作を指し、再生入力に使わない。訂正後も3,487 bytes、hashは `202e1b8984a35140b5c03beaf85d37309a7bba84a2d107d00b35f5a24f9064a8`。現在の実driver試聴版は別の3,564-byte列。詳細は `research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md`、訂正後証拠は `research/evidence/SONG30_REPRESENTABILITY_CORRECTED_2026-09-28.json`。

## 結論と適用範囲

**単位5の部分成果。単位5全体は未完了。**

今回確認したのは、WSC曲`0x30`の命令境界・音符/休符・即時状態更新・ループ構造と、SFC原版形式による音符列の構造的な表現可能性である。

- WSC原版のパーサーを独立した16-bit x86 CPU fixtureで実行し、4トラック、2,624音符/休符、199,129命令の試験が完了。モデルとの読み取り列・音高コード・音長・ループ位置・指定した即時状態の差異は0。
- 4トラックすべて、導入1,053 source ticks、ループ4,212 source ticks、初回終端5,265 source ticks。
- source ticksを2倍したSFC音符/休符/タイ/オクターブ/ジャンプの構造試作は、8トラック分の16-byte header込みで**3,487 bytes**。
- 原版の曲転送先はSPC `$2000`。bootstrapには`$3000..$47FF`を占有する別の6,144-byteブロックがある。従ってこの配置を維持する場合、今回測定した曲領域候補は`$2000..$2FFF`の4,096 bytesであり、構造試作の残余は**609 bytes**。
- この609 bytesは**曲完成後の余裕ではない**。テンポ・音色・音量・エンベロープ・変調などを含めたサイズは未測定。

SFC試作は音楽として再生確認していない。音色や表情命令を省いた試作を採用曲として扱わない。原版ROMの変更、曲選択への接続、最終実装は行っていない。

## 一次資料の同定

添付ZIP内部のROMを直接読み、既存`ROM_INVENTORY_CORE_2026-09-11.json`と照合した。

| ROM | Size | SHA-256 |
|---|---:|---|
| SFC Rev.1 | 1,048,576 | `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` |
| WSC | 4,194,304 | `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` |

両版とも完全一致。新しいprobeはsizeとSHA-256の両方を必須条件にし、不一致入力を拒否する。

旧decoderのbyte-token roundtrip結果は既存の確認済み範囲として継承した。旧Work会話・ChatExportの再調査は行っていない。

## WSCの新しい確認事項

### ROM位置とループ

曲ポインターはfile `$3400D8`、曲ブロックは`$330000..$330C3B`（次曲境界まで3,132 bytes）。4トラックは旧資料と一致する。

| Track | Start | Parsed end (exclusive) | Tokens | 音符/休符 | 導入 | Loop | CPU試験の音符/休符 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | `$000D` | `$01B8` | 219 | 186 | 1,053 | 4,212 | 363 |
| 1 | `$01B8` | `$05D2` | 526 | 503 | 1,053 | 4,212 | 911 |
| 2 | `$05D2` | `$0878` | 343 | 294 | 1,053 | 4,212 | 506 |
| 3 | `$0878` | `$0C3B` | 486 | 463 | 1,053 | 4,212 | 844 |

Track3の宣言上限に残る1 byteは今回も音楽命令として解釈しない。

`9B`は自身を指すtrack-relative cursorを`channel+38`へ保存してから1 byte進む。`A5`はその保存cursorへ戻る。従ってループ時は`9B`自身が再実行される。各トラックの`A5`直後の`80`は、この正常ループでは到達しない。

### 使用命令と原版handler

以下のhandler offsetは**ROM file bank `$340000`からの相対値**。旧decoderのWSR表記`F000:xxxx`を、そのまま本試験のCSまたはROM file offsetとして流用しない。本fixtureのCSは`4000`。

| Opcode | Handler offset | 確認した作用 |
|---|---:|---|
| `80` | `$185A` | 停止handler。今回のループ中は実行されない |
| `82` | `$196A` | waveform indexを`+2E`へ設定し、選択波形を読み込む経路 |
| `8F` | `$1AD9` | `+05`へpitch-table indexを書き、flag04を有効化 |
| `94` / `95` | `$1B6C` / `$1B77` | flag04の有効化 / 解除 |
| `9B` / `A5` | `$188F` / `$1BD2` | sequence cursorの記録 / 復帰 |
| `9D` | `$1BFE` | 同じoperandを`+0E/+0F`へ書く |
| `9E` | `$1C0F` | 同じoperandを`+10/+11`へ書く |
| `9F` | `$1C20` | operand下位4bitを両nibbleへ複製し`+0C`へ書く |
| `A1` | `$1C64` | flag08/10を立て、次のnote処理の状態リセットを抑制する |
| `AB` | `$1D1E` | operandから変換した値を`+34`へ書く |
| `AE` | `$1D41` | 16-bit operandをglobal timing word `$0474`へ書く |

`9D/9E`の参照先は、後段`$167E..$17DD`で左右nibbleのenvelope-table経路に使用される。SFCのADSR命令との同値性を示したものではない。`9F`を単純な左右位置変更と扱うのも不十分で、実際には同じ値を両側へ設定する。

曲が選択するwaveform indexは`1`と`3`。原版waveform tableはfile `$344A4E`、各16 bytes。raw waveformを成果物に埋め込まずhashをJSONへ記録した。これらの番号はSFCの楽器番号と同じ意味ではない。

`AE`が書く値は`3962 / 4015 / 4069 / 4096`。tick scheduler `$0F78..$0FA8`は加算結果の上位nibbleの変化を検出する。音符のdurationをミリ秒やBPMへ換算するには、このschedulerの実際の呼出し周期と初期状態も必要であり、今回は換算していない。

### CPU fixtureの検証境界

Unicorn `2.1.4` / x86 16-bitで、原版ROM bytesを次の配置に置いた。

- code/data bank `$340000..$34FFFF` → fixture memory `$40000..$4FFFF`。
- song bank `$330000..$33FFFF` → fixture memory `$20000..$2FFFF`。
- CS=`4000`, DS=SS=`0000`, SI=`0240`, SP=`F000`、RAMは初期zero。
- track selectorを`$0444`へ設定。
- 原版parser `$1107`へ入り、note処理終了直後の`$1218`で停止。
- duration waitと後段envelope/synthesisを省いて、次のnoteへ繰り返す。
- 2回目の`A5`読取り直前で最終停止。最初の`A5`は原版CPU処理で実際にback edgeを通る。

比較対象はfetch offset/raw、音符のpitch code、duration、累計source ticks、cursor、stack、およびchannel fields `00,04,05,0C,0E,0F,10,11,2E,34,38,39`とglobal `$0474`。

**これはゲーム全体やMesenの再生試験ではない。** 通常ゲームの入力・savestate・割込み・音声出力を試したと報告しない。通常ゲーム試験に進む場合は、現環境で共通試験ゲートを改めて満たす必要がある。

## SFC原版から確認した表現と配置

- bootstrap header: file `$020602`, size `$1303`, SPC destination `$0800`。
- 音符デコード: SPC `$0A56`。opcodeを15で割り、余りで音長表を読む。
- 音長表: SPC `$19F4`, file `$0217FA`。
- command dispatch table: SPC `$1930`; 引数長表: `$198C`。
- `EB`: octave setter `$0F31`。
- `F1`: absolute sequence jump `$100F`。
- note code `00..B3`、rest `B4..C2`、tie `C3..D1`。初稿はrest/tieを逆に記していたため上記訂正を適用する。
- main CPU file `$0201D4`が曲転送先`$2000`を設定する。
- bootstrap file `$022AC5`のblockがSPC `$3000..$47FF`へ6,144 bytesを転送する。`$4800`まで曲領域として使えると解釈してはならない。

原版音長表は`192,144,96,64,72,48,32,36,24,16,12,8,6,4,3`。

曲30の実使用26種類の音長のうち、同じtick単位の加算では`5`だけ表せない。2倍すると、実使用音長はすべて原版音長の和で正確に表せる。この性質の確認に合わせ、今回の構造試作では2倍を使った。

## 構造試作の測定

Workが今回の測定用に選んだ方式であり、承認済み恒久仕様ではない。

- source tick ×2。
- 音長は最少token数の分割で表す。同数の場合は長い音長を優先。
- 長いnoteの続きはtie、restの続きはrest。
- SFC内部pitch indexをWSCの数値pitch codeに一致させる。**音響上の絶対音高やチューニングが同じという意味ではない。**
- octave変更には2-byte `EB`を使用。loop入口ではoctaveを再設定できるようにする。
- `F1`でloop labelへ戻す。
- headerの4未使用trackはzero。

| Track | 構造試作bytes |
|---|---:|
| 0 | 480 |
| 1 | 1,357 |
| 2 | 614 |
| 3 | 1,020 |
| Header | 16 |
| **合計** | **3,487** |

SHA-256: `59283603569c409822bf9d1dd1eee30988cb41ed5abdb28956fa6f166688614d`

別のbyte consumerで試作列を再読出しし、source由来のnote onset、duration分割、初回/2周目のloop、branch範囲を検査した。初回10,530 ticks、loop8,424 ticksで各track一致、差異0。これは**構造モデルによる検査**であり、SPC700原版CPUまたはDSPでの再生検証ではない。

609-byte残余は上記方式に対する値。最小サイズであるとの証明はなく、octave up/downや繰返し圧縮による縮小可能性も今回の結論へ織り込まない。

## 検証・再現

- identified ROMで主probe: PASS。
- raw token roundtrip: 4/4 PASS。
- 原版WSC parser / model: 4/4 PASS、2,624音符/休符、差異0。
- SFC構造列の再読出しと2周目検査: 4/4 PASS。
- 正常試作1件 + 不一致ROM2件 + 破損試作3件: 6/6 PASS。
- 不一致ROM、音長の改変、loop宛先の改変、未許可commandを拒否。

```sh
python -m pip install unicorn==2.1.4
python tools/song30_representability.py \
  --sfc /absolute/path/to/sfc.sfc --wsc /absolute/path/to/wsc.wsc \
  --summary /tmp/song30-summary.json
python tools/check_song30_representability.py \
  --sfc /absolute/path/to/sfc.sfc --wsc /absolute/path/to/wsc.wsc \
  --output /tmp/song30-negative-checks.json
```

主probeに`--private-output /absolute/path/outside/repository`を追加すると、完全IRと構造試作をローカル再生成できる。これらは著作物の楽曲情報を含むためGitHubへcommitしない。出力先がリポジトリ内の場合は拒否する。

保存した限定的証拠:

- `research/evidence/SONG30_REPRESENTABILITY_2026-09-27.json`
- `research/evidence/SONG30_NEGATIVE_CHECKS_2026-09-27.json`
- `tools/song30_representability.py`
- `tools/check_song30_representability.py`

初期のprobe作成時にSPC RET tableへ不要な`+1`を加える誤りと、destination anchorを2 bytesずらす誤りがあった。どちらも原版bytesを検査するassertionで失敗し、修正後の版を再実行している。失敗版を確認済み成果には含めない。

調査補助として[VGMTransのAkaoSnes source](https://github.com/vgmtrans/vgmtrans/tree/33673176917c122627d4c317b69130c4ffbdffcc/src/main/formats/AkaoSnes)でSFC側の候補を絞り、上記位置と命令は添付SFC ROMで照合した。補助資料の実装自体を公式仕様の根拠として扱わない。

## 残課題と次回の開始位置

次回は**同じ単位5の音響制御の対応付け**を継続する。

1. WSCの実tick供給・初期tempoと、SFC timer/tempo accumulatorを対応付ける。2倍tick案の実時間誤差を測る。
2. waveform1/3、envelope table、`A1`の持続、pitch table1と`AB`の後段効果を必要な範囲で追い、SFCで表現する方法を検証する。
3. 音色・表情・tempoを含む全command変換後の実サイズと転送条件を測る。
4. 必要な独立再生試験、既存曲への影響確認を行う。

SFC原版共通driverの変更が必要と判明した場合は、対象曲に限定できる方法と原版曲への影響を評価する。未承認の原版挙動変更や音楽的な簡略化を採用しない。

**次回推奨: GPT-6 Astra / High。** 実時間・波形・envelope・pitch変調という異なる処理を統合し、再現性と変更範囲を判断する必要がある。確認済み変換規則が揃った後のbuilder製造はSolを再検討できる。
