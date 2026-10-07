# Unit10 — source build / Sheryl synchronous battle checkpoint

2026-10-06。工程2のsource再生成とSheryl局所変換、工程3/4の限定結果を時系列で記録。最新は末尾の原版/候補matched SAVE/reset対照、別の描画完了追試、上側到達性、Sherylの限定中断検査と採用前整理。連続対照は同じ16診断ずつで一致したが、旧MSS復元付き走行の25,700件全体は未説明。有限の技術検査は下記範囲で完了し、本人のMesen最終確認・残留判断へ渡す。正式採用・配布、Unit10全体PASSではない。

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

## 工程3/4：同一候補Magic前半と保存・原版保護（2026-10-06）

後続の全candidate実行もSHA256 `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b`。コード・製品ROMは変更していない。Magic前半と下記代表例の限定結果であり、Magic回収・帰港またはUnit10全体の完了ではない。

### 初期入力とboatの来歴

既存の承諾前aligned fixture `f18dc4e2c979da72c586db3e7d95753ec0699f5f7d6a27077c0eae586e9f7dbd` を再利用した。初期HP83/max110、武器record8個は全FF、B8B9=10、8石。船6byteは `E5 06 1D 30 / 10 ED`。歴史的alignmentでは11B2/11B3の2byteを67/DC→10/EDへ変更している。今回新たに船値を注入した入力ではないが、人工準備の履歴は消さない。

6byteは歴史的native上陸結果と一致し、原版setterの01:846F/8475、01:BD88/BD8E（warp/XY）、01:BD7F（map affiliation）、移動時の01:8C33/8A94をsource/ROMで照合した。候補の該当原版範囲は不変。歴史的出航には別の準備操作とobserver本文欠損がある。現在候補によるfreshな乗船→上陸で6byte全てを生成した証拠とはしない。

このstateを**そのstate自身のROM** `0f11ff96…` で開き、通常menu SAVEだけを実行した（730frames、診断0、追加の値変更0）。得たSRAM `ee8777f7b0aa06a0ba23c00ea476ebf20ea725faa1bc5a9a1c8d5e2b7bc1b3e9` を変更せず、新候補の正常起動・タイトル実LOADから開始した。前準備とcandidate走行を分け、途中のROM切替・船値/座標/進行/石/結果注入は0。

### 同一候補の連続実行

1. 正常起動→実LOAD：638frames、B8B9=10、8石、船6byte、context18byte=0を確認。
2. Magic承諾：1390frames。通常二択、8石剥奪、SE96・暗転/復元各1回、6人の起床/退場、B8B9=10→20の変更1回、原版root復帰・scope0。船6byteと装備保持。
3. 通常帰路：上側通路155、東曲り135、native移動193、出口drain81、階段155、海岸接近604frames。途中MSSは直前の同候補出力へhash連結し、復元RAM/CPUを実行前に照合した。
4. 海岸接近31/38waypointで原版敵event0E06に接触。原版戦闘入口を1回確認し、右入力でmenuだけを開いて221+70frames観測。主人公HP83/max110、見えている敵のcurrentHP65、field/battleの武器8recordは全FF。画面は防御・逃走・前後移動のみで、Aによる行動確定はしていない。現在はこの保存済み境界で停止。

新候補11区間は合計3642frames、全て診断0。これは通過した前半だけの値で、回収・港/B8=3は未到達。通常戦闘勝利の証拠や無強化入力での完走ではない。逃走/再接触の反復は行わなかった。

出口の最初のdrain観測は、以前のcountdown 0F41を固定したobserverが現在の0E41を拒否してframe0停止した。失敗を保持し、同じ保存stateのevent056F/mode4/low41/既存countdown範囲を確認して、**observer期待値だけ**を現在値へbindした1回の修正で先へ進んだ。ゲームRAM・PCは変更していない。初期source照合にも未採用paddingまで比較した静的失敗を残し、実行された42個のMagic所有範囲を4a77と照合して一致した後に実行した。

先へ進む入力の判断待ち。既存の強化recipeを承諾前の別入力として用いるか、原版で成立する装備済みsaveを使うかを切り分ける。現在の無強化連鎖は保持している。強化の追加操作・強化入力からの再走行は、この記録時点で未実施。

### 保存互換の追加代表例

- B8B9=1D：今回候補の勝利後再会話stateから通常menu SAVE→reset→タイトル実LOAD。1302frames、SAVE1回、LOAD10回（preview含む）、タイトルLOAD4回。E4/count1、bag、装備、船6byte、B8/B9保持、context18byte=0。slot1のchecksum/終端を検査。新SRAMは `bc753830d5335d87916996934387405bbc3b6384b3560d88eb3517c641a7d521`。
- 上の入力は既存combat fixture由来でfield HP522/max110。原版で通常育成したparty入力とはしない。診断16件を残す。先のreset2例の16件に加わる別の観測であり、同条件の原版resetとの対応比較は未実施。
- B8B9=2D/3D：既存native SAVE出力を無変更で新候補からcold boot・実LOAD。各638frames、診断0。保存中のbag/船6byte/B8B9と一致、context18byte=0。この2例では新しいSAVEは実行していない。歴史的source側にはidentity/結果/SRAM/RAMがある一方runtime.jsonは欠損しており、過去の全出力hash記録まで回復したとはしない。今回のcold LOADのruntime記録とは区別する。
- Driveから取得した原版slot1（SHA256 `0207b02f1a2a18809b2f2a24a2399b9247186ca42ddd45aa7b75ddfa53dd0f9a`）も新候補でcold LOAD。639frames、B8B9=00、診断0。slot1は正しいchecksum/終端、slot2/3は無効。Magic到達済み入力ではなく、部屋の通常画面までの確認。
- これらと先の0Dを合わせたB8=0..3/B9保持の代表例であり、全slot matrixの再演ではない。

