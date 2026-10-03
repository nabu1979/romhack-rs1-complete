# SPC音楽対応

提供された `Romancing SaGa (EMU).zophar.zip` の原版42曲と、2026-09-28に試聴採用された4声の曲30を使用。MP3へのレンダリングは行わず、ブラウザ内でSPCを直接エミュレーション再生する。

ローカルHTML (`file://`) から個別SPCを `fetch()` する制約を避けるため、SPC本体は `assets/audio/spc-data.js` にBase64で内包する。再生エンジンは `@smwcentral/spc-player 2.0.2` をunpkgから読み込む。

|内部ID|アプリ表示|SPC|
|---:|---|---|
|0x00|試練|29 Destined Fate.spc|
|0x01|アイシャ|07 Theme of Aisha.spc|
|0x02|バトル1|11 The Conflict.spc|
|0x03|騎士の誇り|13 Glory of the Knight.spc|
|0x04|傷心のアイシャ|27 Deserted Village.spc|
|0x05|下水道|22 Horrible Shadow.spc|
|0x06|迷いの森|18 Lost in the Forest.spc|
|0x07|クローディア|04 Theme of Claudia.spc|
|0x08|孤独のテーマ|28 Theme of Solitude.spc|
|0x09|キャプテンホーク|09 Theme of Captain Hawk.spc|
|0x0A|冒険者のテーマ|36 Bard's Tale.spc|
|0x0B|バーバラ|08 Theme of Barbara.spc|
|0x0C|宮殿のテーマ|16 Palace of the Dream.spc|
|0x0D|宿屋|99 Good Night!.spc|
|0x0E|ダンジョン1|10 Step Into the Unknown.spc|
|0x0F|ダンジョン2|19 The Conspiracy.spc|
|0x10|グレイ|05 Theme of Gray.spc|
|0x11|クリスタルシティ|17 Crystal City.spc|
|0x12|レクイエム|26 A Requiem.spc|
|0x13|脱出！|20 Hurry Out!.spc|
|0x14|シフ|03 Theme of Sif.spc|
|0x15|バトル2|25 Beat Them Up!.spc|
|0x16|四天王のダンジョン|24 The Four Wills.spc|
|0x17|ジャミル|06 Theme of Jamil.spc|
|0x18|オープニングタイトル|01b Overture (part 2).spc|
|0x19|称号獲得|14 The Salute.spc|
|0x1A|南エスタミル|21 Shop Around the Town!.spc|
|0x1B|魔の島|23 Dim Gleam of Emerald.spc|
|0x1C|船旅|15 Sailing the Ocean.spc|
|0x1D|勝利！|12 Victory!.spc|
|0x1E|ラストダンジョン|31 The Forbidden Realm.spc|
|0x1F|アルベルト|02 Theme of Albert.spc|
|0x20|エンディング後半部|34b Ending Theme (part 2).spc|
|0x21|オーバーチュア|01a Overture (part 1).spc|
|0x22|エスタミル（未使用曲）|38 Walking Down the Street.spc|
|0x23|涙を拭いて|30 Heartful Tears.spc|
|0x25|決戦！サルーイン|33 Coup de Grace.spc|
|0x26|Barbara's Tango|35 Barbara's Tango.spc|
|0x27|スタッフロール|34c Ending Theme (part 3).spc|
|0x28|孤独のテーマ2（未使用曲）|37 Night of the Shooting Star.spc|
|0x29|邪神復活|32 Beat of the Evil.spc|
|0x2A|エンディング前半部|34a Ending Theme (part 1).spc|

## 補足

- 0x24は効果音のため選曲対象外。
- `01a/01b` はオーバーチュア／オープニングタイトルへ対応付け。
- `34a/34b/34c` はエンディング前半部／後半部／スタッフロールへ対応付け。
- `99 Good Night!` は宿屋へ対応付け。
- 曲の長さ・フェードはSPC内ID666タグをプレイヤー側が解釈する。


## 追加：曲30（シェラハ戦）

- セーブビューア内部ID: `100`（原版Rev 1の曲IDや最終ROMの割当を意味しない）
- 入力SPC: `song30-accepted-4voice.spc`
- SHA-256: `be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff`
- サイズ: 66,048 bytes
- SPCタグ長: 128秒
- WSCプレイリスト上の対応: selector `0x30` / `Battle with Sherah`
- `assets/audio/song30-spc.js` はSPCの非ゼロ領域を疎Base64チャンクで保持し、再生時に66,048 bytesへ復元する。ローカルHTML (`file://`) でも外部fetchを必要としない。
- 表示順ではWSCプレイリスト末尾の曲30を置いた後、原版SFC専用の3曲（ID 10 / 34 / 40）を続ける。
