# WSC 渡航NPC配置と会話接続 — 2026-09-09

初回解析日: 2026-09-09  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`WSC第1工程_渡航NPC配置接続_2026-09-09.md`

SHA-256:

`9d35b4b2f78568b8381ee13521712825801e1cfb0ee5646314e2ca25d208b4d3`

サイズ:

`3,342 bytes`

解析対象は既存の基準WSC ROM:

`82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

この成果物は、以前「NPC配置候補」としていた `0x551EC` をmap ID `0x15` の正式なNPC record境界へ確定し、通常接触からevent `035E → 03F7` への接続をROMのcode/dataから追跡したもの。

## map 0x15 のNPC record境界

map pointer:

- table: `0x54480`
- map ID: `0x15`
- pointer entry: `0x544AA`
- LE16 value: `0x5194`
- bank05 map start: `0x55194`

loader `0x3E09C3–0x3E09D2` が map ID × 2 でpointer tableを参照する。

map header解析:

- `header+0x0E = 0x70`
- `0x3E0D42–0x3E0D79` の処理に従ってbit40側の2件×2 bytesと件数1 byteを読み飛ばす
- bit80側の追加3 bytesはない
- `0x551A8` でNPC selector `0x10`
- `0x551A9` からNPC records開始
- 通常recordは `9 + record[8]` bytes
- FE型は4 bytes
- 10 recordsを辿って `0x551FE` の `FF` terminatorへ到達

したがって `0x551EC` は、このmapの正式なNPC record境界に一致する。

## 対象NPC record

raw:

`AD 07 42 4F 00 30 5E 03 00`

解析:

| bytes | 解釈 |
|---|---|
| `AD 07` | state AD が0–7の範囲 |
| `42 4F` | 配置座標 66,79 |
| `00 30` | actor設定値。描画上の詳細意味は未確定 |
| `5E 03` | dialogue/event ID `035E` (LE16) |
| `00` | 追加payload length 0 |

mapの画面上の地名とNPCの固有名は、この成果物ではROM上の別証拠と照合していないため命名しない。

## 配置条件

loader `0x3E135F–0x3E1392` がstate値とrecordの最小/最大値を比較する。

条件不成立時はBP=1となり、`0x3E1550–0x3E159B` の除外経路で:

- actor stateを無効側へ変更
- dialogue IDを0へ変更
- 有効actor数を減算

する。

したがって `AD 07` は単なる会話分岐条件ではなく、**NPC配置そのものの条件**。

## NPC → 035E → 03F7

`0x3E14AA–0x3E14AD` はrecord+6のLE16 dialogue IDを actor+5F へ格納する。

通常接触経路:

- `0x3E26D3–0x3E26D9`: actor+5Fを読み `0x3E4BC6` へ渡す
- dialogue ID `035E` の上位byte `03` は `0x3E5032–0x3E5037` で判定
- dialogue call `0x3E4C72` 側へ分岐

event `035E` at `0x0AA25E`:

- B0 != 0 → `03F7`
- B0 == 0 かつ B1 >= 13 → `03F7`
- B0 == 0 かつ B1 <= 12 → 別応答

B0/B1の物語上の意味は未確定。

`03F7` は既レビュー済みの通り:

- AD=0–7 → 渡航依頼
- AD=8–15 → `02A8`

修正版16ケース動的試験でもこの境界は一致済み。

## 終了状態との接続

終了event `0072` の `3B AD 88` はADへ `0x08` を立てる。

その結果、次回map配置判定では対象recordのAD=0–7条件を外れ、このNPCは配置対象から除外される。

さらにevent `03F7` を直接呼んだ場合でも、AD=8–15なら渡航依頼側へ進まない。

したがって終了状態は、

1. NPC配置側
2. dialogue側

の両方で渡航依頼を抑制する構造になっている。

## この成果物で未確認

- AD bit更新の瞬間に画面上の既存NPCが即時消去されるか
- snapshot参照を含む配置更新の実行タイミング
- 実際の脱出から再訪までの一連の動的動作
- map ID 0x15の画面上地名
- 対象NPCの固有名
- B0/B1の物語上の意味
- 全異常進行・再入場経路

loaderにはF0C8によるsnapshot選択と `0x3E08F8` の参照経路もあるため、再load時の実行タイミングは別途確認対象。

## checkpoint ZIP

ChatExportには `WSC_magic_npc_checkpoint.zip` を作成・Libraryへ保存した記録がある。

今回のChatからZIP本体を取得できなかったため、ZIP内部はレビュー済み資料として扱わない。