### 非対象NPCの原版対照

歴史的native before-call state `cb20737d0b9382602a1df254643d2a62ac3c7caf6ca25282b42f912cb7166882` のcode/live PC/stack/mapper互換性を照合してから、原版Rev.1と新候補を各5frames実行した。これは独立の移植済み保護fixtureであり、上のMagic走行の一部ではない。元の入力にはwarp/石準備の履歴がある。

候補は実際に21:B000→00:980C、21:E400→21:B200→00:A01Fを通過。5つの共通log行でCPU（full A/P/DP/DB/Sを含む）とlive stackが一致し、保護RAMは一致。全WRAM差は以下の既にpopされたstackのみで、各byteの値とwriterを証拠へ列挙した。

- native dialogue：1F0C..1F11の6byte。外側adapterのfull A/X/Y/P保存後の残骸。
- resolver継続点：1F03..1F06の4byte。resolverのX/Y保存後の残骸。

最初の原版観測はobserverの20,000命令capでframe2停止した。失敗を残し、同じROM/state/inputのままglobal traceを固定境界・対象write観測へ置換した1回の修正後、原版/候補がともに診断0。8frame/60秒の既存上限は維持。終点は00:A01Fを実行する直前であり、通常会話全体やSRAM一致の証拠とはしない。

### この追加記録の残件

Magicの真正船接触→九石一回返却→港/B8=3を同一候補でまだ閉じていない。上側接触の到達条件、必要な中断/audioの未閉鎖部分はPLANに従って限定評価する。無強化完走、診断全件無害、正式採用・配布へ読み替えない。

- [Magic前半の保存証拠](../research/evidence/UNIT10_MAGIC_PREFIX_2026-10-06.json)
- [初期入力と原版boat setterの照合](../research/evidence/UNIT10_MAGIC_INPUT_LINEAGE_2026-10-06.json)
- [保存と非対象NPC保護](../research/evidence/UNIT10_SAVE_PROTECTION_2026-10-06.json)
- `tools/unit10_production/check_continuation_evidence.py`：既存のprivate出力を読む検査のみ。新しいemulator実行やゲーム値変更は行わない。

## 承認済み開始前強化入力：同一候補の帰港と保存対照（2026-10-06）

前節の入力判断は、本人の「やり直してよいよ」（Slack1791263529.588589、質問1791262275.941279）で解消。許可されたのは、前回と同じHP999・腕力/器用さ99・アイアンソード/熟練度15を承諾前の別入力へ入れ、途中では値を変えず同じ候補で帰港を確認すること。通常能力の完走や製品balance変更の承認ではない。無強化の既存連鎖は変更せず保持した。

### 入力と一つの候補

既存aligned state f18dc4e2…を自身の0f11ff96…ROMで復元し、0000E/0F、00010/11、00016/18、0001E/20、00053/54の**10byteだけ**を既存recipeと同じ前値/後値へ変更した。全WRAM差分で他の変更0、CPU変更0を確認。通常menu SAVE1回でSRAM `5002e7b6466dfcbcaeb23e4c2c5f0a157ed6f010e1a707bec94cfcd695db2baf` を作り、そのまま候補ed4365c6…を正常起動・タイトル実LOADした。HP/能力/装備、8石、船6byteとB8B9=10を確認。

ここから帰港までの採用連鎖は**同じ候補13区間・5289frames**。各MSS/対応RAMを直前の出力hashへ連結し、原版への途中切替、boat/座標/石/結果/RNG/敵HPの注入、追加強化は0。前準備とcandidate開始を分ける。MSSで区間分割した試験であり、単一emulator processの連続プレイという意味ではない。

### 実際の経路

- Magic承諾は1390frames。8石剥奪、SE96・暗転/復元、6人退場、B8=1→2、通常root/field復帰を確認。
- 同じ通常帰路を歩き、海岸2C21の原版敵0E06へ接触。装備とHP999は原版のparty record転送でbattle側へ入り、通常のアイアンソードaction04を1回選択した。敵currentHP65→0、原版勝利result1、13金を取得。敵/結果を書き換えていない。
- 原版cleanup→同じ海岸へ復帰後、Down4/Left3と通常Aで船へ接触。01:C0D6/X0072、event0072、native船record一致を実測した。旧drain helperを採用・実行せず、ROM切替もない。
- 船接触から帰港までは927frames（nine prefix516＋tail411）。9本の鳥route、9回のlogical08/SE86 request/native driver return/SPC acceptance、全9actor終了後のinventory18writeを確認。26/E0/E1/E2/E3/E4/E6/E8/E9を各1個だけ返した。
- 回収本文のnative12は22:CB1E。4回の無入力wait後に通常Aを1回送り、実際にはDD16側でacknowledgeしてCB1Fへ進んだ。後の人物表示・台詞・通常退出を経て、原版port loader/OAM clear/motion initialization各1回と26drawを確認した。
- 原版callerへ戻る01:C0DAでmap0015/hero4E42、B8B9=30、BF0、context18byte=0。九石は維持。6F0Fのaudio parameter/cacheを各9効果の復帰で検査し、帰港時も一致。この帰港では追加BGM送信branchは呼出0で、実行済みとはしない。

