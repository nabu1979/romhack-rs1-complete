# Unit10 — source build / Sheryl synchronous battle checkpoint

2026-10-06。工程2のsource再生成とSheryl局所変換の限定結果。正式採用・配布、Unit10全体PASSではない。

## 再開の根拠と入力

工程2のsource ZIP再添付と、承諾会話を正常終了させて外側から同期battleを呼ぶ案への続行指示を受領した（Slack1791256610.933779、1791256685.251629。提案1791256404.931729）。GitHub正本への確認済み成果反映を継続する。

9/23 connection ZIPは13,078,045bytes、SHA256 `9c082ca0ba97583344e93785adf6942f096573c8081766352358fccc36baf3ac`、332項目。内部9/22 display ZIPは6,400,077bytes、`edbbcd5c7c6a20514cf1da8b431b71e64799cefdc1b49e89f834e17e293e40e1`。両ZIPの全CRCを検査した。転送障害は解消。必要builderのsourceを回復し、歴史的ROMをbuild入力に使わない。

今後の再取得は本人方針のGitHubとGoogle Driveを基準にする。今回の入力をLibraryの継続可用性へ依存させない。ROM/state/raw RAM/runtimeはrepoに追加しない。

## 候補と再生成

- 候補：2,097,152bytes、SHA256 `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b`。
- 入力：原版SFC Rev.1 `c4f6339b…fa04c8b`、原版WSC `82d05072…c309412`、採用4声SPC `be18648f…252eff`、固定source。完全hashはbuilderが検査する。
- 103個の非重複所有範囲、拡張予約35,972bytes。原版変更89bytesは目的・preimage付きの許可表内。A184の旧backup呼出しは原版へ戻した。2MiB/header/checksumを確認。
- 別processの2回build、Python `-O`、公開用folder構成からのbuildは全byte一致。
- Sheryl以外の74個のnamed範囲は比較専用4a77候補と一致。Magic、敵定義/画像、石定義、曲30をfinal source関数と原版素材から直接生成し、歴史的fixtureのbuild連鎖・ROM切片コピーは使わない。

`tools/unit10_production/unit10_production_build.py` に `--sfc ORIGINAL.sfc --wsc ORIGINAL.wsc --spc ACCEPTED.spc --out NEW_PRIVATE_DIRECTORY` を渡す。既存の出力directoryは上書きしない。`tools/unit9_*` は既存のsource関数だけをimportし、旧ROM builderを実行しない。

## 局所変更と契約

承諾を22:BA52の通常終了へ進め、原版会話から戻った21:B000でdepth0、cursor/end BA53、登録scope/phaseを検査する。scopeを0にして、登録private callsite21:B0F5から20:8200を呼ぶ。原版01:8005の同期処理を利用し、新しいevent slotやpending tokenは作らない。

20:8400は正しいprivate owner/pending/selector、原版commandとVM cursorだけを根拠にactive化する。既存21:8400のRNG seedを保持。C139のNPC保持は固定native return frame BEC8、保存DP1200/DB00、20:825E/21:B0F8を照合し、任意stack探索をしない。新RAM0、FF00..11の18bytes、B8/B9、cleanup/LOAD/resetの無効化を維持する。

旧FF20..41 backup、numeric0800 resolver、旧battle-child script、未使用helperを生成しない。観測legacyアクセスは原版00:81B0の起動時一括初期化だけで、追加codeからのアクセス0。これは全ゲームの間接アクセス網羅ではない。

正常private09のstartup/cleanupは固定VM経路で確認。687状態/325 PCの勝利側静的graphはcleanupを経ずにreturnしない。原版C11Aのbit40早期skipは結果wordを先に0にする。通常callerのguard不一致は原版へtail委譲し、private award復帰点へ進まない。

途中のpendingだけを人工破壊して別の通常戦闘を勝たせる条件は、この確認済みprivate09経路の外。結果だけを使うawardは任意RAM破壊へ一般的に耐えるという主張をしない。その仮想条件のために原版結果bit変更や追加stateを導入しなかった。現実に到達する新経路が見つかれば局所再評価する。

## 実行結果

既存テストSRAM `130f59429e83052c02eb10e7f6ef0192eddce77df59f2b5807b4784c5065b1f1` を正常起動し、タイトルのpreviewと実LOADを区別して使用した。7石取得までの自然なstoryプレイではない。

