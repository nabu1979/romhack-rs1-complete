# WSC一次資料から確認できた事実 — 2026-09-08

初回解析日: 2026-09-08  
再レビュー日: 2026-09-26

## 位置付け

元成果物 `WSC版一次資料解析とSFC実装方式評価_2026-09-08.md`、`rs1_wsc_structure.yaml`、`wsc_probe.py` を照合し、ROM直接確認として扱える事項を抽出した。

設計判断（案3、2 MiB候補、SFC側の最終実装方式等）は、この文書では確認済み事実へ昇格させない。

元成果物 SHA-256:

- report: `169fc05984cd1630095716a285819a7be24e138d12b7981e6e3ea2a6c3c44925`
- structure YAML: `236e8af543f0b1fe8671e7f9771a1b483d974a6dfea0b47cdc9a97f7233ab871`
- wsc_probe.py: `0338148da48f51d5b56bb1a50facd43d7ae59387260ea6d1658b74259f733245`

## WSC ROM identity

解析対象WSC ROM:

- size: `0x400000` = 4,194,304 bytes
- CRC32: `9C98D97D`
- MD5: `a4862ef07e13231ae429a98ef667a74a`
- SHA-1: `06fcc9aad3ae478db6eed27621af4f56a6488a67`
- SHA-256: `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`
- cartridge header: `0x3FFFF6`, 10 bytes
- stored checksum: `0x0889`
- 解析時の再計算checksum: `0x0889`

元Workでは、このhashを以後のWSC解析でも継続して入力同定に使用している。

## Destiny Stone records

WSCの装備性能表は `0x1D4890`。Destiny Stone 10件は `0x1D5070` から5 bytesずつ。

| ID | 名称 | WSC raw |
|---:|---|---|
| E0 | ルビー | `1D 44 80 00 00` |
| E1 | アクアマリン | `18 80 80 00 00` |
| E2 | トパーズ | `1C 10 80 00 00` |
| E3 | オパール | `18 20 80 01 00` |
| E4 | ダイヤモンド | `1D 01 80 01 00` |
| E5 | ブラックダイア | `1D 02 80 00 00` |
| E6 | ムーンストーン | `1A 00 90 01 00` |
| E7 | オブシダンソード | `18 00 FE 00 00` |
| E8 | エメラルド | `18 00 80 00 00` |
| E9 | アメジスト | `1C 00 90 01 00` |

SFC Rev 1とのデータ比較では、10件中8件で先頭1 byteだけが異なる。

| SFC offset | ID | SFC | WSC |
|---:|---:|---:|---:|
| `0xEE0E0` | E0 | 0D | 1D |
| `0xEE0EA` | E2 | 0C | 1C |
| `0xEE0EF` | E3 | 08 | 18 |
| `0xEE0F4` | E4 | 0D | 1D |
| `0xEE0F9` | E5 | 0D | 1D |
| `0xEE0FE` | E6 | 0A | 1A |
| `0xEE103` | E7 | 08 | 18 |
| `0xEE108` | E8 | 08 | 18 |

**この段階で確定しているのはデータ差分が8 bytesであること。**  
「この8 bytesの変更だけで実戦上の耐性挙動までWSCと一致する」は設計判断であり、この成果物では動的検証されていない。

## Magic Island event anchors

WSC側で次のevent anchorが抽出されている。

- `0x0B502A`: 8石条件
- `0x0A2578`: 所持石の一時消去
- `0x0B33E4`: 石の復帰 + E8追加
- `0x0B932A`: エメラルド返還要求台詞

8石条件は単純な所持個数だけではなく、`E0,E1,E2,E3,E4,E6,E9` を個別に列挙する。オブシダンソードは同じitem列とは別の命令系列で扱われる。

初期probeはこの別命令の値 `0x26` について opcode-level confirmation pending と明記していたため、この時点の機械可読証拠だけから命令意味全体を確定したとは扱わない。

石の復帰列には `E8` が追加される。少なくとも魔の島側は `E4` を明示的に要求し、復帰側で `E8` を追加するため、この公式追加系列ではDiamond取得がEmerald取得より前に必要である。

この成果物時点では、Sheryl入口からF7、勝利後E4付与までの完全な制御フローは未確定。

## Sheraha enemy record

WSC enemy table:

- base: `0x1F0000`
- record size: `0x28` = 40 bytes
- Sheraha ID: `F5`
- record offset: `0x1F2648`

raw:

`00 40 9C B4 00 1E 3F 61 35 50 39 28 78 DF 64 09 BE 00 CE 00 D1 00 D3 00 C1 00 FF FF FF FF A8 B1 A8 55 A8 41 28 00 A8 48`

core values:

- HP: `40000`
- defense: `180`
- strength: `30`
- vitality: `63`
- dexterity: `97`
- agility: `53`
- intelligence: `80`
- spirit: `57` (raw `0x39`)
- love: `40`
- charisma: `120`
- resistance mask: `0xDF`

WSC fixed battle `F7` のrecord offsetは `0x1E24C6`。元成果物ではraw `3F 40` と確認されている。

この段階では、SFC側F5を全経路で安全に置換できることは未確認。

## Sheraha music identity

WSC music pointer table: `0x340018`

Sheraha専用曲として抽出された情報:

- music ID: `0x30`
- sequence offset: `0x330000`
- header: `0D 00 B8 01 D2 05 78 08 80 80 80 80 0F`
- 4 track relative starts:
  - `0x000D`
  - `0x01B8`
  - `0x05D2`
  - `0x0878`
- next sequence boundaryによる上限: `0x330C3C`、すなわち最大 `0xC3C` bytes

元WorkはWSR側の選曲番号 `0x30` が `Battle with Sherah` であることも照合している。

この段階では音高・長さ・tempo・pan・envelope・loop等のcommand semanticsは未確定。

## この成果物時点で未確定として維持する事項

- Sheryl入口 → F7 → 勝敗 → E4付与 → 再発防止の完全な制御フロー
- event flag番号・初期値・敗北時処理
- 全追加台詞の話者・分岐対応
- Magic Islandの空き欄条件の正確な意味・必要空き数
- Sheraha画像のtile / palette / animation参照
- Sheraha曲のcommand semantics
- SFC F5の全参照・save・bug技を含む衝突監査
- SFCでHP40000をそのまま扱えるか
- SFC可変長敵形式でSheraha行動仕様を完全再現できるか
- 最終ROM容量
- 最終overlay architecture

これらは後続成果物のレビュー時に更新する。