帰港までの各区間は診断0。回収本文、鳥の受渡し、後の台詞、港の4画像を実画素で確認した。runtimeの `VISUAL_REVIEW_PENDING` は原記録として残し、別の確認記録を追加した。本人によるMesen最終確認・試聴とは区別する。

### 保持した観測失敗

初回承諾観測は1375frameで停止した。JSONからLuaへ変換したcountsのkeyが文字列となり、numeric actor indexの比較相手がnilだった。保存RAMの6人全てのdrain値は旧PASS境界と一致した。source/ROM/入力stateを変えず、jobのkey型だけを直した1回の再観測が上記1390frameのPASS。失敗側の1375framesを採用連鎖に足さない。

初回戦闘観測は2回Rightの観測上限で202frame停止し、武器04/熟練度0Fを保持した通常general menuにいた。現在の画面/VMを確認し、既存の「general menuからRight1回」のhelperで**その同じstateから**続行した。1回のnative攻撃と勝利を確認。上限停止をPASSに書換えず、無駄な逃走/接触loopや能力再注入は行っていない。

### 帰港後の通常SAVE/reset/実LOAD

新しく到達した候補のport stateから通常menuを操作し、SAVE1回→reset→タイトル実LOADを実行した（1302frames、LOAD10回中タイトル4回）。九石/個数、装備、HP/能力、船6byte、B8B9=30を保持し、context18byte=0、追加報酬0。SRAMは `80ddd73d546f3c3215c32c611c12ee5c30d49a94f69e66f0c2b852f7b71e3985`。

**この保存走行は25,700件の未初期化read診断を出した。** 全て異なるbus addressで、00bank5190、01bank203、7Ebank17580、7Fbank2727。帰港までの0件とは別の観測であり、古い16件や8075件と混ぜない。保存内容が一致しただけで全件無害、save回帰clean、Unit10全体PASSとはしない。

PLAN工程1へ戻る分類を、次の範囲で区切った。

1. 同じ新SRAMを原版Rev.1と候補へそれぞれ正常起動からLOAD。各638frames、preview3回＋実LOAD1回、診断は双方0。SRAMは不変で、508byteの保存event block、九石/個数、装備/能力、flags/船/位置を保持。対応するLOAD復帰画像と港画像はbyte一致し、港画像も確認した。これは保存互換の対照であり、原版の同条件SAVE/reset対照ではない。
2. 元のport MSSから5frameだけ無入力で観測。選択した16箇所ではゲーム値が復元された一方、read/write counterは0のまま。うち12箇所の最初のnative readをwriteCount0で観測し、25,700のaddress集合に含まれた。観測した1209個のinstruction-start4byteと最初の01:C0DAは原版と一致。この短い観測は診断0だった。0件は初期化の証明ではない。
3. 固定coreにはmasterClockに依存する診断enable gateがあり、state値と検出履歴の区別は前のUnit10調査でも確認済み。しかし今回のprivate enable値/有効化時点は直接取得していない。25,700全件の発生PC・各writer・安全性をこのsampleから確定せず、未説明範囲を残す。追加の全経路再演や際限のない旧log追跡はしなかった。

### 残る判断と次の小さい確認

単一source build、Sherylの限定経路、強化入力での同一候補Magic帰港、保存互換の代表例は成立した。未完了は、新しい保存走行の診断評価、変更したSheryl公開/消去窓のNMI/IRQ・再入の限定確認、Magic上側接触の自然到達性/留保、本人のMesen最終確認と正式採用判断。旧8075全件の遡及限界、歴史的boat alignment、人工入力等も消さない。

割込みの残件は既定PLANの条件であり、新ACではない。native graphはNMI安全性を主張せず、138opcode caseもinterrupt timingを対象外とする。現在のSheryl probeにはNMI/IRQ境界hookがなく、通常走行・reset/LOAD成功だけでこの窓を完了扱いにしない。対象は21:B000のscope clear/republication、20:8200のowner/selector/pending/armed公開、20:8400のactive化/pending消費、20:8700/8740のclear loopとcleanup/LOAD callsite、および24:8000の読む側guardに限定する。各書込境界の有効/無効な見え方とnative割込みのP/full A/X/Y/DP/DB/SP・live stack復帰、予期しないVM/event/award再入がないことをsourceと短い観測で対応付ける。一般RAM破壊、全IRQ matrixや新しいstate機構を対象にしない。割込みが窓に入った証拠がなければ、それだけで網羅済みとはしない。