- 承諾：1027frames。原版会話終了→scope0/depth0→pending→activeを1回ずつ確認。native RNG seed、曲30 request、石/B8B9の不変を確認。診断0。
- 拒否：827frames。戦闘/報酬0、scope0、元の酒場へ復帰。診断0。
- 勝利：2350frames。既存の人工combat recipeを同じ値で再利用し、原版戦闘が勝利。E4/count1を最初の空きrecord7へ1回だけ付与、B8B9 0D→1D、新しい戦後会話→元の位置42:56へ復帰。Sheryl保持、context0。診断0。
- 通常逃走：1915frames。既存の能力/装備/RNG fixture、敵current/maxは40000。原版result0100、E4付与0、bag/B8B9不変、同じ酒場/位置/Sherylへ復帰。診断0。
- 無強化の別走行は逃走成功でなく、実際の敗北→原版初期化。報酬0、context0。診断0。post-resetのB8=0を保存消失とは扱わない。
- pending中reset→再度実LOAD：1433frames。startup/報酬なし、既存saveのB8B9=0Dへ復帰。
- battle中reset→再度実LOAD：1663frames。旧private callerが復活せず、報酬なし、B8B9=0D/context0へ復帰。
- 勝利後再会話：同候補の直前final stateを連結して462frames。復元RAMは元finalと全byte一致。再戦/再報酬0、E4/count1とB8B9=1Dを保持。独立cold LOADによる再訪とは区別する。

勝利は敵残HP50、主人公battle HP999/能力等の既存人工fixtureである。最大敵HP40000は変えず、敵HP0、結果、報酬、進行、PCを強制しない。自然なfull-HP勝利やbalance検証ではない。combat前後差分は勝利24byte、逃走22byteで宣言表内。装備30byteは後続captureで確認したが、同一callbackの直後equipment captureは欠損し、直後のfull RAM差分を確認済みとはしない。

## 検査・失敗・留保

- 独立opcode model：138case/12test、通常Pythonと `-O` がPASS。bridge拒否26、NPC固定frame49、music63。実CPU/割込みの全網羅ではない。
- 保存evidence checker：11個の終端run、1,614検査で矛盾0。ただし欠損/未実行はPASSへ変えず、JSONへ明示。
- v3承諾は入力observerがchoice後の通常確認入力を止めた待ち状態でFRAME_LIMIT。slot BA53/phase04のまま戦闘0。失敗を保持し、以後の通常入力継続で完了。古いobserver本文snapshotは欠損しており、hashとraw結果を保持する。
- v4前のsource inspectionでRNG seed call脱落を発見し、startupを実行する前に修正した。v2/v3の結果をv4の結果へ読み替えない。
- reset2例は16件の未初期化read診断を出した。他のv4主要結果は0件。sampleはSheryl入口より前の原版04:8024、01:D105..D135で、cold RAM値は原版対照と変動する。診断0は全初期化の証明ではなく、原版PCであるだけで全件無害としない。
- 原版対照は同じcounter位置でNPC会話に入らないcontrol。原版会話完走の比較と呼ばない。先行runのobserver snapshot欠損も残す。
- 曲30のpayload/sourceは不変でrequestを確認。今回の検証はSPC packet/音声の全面再比較ではない。

## 次の一手

この候補の再生成・Sheryl主要経路の局所変更は上記範囲で確認できた。残る工程3/4は、同じcandidateを使うMagicの通常boat生成/承諾→帰路→回収、移行の影響を受ける原版委譲・保存/中断の必要代表例、変更windowの不足だけを確認する。既存matrixの全面再演、20〜30時間の自然story踏破、任意RAM破壊耐性を追加ACにしない。

旧8075診断の遡及不能、上側接触、人工入力等の既存留保を維持。stable 4f091f…は変更せず、正式採用・配布は本人の別判断。次の調査で追加RAM/共通機構/保存形式変更や未説明差が必要ならPLANの停止条件へ戻す。

## 証拠とtools

- [source回復/由来](../research/evidence/UNIT10_SOURCE_RECOVERY_2026-10-06.json)
- [実配置/原版差分](../research/evidence/UNIT10_PRODUCTION_LAYOUT_2026-10-06.json)
- [source/独立opcode検査](../research/evidence/UNIT10_SOURCE_STATIC_CHECKS_2026-10-06.json)
- [native graph](../research/evidence/UNIT10_SHERYL_NATIVE_GRAPH_2026-10-06.json)
- [runtimeの限定結果と欠損](../research/evidence/UNIT10_SHERYL_RUNTIME_2026-10-06.json)
- `tools/unit10_production/`：直接source builder、native graph/opcode checker、入力observer、portable runner、保存evidence checker。

推奨継続：GPT-6.1 Sol / High。同一候補の残るACへ絞り、確認済みsourceとprivate入力identityから進める。
