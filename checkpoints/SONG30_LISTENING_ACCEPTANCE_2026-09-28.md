# 曲30：試聴採用・Unit 5研究区間の完了記録

Date: 2026-09-28 JST. Starting main: `40e2c88bc88a337f4fb542eda9e499159ebab21f`.

## ユーザー判断

提供済みのSFC原版driverによる暫定4声曲30を、ユーザーが実際に試聴した。回答は「よし。曲は完璧、これ以上はない。進めて」。同プロジェクト会話でも「Astra版聴いてる。完璧過ぎる」と報告している。ただしこの文書の判断根拠は**本Work内の今回の明示評価**。

この発言は**今回提示した曲の音楽的結果を採用し、これ以上の音の追加調整を求めない**というユーザー判断として記録する。過去のv4プレビューや別の音源、将来の未製造ROMが同じ評価を得たと推定しない。将来の技術実装で可聴差が出た場合は、今回の評価をその新しい出音に自動適用しない。

## Unit 5の境界

承認済み計画にあるUnit 5の出口は「WSCの必要な命令/loopを解読し、既存曲を変更せずにSFCでの表現と容量を確定する」。`research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md` と各aggregate evidenceが、この限定出口の根拠となる。

- 4声のWSC公式note/rest、rhythm、loopを原版RS1のSPC700 driver形式へ符号化し、原版BRR・tuning・ADSR・pan/echo環境で128秒再生した。
- sequence/controlは3,564 bytes、原版曲領域の残余は532 bytes。2回のloop復帰、pitch、articulationの観測を保存した。
- original input ROM/driver/sample bytes、既存曲に変更なし。
- ユーザーが現行の可聴結果を採用した。**Unit 5の研究・変換出口をPASSとする**。

先行checkpointの「試聴待ち／Unit 5 in progress」をこの範囲で更新する。試聴音声のhashは今回の成果物識別であり、恒久仕様の新設ではない。承認済み4声方針は維持する。

## 未確認と次の境界

原版65816の曲payload転送、ゲーム内曲選択、他曲とのゲーム内共存、シェラハ戦イベントへの統合、Mesen/実機での再生、最終ROM回帰試験は未確認。今回の**音の採用**を、それらの動作確認やUnit 10のfinal implementation承認と混同しない。既存計画の別Unitで処理する。

次回は最新main・README・承認済みplanから再開する。次に扱う研究単位はUnit 6「最小overlay接続のprovenance/ABI/context lifetime/許容差分」の未解決部分。PoCと既存confirmedを再利用し、その単位の出口で停止する。曲30の音色調整、別アレンジ、推定8ch化は開始しない。

**次回推奨：GPT-6 Sol / High。** 過去PoCの方法は揃っているが、caller ABI・return・context lifetimeを複数経路で整理し、原版保護と整合させる判断が必要。次Workの開始前にユーザーが最終モデル選択を行う。

## 2026-09-28 追記：4声採用版の固定

ユーザーの明示指示「現状の4声で固定して進めて」に従い、上記の試聴採用済み曲30を**現行4声版として固定**する。推定8声化、追加旋律、別アレンジ、音の再調整は行わない。この決定は音楽的形態の確定であり、65816転送・ゲーム内選曲・シェラハ戦接続や最終ROMの検証完了を意味しない。