次の推奨は、同じ新SRAMから原版と候補の**正常LOAD→通常SAVE→reset→実LOAD**を各1回、途中MSS復元なしで揃える短い対照。これなら元の物語やMagic全経路を再演せず、通常の保存/再起動経路にも診断が出るか、候補固有差かを区別できる。共通SAVE/LOAD境界、保存内容、選択readのPC/値/書込履歴と診断条件を比較する。未説明の候補差・保存破損・1回のbounded上限到達で止め、条件変更/上限継ぎ足しを反復しない。この対照は本記録時点で**未実行**で、結果が同じでも過去25,700全件の無害証明へ拡張しない。

その後、上側接触はPLAN通り短いsource/通常入力の調査で到達性を分類し、決められなければ4方向完了とせず留保を判断材料へ残す。新しいbalance調整・全story踏破・全旧matrixを足さない。正式採用、stable昇格、ROM/BPS等の配布は引き続き別判断。

- [強化入力の同一候補経路・保存・限定分類](../research/evidence/UNIT10_STRENGTHENED_MAGIC_ROUTE_2026-10-06.json)
- `tools/unit10_production/check_strengthened_magic_evidence.py`：保存されたprivate evidenceのみを再検査。通常Python/`-O`で同じ結果。必要private入力の欠損をskip-PASSしない。
- `magic_recovery_observer.lua` は実行した読取/入力observer。`prepare_magic_recovery_snapshot.py` は当時のprivate source/入力配置を必要とするbinder snapshotで、配布用runnerではない。ROM/raw RAM/MSSはrepoへ追加していない。

継続推奨：GPT-6.1 Sol / High。次は上記のmatched-reset対照を最小範囲で組み、結果と残るACを採用判断へ渡す。モデル変更そのものを自動実施したという意味ではない。

## matched SAVE/reset対照・描画完了・上側到達性（2026-10-06）

前節で提案した対照を実施した。同一native SRAM `80ddd73d…` から、原版Rev.1と候補ed4365c6…をそれぞれ正常起動し、実LOAD→通常menu SAVE→reset→実LOADまで**途中MSS復元なし**で接続。両方1940frames、SAVE1、reset1、LOAD14（最初のpreview3＋実LOAD1、menu preview6、reset後preview3＋実LOAD1）で完了した。

共通native entry/return境界のfull ABI、保護対象、29人分のnative character圧縮/展開、508byte event block、checksum・他slot不変、再LOADを検査した。両側の新SRAMは `3392e4d702599665f7738a47faf963bc58fc3f3a714f65f7135e5ab3c2514938` で一致。対応するcold field/SAVE復帰/reset前/終端の4画像も一致した。

### 診断の差と同一性

完走した原版と候補は、**同じ16 address・同じphaseで診断**を出した。001760/1761の2件はreset後の再起動、7EA462..7EA46Fの14件は最終実LOAD復帰後。完走2例ではreset前の診断は0。今回の通常保存/再起動経路に、候補固有の保存・native ABI差や診断増加は観測されなかった。旧MSS復元付き保存走行の25,700件を16件に置換せず、全件の原因/無害性も確定しない。

81個の選択read値は全て同じだが、10010/10208の8個のcallback PC/X文脈と20個の累積counter値は異なる。callback時のCPU PCは命令開始位置やCPU/DMAの帰属とは限らないため、同じ読取実行と主張しない。16警告address自体は今回の選択read集合外で、警告の正確なinstruction PCは未取得。reset-clearでは16観測address中15個のread/write counterが0、019A0だけは両側ともnative write1回であった。

最初の原版試行はendFrame中のcreateSavestateが復帰しない観測上の問題で、reset前に既存menu capへ達した。失敗を残し、transition captureを次のinstruction callbackへ移す1回の修正後に完走した。入力・上限は変えていない。最初のcallbackのpublic masterClockは失敗試行186、修正後原版306910と異なり、同じrunner/core/ROM/SRAMでも観測開始時期が異なることを確認した。固定coreのenable gateとの関連に注意するが、private enable値/生成時点は直接観測していない。

### 黒い終端を保存したまま、別の短い描画継続を確認

1940frame終端は保存データとmap0015/hero4E42を保持していたが、画像が黒かった。MSSをoffline解析すると、PC00:8488のNMI中で、native return先01:B0A5/X3FA5は原版16KiB VRAM copyの残り91byte地点だった。forcedBlank1/brightness0で、原版のforced-blank解除とfade-inより前である。入力待ちや候補だけの停止とは扱わない。

この元の対照を変更せず、各ROMの**そのままの終端MSS**から無入力の描画継続を各1回実施した。別の120frame/60秒上限内で両側46frames、copy return01:BD58→frame43のnative field/fade条件成立→2つの完全な描画frameを経て01:80CEで停止。forcedBlank0/brightness15、D1800/DB01/SP1F1F、map0015/hero4E42、context・保存対象・全SRAMを確認した。原版/候補の最終港PNGはbyte一致（SHA256 `23e8d9a049a5b25f0c15c72f22dd059f5972585dee16b0fdbd69840050f329da`）、実画素も確認した。

この2例はMSS復元を伴う**別の検出履歴**で、それぞれ診断0。元の連続対照16件へ足したり代替したりしない。全VRAM一致も主張しない。9800..9FFFの差は最初の描画済みcold fieldから各ROM内で保持された既存差である。描画とnative field-service準備完了の確認であり、無入力の追試だけから実際の移動/menu反応を新たに実行済みとはしない。計5launch（保持した失敗1＋連続対照2＋描画継続2）、追加retry/上限延長0。

