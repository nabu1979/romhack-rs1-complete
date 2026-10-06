# Unit10 — source build / Sheryl synchronous battle checkpoint

2026-10-06。工程2のsource再生成とSheryl局所変換、工程3/4の限定結果を時系列で記録。最新は末尾の承認済み開始前強化入力による同一候補Magic帰港と保存対照。経路は接続できたが、帰港後SAVE/reset/LOADの25,700診断は全件未説明。正式採用・配布、Unit10全体PASSではない。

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
