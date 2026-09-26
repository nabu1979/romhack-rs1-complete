# WSC 魔の島接触・復帰・脱出接続 — 2026-09-09

初回解析日: 2026-09-09  
再レビュー日: 2026-09-26

## 位置付け

元成果物:

`WSC第1工程_魔の島接触と脱出接続_2026-09-09.md`

SHA-256:

`24dac9f0ca657fa30e81f4f74bd80bbfa2fd9221542f3f30d8158e8d47ed5ef7`

サイズ:

`4,422 bytes`

解析対象は既存の基準WSC ROM:

`82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412`

この成果物は、第1工程終了条件監査で残件1としたMagic Islandについて、

- mapF4のnative接触処理から復帰event0408への入口
- event0072の脱出命令0860の移動先
- その後のAD更新と通常渡航抑止
- F0C8を使う状態参照の留保

を静的に接続したもの。

## mapF4 native接触 → event0408

ROM `0x3E204C` はcurrent map `E071=F4` の場合、`AX=0408` を設定して `0x3E4BC6` へ渡す。

したがってevent0408は、NPC data内のdialogue/event IDだけを検索しても見つからないnative側の接触入口を持つ。

### E17F側の接触分岐

接触処理 `0x3E27CB` はSI=`E17F` のactorについて:

- actor座標 `+54/+56` が接触座標と一致
- actor state `+59` bit40が0

を確認する。

その後mapF4ならnative operation82による空き判定を実行する。

`C0=2 && 3F=0` の場合:

- `0x3E2817 → 0x294F`

へ抜け、通常接触側へ進まない。

条件を通る場合:

- `AL=3`
- `0x3E204C` をcall
- mapF4なので `0408` を起動

となる。

したがって、**石消去後C0=2の復帰系列に対する空き条件と0408 native呼出元は静的に接続済み**。

## 他の接触分岐

同じ周辺codeには:

- SI=`E1FA` / AL=4
- SI=`E104` / AL=2
- SI=`E089` / AL=1

を使い、同じ `0x3E204C` へ入る別分岐がある。

今回直接確認したoperation82空き判定はE17F側にのみ置かれている。

したがって、

- 「mapF4の全接触が一律に空き不足で禁止される」
- 「他3分岐を使えば通常playで空き条件を回避できる」

のどちらも、この成果物だけでは確定しない。

E17F/E1FA/E104/E089はRAM addressであり人物名ではない。

後続の `WSC第1工程_魔の島接触対象の配置条件_2026-09-09.md` のレビューにより、4分岐は共通保存領域内の別々のmap/座標/BF対象であり、公式Magic Island渡航はBF=3を設定して番号3 / E17F系へ接続することを確認した。

したがって、公式渡航系と空き9枠判定を持つE17F側は静的に接続済み。ただし下船後の実RAM状態と他3対象の通常有効性は未確認。詳細は `research/confirmed/WSC_MAGIC_ISLAND_CONTACT_ACTOR_CONDITIONS_2026-09-09.md` を参照する。

## event0072の脱出命令0860

event0072内の `0860` は:

- event command処理 `0x383A22`
- `0x3E4BC6`
- BH=08により `0x3E4E36`

へ進む。

BL=`60` の場合、bank03の移動data table:

`0x0C00 + 0x60×4 = ROM 0x030D80`

の4 bytes:

`15 00 42 4E`

を読む。

解釈:

- destination map: `0x015`
- coordinate: `0x42,0x4E` = decimal 66,78
- write targets: `E075/E077/E078`

既確認のmap15渡航NPCは:

- coordinate 66,79
- dialogue/event 035E
- placement condition AD=0–7

なので、**0072の0860は渡航NPCの隣へ戻す移動data**。

map15の画面上地名はこの成果物では追加確認していない。

## 0072内の順序

event command上の順序:

1. `0860` によるmap15への移動
2. call `0194`
3. call `0174`
4. 終了側text
5. ADへ0x08をset

したがって、AD更新を移動前と解釈しない。

`0174` はactor20へのcommandとwait、`0194` は条件付きnative処理群へ接続するが、今回それらの演出上の意味までは確定していない。

## 脱出後の通常渡航抑止

0072末尾でADが8–15側になる。

既確認の通常入口では:

- map15渡航NPC placement condition = AD 0–7
- `035E → 03F7`
- `03F7` もAD 0–7のみ渡航依頼側

なので、脱出後は:

- 次回配置評価で渡航NPCが対象外
- dialogue側でも渡航依頼を抑止

となる。

これで**0072脱出 → map15 → AD更新 → 通常渡航抑止**の静的接続は閉じる。

ただし「AD更新直後に現在描画中のNPCが即座に消える」とは扱わない。

## 再渡航防止と再付与防止は別

event0409/040AはC0=2を条件に040Bへ進む。

040B自身には:

- 「既に9石付与済み」の検査
- C0 clear

がない。

したがって、通常渡航入口がADにより閉じることと、**何らかの別経路で0408/040Bを再実行できないことは同義ではない**。

今回閉じたのは通常渡航側の再入場抑止まで。

Magic Islandの「再付与を通常経路で再実行できない」こと全体は、接触actor群の通常有効状態と復帰後操作を確認して初めて閉じる。

## F0C8による状態参照

NPC placement判定 `0x3E136B` はF0C8によってflag参照方法を切り替える。

- F0C8 != 0 → `0x3E08F8`
- F0C8 == 0 → `0x3E0946` 後、通常flag readerではなく `0x38269F`

`0x3E08F8` は共通領域base+01A7の件数とbase+01A8以降の2-byte pairを検索し、

- 該当flagの保存値があれば保存値
- なければcurrent value

を使用する。

したがって、**F0C8自体がflag snapshot値なのではなく、保存値参照を選ぶ制御値**。

`0x3E16C6` でF0C8を0へ戻す経路がある。

脱出sequence全体で、いつ保存値参照からcurrent valueへ切り替わるかは未検証。

## mapF4 NPC列

通常NPC record形式でmapF4を辿り:

- map start: `0x05CC91`
- NPC records: `0x05CCAD–0x05CD4F`

を確認している。

ただしこのNPC列だけからE17F/E1FA/E104/E089を人物へ対応させる結論は出していない。

## 確認水準

今回の内容は基準WSC ROMの静的code/data確認。

新しい動的試験は行っていない。

既に確認済みの:

- 石条件
- 0406空き9枠境界
- AD 16 cases
- Sheryl/空き枠13 cases

を再実行したものでもない。

## 現在も残るMagic Island残件

この成果物で閉じたもの:

- mapF4接触native入口 → 0408
- 0072 → 0860 → map15 NPC隣
- 移動後AD更新 → 通常渡航抑止

まだ閉じていないもの:

- 公式渡航後にBF=0へ移った時点でE17F/E1FA/E104/E089のどれがmapF4上で実際に有効か
- 空き不足時に他3対象が通常回避経路になるか
- actor+62等を含む配置/接触有効状態
- 復帰後に脱出sequenceを中断して0408/040Bへ戻れる通常操作があるか
- F0C8保存参照の脱出全体での切替時点

したがって第1工程およびMagic Island残件1全体はまだ未完了。

## checkpoint ZIP

ChatExportには:

- `magic_exit_connection.json`
- `WSC_magic_exit_connection_checkpoint.zip`

を作成・Libraryへ保存した記録がある。

今回のChatではZIP/JSON本体を取得していないため、元report以外はレビュー済み資料として扱わない。