### Magic上側はboundedなsource到達性を評価し、runtime未確認を維持

upper rowはhero75:48、mage/actor06=75:49、direction02、event02D0、camera0000でlayoutC7を選ぶsourceとして実装されている。しかし現在の承諾前stateのterrain/active actor graphでは、front87cellとnorth67cellが分断され、上側tileの東西は壁、南はmageで塞がる。範囲x6E..7C/y41..7F内の両componentは閉じている。

frontの75:6B/event06F7はF9/5E:3Eへ移動する。northの東側7B:44以降は原版の強制南下地形で、7B:70/event056FはF4/2E:25へ出る。native0500..08FD transition tableのF9入口6個はいずれもnorth外。関連原版code/tableは候補と一致し、map plane/actor位置/座標eventは元の無強化cold stateとも一致した。

この限定領域・現在状態から通常入力で上側へ行ける根拠は見つからなかった。広いstory/scriptによる位置指定やstate-dependentな変化まで不可能と証明したわけではない。上側はsource実装あり/runtime未確認として残し、座標注入、推測した移動、4方向PASS、位置制限の正式採用で埋めない。別の通常到達根拠が得られた場合だけ、その短い経路へ限定して確認する。

### 現在の残件

同条件の通常SAVE/reset/LOADと描画完了では候補固有の差を観測せず、保存走行の比較は前節の未実行提案から前進した。25,700件全体の遡及説明・検出enableの直接観測は未達として残す。次は既定のSheryl公開/消去窓のNMI/IRQ・再入条件であり、現在進行中の自然/模擬観測をこの記録から完了扱いにしない。

上側接触、人工初期入力/歴史的boat alignment、旧診断等の留保をまとめて、本人のMesen最終確認と正式採用判断へ渡す。新しいROM変更、stable昇格、配布は行っていない。

- [matched保存/resetと別描画継続のcompact proof](../research/evidence/UNIT10_MATCHED_SAVE_RESET_RENDER_2026-10-06.json)
- [upper source到達性](../research/evidence/UNIT10_UPPER_CONTACT_REACHABILITY_2026-10-06.json)
- `tools/unit10_production/verification_snapshots/`：実際の観測・保存形式検査・offline MSS解析source。private入力を必要とし、raw binaryは含めない。
- `tools/unit10_production/check_upper_contact_source.py`：source/dataを再計算し、弱い入力との一致を検査。通常Pythonと`-O`で同じ結果となる明示checkを使う。


## Sheryl公開/消去窓：有限の中断確認と採用前整理（2026-10-06）

候補は引き続き `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b`。製品source/ROM、canonicalなMagic連鎖/SRAMは変更していない。既存のcurrent-candidate stateを分けたfixtureで、4自然対照、13模擬NMI例、1no-opの**18観測**を完了した。cleanup/LOADの入口準備2件と、保存したobserver失敗2件を含めて計22launch。全22件の診断は0。

### 実測とsource上の根拠

13模擬例はそれぞれ指定命令の直前に `cpu.needNmi` をfalse→trueへ1回だけ変更した。変更前後の全WRAMと公開machine-stateを照合し、他のfield変更0を検査。CPU/PC/P/I、IRQ enable/timer、敵/結果/報酬/進行は注入していない。指定命令の後のstacked PCをnative vectorで確認し、13件とも正しい窓で1回だけ中断した。**自然対照での対象窓hitは0**であり、模擬例を自然発生とは呼ばない。

全18観測で1,075組のNMI→RTIを対応付け、full A（上位byte含む）/X/Y/P/DP/DB/SP、live stackと保護対象の復帰を検査。対象helperの3,693命令sampleではhorizontal/vertical IRQが無効、pending source0で、4200へのwrite0。実IRQを発生させた試験ではなく、この窓・fixtureでの除外証拠である。

原版NMIの234 PC/243 entry-width状態をsourceで追跡し、全命令byteが原版Rev.1と一致。VM/event/resolver/award/追加helperへの再入や、保護対象へのCPUアクセスがないことを確認。runtimeはそのうち124 PCを実行した。未実行branchや他のstore-prefixはこの静的根拠と保存/復帰条件を組み合わせて扱い、全命令位置で中断したとはしない。

実OAM source readは584,800件、各NMI544件でDMA callbackの正例も検査。選択MDMAの方向/範囲/B-bus、実CPU/DMA保護アクセス、HDMAの方向/B-busを確認した。将来の全HDMA table、任意nesting、全gameのIRQ安全性へ拡張しない。

### 最終差分・補正・限界

各模擬例の終端CPUは経過cycleCount以外が自然対照と一致し、live stackと保護対象も一致した。prefixは同じbattle-start、postは一回のE4/count1報酬とfield復帰、cleanup/LOADは指定native callerへ戻った。no-opは全131,072byte WRAMと公開machine-state全体が自然対照と一致。

模擬NMIの正当な追加効果として、全13件で12F5のnative countdownが1減り（実writer00:8565）、cleanup2件では1217のinput-repeat countdownも30→2F（実writer00:82C3）。残り129個の終端byte差は等しいSP以下のpop済み/free stackに位置し、SPより上のlive stackは全一致した。**この129個はlifetimeによる分類で、最後のmainline writerを全件traceした証明ではない。** 全WRAM一致や全writer attributionとは呼ばない。

