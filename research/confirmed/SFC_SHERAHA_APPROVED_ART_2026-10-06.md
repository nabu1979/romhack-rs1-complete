# 採用済みシェラハ画像のROM反映 — 2026-10-06

> 現行画像としては不採用・B案へ置換済み（2026-10-07 JST）。本人のROM試遊後、生成版の顔・脚周辺の変更を退け、WSC原画の全画素を残すB案を採用した。[現在のB案](SFC_SHERAHA_WSC_B_4TO3_2026-10-07.md)を参照。この文書の採用・検証表現は当時の履歴であり、現在の選択を示さない。

## 採用範囲

本人の「よし。今回案を採用する。ロムに反映せよ」に基づき、確認済みの生成案を既存Unit10候補へ組み込んだ。新たな画像生成・体型の再設計は行っていない。正式版全体の採用、全体回帰、公開配布の許可とは区別する。

## 画像と再現

- 採用PNG SHA256: `34ae0ac96e8854646a51e87d6d37651bd479da222446be6c39d6351212c9f774`
- 入力1059×1485、alpha非zero bbox `(0,16)-(1048,1485)` を87×122へ整数pixel-center最近傍標本化。元比率の高さ121.949…を122へ丸めるだけで、追加の縦横補正はない。
- alpha128未満を透明化し、既存SNES paletteの15不透明色へRGB二乗距離が最小の色で対応。同点は小さい色番号。補間・dither・新しいpaletteは使わない。
- 96×128転送枠、上6pxと右9px以上の透明余白。最終不透明bbox `(3,6)-(87,127)`、84×121。枠87×122と不透明bboxは区別する。
- canonicalな4bit色番号全12,288画素を `sheraha_approved_sprite.py` に保存。通常buildはPNGやPillowへ依存しない。元PNGがあれば別の変換auditで全画素を再計算できる。
- SNES 4bpp 6144bytes SHA256: `980b4619b21fa753a99f0ba47dca2f18f9174f34ce0463c30a2cc7d9a88812bc`

## 最小の実装変更

旧candidate SHA256 `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b`。
新candidate SHA256 `13d3e2f1d580733841381f5da7112f814d9e32a6d6d2762ed4e189b30ef1c772`、2MiB。

1. 画像 `111000..1127FF`、転送6144byte（12×16tiles）。従来の画像先頭を維持。
2. 同一32byte paletteを `112500` から `112800` へ移動。画像との重複を解消。直後は `112820..1130FF` の2272byte空き、次の既存eventは `113100`。
3. 既存scoped display helperの即値3byteのみ変更：`10A045:0E→10`（縦16tile）、`10A163:15→18`（転送長1800h）、`10A23F:A5→A8`（palette pointer）。入口・guard・分岐・ABIは同じ。
4. SNES header checksum/complementを再計算。

旧ROMからの差分4722byteは上記画像・palette・3operand・headerに限る。原版1MiB領域の旧候補からの差はchecksum4byteのみ。その他98owner blockはbyte一致。敵能力/AI・装備/術・会話event・石・Magic・4声曲30は変更していない。103非重複owner、拡張領域予約36740byte（旧候補から+768byte）。

## 検証済み

- 最新main sourceとの照合と旧候補の再build一致。
- 原版SFC/WSCと採用SPC・sourceから独立3build（通常2、Python -O 1）が全byte一致。
- 原画像の決定的変換、全4bpp再decode、余白/範囲、4異常source variantの拒否。5testを通常/-OでPASS。
- read-only比較checkerが全ROM差分・palette・owner hash・range・checksumを検査。通常/-Oで同一結果。
- 会話前fixtureから通常会話を経て新しい戦闘へ入り、旧MSSに格納された戦闘VRAMを表示しただけではないことをcopy観測で確認。
- 3072回のword copy、ROM `$22:9000..A7FF` の6144byte readとWRAM `$7F:BC00..D3FF` の6144byte write。画像全192tilesが最終VRAMに一致。
- 画面の不透明7582画素がROM decode＋実CGRAM色へ完全一致。最終canvas原点 `(56,47)`、不透明描画bbox `(59,53)-(143,174)`。切れ/欠損なし。
- 4:3表示はMesen239行bufferの有効行7..230を256×224へ取り出し、896×672へ最近傍拡大（横/縦倍率比7/6）。

### 配置に関する訂正

当初は上6px余白で旧画面の足元位置も保存できると推測したが、実際のnative配置では縦tile枠の拡大に応じて原点が8px上がる。旧不透明bboxは `(56,55)-(143,166)`、新画像の下端は8px下がる。新画面は全体が表示され、味方の列と重ならない。旧の画面足元位置が不変とは主張しない。形状・比率と、画面上の位置を区別する。

## 検証の留保

旧ROMの会話前MSSを新ROMへ復元する走行は3846件の未初期化read診断を出した。同じMSS/旧ROMでは0件だった。この差を無害と確定せず、同一SRAMからのcold起動対照と新ROM自身のstateを別に確認する。原ログは保持する。

今回の範囲は画像/配置/転送と戦闘開始。勝利・報酬・全SAVE/LOAD・Magic全経路・全game回帰を今回再実行したものではない。従来Unit10の人工fixture・上側到達性・旧診断等の留保を消さない。

## 正常起動対照と配布用の同ROM state

旧ROM/新ROMそれぞれへ同じSaveFix v2の通常SRAM（8192byte、SHA256 `035ad6b5b61991499def8c7e66a3a60d4268cf20e631cc0bbaa44888b2db8292`）を無変更で与え、正常起動→タイトルLOAD→通常会話→戦闘へ接続。新ROMは1026framesで新画像を表示し、両側とも診断0。新画像192tiles・7582不透明画素・paletteの一致を再確認した。

新ROMの正常LOAD後、会話開始前のMSSを作成し、その同じ新ROMへ再読込して通常会話→戦闘を確認。再読込走行も診断0。復元直後の全131072byte WRAMが保存時と一致し、SRAMは復元時/戦闘時ともv2原本と全byte一致。cold/復元の戦闘画像は全pixel一致し、会話前酒場画像もv2と一致。保存領域 `0000..11FB`、field/VM `1200..16FF`、private event `1FF00..1FF41` はv2と一致する。

この新ROM用MSSのSHA256は `498d8a8a2c75b368408280d32f610421abf6527062ebbb7ecf71450bf3269c3e`。旧MSSとのcross-ROM診断3846件の一般的な無害性は証明しない。個人試遊には新ROM用に作ったこのstate、または確認済み通常SRAMを使う。

5launchは、旧ROM/MSS、旧MSS→新ROM、旧ROM/cold、新ROM/cold、新ROM/同ROM-MSS。診断は順に0、3846、0、0、0。診断のあった走行を0件の走行で書き換えない。製品ROMのretry修正はなく、最初の画像実装candidateを維持した。

追加の静的回帰：既存 `check_sources.py` は74非adapter範囲の独立emit・4異常入力guardを確認。既存opcode suiteは通常/-Oとも138case（12test method）をPASS。最初の2commandはreport-rootを許可外の場所に指定したため試験実行前に拒否され、所定のdefault出力先へ訂正した。ROM/試験caseは変更していない。

再現source: `tools/unit10_production/sheraha_approved_sprite.py`、`convert_sheraha_approved_png.py`、`test_sheraha_approved_sprite.py`、`check_sheraha_art_build.py`。実行snapshot: `tools/unit10_production/verification_snapshots/sheraha_art_20261006/`。

[入力・build・5走行の証拠](../evidence/SHERAHA_APPROVED_ART_2026-10-06.json)。