入口準備はcleanup990frames、最初のnative preview LOAD307framesで、既存fixture以外の戦闘/進行書換え0。保持したframe0失敗2件は復元後最初の命令callbackのmodel不足によるものだった。PHP完了状態、およびnative LDAと直後の実NMI/RTIをそれぞれ正しくbindする1回ずつのobserver補正後に完了した。入力・中断target・上限・製品codeを変えていない。古いobserver3版とraw bus-address記録は保持し、DMAの7E/7F address正規化は後のoffline検査として明示した。

全408個の保存済みrun artifactをhash/byte数で再照合した。18例のcheckerは通常Pythonと `-O` で同一結果。独立した読取専用レビューでも、全例・差分台帳・原版NMI graphを照合し、上記のboundedな結論に追加blockerは見つからなかった。再確認は既存ファイルを読む検査で、新しいemulator走行ではない。

### 既定PLANの到達点と残る本人判断

- 工程2：原版＋識別sourceからの単一candidate build、容量/原版差分/18byte RAM契約とSheryl局所変換を確認。
- 工程3：承認済み開始前強化入力から、同じ候補で承諾→通常帰路/通常敵勝利→真正船接触→九石一回回収→原版港/B8=3まで接続。途中game値注入/ROM切替0。非強化完走や自然な船生成の全story実証とはしない。
- 工程4：Sheryl勝利/通常逃走/敗北/再訪/reset、B8=0..3の保存代表例、非対象NPC原版対照、今回の通常SAVE/reset/LOAD原版対照と描画完了、限定NMI/IRQ・非再入を確認。未実行の全matrixへ拡張しない。
- 残留：上側接触はsource実装あり/通常到達の根拠なし/runtime未確認。Sheryl勝利の人工戦闘条件、Magic開始前強化と歴史的boat alignment、先行observer/equipment capture欠損、旧8,075件および25,700件全体の遡及原因未確定を保持する。最新matched通常resetの双方16件は候補固有の増加がない証拠で、過去全件を無害へ変更しない。

この有限scopeで追加の製品修正を要する不具合は確認されていない。次は本人が実際のこのcandidateをMesenで確認し、Sherylの会話/人物/戦闘曲/一回報酬、Magicの剥奪/鳥回収/台詞/帰港、通常操作の見え方を確認したうえで、具体的留保を受け入れるかを判断する段階。既定PLAN外の長時間story踏破、balance再調整、一般RAM破壊/IRQ matrixは追加しない。

候補の正式採用、stable昇格、私的検証用BPS等を含む配布物生成/送付先と範囲は別途明示判断。ROM/raw RAM/MSS/runtimeをrepoへ追加しない。採用未判断のまま「正式版」「無条件PASS」へ名称変更しない。

- [限定interrupt結果と限界](../research/confirmed/SFC_UNIT10_SHERYL_INTERRUPTS_2026-10-06.md)
- [18例の集計と全終端差分](../research/evidence/UNIT10_SHERYL_INTERRUPTS_2026-10-06.json)
- [原版NMI graphとstore-prefix](../research/evidence/UNIT10_SHERYL_INTERRUPT_STATIC_2026-10-06.json)
- [source/全launchのidentity](../research/evidence/UNIT10_SHERYL_INTERRUPT_PROVENANCE_2026-10-06.json)
- `tools/unit10_production/verification_snapshots/rs1-unit10-interrupt-coverage/`：原layoutのcheckerとobserver source。過去launchの再実行指示ではない。

継続推奨：GPT-6.1 Sol / High。次の作業は本人確認/採用判断と、その判断で必要になった最小変更に限定する。モデル変更は自動実施していない。



## 採用済みシェラハ画像の反映と個人試遊候補（2026-10-06 UTC）

本人は比較済みの生成案に「よし。今回案を採用する。ロムに反映せよ」と指示した。これに従って、画像・転送寸法・移動が必要なpalette配置だけを更新した。原版SFC/WSCと採用SPC・sourceから生成した新しい個人試遊候補は2MiB、SHA256 `13d3e2f1d580733841381f5da7112f814d9e32a6d6d2762ed4e189b30ef1c772`。

**この節以前の `ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b` のbuild・Magic・Sheryl・保存・割込み試験は当時の候補の記録として保持する。新画像候補でその全体を再実行済みとはしない。** 本人の今回の採用対象は画像案であり、旧診断等の留保を含むUnit10全体の正式採用判断を代替しない。

### source・差分と配置

- 採用PNGは87×122の比率維持標本化枠へ決定的な最近傍変換を行い、既存SNES paletteの15不透明色を用いた。最終不透明bboxは84×121、転送枠96×128。新しい画像生成・paletteの再設計は行っていない。
- `sheraha_approved_sprite.py` に全indexed画素を保存。通常buildは高解像度PNG/Pillowに依存しない。任意の原画再audit用converterと、全4bpp decode・幾何・異常入力guardのtestを追加した。
- ROM画像は `111000..1127FF` の6144byte、同一32byte paletteを `112800..11281F` へ移動。次の既存event `113100` まで2272byte空き。103ownerの非重複、拡張予約36740byte（+768）を確認。
- 画像/再配置palette/checksumを除くcode差分は既存helperの即値3byteだけ。その他98owner blockは旧候補と全byte一致し、原版1MiB領域での旧候補との差はchecksum4byteのみ。能力/HP/AI/会話/石/Magic/音楽は変更していない。
- 独立3build（うちPython -O 1）が全byte一致。新しい5testとbuild比較checkerは通常/-O一致。既存source emission検査と138opcode caseもPASS。

### 新しい戦闘画面の確認

SaveFix v2の通常SRAMを無変更で用い、旧ROM/新ROMを各々正常起動→タイトルLOAD→シェリル会話→戦闘開始。両走行の診断0。新候補は1026framesで到達し、6144byteのROM読取とWRAM書込、全192tilesのVRAM一致、不透明7582画素の実画面一致を確認した。4:3画像を実画素で確認し、欠損/切れ/味方列との重なりはない。

native配置は背の高いtile枠を中心寄せするため、新不透明bbox `(59,53)-(143,174)` は旧 `(56,55)-(143,166)` より下端が8px下がる。旧画面足元が不変とは主張しない。形状・比率は採用案の決定的縮小で保持した。

### 新ROM用stateと診断の区別

旧ROMの会話前MSSを新ROMへ直接復元した初回走行は、画像は表示されたが3846件の未初期化read診断を出した。この走行は原記録として保持し、無害・0件へ変更しない。

正常LOAD後の新ROM自身から会話前MSSを作成し、同じ新ROMへ再読込して会話→戦闘を確認した。診断0、復元直後の全WRAM一致、旧v2のparty/save・field/VM・private event各領域と酒場画面の一致、復元時/戦闘時のSRAM全byte不変、cold/再読込の戦闘画面全pixel一致を確認。私的試遊はこのpaired stateまたは通常SRAMを使う。

- 新ROM用会話前MSS: SHA256 `498d8a8a2c75b368408280d32f610421abf6527062ebbb7ecf71450bf3269c3e`
- 既存v2と同一SRAM: SHA256 `035ad6b5b61991499def8c7e66a3a60d4268cf20e631cc0bbaa44888b2db8292`
- 5launchの診断: 旧ROM/MSS=0、旧MSS→新ROM=3846、旧ROM/cold=0、新ROM/cold=0、新ROM/paired-MSS=0

新画像ROM・paired state・同一SRAM・README/checksumsの私的試遊ZIPはSHA256 `831c3419d5558618f28d5a1df709a4059f95a881776b2c15b9bc61f4759d01db`。原ROM、旧候補、旧stateは保持し、ROM/MSS/SRAM/runtime binaryをrepoへ追加しない。

今回の確認範囲は画像変換・転送・配置・通常LOADからの会話/初期戦闘表示とstate保持。戦闘勝利/報酬/Magic全経路/全SAVE・LOAD/全編回帰は今回の新候補で再実行していない。前節までの人工入力・上側到達性・旧診断の限界、全体正式採用の留保を維持する。

- [画像反映・限定検証の詳細](../research/confirmed/SFC_SHERAHA_APPROVED_ART_2026-10-06.md)
- [build・5走行・paired stateの証拠](../research/evidence/SHERAHA_APPROVED_ART_2026-10-06.json)
- [再生成とfocused checkの手順](../tools/unit10_production/README.md)



## シェラハ画像をWSC全画素保持B案へ変更（2026-10-07 JST）

本人は前節の生成画像ROMを試した後、顔・脚周辺の変更を退け、「4:3表示でWSC版と同じ見え方にしたい」と指示した。WSC原画に基づくA/B比較の後、「縮めると欠損だからBを採用する。ロムに反映してくれるかな」とBを採用した。前節の生成画像案は現行採用版ではない。前節までの試験identity・結果は歴史的な記録として保持する。

Bの新候補は2MiB、SHA256 `3e31f5e979e6630f45d581f888cfb4ea63a66f7c3ca64ffb42f4d943ca674e8b`。原版WSCから87×111の全色番号を直接取得し、xは変更せず19行を複製した87×130を使う。承認済みBと全11310byte一致し、元の9657画素は全数復元できる。生成画素、顔/衣装の描き直し、新色、横方向の間引きは0。strict 4:3の横7/6に対し高さ129.5を130へ丸めるため、元比率との差は約0.38%残る。全体寸法まで同じという意味ではない。

12×18tile/96×144の転送枠にBを(0,13)へ配置。6912byte画像は `111000..112AFF`、不変paletteは `112B00..112B1F`、次event `113100` まで1504byte空き。前の生成画像ROMからの変更は画像/palette配置、既存display即値3byte、checksumだけで、他98ownerは全byte一致。原版1MiB領域ではchecksum4byte以外に前候補との差はない。独立3build、B専用6test/比較checkerの通常/-O、既存source emission/138opcodeを確認した。

同一SaveFix v2 SRAMからのcold起動→会話→戦闘、およびそのB-ROM自身で作った会話前MSSの同ROM再読込→戦闘が診断0。全216VRAM tileと8588不透明画素を実画面に照合した。実不透明bbox `(56,52)-(143,182)`、画面外への切れなし。味方OAM左端x152との空きは9pxで、x152以右のparty/UI画素、party/save・戦闘records・context・musicは旧候補対照と一致。冷起動と再読込の戦闘画面も全pixel一致。

新paired MSSのSHA256は `7f0cb473451f256a1fad17662b457b8b6049845dc5c996161929a2f234122972`。通常SRAMは従来v2と同じ `035ad6b5b61991499def8c7e66a3a60d4268cf20e631cc0bbaa44888b2db8292`。酒場修正とparty/save/field VM/private event各領域を保持し、復元直後WRAM全byte一致とSRAM不変を確認した。B-ROM用stateまたは通常SRAMを使用し、旧ROM用MSSのcross-ROM互換を新たに保証しない。

私的試遊ZIP `RS1_Complete_Sheraha_WSC_B_2026-10-07.zip` はSHA256 `180db45cd4c22c022ffdbaf1ac183d1e6dc110512f65bfbf75f30f4d057129cd`。旧ZIP/ROM/stateを上書きせず、ROM/MSS/SRAM/runtime binaryをrepoへ置かない。今回の有限scopeはBの変換・転送・初期戦闘表示で、全戦闘/勝利・報酬・Magic全経路の再回帰やUnit10全体正式採用を意味しない。前節までの旧診断・人工fixture・上側接触等の留保は不変。

- [B案の実装・限定検証](../research/confirmed/SFC_SHERAHA_WSC_B_4TO3_2026-10-07.md)
- [元画素・build・runtimeの証拠](../research/evidence/SHERAHA_WSC_B_4TO3_2026-10-07.json)
- [再生成と検査手順](../tools/unit10_production/README.md)

Bの追加read-only DMA追試も診断0。native buffer BC00..D6FF（Y=D700の1B00byte）を18回×384byteでVRAM1000..337Fの行stride200hへ転送し、全216tilesと一致。frame211..214の転送後、staging再利用はframe215から。BG tilemap4000や味方OAMとの境界に食い込みはない。製品codeを変えず、同一ROMの同ROM復元を1走行追加した限定証拠。



## 顔の12x13画素領域を初期WSC移植版へ復元（2026-10-07 JST）

本人の追加指示「顔は最初に出してくれたWSCをそのまま移植したバージョンに戻してほしい」に従い、Bの胴体・縦補正を維持して顔の12×13領域を原寸に戻した。現行候補SHA256 `6a8caedbcdf551e7cdb6c0e76574f32384b8f5f18517637ffc49d5e94267970c`、2MiB。

原画 `(35,20)-(47,33)` の156色番号をB領域 `(35,24)-(47,37)` へ1:1コピー。canvasでは `(35,37)-(47,50)`。接続窓はB座標 `(35,22)-(47,40)`、source rows `19,19,20..32,33,33,33`。原画の暗い髪と首のrowへ重複分を寄せ、顔内部の行を繰り返さない。実変更は86色番号で、窓外の全B画素は不変。初期trial ed4365c6…の実ROMをdecodeした12×13と全数一致する。頭/兜/髪全体を初期寸法に戻す意味ではない。

B候補3e31f5e9…からのROM差分58byteは画像56byte＋checksum/complementの変化2byteだけ。実行code・palette・allocation/loader・event・stat/AI・曲30を含む他102owner blockは全byte一致。96×144/216tiles/6912bytes、37508bytes予約、palette112B00も不変。3独立buildが同一、6顔専用testと比較checkerは通常/-OでPASS、既存source emission/138opcodeも確認した。

cold通常LOAD→シェリル会話→戦闘、および新FaceFix-ROMで作った会話前MSSの同ROM再読込→戦闘は診断0。全216tiles/8588不透明画素を実画面で確認し、Bとの画面差分は86画素だけ。その他全screen、party/UI・pub・保存内容・music・geometryは保持。顔矩形は画面 `(91,76)-(103,89)`、初期版の同じ領域より1px下だが原寸である。全体bboxはBと同じ `(56,52)-(143,182)`、味方との空き9px、clippingなし。

paired MSS SHA256 `fe0bbf8bfe04cb1a9d9a8ca861e7651781b0d93f653f7df75f88470e43fedc6b`、通常SRAMはv2の `035ad6b5b61991499def8c7e66a3a60d4268cf20e631cc0bbaa44888b2db8292` を無変更で使用。全WRAM復元一致とSRAM不変を確認。FaceFix用MSSまたは通常SRAMを使い、旧ROM用MSSのcross-ROM互換を保証しない。

試遊ZIP `RS1_Complete_Sheraha_WSC_B_FaceFix_2026-10-07.zip` はSHA256 `9ff1e564a516f2b827f932898579d72838e565b0e5e298668f4be6c40180e9a5`。旧成果を保持し、ROM/MSS/SRAM/runtimeのbinaryはrepoへ入れない。顔復元前Bの証拠も履歴として保存する。今回の限定確認は初期描画・state保持であり、全戦闘/勝利・報酬/Magic等の全回帰やUnit10正式採用ではない。

- [顔領域復元の詳細](../research/confirmed/SFC_SHERAHA_ORIGINAL_FACE_2026-10-07.md)
- [source・顔矩形・build・runtimeの証拠](../research/evidence/SHERAHA_ORIGINAL_FACE_2026-10-07.json)
- [再生成手順](../tools/unit10_production/README.md)
