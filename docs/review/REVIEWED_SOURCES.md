# Reviewed sources

元Workの成果物を時系列で1件ずつレビューし、GitHubへ反映した範囲を記録する。

この一覧は「どこまでレビュー済みか」を示すための索引であり、成果物そのものを確定仕様へ昇格させるものではない。

## 2026-09-08

### SFC版ロマサガ完全版_実装方式設計評価_2026-09-08.md

- SHA-256: `f146b69fcecf0eff0e866a57a0b28b1a8316342297639dbeec4e61e86ec270b8`
- レビュー結果: **部分採用**
- 理由: ROM直接確認、付属資料、G&S推定、設計判断が1文書内に明示的に混在しているため、文書全体を確認済み事実としては登録しない。
- 反映先: `research/confirmed/GS65_STATIC_FACTS_2026-09-08.md`
- 設計推奨、2MiB候補、時間経過表の必要性評価、F5の完全な安全性などは、この成果物だけから確定事項にはしない。

### rs1_rom_structure.yaml

- SHA-256: `507da2431fb1b4b7f87e3635f36b44ddf86499193706dab0540e83a84c1e2d65`
- レビュー結果: **原本は未登録**
- 理由: 機械可読で有用だが、`rom_direct`、`supplied_document`、`gs_inference`、`design_decision` が同一ファイルに含まれる。
- ROM直接確認と整合する主要値は上記の確認済み事実へ抽出した。
- 将来、機械可読ROM mapが必要になった時点で、確認済み項目だけに分離して再構成する。

### ips_tool.py

- SHA-256: `af8339c0c7a587ce09917f0a689630f007781773c0d68d51c5211841e2c6050c`
- レビュー結果: **採用**
- 反映先: `tools/ips_tool.py`
- 2026-09-26レビュー時に、構文コンパイル、literal record、RLE record、EOF後3-byte truncate、CLIでの適用・JSON出力を人工fixtureで確認。
- このレビューでは実物のG&S IPSを再投入していないため、2026-09-08時点のG&S解析値そのものの再計算までは行っていない。

### WSC版一次資料解析とSFC実装方式評価_2026-09-08.md

- SHA-256: `169fc05984cd1630095716a285819a7be24e138d12b7981e6e3ea2a6c3c44925`
- レビュー結果: **部分採用**
- 理由: ROM直接確認、外部照合、未確定事項、設計判断が同一文書に含まれるため、原文全体を確認済み事実としては登録しない。
- 反映先: `research/confirmed/WSC_PRIMARY_FACTS_2026-09-08.md`
- 確認済みとして抽出: WSC ROM identity、Destiny Stone records、Magic Island event anchors、Sheraha F5 core stats、fixed battle F7、music ID 30とsequence/track boundaries。
- 確認済みにしない: 案3の最終採用、2MiB確定、8-byte差分だけで実戦耐性まで正常化すること、HP40000のSFC側実装可否、F5全経路安全性、画像・音楽command semantics。

### rs1_wsc_structure.yaml

- SHA-256: `236e8af543f0b1fe8671e7f9771a1b483d974a6dfea0b47cdc9a97f7233ab871`
- レビュー結果: **証拠資料として採用**
- 反映先: `research/evidence/rs1_wsc_structure_2026-09-08.yaml`
- 理由: ROM identity・主要table・official addition anchorsを機械可読で保持し、confidence欄で `event_sequence=rom_direct_with_opcode_semantics_pending`、`graphics=unresolved` を明示している。
- このYAML単体を最終仕様とは扱わない。

### wsc_probe.py

- SHA-256: `0338148da48f51d5b56bb1a50facd43d7ae59387260ea6d1658b74259f733245`
- レビュー結果: **採用**
- 反映先: `tools/wsc_probe.py`
- read-only tool。ROM identity、石records、F5、event anchors、F7、music tableを出力する。
- 2026-09-26レビュー時に構文コンパイルと人工4MiB WSC fixtureで実行し、checksum、HP40000、core stats、JSON出力を確認。
- 制限: WSC入力はsize `0x400000` しか拒否条件がなく、期待SHA-256を強制しない。SFC入力にもhash/size gateはない。実使用時は出力されたidentityを基準hashと照合する必要がある。
- 今回は実物WSC/SFC ROMを再投入していないため、元解析結果の再計算ではない。

### rs1_charset.py

- SHA-256: `c1bde1fb6bd6a17b8d15a61ca005782b3292344fc527e0e61b91cf00a043fa8d`
- レビュー結果: **採用**
- 反映先: `tools/rs1_charset.py`
- 2026-09-26レビュー時に構文コンパイルと、one-byte + `0x3F` prefixを含む人工文字列のencode/decodeを確認。
- 制限: 同じ字形がone-byte表とKANJI表の両方にある場合、`encode()` はone-byte側を優先する。したがって文字列の意味的round-tripには使えるが、元byte列の一意な再生成器としては扱わない。

### text_runs.py

- SHA-256: `ee31b5174bfcb3711f8172961628a7f158c7ca2e64a81482f396dbef5e4d4dd4`
- レビュー結果: **採用**
- 反映先: `tools/text_runs.py`
- 2026-09-26レビュー時に構文コンパイルと人工byte列からのoffset付きrun抽出を確認。
- これはopcode decoderではなく、mixed bytecode中の「文字らしい連続列」を拾うheuristic tool。抽出結果だけでevent semanticsを確定しない。

### ロマサガ_overlay_PoC検証更新_2026-09-08.md

- SHA-256: `4aa6eb9f0237123119077aa0e39aeba76e9e3ff5beba30e137e9cd489cbbbc3c`
- レビュー結果: **部分採用**
- 反映先: `research/confirmed/OVERLAY_RESOLVER_POC_2026-09-08.md`
- 確認済みとして採用: 先行PoCのバンク間復帰誤りの訂正、修正版resolverの3072ケース観測一致、2ケースの追加側dispatch/return、原版保護検査、限定的なF5静的scan、曲30のbyte-token roundtrip。
- 範囲外: 全イベント不変、追加台詞、戦闘、flag、save、interrupt、F5完全安全性、最終ID設計、最終容量。
- `index >= 0x0800` は本番条件として不採用のまま。
- 後続ChatExportも照合し、後のSFC input-runner設定漏れは「入力に依存しない3072ケースresolver比較を無効化しない」と明示されていることを確認。

### rs1_overlay_poc_checkpoint.zip

- SHA-256: `0f7781f892da414518171513a26359cda45bbd40a10a0900635452a254d0274d`
- Size: `23,502 bytes`
- レビュー結果: **採用**
- ZIP CRC: pass
- 21 entries / expanded 44,320 bytes
- ROM本体・compiled Mesen binaryなし。
- report、builder、protection verifier、resolver matrix、static tests、F5 audit、song30 decoder、runner source、保存済み結果を含む。
- 内包reportは別添Markdownとbyte-identical。
- 反映先: `checkpoints/rs1_overlay_poc_checkpoint_2026-09-08.md`
- ZIP本体はGitHubへは登録せず、SHA-256・サイズ・構造・CRC検査結果をmanifestへ記録。
- 2026-09-26レビュー時、含まれるPython 6本は構文compile成功。実SFC/WSC ROMは再投入していない。protection verifierのみ人工1MiB fixtureでpass/reject/truncationを再試験。

## 2026-09-09

### WSC第1工程_魔の島終了フラグ参照_2026-09-09.md

- SHA-256: `7d7d37cf6d85db4a467585ca37c4bb6b3b8654b0b85455e257d7e1425a2b314b`
- レビュー結果: **部分採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_COMPLETION_FLAG_2026-09-09.md`
- 確認済みとして採用: 終了イベント0072末尾 `3B AD 88`、opcode3Bの対象state下位4bit更新、状態ADへ0x08を立てること、03F7入口 `28 AD 07 02 A8`、AD範囲判定から02A8への静的接続。
- 03F7の通常NPC呼出元・全再入場経路はこの時点では未確認。
- 16ケースの12一致/4不一致はfixture isolation未成立の動的試験であり、現行仕様として採用しない。
- ChatExport照合で、この動的試験には後続の訂正成果物が存在することを確認。訂正内容自体は、その成果物をレビューする時点で反映する。

### WSC_magic_completion_checkpoint.zip

- SHA-256: `76d94f79423d0c372f4af618aa5ab59b671eca3fed5cbd362b192f7df5d1dde9`
- Size: `3,855 bytes`
- レビュー結果: **採用**
- ZIP CRC: pass
- 4 entries / expanded 6,729 bytes
- report、Lua trace harness、16-case TSV、evidence JSONを含む。
- 内包reportは別添Markdownとbyte-identical。
- 反映先: `checkpoints/WSC_magic_completion_checkpoint_2026-09-09.md`
- ZIP本体はGitHub未登録。manifestにidentity・構造・内部整合確認を記録。
- 2026-09-26レビュー時、evidence JSONの0072 raw末尾と03F7 raw先頭、TSVの16件/12 pass/4 failを内部整合確認。実WSC ROM・Mesen実行は再実施していない。



### WSC第1工程_魔の島分岐試験訂正_2026-09-09.md

- SHA-256: `87f5e342bdef5090775779c50a418914008b874b3c2b55785d062e3c55f10217`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_COMPLETION_FLAG_2026-09-09.md`
- 修正版fixtureでAD=0〜15の全16値が静的解析と一致。AD=0〜7は渡航依頼、8〜15は02A8側。
- 前回4件の不一致は旧fixtureの実行入口設定の問題として訂正。prefetch/callback timingの詳細原因までは未確定。
- event035Eを03F7の直接呼出元として特定。
- ROM `0x551EC` のNPC recordは035E配置候補として整合するが、record boundaryとmap接続は未完了。
- 同じ旧fixtureを使った過去13ケースの動的合格結果は再検証対象へ戻す。静的証拠は維持。



### WSC第1工程_条件判定13ケース再検証_2026-09-09.md

- SHA-256: `6967e41c0afccf97da03e05a9e8129fb2b5a9d44d1399eb0d0e491db50ad5362`
- Size: `2,416 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_CONDITION_BOUNDARIES_2026-09-09.md`
- 修正版fixtureで13/13ケースが静的解析と一致。
- 7石条件は `26/E0/E1/E2/E3/E6/E9` のいずれかを欠くと `00FF`、7種所持時は `C2=0→041C`、`C2=1→041D`。
- 魔の島側は通常の末尾連続空き配置で空き9枠が境界。
- ダイアモンド側は空き1枠が境界。
- 旧13ケースの仕様訂正はなく、旧fixtureで保留した動的根拠を修正版実行ログへ更新。
- 通常NPC到達、戦闘、勝敗、実付与、再訪、装備側のみ所持、C2=2〜15、途中穴inventory等はこの13ケースの範囲外。
- ChatExport上でこの結果が後続監査・解析でも根拠として参照されていることを確認したが、後続成果物の内容自体は先取りして確定資料へ入れていない。



### WSC第1工程_渡航NPC配置接続_2026-09-09.md

- SHA-256: `9d35b4b2f78568b8381ee13521712825801e1cfb0ee5646314e2ca25d208b4d3`
- Size: `3,342 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_TRAVEL_NPC_CONNECTION_2026-09-09.md`
- 以前候補だった `0x551EC` をmap ID `0x15` の正式なNPC record境界として確認。
- 対象record `AD 07 42 4F 00 30 5E 03 00` はAD=0〜7の配置条件、座標66,79、dialogue/event ID035Eを持つ。
- 通常接触経路から `035E→03F7` へのcode/data接続を確認。
- event0072がADへ0x08を立てると、以後このNPCは配置条件から外れ、03F7を直接呼んだ場合にも渡航依頼が抑制される。
- 未確認: bit更新直後の画面上NPC消去タイミング、snapshotを含む再配置タイミング、脱出→再訪の通し動作、map15の画面上地名、NPC固有名、B0/B1の物語上の意味、全異常進行経路。
- ChatExportには `WSC_magic_npc_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。



### WSC第1工程_シェリル入口接続_2026-09-09.md

- SHA-256: `0fb892033002b7182656cbf3f1d69167b25422238e481b746441ab4121a4c53d`
- Size: `3,384 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_SHERYL_ENTRY_F7_CONNECTION_2026-09-09.md`
- map02 / AA のNPC列から会話/event `0400` と固定戦闘入口 `0EF7` を正式recordとして確認。
- 0EF7の接触処理からF7 table `0x3850BA` を経て、戦闘前0400・戦闘後0404・後続0405へ接続する静的経路を確認。
- 0400の7石条件とC2分岐は修正版13ケースの確認結果を引き継ぐ。0EF7配置だけで戦闘が無条件開始するわけではない。
- `1E80` が検索する `0400` はNPCの種類番号ではなく actor+5F の会話／event参照値。「NPC種類0400」「NPC種別0400」という旧表現を訂正。
- 未確認: map02/AAの画面上地名、通常playで接触からF7までの通し動作、0400直接会話と0EF7接触の全操作状態、C3・勝敗後・再訪。
- ChatExportには `WSC_sheryl_entry_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。



### WSC第1工程_戦闘後状態と再訪_2026-09-09.md

- SHA-256: `e3a6bc5e25fdc9a4e7fc316a21ce712f4da8d3586530f2f6d63991f5295d08a5`
- Size: `3,976 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_SHERYL_POSTBATTLE_REVISIT_2026-09-09.md`
- C3は共通会話開始時に0へ戻される制御値であり、永続完了flagとして扱わない。0400/0404/0405のC3=1は共通終了処理の制御へ接続する。
- F7後eventは0404。結果処理ではAL=00/01/02/03ごとのstate更新を確認したが、この成果物単独ではbattle engine側の結果code生成元を確認していないため、AL=00=勝利 / AL=01=敗北はまだ最終確定しない。
- 0404はE4 item処理後に3F=2、C2=1、C3=1を設定。C2更新元と取得済み再訪分岐を接続した。
- C2取得済み側041Dには0403への戦闘承諾分岐やE4再付与がなく、3F=1のまま固定戦闘側で中止されるため再戦しない構造。
- 未確認: AL=00/01生成元、敗北後C000=0の進行、game over表示、AL=02/03の意味、選択肢全対応、E4付与後までの通し動作。
- ChatExportには `WSC_sheryl_postbattle_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。



### WSC第1工程_勝敗コード生成元_2026-09-09.md

- SHA-256: `57d51a2289936fce4881fc47a17ec1fa58946f8fab9241f8ead26f010c2a26ab`
- Size: `3,278 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_BATTLE_RESULT_ORIGIN_2026-09-09.md`
- 戦闘結果値をRAM `1FA4` に書込み／読出しし、field側結果分岐へ渡す経路を確認。
- 通常結果判定から00/01/02の生成条件を静的に追跡。関連state bit `8000/E000/0800` の正式意味は未確定。
- 結果01側ではC000=0となり、後event0404を呼ばないためDiamond報酬へ進まない。
- C000=0から共通初期化を経てgame state4へ戻る静的経路を確認。state4は起動時にも使われるが、1FCA等が異なるため画面表示まで同一とは扱わない。
- 00=勝利側 / 01=敗北側という解釈を強く補強するが、Sheraha戦敗北から実表示までの通し動作は未確認。
- ChatExportには `WSC_battle_result_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。
- 次の成果物 `WSC第1工程_敗北後表示経路_2026-09-09.md` がこの残件を追っていることだけ確認。内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_敗北後表示経路_2026-09-09.md

- SHA-256: `b97106535b29a9c74c5557f2e7193c7e40286f3df1aed7e4c514981c986f07ef`
- Size: `2,526 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_LOSS_DISPLAY_PATH_2026-09-09.md`
- 通常field event中にC000だけを0へする限定動的試験で、state0→state4へ遷移し、SQUARESOFT logo・背景・opening scene開始まで到達することを確認。
- state4は起動時にも使われるが、1FCA判定により敗北後はinternal path4、通常起動側は別pathを通るため、「起動時と同じ表示経路」とは扱わない。
- 「titleへ直接復帰」「game-over専用画面を確認済み」は不採用。titleまでの全再生とSheraha実敗北からの通し試験は未実施。
- 結果01/02を分ける `E000/0800` state wordの正式意味は未確定。E000は複数bit maskであり、0800にも未確認の状態名を付けない。
- ChatExportには `WSC_loss_display_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。



### WSC第1工程_結果02と報酬条件_2026-09-09.md

- SHA-256: `92880cb317040968c052060a7be42787554f717b25cb2e8b4bb06b68736f16fc`
- Size: `2,499 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_RESULT02_REWARD_DEPENDENCY_2026-09-09.md`
- 効果index5から処理 `0x39C545`、state word `0x0800` の実書込までを接続。
- 結果02はfield側でC000を変更せず共通post-processingへ合流する。
- F7のpost-event dispatchは `F0C0!=FFFF && C000=2` を条件とし、state31=1（結果00）を要求しない。0404側にも結果00限定検査はない。
- したがってF7で結果02が発生しC000=2のまま戻れば0404のE4処理へ進み得る。ただしこれは静的な条件付き結論で、F7で結果02が実際に発生するかは未確認。
- 設計時に「結果00だけが報酬」と勝手に狭めない一方、「逃走でDiamond取得」等を未確認仕様として追加しない。
- 効果index5のgame内名称、0800の正式state名、結果02の正式意味・F7到達可能性は未確認。
- ChatExportには `WSC_result02_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。
- ChatExport上では次の成果物が効果index5の呼出データとF7の逃走制約を追っていることを確認したが、その内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_逃走効果とF7制約_2026-09-09.md

- SHA-256: `23dd72c838bdb1f9bbb2fe3251ce26e3a24b27792a40dd9c031e53d26b7743d9`
- Size: `2,834 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_ESCAPE_EFFECT_F7_CONSTRAINT_2026-09-09.md`
- 効果index5を参照するROM dataとしてID55「マジカルシェルター」とID7D「にげる」を確認。
- index5→処理0x39C545→state word 0x0800の既確認経路と、実際の「にげる」dataを接続。0800は少なくとも「にげる」が使う離脱系stateと接続するが、正式state名は未確定。
- F7承諾時3D=2からbattle共通+06 bit0へつながり、通常stateの味方によるID7D「にげる」はaction typeを03へ変更され、index5取得へ進まない。通常「にげる」→結果02の直接経路は抑止される。
- ただしCL bit4側、state0008、ID55等の例外候補が残るため「あらゆる逃走手段が不可能」とは一般化しない。
- 結果02→0404の条件付き接続は維持するが、F7での結果02到達可能性全体は未確定。
- ChatExportには `WSC_escape_effect_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。
- 次の成果物 `WSC第1工程_逃走例外候補の切分け_2026-09-09.md` がID55とstate0008を追っていることだけ確認。内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_逃走例外候補の切分け_2026-09-09.md

- SHA-256: `f03d137f031081f60eb0bd09769ecf6e9d9732e1365f3aa59394cadf98db2239`
- Size: `4,647 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_ESCAPE_EXCEPTION_CANDIDATES_2026-09-09.md`
- ID55「マジカルシェルター」は通常battle command選択判定で先頭bit80を満たさず、通常操作では選択対象にならないことを静的に確認。
- state0008ありのID7Dはeffect index5取得へ進むが、effect05内部で通常の0800 ORではなく保存data復帰処理へ分岐する。保存command領域と実行時registerを区別する必要がある。
- state0008が変身等からの復帰に相当する可能性は強いが、正式state名としては採用しない。
- この2候補から「Sheraha戦から逃走してDiamondを取得できる」とは判断しない。結果02→0404の条件付き静的接続は維持する一方、F7での結果02実到達性は未確認。
- 異常command注入、別action経路、bug技、敵側、保存data復帰元等まで含む結果02の全到達不能は証明していない。
- 元Work記録では `escape_exception_evidence.py` とJSON、`WSC_escape_exception_checkpoint.zip` も作成されているが、今回それらの実体は取得していないため未レビュー。
- 次の成果物 `WSC第1工程_シェリル選択肢対応_2026-09-09.md` が0402の表示順と0403承諾／取消対応を追っていることだけ確認。内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_シェリル選択肢対応_2026-09-09.md

- SHA-256: `1cd244e915d2fd7adda885d4869bbb82de9c5fcefde98830b8f18ee47995d177`
- Size: `4,219 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_SHERYL_CHOICE_BRANCHES_2026-09-09.md`
- event0402の2択について、ROM命令と実行traceから表示順・cursor値・決定後branch番号を接続。
- 上段「かしてください」→event0403→3D=2・3F=3で承諾側。
- 下段「またこんどで」→0403を通らず終了側。
- A決定時にF2D5が1増加し、opcode19が `1 + F2D5×2` で進むため、raw branch bytesを単純に0始まりで上から対応付ける読み方を訂正。
- event0402ではB buttonは取消確定ではなく次の選択肢への移動。独立traceでB→cursor1→A→下段branchを確認。
- traceは通常map移動からの通し試験ではなく、上段／下段／Bで別実行を含む。全case正常完走とは扱わない。
- 実画面画像の目視確認、通常mapからF7までの通し動作、全共通UIでのB意味は未確認。
- ChatExportには `WSC_sheryl_choice_checkpoint.zip` 作成記録があるが、現在のChatからZIP本体を取得できないためZIP内部は未レビュー。
- 次の成果物 `WSC第1工程_シェリル台詞と状態対応_2026-09-09.md` が追加台詞・話者・発言順・event状態の接続を追っていることだけ確認。内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_シェリル台詞と状態対応_2026-09-09.md

- SHA-256: `522156e9d99f164d030a798dbfc3a3556a736d63c175ba8a4c0dcbfb285ee473`
- Size: `6,813 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_SHERYL_DIALOGUE_STATE_MAPPING_2026-09-09.md`
- シェリル系列59 text断片をROM位置・raw・前後命令・event状態・話者解釈へ接続。59種類の新規台詞を意味せず、位置別複製・選択肢・未接続候補を含む。
- 初回条件→指輪応答→説明→選択→0403承諾→F7後0404→戦闘後説明→C2非0再訪、というevent状態系列を整理。
- 0402/0419の初回説明、0405/0412–0414/041Aの戦闘後説明、041D/0415–0417の再訪応答についてraw一致を確認。
- 接続済み戦闘後経路は0405/0412/0413/0414。041Aは同一textを持つが対象37 event範囲ではcall/jump未確認。「5箇所の複製は話者／状態別」という旧説明を訂正。
- 話者人物名はevent継続性等から強い推定として維持し、人物名tag・表示制御による直接確認と区別。
- 文面一致だけで位置別演出まで同一とは扱わない。WSC候補textをSFC既存text比較前に全て新規追加ともしない。
- 後のSFC prototypeがWSC041A textを使用している事実は、WSC原版の041A call経路確認とは区別する。
- 元Work記録では `sheryl_dialogue_ledger.json` / `sheryl_dialogue_ledger.py` / `WSC_sheryl_dialogue_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_魔の島台詞と状態対応_2026-09-09.md` が魔の島の台詞・選択肢と石の消去・復帰・完了処理を接続していることだけ確認。内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_魔の島台詞と状態対応_2026-09-09.md

- SHA-256: `646d3b92fcd5f75fca88b5ba2bab34f66f90fcada085305e8d7a132bc780ba26`
- Size: `6,658 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_DIALOGUE_STATE_MAPPING_2026-09-09.md`
- 0406の8石＋空き9枠通過後の2択を制御flowへ接続。上段は0407の石消去系列、下段は拒否応答・C0=1・石消去なし。
- 承諾側のC0=2は石消去直後ではなく、喪失反応・041F–0421表示制御・起床台詞・後続演出の後に設定される。
- 0408はC0=2で040Bへ進み、040Bが `26,E0,E1,E2,E3,E4,E6,E8,E9` の順に9種を付与。E8はE6とE9の間。
- 「Destiny Stoneが互いを呼び合う」説明は9種付与後、Emerald返還要求はさらに後。そこから0072へ接続し、既確認のAD bit8終了状態へ進む。
- C0とAD完了状態は別。今回C0をclearする新処理は確認していない。
- 空き9枠判定は石消去前の0406にあり、不足時は専用空き不足textではなく03FAへ進む。
- 041F–0421はCE値に応じた表示command切替で、台詞本文や石付与条件を持たない。CEの正式意味は未確認。
- 話者人物名は文脈からの強い推定に留め、人物名tag・actor IDによる直接証明と区別。
- 元Work記録では `magic_dialogue_ledger.json` / 再生成script群 / `WSC_magic_dialogue_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_終了条件監査と残件_2026-09-09.md` が終了条件A/B/Cと残件を整理していることだけ確認。内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_終了条件監査と残件_2026-09-09.md

- SHA-256: `194479fef213510dabc92a4bcaf394edcc47b1165964355b2b36ea81156a8799`
- Size: `6,940 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_PHASE1_EXIT_CRITERIA_AUDIT_2026-09-09.md`
- 第1工程は未完了。A=Sheryl系列、B=追加台詞、C=Magic Islandについて、既存証拠で説明できる範囲と実装時に仕様を選べない残件を分離。
- 残件を3処理単位へ集約: (1) Magic Island取得・脱出・再実行防止、(2) 追加台詞のSFC新旧・話者確定、(3) Sheryl系列の最終接続。その後にA/B/Cを再評価する。
- Magic Islandは0406の提案時空き9枠だけでなく、石消去後のmapF4 native接触側にもoperation82と `C0=2 && 3F=0` を使う制限がある。直前の台詞対応表だけを完全な取得条件表とは扱わない。
- 修正版16ケース、修正版13ケース、Sheryl選択肢は解決済みとして再試験対象に戻さない。
- C3/C2/C0/ADは別役割。保存される変数を一律に永続完了flagと呼ばない。
- 全bug route、全C2値、全異常inventory、041A全ROM到達不能証明、music/graphic/SFC HP/F5/overlay設計は第1工程完了条件へ無条件追加しない。
- 「通し動作」はゲーム開始から全て遊び直す意味ではなく、解析済み前提から必要な入口・終了までを追い、静的に決められない保持状態だけを局所観測する。
- ChatExport上の次の実作業は `WSC第1工程_魔の島接触と脱出接続_2026-09-09.md`。その内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_魔の島接触と脱出接続_2026-09-09.md

- SHA-256: `24dac9f0ca657fa30e81f4f74bd80bbfa2fd9221542f3f30d8158e8d47ed5ef7`
- Size: `4,422 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_CONTACT_EXIT_CONNECTION_2026-09-09.md`
- mapF4 native接触処理のE17F側からoperation82の空き判定を経て、条件通過時にAL=3で0x3E204Cへ入りevent0408を呼ぶ接続を確認。
- `C0=2 && 3F=0` では通常接触側を通らない。周辺のE1FA/E104/E089分岐には同じ位置の空き判定が見えないが、通常playで有効か未確認のため、回避可能とも不可能とも断定しない。
- event0072の0860はROM030D80の `15 00 42 4E` を使い、map15座標66,78へ移動。既確認の渡航NPC66,79の隣に対応。
- 0072の順序は移動→0194→0174→text→AD 0x08 set。AD更新を移動前と扱わない。
- 脱出後はAD=8–15となり、渡航NPC配置条件と035E→03F7の会話条件の両側で通常渡航を抑止する。
- ただし通常渡航抑止と0408/040Bの再実行不能は同義ではない。C0=2は残り、040B自身には取得済み検査やC0 clearがないため、別接触分岐の通常有効性が残件。
- F0C8はflag snapshot値そのものではなく、保存値参照を使うかを選ぶ制御値。脱出sequence全体での切替時点は未確認。
- ChatExportには `magic_exit_connection.json` と `WSC_magic_exit_connection_checkpoint.zip` 作成記録があるが、現在のChatでは実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_魔の島接触対象の配置条件_2026-09-09.md` がC0=2時の接触actor有効性と空き不足時経路を追っていることだけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_魔の島接触対象の配置条件_2026-09-09.md

- SHA-256: `6aaa61f50e961d6f89d9ad5694cf8fe73e0741f838508794c5fbb5a13674d5b4`
- Size: `3,946 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_CONTACT_ACTOR_CONDITIONS_2026-09-09.md`
- mapF4周辺の4接触分岐は、共通保存領域内の別々の保存map/X/YとBF番号に対応する対象。E089/E104/E17F/E1FAは番号1/2/3/4に対応。
- BF=0で4対象の接触照合へ入り、BF=1–4は別経路。4分岐が常時無条件に並列実行されるわけではない。
- 公式渡航03F7はBF=3を設定し、06E5でmapF4座標48,86へ移動。BF=3はbase+15/+17/+18とactor E17Fの番号3対象へ対応する。
- 前工程のoperation82空き9枠判定は番号3 / E17F側にあるため、公式渡航系列と空き9枠判定を持つ接触対象を静的に接続できた。
- 他3分岐に同じ位置の空き判定がない事実は保持するが、通常playでmapF4に配置・接触可能か未確認のため、空き条件の抜け道とも到達不能とも断定しない。
- 乗物の乗降・駐留処理という解釈は有力だが、各番号を馬・船等の具体名へは確定していない。
- 新規動的試験はなし。次は公式渡航・下船後のBF、保存map/座標、4対象の有効状態を限定観測する成果物。
- ChatExportには `magic_contact_actor_conditions.json` と `WSC_magic_contact_actor_checkpoint.zip` 作成記録があるが、現在のChatでは実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_魔の島到着状態の観測_2026-09-09.md` の存在は確認したが、内容は先取りして確定資料へ入れていない。



### WSC第1工程_魔の島追加差分への範囲修正.md

- SHA-256: `99df54dceaf2d2fdf937bbd0369c3f331fdc6f3d586b2152d586592055b4eb39`
- Size: `3,378 bytes`
- レビュー結果: **採用（工程範囲の修正。新規ROM仕様ではない）**
- 反映先: `docs/review/WSC_MAGIC_ISLAND_SCOPE_REFINEMENT_2026-09-09.md`
- 既確認の空き9枠、0406条件、0407承諾/C0、0408→040B、0072、AD再渡航抑止を引き継ぎ、再検証しない。
- 往路・上陸・全接触対象/全乗物配置、他3分岐の通常到達不能証明、全bug route監査を第1工程Magic Island完了の必須条件から外す。
- 残る確認を `0408→0409/040A→040B→040C/040D→040E/041E→0072` に限定し、復帰後から既存脱出までに自由操作へ戻るか、再付与へ戻る分岐があるかだけを確認する。
- 040Bに取得済み検査/C0 clearがないことは維持するが、ADの通常再渡航抑止を任意再実行の完全禁止とは表現しない。
- 空き9枠はWSCで確認済みの事実として保持するが、消去前にも9枠を要求する設計意図とSFCでの採否は未決定。
- 第1工程全体は未完了。台詞の新旧/話者、Sheryl最終接続は別残件として維持。
- ChatExport上では次に `WSC第1工程_石の復帰から脱出への接続.md` が作成されていることを確認したが、内容はまだ先取りして確定資料へ入れていない。



### WSC第1工程_石の復帰から脱出への接続.md

- SHA-256: `2982c1cf81238988f5b044a76b1a6d018fa4d21f0cb1698af435eb5f4ace363d`
- Size: `2,746 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_RETURN_TO_EXIT_CONNECTION_2026-09-09.md`
- 対象9 event recordを原ROMから再読し、既存decoderで命令境界を再照合。raw再結合は元recordと一致し、未decode tailなし。
- `0408→0409/040A→040B→040C/040D→040E/041E→0072` をevent-levelで接続。位置別両経路は0072へ合流。
- 040B以降には選択肢opcode19/3Cと040Bへ戻る明示branchがなく、復帰・E8追加→説明→Emerald返還要求→0072脱出という通常系列を支持する。
- event jump処理はdescriptorを切替えて実行を継続する構造で、各event間にplayerによる別会話開始を必要としない。
- 静的graphだけでは演出待ち中の移動入力・別接触gateまでは証明しない。「無操作で必ず完了」「あらゆる再付与が不可能」とはしない。
- 当時提示されたニコニコ動画は閲覧できず、仕様根拠には使用していない。
- ChatExportにはaudit script/JSONと `WSC_magic_return_graph_checkpoint.zip` 作成記録があるが、現在のChatでは実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_復帰演出中の通常操作ゲート.md` が入力・接触gateを追っていることだけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_復帰演出中の通常操作ゲート.md

- SHA-256: `a6e06d1ef3fcf7b13aa07899218759296068bcf1442ee2a9d358b23ea7dca3db`
- Size: `2,869 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_INPUT_GATE_2026-09-09.md`
- event開始処理はF191=1、field state F0B9=0Bを設定。F191非0ではevent側stateへ進み、通常state04とは分離される。
- 通常接触を含む処理はF0B9=04の場合だけ呼ばれ、F0B9≠04では後続の通常入力処理をskipする。player actor側の通常処理もstate条件付き。
- event jumpはdescriptorを切替えて実行を継続し、その箇所でF191を0へ戻していない。
- 前工程の040B→040C/040D→040E/041E→0072 graphと合わせ、通常の公式進行では石復帰から脱出まで自由操作へ戻らず継続する説明を**強い推定**として採用。
- 全frameでF0B9=0B維持を動的観測したわけではなく、native/actor内部命令の全state書込元も網羅していないため、「あらゆる割込みが不可能」とはしない。
- 040B自体に取得済み検査/C0 clearがない事実は維持。通常進行上の再付与抑止はevent継続実行と0072後のAD再渡航抑止の組合せで説明する。
- 範囲修正後のMagic Island残件は第1工程ではここで一区切り。全bug routeや任意event再実行の不存在証明は要求しない。
- ChatExportには `magic_input_gate_evidence.json` と `WSC_magic_input_gate_checkpoint.zip` 作成記録があるが、現在のChatでは実体未取得のため未レビュー。
- 次は追加台詞のSFC既存 / WSC追加切り分けへ進む。ChatExport上には `WSC第1工程_魔の島台詞のSFC既存部分照合.md` が存在するが、内容は先取りして確定資料へ入れていない。



### WSC第1工程_魔の島台詞のSFC既存部分照合.md

- SHA-256: `f1c1e34219a08e5b019d79e5ab68b2d8bdde9de3d43e0af77303b74cfb60f415`
- Size: `2,570 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_SFC_EXISTING_TEXT_MATCHES_2026-09-10.md`
- Magic Island台帳28断片をSFC Rev.1会話領域0xD0000–0xE261Fへ照合。7断片でSFC原版の対応本文を確認。
- 内訳は6断片が修正後の比較規則で本文完全一致、03FAの笑い声1断片が先頭余白を除いた本文12 bytes一致。表示命令まで同一とは扱わない。
- 0072の帰還本文と03FAの通常応答はWSC新規本文として重複追加せず、SFC既存本文の保存を優先。
- event番号・event全文・周辺演出までSFC/WSCで完全同一と証明したものではない。
- WSC→SFCで句読点codeを一律に1段shiftする旧比較仮説は原版rawと一致せず訂正。句読点はrawのまま、観測された空白FE→FF差のみ必要箇所で扱う。
- この訂正は `tools/rs1_charset.py` 全mappingの誤りを意味せず、旧比較時の一律shift仮説を否定するもの。
- 残る21断片は未一致だが「WSC新規」確定ではない。改行・表示命令・漢字code・fragment分割を考慮した文脈照合が必要。
- 元Work記録ではcompare script/JSONと `WSC_magic_sfc_text_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_魔の島台詞の文脈照合.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_魔の島台詞の文脈照合.md

- SHA-256: `34261fcf3bf42f967eef32c6a812d34565524a110ea522d72d68ead35cdd251c`
- Size: `3,359 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_CONTEXT_TEXT_MATCHES_2026-09-10.md`
- 前回未一致21断片を、SFC側のFF空白・10改行、WSC側のFE/FF余白を除いた限定正規化で再照合。
- 0407「死のしゅんかん その」と「いっしゅんだけ めをさますぞ！」の2断片をSFC既存本文と対応付けた。前者は空白位置、後者は途中の改行command10が差。
- 前工程と合わせ、28断片中9断片でSFC対応本文を確認。9種類の独立台詞という意味ではなく、同じSFC本文に対応する複数fragmentを含む。
- 今回の2断片はWSCでは石を渡した後の承諾event0407で表示されるため、本文がSFC既存でもWSC追加系列から表示を省略しない。本文新規性とevent内使用位置を分離。
- 残る19断片はWSC追加候補だが、SFC内不存在の網羅証明ではない。SFCには2D名称参照があり、今回その展開は未実施。
- 3F漢字prefixのargumentは保持し、文字byteをcontrolとして落とさない。ROM改変なし。
- 元Work記録ではcontext compare JSON/scriptと `WSC_magic_context_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_魔の島名称参照の限定照合.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_魔の島名称参照の限定照合.md

- SHA-256: `e5c28a8e135da23f53834f7918d92b64c19e22828406be174e46b4b40910defe`
- Size: `2,484 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_MAGIC_ISLAND_NAME_REFERENCE_TEXT_AUDIT_2026-09-10.md`
- 残る19断片についてSFCの名称参照候補 `2D B0 / 2D E8` を展開し、空白・改行差を除いて再検索。新規一致は0件。
- SFC `E5100` にDestiny Stone、`E5330` にEmerald対応rawがあり、基点 `E4A20` の10-byte固定長配置とB0/E8番号に整合。会話DCF98/DCF9Bにも `2D E8 / 2D B0` がある。
- B0/E8の名称展開は固定長table配置・番号・周辺文脈からの**強い推定**。2D handler全体を逆アセンブルして一般仕様を完全証明したものではない。
- SFC既存の03FA通常応答と、WSCの0406提案/0407承諾後追加展開を分離。既存本文をWSC文面で置換せず、既存会話の再配置もしない。
- Magic Island台詞は28断片中9断片=既存本文対応、19断片=追加系列候補として記録。19断片がSFC全領域・全生成方式に存在しないとは断定しない。
- 新規性証明だけのためにSFC全会話engine・全動的文字列生成まで解析範囲を広げず、Magic Islandの新旧照合はここで区切る。
- 元Work記録ではcompare script/JSONと `WSC_magic_name_reference_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_シェリル台詞のSFC照合.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_シェリル台詞のSFC照合.md

- SHA-256: `1a98e48aea68cb43e89684f83d91e01633d5f0b81e2ed5baed250e2a7862ebe3`
- Size: `3,084 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_SHERYL_SFC_TEXT_COMPARISON_2026-09-10.md`
- Sheryl台帳59断片のrawを原ROMと照合し、同一rawをまとめると15種類の本文。
- SFC会話領域との限定比較で部分対応候補は2種類: `デステニィストーンは` と `もっています`。前者は別文脈にも出る主題句、後者は一般的な短い語尾で、Sheryl説明event全体の一致根拠とはしない。
- 残る13種類は追加系列の文面候補として保持するが、SFC全領域・全生成方式での不存在証明ではない。
- 比較方法はMagic Islandで訂正済みのものを継承。句読点shiftなし、比較時のみ空白/SFC改行10を除外、3F漢字argument保持。B0/E4名称展開は候補であり2D handler全体の完全実証ではない。
- 041Aは戦闘後本文と同一rawだが対象event範囲でcall/jump未確認のため、本文一致を理由に実装必須eventへ格上げしない。
- WSC原文 `１０こある デステニィストーン` はそのまま保持。通常取得石9個・Black Diamond非復活という仕様方針を理由に本文を `９こある` へ独自変更しない。
- 原文raw・表示用rawは変更していない。
- 元Work記録ではcompare script/JSONと `WSC_sheryl_sfc_text_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_終了条件再監査_2026-09-10.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_終了条件再監査_2026-09-10.md

- SHA-256: `f92257f2aba613a34189cba0d4c53d877283e70057423b17c6afe31c676b336f`
- Size: `4,547 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_PHASE1_EXIT_CRITERIA_REAUDIT_2026-09-10.md`
- 新規ROM実測ではなく、既存成果をA/B/Cへ再対応させた監査。後続で解消・範囲修正された「未確認」を累積せず、第1工程必須残件を2系統へ縮小。
- A Sheryl系列: 入口配置、7石、初回/再訪、選択肢、F7前後、結果処理、E4/C2更新まで既確認。残る必須確認は通常0EF7入口から戦闘後処理までの対象actor・event保持状態の接続。
- B 台詞: 本文分類は進んでおり、残る必須確認は未確定字形と話者 / 表示対象。全ROM不存在証明は要求しない。
- C Magic Island: 通常系列を説明できる水準として、第1工程では追加の往路・上陸・全特殊経路調査を要求しない。全frame入力不可、AD表示反映時点、任意event等は限界として保存。
- 040B自身に取得済み判定がない事実は維持し、通常進行上の再実行抑止はevent継続と0072後AD渡航制限の組合せで説明する。
- Aの再確認対象は `0EF7→0400→0403→F7→result00/01→0404/0405`。7石/空き1枠/選択肢境界は再試験しない。
- 状態注入fixtureを実際の勝利/敗北と表現しない。result02の全bug route到達不能証明も要求しない。
- 元監査は歴史的動画照合も根拠に挙げるが、その動画照合成果物自体は現在の時系列レビューでは未レビュー。動画由来の個別事実をこのレビューだけで確認済みへ昇格させない。
- 次の成果物 `WSC第1工程_シェリル戦闘前後の参照対象.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_シェリル戦闘前後の参照対象.md

- SHA-256: `c49034bb0a50af775534e1d7f18093f200f37556a9ca755ebcd73065357afe10`
- Size: `2,498 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_SHERYL_BATTLE_REFERENCE_RETENTION_2026-09-10.md`
- 戦闘入口の接触対象と、後続会話で位置判定する0400 NPCは同じ保存ポインタを継続利用しない。
- F065接触対象はE06Eへ保存されるが、結果処理合流0x3E1BA9でE06E=0。これはpost-event0404呼出し前。
- native80はactor列からactor+5F=0400の対象を改めて検索し、保存E06Eを使用しない。map02/AAで0400 NPCと0EF7接触recordが別配置である既確認結果と整合。
- F7 tableのpost-event0404はF0C0へ別管理され、E06E clearと独立。F0C0!=FFFFかつC000=2なら0404を呼ぶ。
- 0404はE4処理後に3F=2/C2=1/C3=1。後続制御は3F=2から0405へ接続する。
- result01は承諾時3D=2からC000=0となり、0404報酬条件を満たさない。実戦敗北映像確認済みとはしない。
- 入口レビューのE06D low-byte F7保存と、今回のE06E接触対象保存は別値として区別する。
- すべて原ROMの静的確認。全戦闘区間のwrite動的観測や、field復元後の0400 NPC実在通し観測は未実施。
- 次の成果物 `WSC第1工程_戦闘後フィールド復帰の限定確認.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。
- 元Work記録では `sheryl_postbattle_retention.json` と `WSC_sheryl_retention_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。



### WSC第1工程_戦闘後フィールド復帰の限定確認.md

- SHA-256: `e11b02d31bfbf91981473dc50cf8cec94d6e392deabaca9d5f7690a3ac9adca3`
- Size: `3,445 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_SHERYL_FIELD_REENTRY_2026-09-10.md`
- field再入場は3E1ADA、全初期化3E19CEとは別経路。battle後に全NPC/eventを初期化してからpost-eventを処理するmodelは採用しない。
- F0C0!=FFFFかつC000=2ならpost-eventを呼び、F191=3でevent実行loopへ進んだ後、0x3E1C2FでF0C0=FFFF。post-event IDは呼出し前ではなく実行後にclear。
- NPC後始末3E07EFの直接書込み先に+5F会話ID、+54/+56座標はない。描画/登録linkやresource解除で論理NPC dataを保持する構造と**強く整合**する。
- ただし3F3A7Eにはlink先への間接書込みがあるため、任意の壊れたlinkまで不変とは主張しない。
- native80によるactor+5F=0400 NPC再検索との整合は強いが、実際のF7全区間でのNPC保持・再検索成功は動的未観測。
- 0404→E4/C2更新→0405の既確認接続は維持。今回確定した主眼はF0C0 clear時点とfield復帰経路。
- 第1工程全体はまだ完了扱いにせず、次は追加台詞の未確定文字・話者・表示対象へ進む。
- 元Work記録では `sheryl_field_reentry.json` と `WSC_sheryl_field_reentry_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_追加台詞の字形と話者の照合.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_追加台詞の字形と話者の照合.md

- SHA-256: `9f56d47f62fca2848f749b82952b22426e34bb4e329d406c8a2b277fdfba9bcc`
- Size: `4,966 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_DIALOGUE_GLYPH_SPEAKER_AUDIT_2026-09-10.md`
- Sheryl59断片+Magic Island28断片=87断片を対象。87個の新規台詞という意味ではなく、重複とSFC既存本文を含む台帳数。
- 87断片の保存rawは基準WSC ROM指定位置と一致。使用文字codeは重複除外97種類。既存font復元方式で対象字形を描画・目視照合し、現在の文字対応表に訂正不要。
- F7は二点字形として既存転記「‥」を維持。F7 F7を別句読点へ正規化しない。Diamond本文の「ヤ」はDFのまま保持。
- 字形確認からUnicode全角/半角、FE/FF余白、改行/吹出しlayoutまで確定しない。rawと表示commandを保持。
- Sheryl側、player choice、Wey=Quevin側、起床人物側、再訪等をevent順へ整理。ROMだけで人名tagまで直接確認できない箇所は強い推定として維持。
- 040Bの石説明は特定話者を割り当てない。同じ13 0Bが別台詞にも先行する事実だけで同一人物の発言とはしない。
- 041Aは類似本文があっても通常系列への接続未確認のため発言順へ追加しない。
- 元成果物は一部話者整理に歴史的動画照合を使うが、その動画成果物は現在の時系列レビューでは未レビュー。動画由来事実をこのレビューだけで独立確認済みへ昇格させない。
- B=追加台詞残件は、第1工程の実装仕様選択に必要な水準まで整理されたと評価可能。ただしこの成果物単独では第1工程完了を宣言しない。
- 元Work記録ではglyph audit JSON/PNG/scriptと `WSC_dialogue_glyph_checkpoint.zip` も作成されているが、今回は実体未取得のため未レビュー。
- 次の成果物 `WSC第1工程_終了条件最終評価_2026-09-10.md` の存在と目的だけ確認。内容は先取りして確定資料へ入れていない。



### WSC第1工程_終了条件最終評価_2026-09-10.md

- SHA-256: `b66054f467857f035a03b4bbf0e27637e5cbb0f986e95d5a1bd9a37d6ff6cbca`
- Size: `9,709 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_PHASE1_FINAL_GATE_EVALUATION_2026-09-10.md`
- 新規ROM試験ではなく、蓄積済み成果のA/B/C最終評価。
- 判定は A=未充足、B=充足（対象台帳範囲）、C=充足（通常系列）。第1工程全体はAの残件1点のため未完了。
- Aで残るのは、F7戦闘区間を実際に挟み、保存post-event情報と0400会話NPCが後処理へ接続し、0404のE4/C2更新と0405到達まで成立すること。
- Aの限定検証ではF0C0/C000/F064/0400 actor+5F/native80/0404/E4/C2/0405を観測対象とし、0404直接呼出しや条件を壊すregister差替えでは接続確認済みにしない。
- Bは87断片/97 codeのraw・font字形・event順・話者/表示対象整理までで対象範囲を充足。全WSC会話/全話者名/全layoutの完全解析は要求しない。
- Cは8石、空き9枠、承諾拒否、C0=2、9種復帰、0072、AD再渡航抑止までで通常系列を充足。全bug route・往路/上陸全面解析は要求しない。
- result02全特殊route、全主人公/全save、041A全域未使用、声の正体、SFC側実装成立性は第1工程完了条件へ追加しない。
- 元評価は一部で歴史的動画照合を根拠に含むが、その動画成果物は現在の時系列レビューでは未レビュー。動画由来個別事実は本レビューだけで確認済みへ昇格させない。
- 元評価の広い文字対応訂正履歴は、現在のレビューで直接確認済みの97 code font照合を超えて一般化しない。
- 次の成果物は `WSC第1工程_F7接続検証の開始状態.md`。ChatExport上ではこの時点ではまだF7戦闘・報酬到達に成功していないことだけ確認し、その後の成果は先取りしない。
- 元Work記録では `WSC_stage1_gate_assessment_checkpoint.zip` も保存されているが、今回は実体未取得のため未レビュー。



### WSC第1工程_F7接続検証の開始状態.md

- SHA-256: `31f78794c758ef648c62c024b60911ec3d019b797b8f1db2af2276007ffcc44b`
- Size: `3,177 bytes`
- レビュー結果: **採用（検証開始状態。A完了証拠ではない）**
- 反映先: `research/confirmed/WSC_SHERYL_F7_CONNECTION_START_STATE_2026-09-10.md`
- 通常play到達saveではなく、既存field保存状態にmap02/座標66,84/7石/C2=0を設定し、ROM自身のmap loadで検証用状態を生成。
- ROM生成された会話0400 actorはE7BE、0EF7接触領域はE839/E8B4/E92F。IDを手書きしたfixtureではない。
- 独立実行 `sheryl_f7_continuity_run.lua` でplayer inputから3E6A84固定戦闘入口と382419の0400 NPC再検索後座標読出しへ到達。E06D=F7と0400 actorの存在を動的確認。
- ただし座標判定後は中止側へ戻り、承諾/F7戦闘/result00/0404/E4/C2/0405へは未到達。第1工程Aは未完了のまま。
- `sheryl_battle_continuity.tsv` は前processとの同名log混在があるため証拠から除外。入口根拠は独立log `sheryl_f7_continuity_run.tsv`。
- `sheryl_f7_positioned.lua` の位置/方向RAM変更試行は接触開始に至らず、F03B等の人工設定を通常配置/公式条件として採用しない。
- 敵状態0x8000の人工終了callbackは準備したが今回未実行。新しいresult00/E4/C2/0405証拠ではない。
- 次は保存済みmap02状態から位置・向き/接触だけを合わせてF7前後を観測。0404直接呼出しを接続確認の代用にしない。
- ChatExport上ではこの後に複数の限定試行が続くが、次の別MD成果物は `WSC第1工程_完了報告_2026-09-11.md`。内容は先取りしない。

## 2026-09-11

### WSC第1工程_完了報告_2026-09-11.md

- SHA-256: `9d1fb901937bf5a3053f1f55540c8d82a951fb7a6ff456e165e7fd465d2bd58d`
- Size: `8,484 bytes`
- レビュー結果: **採用**
- 反映先: `research/confirmed/WSC_PHASE1_COMPLETION_2026-09-11.md`
- 第1工程Aで最後に残っていた、F7戦闘区間を実際に挟いだpost-event情報と0400 NPCの保持から、0404→E4/C2→0405→通常field復帰までの限定動的接続を確認。
- 成功試験は通常接触→0402→0403→F7入口→field再入場→0404→0405まで連続。戦闘中もF0C0=0404、E06D=F7、0400 actorを保持し、post-event実行後にF0C0=FFFFへclear。
- 完了後はC2=1、E4が追加され、元の7石も保持。通常field状態へ復帰後もE4/C2を保持。
- 戦闘短縮のため敵側state wordへ0x8000をORしており、通常攻撃だけでHPを削り切った実戦勝利、AI、戦闘バランスの確認とはしない。
- 1FA4、F0C0、E4、C2、0404/0405、0400 NPC IDは成功試験中に直接書き換え・直接呼出ししていないため、F7区間を挟んだ後処理接続の限定動的証拠として採用。
- 以前の接触失敗は位置・向きfixtureの問題。方向10で前方Y減算を使い、成功試験ではF03Bの不要な人工設定を含めない。公式event条件の変更ではない。
- A=充足へ更新。B=充足（対象台帳範囲）、C=充足（通常系列）を維持し、**第1工程全体を完了**とする。
- SFC側のF5安全性、HP40000、敵形式、画像、曲30、overlay、save影響、容量、統合試験などは第2工程以降。第1工程完了へ混ぜない。
- 元報告が参照する `WSC_stage1_completed_checkpoint.zip` は今回未取得のためZIP内部は未レビュー。

### SFC第2工程_追加イベントIDの識別境界_2026-09-11.md

- SHA-256: `c8d969cd95a0fc66150bae54b178a9436085565a71bc8c9d1f90960b374fab54`
- Size: `4,995 bytes`
- レビュー結果: **採用（ROM観測事実・PoC継承範囲・設計候補を分離）**
- 反映先: `research/confirmed/SFC_PHASE2_EVENT_ID_DISCRIMINATION_BOUNDARY_2026-09-11.md`
- 第2工程の最初の単位。resolverはfile 0x00201A / CPU 00:A01A。原成果物に記録された直接 `JSR A01A` byte列は0x002015 / 0x0021A4 / 0x00334Aの3か所。
- 3件は直接呼出しbyte列のscan結果であり、間接呼出しや全control-flowの網羅証明ではない。3番目の用途も未確定。
- 既存PoCの `index 0x0800` は名目event ID 0x0400に対応。event IDと2倍indexを同一視しない。
- 3072ケース結果は再実行せず既レビュー結果を継承。原版範囲外値、全RAM、interrupt、実event終了、任意追加ID tableの安全性は証明しない。
- `index >= 0x0800` を本番discriminatorには採用しない。原版由来の範囲外値まで追加側へ捕捉し得るため。
- 第一候補は「追加側由来と識別済みの要求だけ追加resolverへ送る」契約。具体的なhook / context / RAM / 識別解除方式は未確定なので確定実装仕様にはしない。
- WSC event IDは出典として保持し、SFC global IDの予約とは扱わない。
- 既存pointer tableの全面移動や敵形式固定長化は、この識別要件の解決策として採用しない。
- 9/23の既知正常状態で原版00FFを保持してNPC contextで解決先を変えた方式とは整合するが、後続実装を使って9/11時点の未確定事項を遡って確定しない。
- 次の単位はresolver呼出し・復帰経路とevent contextを追い、識別情報の保持・解除、追加→原版→追加の入れ子を扱える場所を確認すること。

### SFC第2工程_イベント呼出しと識別情報の保持_2026-09-11.md

- SHA-256: `01cce91c58f7524b19d0738b63eb1ac1910d212dc532398e11e4262aad33c116`
- Size: `5,665 bytes`
- レビュー結果: **採用（静的確認と設計候補を分離）**
- 反映先: `research/confirmed/SFC_PHASE2_EVENT_CALL_CONTEXT_RETENTION_2026-09-11.md`
- SFC event bytecodeの直接jumpでは先頭値04以上がnative処理側へ分岐し、WSC0400/0404/0405をそのまま置いても追加resolverへ届かない。原版04xx native領域を追加event namespaceとして一括で奪う方式は採用しない。
- この境界は直接jumpの解釈についての確認であり、subroutine引数や外部resolver入力へ無条件に一般化しない。
- opcode1B subroutineは9Bをdepthとして増加させ、8byte間隔のexecution state slotを選択してresolverへ進む。終了側はdepthを戻して親slotを再選択する静的構造。
- したがって追加側識別を単一global flagではなくdepth対応slotへ結びつける方式が有力。ただし具体的field/RAM/slot拡張方法は未確定の設計候補。
- fetch/cursor側のDP相対9C/9E等とresolver側129C+Y等の対応を確定するには通常event実行時DPの動的確認が必要。旧resolver PoCのDP=0を通常実行へ流用しない。
- 原版cursorにbank増加処理があるだけでmulti-bank追加segmentの安全性は証明しない。当面bank非跨ぎを候補とするが確定仕様ではない。
- slot数、depth上限、overflow/underflow、abort/error時巻戻し、識別情報の格納先は未確認。
- 9/23の既知正常状態にあるcontext分岐・実行状態退避復元とは整合するが、後続実装から9/11時点の具体方式を遡って確定しない。
- 次は短い原版subroutine呼出しを動的観測し、DP/9B/X-Y/親子cursor/復帰の実値を確認する。

### RS1_resume_checkpoint_2026-09-11.zip（Mesen関連削除後の軽量版）

- Size: `1,772,875 bytes`
- SHA-256: `7938f4230fd39ce8852c64f427a5723da04f730ec9ae7f6d476b3509281f5c19`
- ZIP entries: `336`
- ZIP CRC test: **pass**
- レビュー結果: **部分採用（再開に有用なメタ情報・証拠・sourceのみ選別回収）**
- 反映先: `checkpoints/RS1_resume_2026-09-11/README.md` / `checkpoints/RS1_resume_2026-09-11/MANIFEST.json` / `research/evidence/`
- 軽量化前READMEは約107MiB・3041 filesの完全checkpointを前提としていたが、今回のZIPではMesen source/builddeps/home/video等が意図的に削除済み。
- そのためZIP内の `FILELIST.tsv` / `SHA256SUMS` / `checkpoint/verify.py` は削除前3041-file版のままでstale。現在の軽量ZIPへ `verify.py` を実行すると意図的削除分をMISSINGとして報告するため、軽量版の完全性証明には使用しない。
- 現在の軽量ZIPそのものについて、size/SHA-256/entry count/ZIP CRCを新たに採取してcheckpoint台帳へ記録した。
- 第2工程の静的根拠 `stage2_id_boundary.json` / `stage2_event_context.json` を直接証拠として回収。
- 未完了動的試験 `sfc_call_context_v2.lua` と `sfc_call_context_v2.tsv` も回収したが、TSV末尾は **TIMEOUT**。目的のsubroutine call/return成功証拠ではなく、失敗試行の記録として扱う。
- SFC RecentGames由来 `Savestate.mss` は停止ログ約0.06秒後の保存候補だが復元未検証。binary本体はGitHubへ置かず、size `189,509 bytes` / SHA-256 `2b1b706179ba82cf265b04415eb1f7affa7156dc5c21b2acbffb7e4d8099c3e7` と未検証statusだけを回収台帳へ記録。復元専用Luaのみ保存。
- WSCの3 savestateもbinary本体は登録せず、identityだけを回収台帳へ記録。
- ROM本体・派生ROM・Mesen binary/source・大量log/image/video・旧3041-file manifestはGitHubへ移していない。
- 旧overlay PoCのbuilder/protection verifier/resolver matrix/F5 audit/song30 decoderは歴史的再現source snapshotとしてcheckpoint配下へ回収。現在の本番設計へそのまま流用しない。
- このcheckpoint回収は新しい技術結論ではないため、レビュー位置は進めない。

### RS1_resume_checkpoint_2026-09-11.zip（軽量化版）

- Size: `1,772,875 bytes`
- SHA-256: `7938f4230fd39ce8852c64f427a5723da04f730ec9ae7f6d476b3509281f5c19`
- ZIP entries: `336`
- Expanded total: `8,500,312 bytes`
- ZIP CRC: pass
- レビュー結果: **部分採用／再開資料として抽出**
- 反映先: `checkpoints/RS1_resume_checkpoint_2026-09-11.md` ほか
- ユーザーがMesen関連を削除して軽量化した版。ZIPコンテナ自体のCRCは正常。
- ただし内部 `FILELIST.tsv` / `SHA256SUMS` / `verify.py` は削除前の構成を参照しており、verify実行は削除済みMesen/build dependency等をMISSINGとして失敗。軽量化ZIP全体をmanifest検証済みにはしない。
- `checkpoint/RESUME.md`、stage2 evidence JSON、ROM identity、savestate identity、未完了call-context Lua、restore helperを個別に抽出してGitHubへ登録。
- SFC RecentGames自動保存候補 `Savestate.mss` は189,509 bytes / SHA-256 `2b1b706179ba82cf265b04415eb1f7affa7156dc5c21b2acbffb7e4d8099c3e7`。停止直後候補だが復元未実行・CPU frame一致未確認のため、既知正常checkpointにはしない。
- runtime identityとしてheadless runner SHA-256 `2a73052887a03dd111a19f6561c2828ca6f4ee16c94f1e85200e0429d3d6a743`、MesenCore.so SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`、source commit `b9fa69ddc6d0a331fb103fdb5eef6904305703c2` をcheckpoint manifestに保持。
- 3041-file旧パッケージやMesen source/binary一式そのものはGitHubへ移さない。

### SFC_call_return_checkpoint_2026-09-11.zip

- Size: `1,095,367 bytes`
- SHA-256: `da1e00bd29dbf0132d266ac9a9d3a0c5e2c05bfb7ade670e12160fe73136b52d`
- ZIP entries: `34`
- Expanded total: `2,725,113 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 33/33一致
- レビュー結果: **採用（限定動的確認）**
- 反映先: `research/confirmed/SFC_PHASE2_ORIGINAL_CALL_RETURN_DYNAMIC_2026-09-11.md` / `checkpoints/SFC_call_return_checkpoint_2026-09-11.md`
- 修正版SFC runnerでPort1をSnesControllerとして明示設定。旧runnerはcontroller未設定だったため、旧v2/v3/v4のopening待機を入力成功証拠として扱わない。
- この訂正は入力非依存のresolver 3072-case比較を無効化しない。
- v5はdepth `0→1→0` を観測。v6を主証拠とし、depth `1→2→3→2→1`、DP=1200、A01AのY=depth×8、A168/A0A5で親slot復帰、最終A0A5親dispatch再開を確認。
- 親cursor/endは子・孫実行中も対応slotに保持され、復帰後に再選択された。
- 今回のrouteは `1684 bit0=1` の原版alternate table / bank00 eventに限定。通常会話table `bit0=0` へ一般化しない。
- 以前のRecentGames recovery候補 `2b1b70...` はv3で実際にload成功。復元未検証という状態は更新。ただし元v2停止瞬間との完全同一性までは別途証明していない。
- 次は保存地点から通常会話table側 `1684 bit0=0` の同等call/returnを限定確認する。

### SFC_normal_dialogue_progress_2026-09-11.zip

- Size: `1,713,400 bytes`
- SHA-256: `44bf29619f60032faad98f32c96598ac4861ba179a252fa522188d88baca3627`
- ZIP entries: `93`
- Expanded total: `9,120,645 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 92/92一致
- レビュー結果: **採用（進行確認。call-return完了ではない）**
- 反映先: `research/confirmed/SFC_PHASE2_NORMAL_DIALOGUE_RESOLVER_PROGRESS_2026-09-11.md` / `checkpoints/SFC_normal_dialogue_progress_checkpoint_2026-09-11.md`
- 通常table `1684 bit0=0` でresolver A01Aへ到達。ID0100、0278、0174を動的観測し、いずれもDP=1200 / Y=0000 / depth=0。
- 原版pointer tableの対応と後続context addressは整合。0174→1A:FA58..FA5F、0278→1B:B47D..B516等。
- v11ではresolver外のPC01:A5B9 / 01:A243でDP=1800も観測。DP=1200をCPU実行全体へ一般化しない。
- v13/v14は城内でdepth0の通常event終了付近を観測。通常会話側opcode1B子callは未到達。
- v15はYで道具画面へ入りmode1684=01 / depth1となるため、通常会話継続の再開点には使わない。
- 推奨再開stateはv14/last.mss、130,003 bytes / SHA-256 `6f65db1c521d86ee328d0cadd932e447243ea90b3c1bbac3169085c3fd9d2e64`。binary本体はGitHub未登録、identityを台帳へ保持。
- 会話領域のliteral 1B 526件はbyte scan候補数にすぎず、526個のsubroutine命令とは扱わない。
- 次は無作為入力ではなく、通常tableで実行可能かつopcode1Bを命令境界として持つ原版eventを1件だけ静的に特定し、そのeventを狙ってcall-returnを観測する。

### SFC_normal_call_verified_checkpoint_2026-09-11.zip

- Size: `647,635 bytes`
- SHA-256: `7d8ab5ff9b622fa4196222fac2c7852261e6beb35c8ad67151d1e73b039160ae`
- ZIP entries: `15`
- Expanded total: `869,939 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 14/14一致
- レビュー結果: **採用（入口ID差し替えfixtureによる限定動的確認）**
- 反映先: `research/confirmed/SFC_PHASE2_NORMAL_CALL_RETURN_DYNAMIC_2026-09-11.md` / `checkpoints/SFC_normal_call_verified_checkpoint_2026-09-11.md`
- 最初の通常resolver A01A到達時だけ、X `0100→0046`、DP+1F/20 `0200→008C` へ差し替え。その後のchild ID、depth、親子pointer、復帰先、mode1684は人工変更していない。
- 原版route `0046→002E→0046` を観測。depth `0→1→0`、mode1684=00、DP=1200。
- B399以降、親slot0 `D0 97 1A D2 97 00 00 00` を子終了まで保持。子はslot1 `1A:90B8..90E1` を使用。
- A154でchild current=end、A168でdepth0へ戻り、A0A5で親cursor `1A:97D0` / end `1A:97D2` を再選択して親dispatch再開。
- checkerは親保持、depth、DP、mode1684、基準ROM SHA-256を検査してPASS。
- 通常playで0046へ自然到達したこと、0046全文表示、親残り2byte後のfield復帰、任意depth、異常復帰、追加event相互呼出しは未確認。
- ZIP内 `after_redirect.mss` は0 bytes。元報告の「変更前後の保存状態を保持」のうちafter_redirect savestate本体は成立しない。ただしFIXTURE_BEFORE/FIXTURE_AFTERの値はtraceに残り、before_redirect/call_entry/lastは有効。
- alternate tableとnormal tableの両routeでdepth別8byte contextによるcall-return機構が限定動的に確認されたため、次は追加側provenanceを扱う境界をentry / opcode1B child call / parent restoreへ絞る。

### SFC_overlay_dispatch_contract_checkpoint.zip

- Size: `11,065 bytes`
- SHA-256: `5f70f568dfe8827412b207ec8a9e1693be3a10f23fcc750697963118e203bc1e`
- ZIP entries: `7`
- Expanded total: `29,924 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 6/6一致
- レビュー結果: **採用（設計契約候補。ROM実装ではない）**
- 反映先: `docs/design/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.md` / `research/evidence/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.json`
- 新規ROM解析・CPU試験・hook・ROM生成はなし。既レビュー済みのID境界、event context、normal call fixtureを統合した設計整理。
- original-originはID値にかかわらずoriginal resolver/semanticsへ通す。thresholdやbank addressだけをoverlay authorizationにしない。
- overlay activationはapproved entryまたはoverlay-origin control transferだけが生成する候補。
- overlay→original callではchildをoriginalとして解決し、parent overlay identityを保持する。単一global boolだけでは不十分。
- jumpはcall depthを増やさずcurrent logical identityを置換する候補。
- returnは独自depth--ではなく原版engineの実際のunwind結果に追従し、surviving parent provenanceへ戻す。
- hook role候補はapproved entry、A01A resolver、B385..B39B call、A172..A1A4 jump、A154..A168/A0A5 return。exact patch spanやhook本数を確定したものではない。
- logical keyとしてactivation generation / interpreter context / call depthを置くが、これらをそのままWRAMへ格納する仕様ではない。
- overlay control metadataをsegment+instruction offset→operation/target-domain/target-idとして持つ案は候補。専用opcodeやID範囲は未確定。
- 未解決: native/menu/interrupt中のcontext ownership、root/abort/load/reset/repeated unwindのinvalidaton、safe RAM/capacity、1684等の復元粒度、ABI/register/DB/DP保存、Sheryl/Magic Islandの実SFC entry gate。
- 次はnative/modalへの移行を1経路だけ追い、provenanceを保持・退避・破棄すべきlifecycle地点を確認する。

### SFC_native_boundary_checkpoint.zip

- Size: `839,566 bytes`
- SHA-256: `d6a3c7c4123a611b65ff85d094127a8fcc547fe82a3fbd48dcc637c8e3822ffc`
- ZIP entries: `24`
- Expanded total: `1,152,865 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 23/23一致
- レビュー結果: **採用（native command0800の一経路に限定した動的確認）**
- 反映先: `research/confirmed/SFC_PHASE2_NATIVE_BOUNDARY_RETENTION_2026-09-11.md` / `checkpoints/SFC_native_boundary_checkpoint_2026-09-11.md`
- 原版event0100内のnative command0800を、保存state読込＋A入力のみで観測。ROM/CPU/RAM注入なし。
- A17F→A184→native→A188→A18D→A0D2を83 framesで往復。
- native中DPは1200→1800→1200へ変化するが、event context `129B..12BB` の33 bytesはbegin/restoredで一致。
- したがって今回の経路では、native側へ移っただけでevent provenanceを破棄してはいけない。同一event contextへ復帰する。
- X/Y/DP/DBR/Pは原版outer sequenceで復元されたが、Aは `8000→8802` のまま。全CPU状態をbegin値へ巻き戻す設計は原版結果を破壊し得るため採らない。
- WRAM1200..13FFの512byte比較では12F5がDA→87。広いWRAM snapshot/restoreも不適切。
- A184/A188..A18Dはこの経路のprovenance保持/再選択を観察する候補境界にはなるが、本番hook位置・命令長・ABIを確定したものではない。
- 初版scriptは命令境界誤りで失敗、2回目は全命令traceでtimeout。成功証拠は3回目のbounded run。
- 他native command、menu、battle、interrupt、abort/load/reset、root event終了は未確認。
- 次はA0D2停止状態からroot event終了→次root開始を1回だけ追い、old provenanceの破棄地点とnew generationの作成地点を確認する。

### SFC_work_plan_and_partial_checkpoint.zip

- Size: `495,727 bytes`
- SHA-256: `3cf2a94e981e105cce2b9fbf46fbb7b589f6e6c0d37d7c934a88bdd28b52eb1c`
- ZIP entries: `14`
- Expanded total: `533,834 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 13/13一致
- レビュー結果: **計画は採用／root lifecycleは部分観測として保留**
- 計画反映先: `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md`
- 部分観測反映先: `research/evidence/SFC_ROOT_LIFECYCLE_PARTIAL_2026-09-11.md`
- ユーザーが残作業順、依存、終了条件、単位ごとの確認停止を承認。本実装開始は別途明示承認が必要。
- 画像・曲の表現可能性はprovenance完全解析を待たせない。save/RAM影響は配置確定前、容量確定は敵・画像・曲・codeのSFC形式実測後。
- 共通試験を工程0へ追加。ROM/core/runner/state同定、合法callbackでの復元・保存、controller設定、API readbackとgame-side入力受付、log、保存state再読込み、明示停止、clean exit、Lua例外なしをPASS条件とする。
- field開始候補v14は既知identity `130,003 bytes / 6f65db1c...` だが、次単位で実ファイル再取得・同定・復元・画面確認するまで利用可能とは扱わない。
- root lifecycle部分観測ではframe5502 A0DEでdepth0/current=end=1A:FA5F、5503 9FB0、5582 mode01で9FF7→A01A ID0007を観測。同じDP1200/depth0でも別table側開始が起こり、old slot bytesが最初の入口時点で残る。
- したがってID変化、DP、depth0、slot内容だけをroot generation判定に使えないという設計警告は維持。
- ただしpart2はframe callback内createSavestateで例外、停止条件不一致、clean exitなし、candidate state再読込み未確認。root lifecycle完了・正常試験とは扱わない。
- `root_end.mss` と `next_root_entry.mss` は非空exec-callback saveだがreload未検証。verified checkpointへ昇格しない。
- 次はroot lifecycleを続けず、共通試験PASS→通常フィールド会話一例の順で進める。

### SFC_common_probe_field_checkpoint.zip

- Size: `1,211,255 bytes`
- SHA-256: `800bb228a562fd29ed415eb51691edd6af9a62d4b3c265141ac43748d153659f`
- ZIP entries: `78`
- Expanded total: `4,594,773 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 77/77一致
- レビュー結果: **共通試験PASS／通常フィールド会話は未完了**
- 共通試験反映先: `research/confirmed/SFC_PHASE2_COMMON_TEST_GATE_2026-09-11.md`
- 未完了会話反映先: `research/evidence/SFC_FIELD_CONVERSATION_PENDING_2026-09-11.md`
- v14 field state `130,003 bytes / 6f65db1c...` を実体から再取得・hash一致・復元。
- ROM/core/corrected runnerのidentityは既レビュー値と一致。Port1=SnesController。
- save runは合法main-CPU exec callbackでstate作成、CPU+WRAM1200..13FFの期待値を保存してPASS_STOP、returncode0。
- reload runは同stateを別プロセスで読み戻し、K/PC/D/DBR/A/X/Y/SP/PSとWRAM1200..13FFが期待値と完全一致、RELOAD_MATCH_PASS_STOP、returncode0。
- accepted common-test formはsave/reloadを2 bounded processに分離し、同checkpointの短いinput diagnosticでgame-side deliveryを補完。ユーザーが工程0 PASSとして採用。
- 廊下input diagnosticではrightがJOY1=0100、AがJOY1=0080となり、sampled game RAMにも対応bitが到達。解除後は0へ戻る。
- したがって会話不応答をcontroller未設定・setInput失敗・API readbackだけの問題として再試行しない。
- 通常会話resolver / parent-child / parent resumeは発生せず、Unit1は未完了。
- 最新state `0cbff606...` はexec callback保存だがreload未確認。次単位はまずstate再読込み・画面/CPU確認を行う。
- upper-roomの表示は後に設備と判断し、NPC証拠には使わない。廊下の人型表示も接触・相対位置未確定。
- `field_exit/screen_024.ppm` は途中までの画像データで、画面判断から除外。
- 次は待機延長や周期A入力ではなく、位置・向き・移動状態・contact/collision・会話受付gateへ調査を絞る。

### SFC_natural_call_candidates.zip

- Size: `4,095 bytes`
- SHA-256: `1a936729d8048d43cd9df4cecf33157a98218a94768aa437b4c4d824cbf4f4e5`
- ZIP entries: `4`
- Expanded total: `7,985 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3一致
- レビュー結果: **採用（ROM直接の通常会話子呼出し候補確認）**
- 反映先: `research/confirmed/SFC_NATURAL_CALL_CANDIDATES_2026-09-12.md` / `checkpoints/SFC_natural_call_candidates_checkpoint_2026-09-12.md`
- 新規ゲーム操作・ROM変更・savestate更新なし。
- event0355はpointer-defined range `0DFC8E..0DFC96`、raw `1B 00 6E 1B 00 70 00 71`。
- 既レビュー済みopcode1B意味に基づき、0355は006Eを呼び、復帰後0070を呼ぶ候補として確定。
- 006E/0070は船案内文系のfragment。仮decode全文は共通文字表の限界があるため公式文面として採用しない。
- event0077も先頭 `1B 00 45` で0045を呼ぶfallback候補。
- scanはpointer-defined event entry先頭のknown 1Bだけを列挙。全bytecode decoderでも全call一覧でもない。
- NPC、map、配置、自然到達、current saveからの到達コストは未確認。
- 034DとIDが近いことを同一場所/NPCの根拠にしない。
- 次は0355を参照するNPC/map配置だけを静的に追う。遠い進行が必要なら0077と到達コスト比較。ゲーム操作前に対象NPC/mapを提示する。

### SFC_0355_placement.zip

- Size: `4,831 bytes`
- SHA-256: `180f0d3e544cefad81eb1c9b34487c3a2647cb810d79b9db9f14604044b72d5f`
- ZIP entries: `4`
- Expanded total: `12,904 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3一致
- レビュー結果: **採用（直接確認と強い推定を分離）**
- 反映先: `research/confirmed/SFC_0355_PLACEMENT_REFERENCE_2026-09-12.md` / `checkpoints/SFC_0355_placement_checkpoint_2026-09-12.md`
- map index15のplacement block `0C0C7D..0C0CF2` 内、record `0C0CB6` の+6/+7が `55 03` でevent0355を参照することをbounded parserで直接確認。
- controlとしてmap0Aの同形式解析が、既に自然会話で観測済みの034D recordと整合。
- map header name index2Fを8byte固定長name tableへ対応させてオービルと読むことは強い推定。SFC loader/display-name lookupは動的未確認。
- target bytes `3C 4D` を初期座標 `(60,77)` と読むことも同じbounded record-formatに基づく強い推定。
- child006E/0070の船案内文fragmentとplacement evidenceは「オービル案内/船情報NPC」解釈と整合するが、NPC roleは直接確認ではない。
- leading `00 0F`、`04 0D`等のfield意味、表示条件、移動、向き、runtime current座標は未確認。
- screen上NPC、natural interaction→0355、current Ismas stateからのreachabilityは未確認。
- 元Work末尾の「イスマス序盤からオービルへ行けるか」は歴史的な確認質問であり、現在ユーザーへの質問・次taskとして扱わない。

### SFC_gray_boat_call.zip

- Size: `736,093 bytes`
- SHA-256: `64e52caf8525effd753bd6674a744b4e5d641a20874f1247da1891c451ee0b16`
- ZIP entries: `28`
- Expanded total: `1,980,660 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 27/27一致
- レビュー結果: **採用（自然入力で通常フィールド親→子呼出し確認。親再開は未確認）**
- 反映先: `research/confirmed/SFC_NATURAL_FIELD_CHILD_CALL_2026-09-12.md` / `checkpoints/SFC_gray_boat_call_checkpoint_2026-09-12.md`
- 3 bounded runはいずれもexit code0。ROM patch・CPU/RAM注入・人工event-ID差し替えなし。
- frame2517に通常resolverでevent0130、mode1684=00、DP1200、depth0を観測。
- frame2519にB385→B399→9FF7/A01Aでchild0015へ。depth0→1、child Y=0008。
- parent slotは `1A:E8A7..1A:EB00` を保持し、child slotは `1A:8B48..1A:8B87` を使用。
- これは人工fixture0046→002Eとは独立した自然入力のnormal-table child-call証拠。
- decline選択後、ID01FFを同じdepth1で解決し、A0DE時にはdepth0へ戻る。後に9FB0を観測し、最終画面は同じfield/boat areaへ復帰。
- ただしA154/A168→parent A0A5の通常child-end resumeは観測されず、PARENT_RESUMED markerもない。parent0130のE8A7以降再開は未確認。
- decline branchが会話全体を終了するという解釈は強い推定で、途中全instructionの連続traceではない。
- source screenshotは船案内promptと「のらない／のる」を保持するがbinary画像本体はGitHub未登録。ZIP identity/hashで追跡。
- 元Work末尾の「のる側を静的確認する」は歴史的な次step提案であり、現在のユーザー依頼として扱わない。

### SFC_boat_board_branch.zip

- Size: `5,395 bytes`
- SHA-256: `67f2cb37411e3a240fd4dc701aca612d2aafa9c649644efb4ac5394d7c055015`
- ZIP entries: `4`
- Expanded total: `9,479 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3一致
- レビュー結果: **採用（のらない全体終了は確定／のる成功側parent resumeは条件付き静的のみ）**
- 反映先: `research/confirmed/SFC_BOAT_BOARD_BRANCH_STATIC_2026-09-12.md` / `checkpoints/SFC_boat_board_branch_checkpoint_2026-09-12.md`
- event01FF rawは `40 4B`。native dispatchは00:B861へ入り、`STZ $9B; JMP A0DE` を実行。したがって「のらない」はcall depthを0にして会話スタック全体を明示終了する。
- child0015のchoice1は0D0B77から別sequenceへ進む。choice handlerにはinvalid/cancel stateもあるため固定2-target表として一般化しない。
- 01C9は「お金がたりません」に対応するtextを含み、末尾が同じ `40 4B`。不足側も親復帰ではなく全体終了。
- 成功側は末尾 `1E 0B`。generic1Eがcommon処理から正常復帰した場合A0D2へ戻るため、common0Bがdepth1を保ってchild endに到達すれば既存A154/A168/A0A5でparent0130へ戻る経路はある。
- ただしcommon0Bの内部、実際の支払い・乗船・map移動、成功側parent0130 resumeは未確認。
- Unit1は自然child call確認済み、decline/不足終了形まで整理済み、ordinary parent resumeのみ未達。
- 元Work末尾の「保存済み選択画面からのるを試す」は歴史的次step提案であり、現在のユーザー依頼・実行許可として扱わない。

### SFC_gray_parent_return.zip

- Size: `307,137 bytes`
- SHA-256: `8c3b0acdcb04515ff6ffc2c8a31205cfca0ddc0b036fd67e70d321d179eb5c99`
- ZIP entries: `18`
- Expanded total: `905,430 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 17/17一致
- レビュー結果: **採用（自然通常NPC会話の子終端→親復帰を動的確認）**
- 反映先: `research/confirmed/SFC_NATURAL_FIELD_PARENT_RETURN_2026-09-12.md` / `checkpoints/SFC_gray_parent_return_checkpoint_2026-09-12.md`
- 保存済み「のる」選択stateから自然経路を継続。ROM patch・CPU/RAM注入・人工event-ID差し替えなし。
- restore時 depth1、parent `1A:E8A7..1A:EB00`、child `1A:8B71..1A:8B87`。
- frame2658 A154でchild current=end `1A:8B87`、depth1。
- 同frame A168でdepth0へ戻り、parent contextは同一。
- A0A5でX0000、parent cursor `1A:E8A7` を確認してPARENT_RESUMED停止。
- DP1200 / mode1684=00を全主要点で確認。checker PASS、exit code0。
- 停止点は再開親opcodeの実行直前。支払い額、引落しtiming、乗船後のmap移動、会話全終了は未確認。
- これでUnit1の終了条件「自然通常会話でresolver、DP、depth、親子cursor、親再開を一例で対応付ける」を満たす。
- Unit1を**PASS / 完了**へ更新。
- 元Work末尾の「次はHP40000・敵形式…」は歴史的な次step提案であり、現在の実行指示として扱わない。

### SFC_remaining_work_HP_policy.md

- Size: `4,571 bytes`
- Lines: `37`
- SHA-256: `997cd09dd60784cfbc3aad32621d8c84099742bf3dd7e4a90b133746fc18d7cc`
- レビュー結果: **採用（HP方針差分・既存断定の訂正）**
- 反映先: `docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md` / `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md`
- HP40000を原版で安全に扱えるなら修正しない。
- 少数の局所修正で済み影響範囲を説明できるならWSC HP40000維持案を示す。
- 広範な戦闘演算・敵形式変更が必要なら40000追求を止め、実測で安全性を確認したSFC原版上限候補へ合わせる。
- **具体的なSFC安全上限は未確定**。
- 旧資料の「SFC原版に符号付き上限問題がある」という断定は現行確認済み事実へ引き継がない。
- `32767`、`32768`、`40000`は必要な境界実測候補であり、32767を上限と前提にしない。
- HP40000の修正必須も前提にしない。
- HPだけのために敵データ全体を再構成しない。HP以外の能力・公式仕様変更の承認ではない。
- F5は未決定。既存literal F5 scanは間接参照・特殊経路・既知bugとの無衝突を証明しない。
- Unit2を2A HP処理経路map → 2B境界実測/変更量評価 → 2C敵形式/F5限定監査へ分割。
- G&S 65535修正はSFC固有障害を特定した後に対応箇所だけ参照する探索ヒント。
- 表示は実在するHP表示経路のみ、saveは戦闘中HPが保存対象と判明した範囲のみ調査。
- Phase1 A/B/C、案3/overlay候補、原作保護要件、本実装未着手は変更なし。
- 元Work末尾のHP処理解析開始確認は歴史的質問であり、本レビューではUnit2Aに着手していない。

### SFC_HP_load_candidates.zip

- Size: `4,288 bytes`
- SHA-256: `b9deae218984d6a4a575ec555b21f408f45104a8ce866dcb3b57c125948ca173`
- ZIP entries: `4`
- Expanded total: `7,026 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3一致
- レビュー結果: **採用（Unit2Aの候補切分け。HP処理経路mapは未完了）**
- 反映先: `research/evidence/SFC_HP_LOAD_CANDIDATES_2026-09-12.md` / `checkpoints/SFC_HP_load_candidates_checkpoint_2026-09-12.md`
- 新規戦闘実行・ゲーム操作・ROM変更・CPU/RAM注入なし。
- selected enemy record先頭wordをraw確認: 00=001E、01=0089、E8=01F4、F5=0000、FE/FF=FFFF。これをそのままruntime HP値と解釈しない。
- 共通処理bytecodeの `0EA3EE..0EA440` に、base `8A08` と16byte record算出に整合する強い候補を確認。
- notable sequence: `04 1E`、`C1 10 E3 08 8A`、`1F 05 F3 D8`。
- called block `0ED8F3` rawは `27 96 27 96 06`。
- bank選択、×16、base加算、word read/cursor advanceという意味付けは現時点では候補。各VM handler未確認。
- native `0x015C84` 付近にも8A08加算があるが用途未確定で、数値一致だけではHP loaderと判定しない。
- HP格納先RAM、current/max HP、post-load補正、32767/32768、damage、heal、death判定は未確認。
- 16bit格納幅だけでHP40000安全とはしない。符号付き32767制限があるとも結論しない。
- Unit2Aは開始済みだが未完了。次の技術課題は候補VM命令の限定意味付けと最初の格納先への接続。
- 元Work末尾の「この候補が実際にHPを読み出しているか確認する」は歴史的次step提案であり、現在の実行指示として扱わない。

### SFC_HP_copy_path.zip

- Size: `4,613 bytes`
- SHA-256: `4fd16c351bd8597d02e963e83ee937446d413cfc3c9a35719fc7481ec41e9354`
- ZIP entries: `4`
- Expanded total: `8,324 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 3/3一致
- レビュー結果: **採用（敵record先頭word→RAM2箇所コピーを静的確認。HP役割は強い推定）**
- 反映先: `research/confirmed/SFC_HP_COPY_PATH_2026-09-12.md` / `checkpoints/SFC_HP_copy_path_checkpoint_2026-09-12.md`
- VM解釈を更新。前回候補だった `27 96=word read` は撤回し、pointer1396 incrementと確認。
- enemy index×16 + base8A08、bank1Eで16byte enemy recordを指す経路を確認。
- record先頭wordを `7F:600E` へcopyし、1396を2進め、1398を進めず同じsource wordを `7F:6010` へ再copy。
- この局所copyには32767 clamp/saturation/sign-bit rejectionを確認しない。
- ただしこれは**copy時点だけ**の結論で、HP40000のbattle arithmetic安全性を意味しない。
- `600E=current HP`、`6010=max HP` は対になった参照と初期化形から強い推定。役割確定はdamage/heal/death接続待ち。
- literal `0E60/1060` xref候補は保存したが、全てをsemantic xrefとして扱わない。
- HP40000安全性、修正要否、SFC安全上限は引き続き未確定。
- Unit2Aは進行中・未完了。次に必要なのは600E/6010の役割確定とdamage/defeat経路への限定接続。
- 元Work末尾の「両領域の役割を確定し、ダメージ・撃破判定へ接続」は歴史的次step提案であり、現在の実行指示として扱わない。

### SFC_HP_arithmetic_path.zip

- Size: `13,130 bytes`
- SHA-256: `ccb628001eb501c89abdf23e84f5f621e62b431c47282d9197f8e5a1e2aaf552`
- ZIP entries: `7`
- Expanded total: `29,110 bytes`
- ZIP CRC: pass
- `SHA256SUMS`: 6/6一致
- レビュー結果: **採用（Unit2A完了）**
- 反映先: `research/confirmed/SFC_HP_ARITHMETIC_PATH_2026-09-12.md` / `checkpoints/SFC_HP_arithmetic_path_checkpoint_2026-09-12.md`
- 新規エミュレータ実行・ゲーム操作・ROM変更・CPU/RAM注入なし。
- `7F:600E + slot*100` は減算・0下限処理へ接続しcurrent HPとして確定。
- `7F:6010 + slot*100` はheal cap上限として使用されmaximum HPとして確定。
- `1D:C6DA` は current = max(current - 13D7, 0) の経路。
- `1D:C596` は current = min(current + 13D7, maximum) の経路。
- native比較はreviewed pathでunsigned carry/equalityを使用し、bit15をsign判定に使う32767境界問題は確認されない。
- currentHP==0は追加処理へ進み、`1D:C6F4` でbattle-slotの600Dへbit20 OR後に後段へ接続。
- bit20のゲーム上名称、敵消去/演出、battle result完了、battle復帰は未確認。
- 別経路では600Dへ80を書くためbit20/bit80を同一意味と扱わない。
- Unit2Aの終了条件であるsource/load/storage/current/max/subtraction/range/zero judgment/heal path/minimum Unit2B observation pointsを満たす。
- HP40000用patchを追加する根拠は現時点でないが、**HP40000 battle-safeの判定ではない**。
- Unit2AをPASS/完了、Unit2Bをplanned next/not startedへ更新。
- 元Work末尾の境界値試験開始確認は歴史的質問であり、本レビューでは実行していない。

### SFC_HP_boundary_test.zip

- Size: `7,900,223 bytes`
- SHA-256: `d6f1a7f1c50f1af5d00f95e1717a068e0ffdcaede1f5f0850754f6f216db06e9`
- ZIP entries: `88`
- Expanded total: `8,328,862 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（Unit2B完了）**
- 反映先: `research/confirmed/SFC_HP_BOUNDARY_RUNTIME_2026-09-12.md` / `checkpoints/SFC_HP_boundary_test_checkpoint_2026-09-12.md`
- artificial CPU/WRAM fixtureで原版VM/native経路を実行。完成battleやROM patchではない。
- 26ケース中26ケースが期待値一致。damage17、heal9。
- boundary familyは32767 / 32768 / 40000。
- 40000-1=39999、40000-40000=0/zero、40000-40001=0/zero、40000-7232=32768、40000-7233=32767を実測。
- heal 39999+2/max40000は40000へcapし、effective amount1。
- reviewed pathについてHP40000用arithmetic patchは不要。32767へfallbackする根拠も得られない。
- **ただしglobal safe max=40000や65535は確定していない。**
- normal battle entry、damage generation、敵消去、勝敗確定、battle return、display、interrupt integration、F5は未確認。
- attempt1はsavestate callback misuse後に即停止しなかったため成功証拠に使わない。
- attempt2はcallback restrictionを明示確認した失敗診断。
- final harnessは26観測完了後、outer runner timeoutでexit124。clean exitとは扱わない。
- saved case26 startを別runでreplayし、40000-7233=32767、max40000、positive branchを1079命令で再確認。replay exit0。
- checkerはactual Mesen TSVをoracle値と比較し26件PASS、環境hash、preflight、checkpoint replayも検査。
- Unit2BをPASS/完了へ更新。
- 元Work末尾の「実戦一例で撃破・戦闘終了まで確認」は歴史的next-step提案であり、現在の実行指示として扱わない。

### SFC_Aisha_defeat_rescue_checkpoint.zip / SFC_Aisha_defeat_rescue_trace.md

- ZIP Size: `2,770,391 bytes`
- ZIP SHA-256: `b55633314a72d3d8214648c8817b7e3198dead5c03ba9ec164314e7b0c373067`
- ZIP entries: `97`
- Expanded total: `2,892,533 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 96/96一致
- Report Size: `3,126 bytes`
- Report SHA-256: `25726e0068c941be35c40ba22cf89c1603b6fa8ce5b1f48fc4e82cae787a4ad8`
- レビュー結果: **採用（原版アイシャ敗北→救済加入→強制再戦の自然経路）**
- 反映先: `research/confirmed/SFC_AISHA_DEFEAT_RESCUE_2026-09-12.md` / `checkpoints/SFC_Aisha_defeat_rescue_checkpoint_2026-09-12.md`
- ROM patch・CPU/HP/RAM injection・人工event-ID差替えなし。通常入力で戦闘し「うしろにさがる」を繰り返して敗北。
- HP1から実ダメージでHP0へ到達し、`C6DA -> C6F3 -> 9902 -> C6F4 -> CF8A -> D030` を観測。
- battle-slot statusは `00 -> 20`。
- battle終了後に草原へ復帰し、入力なしで救済NPCが加入。
- transition captureではframe150時点 Aisha0/50:s80、frame165でAisha1/50:s00・加入者100/100:s00、frame180で敵2体との再戦画面。
- 敵symbol外見から編成を決めず、接触後に実際に出現したformationを観測対象とする。
- 原版敗北側baselineとしては十分。今後同じ敗北を繰り返す必要はない。
- ただし再戦後のparty UI・通常入力受付・再戦完了、enemy defeat/victory、Shelah固定戦闘復帰は未確認。
- 従来expected core実体はtruncated ELF化しており、旧hashを上書きせずrecovery core/runnerを別同定。
- recovery core SHA `6c52fd...`、runner SHA `fc8918...`。旧MSS復元・入力・再保存・再復元・normal exitを確認したが互換性は今回経路に限定。
- Unit2BのHP40000 arithmetic決定は変更なし。今回の自然敗北はplayer HP0 downstream接続の実例であり、enemy HP40000自然実戦証明ではない。
- Unit3にはsupporting original-loss baselineとして記録するが、target fixed battle test完了にはしない。
- 元Work末尾の「再戦後のparty表示とinput受付を確認する」は歴史的next-step提案で、現在の実行指示として扱わない。

### SFC_loadout_capacity_checkpoint.zip

- Size: `293,215 bytes`
- SHA-256: `02a1b20883f565a9a5b134f4a424300f32f49c4399f399960aae52283489d74b`
- ZIP entries: `23`
- Expanded total: `586,970 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 21/21一致
- レビュー結果: **採用（Unit2C開始。敵可変長loadout容量と自然read path確認）**
- 反映先: `research/confirmed/SFC_LOADOUT_CAPACITY_2026-09-12.md` / `checkpoints/SFC_loadout_capacity_checkpoint_2026-09-12.md`
- SFC enemy recordは16byte。+0C/+0Dはbank1Eのloadout pointer。
- +0F上位3bitはequipment-like pair countで0..7組。
- +0F下位5bitはspell/school存在maskで最大5組。各pairは2byte。
- +0E bit7にoptional-prefix分岐あり。用途全体は未確定。
- natural encounter ID7Dでnative `09:F085/F0CE/F128/F15C` 系の実readを確認。
- ID7D loadout `1E:9D9B` から `31 02 38 02 34 02 C7 00` をframe3038で読出し。run exit0。
- 初回VM限定observerが空だったことを「loadなし」と解釈しない。native実行中の機械的vm表示もevent-VM位置と解釈しない。
- WSC Shelahのloadout6組・spell-side5組は9/8既存抽出の継承値で、今回WSC ROMを再readしていない。
- **項目数だけなら SFC 7/5容量内に WSC 6/5が収まる。**
- この容量事実だけを理由に既存敵全体を固定長化する必要はない。
- ただしWSC spell acquisition byte意味、SFC spell candidate生成、action候補、選択確率、optional prefix変換は未確認。
- F5はglobally blankではない。loadout pointer `1E:A05A`、equipment count5、既存10byte bodyを持つ。F5 collision safetyは未確定。
- Aisha rescueの再戦UI/input追試はrequired nextから撤回。generic normal-loss→title試験もShelah前提として追加しない。既記録事実は維持。
- Unit2Cは**進行中・未完了**。
- 元Work末尾の「Shelah術法5組をWSC/SFCで照合する」は歴史的next-step提案であり、現在の実行指示として扱わない。

### Sheraha_spell_storage_checkpoint_2026-09-14.zip

- Size: `535,450 bytes`
- SHA-256: `688680be79004007eaa0b5a9e34bdf603921f9a97f781028bd95783464039d8f`
- ZIP entries: `29`
- Expanded total: `681,590 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 28/28 payload一致
- Report: `deliverables/Sheraha_spell_storage_mapping_2026-09-14.md`
- Report SHA-256: `41ff43fc8d61eaad790cb315c99c4ddd378daa5489c0c9ba2a41b1c94d60ba85`
- レビュー結果: **採用（Unit2Cの術格納変換を確認。AI/行動選択は未確認）**
- 反映先: `research/confirmed/SHERAHA_SPELL_STORAGE_MAPPING_2026-09-14.md` / `checkpoints/Sheraha_spell_storage_checkpoint_2026-09-14.md`
- WSC F5末尾5pairは `A8 B1 / A8 55 / A8 41 / 28 00 / A8 48`。
- WSC実行観測のpower `00 28 00 28 00 28 00 28 00 28`、learned `00 B1 00 55 00 41 00 00 00 48` を保持。
- WSC bytesをSFC loaderへ単純投入するとlearnedは一致するが4組目power配置が不一致。
- 4組目のみ `28 00 -> A8 00` と変換するとSFC原版loaderがWSC観測と同一のpower/learned 20bytesを生成。
- SFC局所probeはROM file非改変。CPU/DP/WRAM人工設定、10 ROM-read return override、NMI/IRQ/DMA無効化のisolated test。
- WSC側は既存人工position fixtureを再利用。battle start frame187、F5 read frames274-275、SUCCESS frame306。
- WSC learned maskから12 spell ID/name候補を列挙。これは**候補集合**であり、12術すべての実戦選択観測ではない。
- 「ウォーターガン」はWSC名、SFC既存名は「ウオーターガン」。既存SFC名称変更の根拠にはしない。
- Drainはこの5pair block外で、12候補に含めない。
- 未確認: SFC learned-bit consumer、candidate生成、各候補の実選択、確率/turn/HP条件、Drain action encoding、F5 collision safety、integrated battle。
- early SFC stop logとWSC endFrame save error logは失敗履歴として保持し、成功根拠には使わない。
- 元Work末尾の「SFC側候補生成処理へ進む」は歴史的next-step提案であり、現在の実行指示として扱わない。

### WSC_Sheraha_action_analysis_2026-09-14.md / WSC_Sheraha_action_checkpoint_2026-09-14.zip

- Report Size: `14,709 bytes`
- Report SHA-256: `d21e54432e68a70e43b5e91d06f16751869ec9192286e88268b441593810a431`
- ZIP Size: `259,717 bytes`
- ZIP SHA-256: `038bb99211a202c0c58fc09c76e05d1b470141816057192359ce6bb9dc3b0fc7`
- ZIP entries: `54`
- Expanded total: `1,166,718 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 53/53 payload一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（WSC通常状態シェラハの行動決定モデルを復元。SFC同値性は未確認）**
- 反映先: `research/confirmed/WSC_SHERAHA_ACTION_SELECTION_2026-09-14.md` / `checkpoints/WSC_Sheraha_action_checkpoint_2026-09-14.md`
- school選択は `R(9)` 起点でcurrent mana>0の最初の系統。習得bitはこの段階で見ない。
- 気はmana40だがlearned mask0。選ばれた場合は他の術系統を探し直さずfallback側へ進む。
- magic試行判定は `q=min(255, enemyAI + commonBonus[rank])`。F5 enemyAI=128、rank0ではq=128。
- 各系統内はlearned bit7→bit0順。mana不足候補はadoption RNGを消費せずskip。
- spell採用閾値は `p=min(255, 2*intelligence + table[rank])`。今回intelligence80、rank0でp224。
- spell不採用/使用不能時のfallbackは装備行動Drain。F5 action slotは実質1枠。
- tracked PRNGは `x=(3x+y)&255; y=(y+1)&15; R(n)=x%n`。
- mana消費は実行後も保持。いやしの水でwater40→39、次AI入口でも39。
- tracked normal main pathにown HPやelapsed turnの直接分岐を確認しない。HP1/20000/40000の同seed試験で同action/同RNG結果。HP40000でもいやしの水選択を確認。
- ただしこれは全ROMでHP依存が不存在という証明ではない。
- target selectionはaction決定後。same-side/self、policy1の `floor(currentHP/5)` low8bit比較、random-list等を一部確認。全range/status exclusion semanticsは未復元。
- rank0/stat80/initial mana固定でincoming PRNG 4096状態を全列挙し、original CPU vs modelのaction + target前RNG stateが4096/4096一致。
- representative/state-variant 27ケースも全件一致。mismatch0。
- 4096件のcountはconditional state enumerationで、実戦使用頻度ではない。
- fixed条件でアイスジャベリンcount0だがwater mana0条件では選択例あり。「絶対に使わない」としない。
- initial observerのRAM保存API誤りはfailure history。成功根拠はcorrected observer。
- Unit2CではWSC target behavior側が具体化したが、SFC再現、Drain移植、F5 collision safety、final placementは未完了。

### SFC_WSC_Sheraha_action_comparison_2026-09-15.md / checkpoint ZIP

- Report Size: `12,695 bytes`
- Report SHA-256: `440059520f45a8a0c40ac880d52483e78e8595f9e3ac38513927c32e0a2ebb83`
- ZIP Size: `502,800 bytes`
- ZIP SHA-256: `a5f3ebbc33e35b940c2d6dfb79d5d3f14c30879698a171a9ef70f26b6f4c458b`
- ZIP entries: `43`
- Expanded total: `1,613,608 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 42/42一致
- ZIP内reportと別保管reportはbyte一致
- レビュー結果: **採用（SFC原版AIはWSCシェラハと非同値。Unit2C進行）**
- 反映先: `research/confirmed/SFC_WSC_SHERAHA_ACTION_COMPARISON_2026-09-15.md` / `checkpoints/SFC_WSC_Sheraha_action_comparison_checkpoint_2026-09-15.md`
- 術5pairの格納変換と12術の初期ID/法力対応は維持。
- ただし原版SFC AIをそのまま使ってもWSC行動は再現しない。
- 差分: school start WSC0..8 / SFC0..9。
- original F5 magic gate WSC128 / SFC0。
- per-spell threshold WSC `min(255,2I+64+8r)` / SFC `min(255,2I+128+4r)`。
- adoption条件 WSC `R(255)<p` / SFC `R(255)<=p`。
- bound255乱数値域 WSC0..254 / SFC0..255。
- PRNG y巡回 WSC0..15 / SFC0..14。
- SFCでは法力不足/不採用後にlearned-mask pointerを復元せず、spell definition先頭byteを次のbit走査へ使う経路を確認。
- water learned B1 / mana3では、0F不足後 pointer=`1D:E234`、値89を再走査し、local testで非習得ID0Bを選択。
- 風mana1でfallback、闇mana2で非習得ID29を選ぶ例も確認。
- 31局所ケース全件PASS。26件はbranch用RNG returnを制御、5件は原版RNG returnを使用。
- checkerはselected action、target前RNG、全RNG call、p、gate override、pointer fallback、ROM/table anchorを照合。
- integrated F5 battle、target一致、術の実発動/effect、自然頻度は未確認。
- F5 collision safety、SFC rank-index source、専用selector hook/return、final placementは未完了。
- 「共通AI/乱数を全敵向けに変更せずSheraha専用処理へ限定」は技術提案であり、採用済み設計ではない。

### SFC_F5_dispatch_audit_2026-09-15.md / checkpoint ZIP

- Report Size: `10,763 bytes`
- Report SHA-256: `33c833c26384c7591bf08445d9847425cb6cf74817f159c64d0a0c23ca119d95`
- ZIP Size: `203,042 bytes`
- ZIP SHA-256: `6fbcb06c805ccf379c58bb2830ed8546eee034a0a401089c51d19914ecfc68ef`
- ZIP entries: `25`
- Expanded total: `509,375 bytes`
- ZIP CRC: pass
- `SHA256SUMS.txt`: 24/24一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（F5の既知編成表非出現＋専用AI再接続3ケースを確認。global free判定はしない）**
- 反映先: `research/confirmed/SFC_F5_DISPATCH_AUDIT_2026-09-15.md` / `checkpoints/SFC_F5_dispatch_checkpoint_2026-09-15.md`
- 通常selector 368、固定selector 128、enemy placement 1024 cellを構造に沿って監査。
- placement cell内の敵F5は0件。
- 固定戦闘番号F5/F7と敵ID F5を混同しない。fixed tableの2byteも敵2体の列ではない。
- 原版F5はname FFだがstatus/loadoutは非blank。loadout pointer `1E:A05A`、equipment5組、10byte body。
- documented status record 232件のloadout spanではF5領域ownerはF5自身のみ。
- ただし `02:B8C0` にtable外のdirect enemy-ID entryがあり、caller `02:BFC5` はRAM1125由来値を渡す。1125の全producerは未追跡。
- event領域のraw F5 byte29箇所は未分類であり、敵参照とも非参照とも断定しない。
- よって「既知表では未使用」は確定するが「全経路で空きF5」は不成立。
- 専用normal-AIのlogical entry候補はcopy後のVM `1D:8451`。
- spell結果は `1D:853A`、Drain/basic equipmentは `1D:8633` へ戻すと、原版metadata生成後に `1D:864C` へ接続できる。
- 3局所case PASS: うずしお81:07→metadata B4、幻霧術89:03→B4、Drain64:00→10。
- 13D0を55でpoisonしてから原版定義値へ更新されることを確認。
- callbackによるVM位置変更はproduction hook実装証拠ではない。
- design proposal: original F5を保持し、added-battle provenanceかつtarget F5のときだけ追加data/専用AIへ分岐。global AI/PRNGは変更しない。
- 未確定: added contextの表現・寿命・clear、RAM割当、hook命令列、interrupt/reentry、target/effect一致、F5最終採用。
- Unit2Cは**進行中・未完了**。

### SFC_battle_hook_design_2026-09-15.md / checkpoint ZIP

- Report Size: `13,781 bytes`
- Report SHA-256: `f54d7303de270f5b40b61b7901add8fa3b7f3bdaf0807e99f0363c77a960e305`
- ZIP Size: `692,160 bytes`
- ZIP SHA-256: `ce59ae4e0388fac350cc4bf2ff682c5e408702cc70687cfc5c9fb2aa2c1241f2`
- ZIP entries: `41`
- Expanded total: `2,040,425 bytes`
- ZIP CRC: pass
- `checkpoint_files.json`: 40/40 payload hash一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（battle VM opcode03による追加bank呼出し＋原版行動再接続の局所PoC）**
- 反映先: `research/confirmed/SFC_BATTLE_HOOK_CONNECTION_POC_2026-09-15.md` / `checkpoints/SFC_battle_hook_checkpoint_2026-09-15.md`
- VM opcode03 `03 <lo> <hi> <bank>` は `00:DFD4` を通じてnative codeを呼び、RTL後にVMへ戻れる。
- PoCは `1D:8451..8458` の8byteだけをnative-call bridgeへ置換し、追加bank20へ移行。
- 非対象6条件では追加bank上で上書き前の原版VM命令を実行後、VM bank/cursorを明示復元して `1D:8459` へ戻る。
- 対象術は `1D:853A`、Drain/basic equipmentは `1D:8633` へ再接続し、原版metadata生成後 `1D:864C` へ到達。
- fallback6/6でaction、metadata、RNG、RAM1300..13FF、reviewed VM stack、SP、data bankが原版一致。
- selected2/2で固定術81:07/B4、Drain64:00/10へ正常接続。固定行動PoCなのでRNG37:05は保持。
- full WRAMは同値ではなく、各fallback caseで18byte差分あり。121C、16B3/16B5、使用済stack領域、7F:5800..5801。
- この18byteを無害とは断定しない。interrupt/reentry/timing/別readerの同値性は未証明。
- 試験用 `7F:FF00` はproduction RAMではない。
- startup観測で `1D:80DE -> 02:8000 -> 02:BD3E ... -> 1D:80E2` と戻るが、action AIはその後。したがってactive added-battle contextはstartup native call return後も保持が必要。
- cleanup候補 `1D:9552/95BA -> 02:8004 -> 02:C001` は確認したが、全終了経路の通過証明ではない。
- pending requestとactive contextを分けるlifecycle案は技術提案。formal RAM allocation/init/clear/save-reset behaviorは未実装。
- 2MiB probe ROMは最終容量決定ではない。
- dedicated WSC AI本体、target/effect同値性、本番hook、context lifetimeは未完了。
- Unit2Cは**進行中・未完了**。ユーザー判断が必要な新規仕様分岐は今回なし。

### SFC_context_memory_2026-09-15.md / checkpoint ZIP

- Report Size: `10,151 bytes`
- Report SHA-256: `e561de725a7ad2c5bea9f0aef57a2002e598dff9cb87a15c4afbd587e7871e23`
- ZIP Size: `299,875 bytes`
- ZIP SHA-256: `8e7d45f5b8ead00f7d97a5f0f0035cd634c48dc0e8bb2f1963ed5c0055146376`
- ZIP entries: `32`
- Expanded total: `470,649 bytes`
- ZIP CRC: pass
- `checkpoint_files.json`: 31/31 payload一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（context RAM候補のsave/load/reset/cleanup挙動＋明示clear hookを確認）**
- 反映先: `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md` / `checkpoints/SFC_context_memory_checkpoint_2026-09-15.md`
- 候補 `7F:FF00..FF0F` 16byte。
- reviewed通常saveは候補を保存しない。
- reviewed通常loadは候補を復元/clearせず内容が残る。
- original reset initializerはbank7F全体をclearするため候補も0。
- original battle cleanupは候補を残す。
- field/contact/start251 framesで `7F:F000..FFFF` access0。positive control `7F:6000..601F` は45 access。
- これは今回windowの未使用観測でありglobal free proofではない。
- PoC clear hookは `00:8797` load入口と `02:C001` cleanup入口。
- original5 routine / patched5 routineを局所実行。
- patched successful load / invalid load / cleanupで候補16byteを0、隣接69/96は保持。
- resetはoriginal clearのまま。reset時は周辺bank7Fも0。
- reviewed A/P/SP/DP/DBはoriginalとpatchedで一致。
- load成功戻り値FFFF、checksum reject戻り値0001を維持。
- original/patched SRAMは8192byte全一致、SHA-256 `4b7fdb672c3c803927e4ba62b6d1d270481640939d616098a8d767cc7f77a5f4`。
- 初回reset試行timeoutはfailure historyで成功件数に含めない。
- 候補RAMの正式予約、全場面未使用証明、event-origin request setter、request→active promotion、全終了/abort lifecycleは未完了。
- 元Work末尾の「次は設定経路を接続」は歴史的next-stepであり、現在の実行指示として扱わない。

### SFC_battle_origin_2026-09-15.md / checkpoint ZIP

- Report Size: `7,590 bytes`
- Report SHA-256: `4d360127e60eb58e6f9ae810f3e46b8ee053877673642b20289ea79a683337e6`
- ZIP Size: `647,144 bytes`
- ZIP SHA-256: `67e4346952b9d8a4c3cb5c4a39d35844f82ef661623de53d407adb33c481bb1b`
- ZIP entries: `22`
- Expanded total: `679,829 bytes`
- ZIP CRC: pass
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（added event request→battle start active contextの局所handoffを確認）**
- 反映先: `research/confirmed/SFC_BATTLE_ORIGIN_HANDOFF_2026-09-15.md` / `checkpoints/SFC_battle_origin_checkpoint_2026-09-15.md`
- synthetic event ID0800、`22:8000=0E 09` を使用。通常プレイのシェラハ導線ではない。
- exact event ownershipでcontext初期化し、field native call前にslot/bank/cursor/end/commandを照合してpending C7・live01を設定。
- 原版 `01:8005` は常に呼ぶ。途中の別internal `01:8005` call（0F FE）はpendingを消費しない。
- battle start wrapperでpending/origin/slot/event location/selector/VM位置を再照合し、pendingを一度だけconsume。
- valid時のみactive A5・definition01・actual selector09を設定して原版 `02:8000` へ渡す。
- integration traceではframe93でactiveへ昇格し、frame142のVM80E2復帰後もactive contextを保持。
- 22 cases PASS: field8、begin/reuse11、clear3。
- original routineへdelegateする20 casesでA上位8bitを含むA/X/Y/DP/DB/P保持を確認。追加call分のSP差も期待どおり。
- 22/22で隣接 `7F:FEFF=69` / `7F:FF10=96` 保持。
- consumed token再使用、条件不一致はtested scopeでfail closed。
- cleanup/load/alternate startで16byte全clear。
- candidate `7F:FF00..FF0F` は依然global free proofなし。今回のoffset/valueはPoC選択で正式仕様ではない。
- 専用Sheraha AI、自然導線、追加enemy formation/data、全exit/abort、nested/multiple event、正式RAM配置は未完了。
- 元の未保存work directory消失後、handoff/resumeからsourceを復元し、hash照合後にintegrationと22 casesを再実行。採用根拠はZIP内rerun logs。
- 元Work末尾の「次は専用AIへ統合」は歴史的next-stepであり、現在の実行指示として扱わない。

### SFC_battle_dispatch_2026-09-15.md / checkpoint ZIP

- Report Size: `5,792 bytes`
- Report SHA-256: `2b03974368e356519108a3e64b84d716375061f398f5def1d4db434daa2f943d`
- ZIP Size: `782,271 bytes`
- ZIP SHA-256: `68611634a35f0fedce706715e0b3edfdea1fd8006ad0d8284529dd12bd7fdf35`
- ZIP entries: `45`
- Expanded total: `818,380 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 44/44 payload hash一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（active context＋enemy IDによるaction dispatch境界を確認）**
- 反映先: `research/confirmed/SFC_BATTLE_DISPATCH_BOUNDARY_2026-09-15.md` / `checkpoints/SFC_battle_dispatch_checkpoint_2026-09-15.md`
- action entryはVM `1D:8451`。原版先頭8byteを追加領域へ移し、native `20:8800`を呼ぶ。
- 対象条件はactive A5 / definition01 / actual selector09 / request selector09 / pending00 / live00 / enemy F5の全一致。
- target2件（rank0/15）は固定術81:07へ分岐し、原版 `1D:853A` からmetadata生成へ接続。WSC AIではない。
- fallback10件は原版AIへ復帰。
- fallback10/10でaction、metadata、RNG、SP、VM stack、data bank、contextが原版一致。
- `1300..13FF` の256byte work areaも10/10で原版一致。
- combined ROMでもsynthetic event-origin handoffは142 framesでVM80E2へ到達し、context `01000009A50109000000000000000000` を維持。
- ただしaction比較ではその16byteをAI-entry fixtureへコピーしており、battle start→AIの連続走行ではない。
- enemy IDや判定条件もfixture上の人工設定。natural F5 encounterではない。
- 原版enemy data `F0000..FFFFF` と原版PRNG codeは変更していない。
- 未完了: WSC selector実装、startup→AI/action連続確認、追加enemy data/formation、自然導線、target/effect、正式RAM/lifecycle。
- 元Workの次工程提案は歴史的textとして扱い、自動実行しない。

### SFC_WSC_AI_selector_2026-09-15.md / checkpoint ZIP

- Report Size: `8,346 bytes`
- Report SHA-256: `7436e1fda33464b282d3eb42dc99aeb05f58934649cff4b34e7a2ad65c8766ea`
- ZIP Size: `1,152,064 bytes`
- ZIP SHA-256: `2f4eb3886ea81cf2c1e54916f0ef291ffadfe7462498349044a1cd6799e5b583`
- ZIP entries: `56`
- Expanded total: `5,100,051 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 55/55 payload hash一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（WSC式通常シェラハselectorをSFC65816上で局所実装・検証）**
- 反映先: `research/confirmed/SFC_WSC_AI_SELECTOR_2026-09-15.md` / `checkpoints/SFC_WSC_AI_selector_checkpoint_2026-09-15.md`
- fixed test action branchをWSC式selectorへ置換。
- 4138/4138 selector casesでaction、各RNG bound/result/update/call count、final private RNGがmodel一致。
- 4096 canonical statesは以前のWSC原版CPU `seed_replay.tsv` とaction/final RNGを直接照合して全一致。
- 追加42 casesは既存WSC condition cases＋stat0/40/95/96/255 × rank0/15/255。
- 80 spell costはWSC/SFCで80/80一致。
- selectorはSFC共通RNGを進めず、private `7F:FF08/09`だけ更新。
- startup PoCではcommon RNG23:0Cをprivate seedへcopyし、common RNGはadvanceしない。
- このseed policyはWork側の暫定方式で、production仕様として未承認。battle-wide WSC RNG列一致の証拠ではない。
- private scratchは `FF0A..FF0F`。全 `7F:FF00..FF0F` は依然candidateでglobal free proofなし。
- fallback10/10は原版action/RNG/主要state＋`1300..13FF`256byte一致。
- inherited `hp_1/hp_20000/hp_40000` labelsは今回HPを変更していないため、新しいHP境界試験として扱わない。
- startup→selectorはまだ同一game stateの連続走行ではない。
- 未完了: actual enemy data/loadout/formation、自然導線、target selection、spell/Drain execution、repeated-turn mana/state、final RNG/RAM/lifecycle、full battle equivalence。
- Unit2Cは**進行中・未完了**。

### SFC_action_execution_2026-09-16.md / checkpoint ZIP

- Report Size: `6,463 bytes`
- Report SHA-256: `36d5f9ecfb71713dbfb034ba5fd12b5dd5ed7db69cee92b048dbc97b5b4f21e6`
- ZIP Size: `1,060,273 bytes`
- ZIP SHA-256: `0e8b26ba95d341cda190308e5b11a43cfbef94be934107bfb4e70ab0bd429759`
- ZIP entries: `41`
- Expanded total: `1,860,389 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 40/40 payload hash一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（専用selector→原版effect→HP/法力更新→次回AI入口を3行動で確認）**
- 反映先: `research/confirmed/SFC_ACTION_EXECUTION_RETURN_TO_AI_2026-09-16.md` / `checkpoints/SFC_action_execution_checkpoint_2026-09-16.md`
- 前回と同じselector ROMを再生成して使用。専用AI本体や原版effect処理への追加修正なし。
- Healing Water `81:00`: player10000維持、enemy20000→29245、水mana40→39、frame449で次AI。
- Drain `64:00`: player10000→9599、enemy20000→20401、水mana40、frame510で次AI。
- Water Gun `81:04`: player10000→9001、enemy20000維持、水mana40→37、frame449で次AI。
- 3ケースともselector入口乱数を人工設定したが、選択後にLuaでaction/HP/mana/RNG結果は上書きしていない。
- action決定後 `1D:864C` から原版target/effect処理へ進み、HP/mana書込みを経て次の `1D:8451` へ戻る。
- Healing enemy HP更新 `1D:9EAC`、Drain/Water Gun player damage `1D:C6EE`、Drain enemy heal `1D:8F91`、spell mana `1D:D85C`。
- HP書込みはlow/high byte別々のためwrite callback途中値を最終HPと扱わず、post-action savestateの16bit値で判定。
- next AI entryでwork mana10枠とactor mana10枠が一致。learned masksもactor側と一致。
- added-battle identity/private selector stateも3件とも保持。
- 次回selectorの選択そのものは未実行。
- 初回Healing探索runはAI入口countとframe-callback savestate APIの問題があり成功証拠から除外。修正版3runはbudget未到達で正常終了。
- 未確認: 全12術、全体/状態異常、WSC target/effect量一致、natural Sheraha startup、real enemy data/formation、勝敗後、final RAM/PRNG policy。
- Unit2Cは**進行中・未完了**。

### SFC_definition_loader_2026-09-16.md / checkpoint ZIP

- Report Size: `7,371 bytes`
- Report SHA-256: `6de01ec834c9b2411aaef4c244bb5ed78e87625076609f0ef0d3fca4b409be67`
- ZIP Size: `1,438,389 bytes`
- ZIP SHA-256: `26cd6c2364247be25c39073f57318b9bf082d373975c0e0d7d9e1b2f0c38da36`
- ZIP entries: `55`
- Expanded total: `1,632,420 bytes`
- ZIP CRC: pass
- `file_hashes.json`: 54/54 payload hash一致
- ZIP内reportと別添reportはbyte一致
- レビュー結果: **採用（拡張ROM定義→敵初期化→専用AI選択の局所統合を確認）**
- 反映先: `research/confirmed/SFC_DEFINITION_LOADER_2026-09-16.md` / `checkpoints/SFC_definition_loader_checkpoint_2026-09-16.md`
- 定義は `22:8100..810E` の15byte: HP40000、stat80、Drain64:09、spell5 pair。
- spell4組目は既確認の `28 00→A8 00` を適用。
- 展開後 current/max mana = `00 28 00 28 00 28 00 28 00 28`、learned = `00 B1 00 55 00 41 00 00 00 48`。
- 原版loaderはbank1Eを命令内に持つため、actor-init末尾 `09:F3B4` から scoped reader `21:9000` を呼ぶPoC。
- valid1 caseでdocumented fieldsのみ変更。fallback7 casesはactor256byteが前版と完全一致。
- 全8 casesでA/X/Y/DP/DB/P/SPとcontextが前版一致。
- original enemy-data region `F0000..FFFFF` は前selector ROMと同一で、原版F5をglobal置換していない。
- loaded stateから150 framesでAIへ進み、HP40000/stat80/mana/masks/actionを維持して Whirlpool `81:07` を選択。
- combined runはsynthetic event0800から270 framesの一走行。frame106で15byte全read、frame142 startup return、frame270 AI selection。
- private RNG `23:0C→52:0F`、rank0/stat80/mana条件でWSC modelとaction/final RNG一致。
- ただしframe106で actor IDだけ `6D→F5` をLuaで1回変更している。正式な追加formation/enemy generationではない。
- armor・他stats・resistance・graphics/name等は未移植。fixture由来状態を保持。
- combined runはWhirlpool選択前後までで、発動は未確認。
- Unit2Cは**進行中・未完了**。

### SFC_scoped_spawn_2026-09-16.md / checkpoint ZIP
- Report Size: `5,736 bytes`
- Report SHA-256: `b5f661719102ff180051aa60fac4837acc29307db4ebcb55717233dd6b1dc343`
- ZIP Size: `1,849,576 bytes`
- ZIP SHA-256: `157d519a7c7357c2ccfc71cfe97dbc7606551323332d6c51f5fd5dc319d2211d`
- ZIP entries: `85`
- Expanded total: `2,213,760 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（ROM側F5生成→原版actor init→定義loader→専用AIを確認）**
- 反映先: `research/confirmed/SFC_SCOPED_SPAWN_2026-09-16.md` / `checkpoints/SFC_scoped_spawn_checkpoint_2026-09-16.md`
- 前版のLua `6D→F5` 書換えを除去。ROM `22:810F` からF5を読み原版1体生成へ渡す。
- fallback6件でregister/context/common RNG/formation8192byteが前版一致。
- 16byte定義を実読出ししWhirlpool `81:07` 選択まで接続。
- event0800 resolver入口は人工。
- 後続base-statsで旧loader hookとallocation-failure branch targetの衝突を発見。spawn成立証拠は維持し継続ビルドは後続版へ更新。

### SFC_base_stats_2026-09-16.md / checkpoint ZIP
- Report Size: `8,072 bytes`
- Report SHA-256: `3f1e4d02b4d8f4286765f712cbd6167bba7c18ba6f4da655b68aa1101930a7b6`
- ZIP Size: `2,505,633 bytes`
- ZIP SHA-256: `3da6cccab1401ec881073e699fbfa3bdb1241cab423d396aac8d43519043e007`
- ZIP entries: `138`
- Expanded total: `3,124,148 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（WSC能力値8項目初期化＋旧loader hook不具合修正）**
- 反映先: `research/confirmed/SFC_BASE_STATS_2026-09-16.md` / `checkpoints/SFC_base_stats_checkpoint_2026-09-16.md`
- WSC値 `30,63,97,53,80,57,40,120` をactor base/currentへ展開。
- 旧hook `09:F3B4..F3B7` がallocation failureのbranch target `09:F3B6` と衝突。hookを合流後 `09:F3B8` へ移動。
- target1 + fallback7 + allocation-failure1の9件でreturn registers/context/stack一致。
- integrated runでF5生成→24byte ROM read→HP40000/stat8→Whirlpool選択。
- 全8statの戦闘効果同値までは未確認。

### SFC_armor_mapping_2026-09-21.md / checkpoint ZIP
- Report Size: `5,380 bytes`
- Report SHA-256: `0be7cba1c8ce85c940f988992217f645050d4fb2d0648bc558df914b8ee9aa36`
- ZIP Size: `2,524,663 bytes`
- ZIP SHA-256: `7cda2e402e199c673236c26bece8363a7bf19bfadb3a7d393640e3746dd9ffa9`
- ZIP entries: `146`
- Expanded total: `3,171,204 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（防御180＋防具5組の耐性合成を静的対応し試作へ追加）**
- 反映先: `research/confirmed/SFC_ARMOR_MAPPING_2026-09-21.md` / `checkpoints/SFC_armor_mapping_checkpoint_2026-09-21.md`
- enemy body defense `B4` はactor+66。
- BE/CE/D1/D3/C1の5防具は両版で5byte定義一致。
- reviewed pathでは5組ともtype1、defense add0、resistance OR合成 `55 BC`。
- post-init `B4 00 55 BC 00 00` は既存WSC battle RAMと一致。
- prototypeへ6byte追加しbranch/write scope/original enemy-data保持を静的確認。
- runtime保持・個別耐性効果はこの成果単独では未確認。

### SFC_armor_runtime_2026-09-21.md / checkpoint ZIP
- Report Size: `4,747 bytes`
- Report SHA-256: `1ecb6da571184da40d4e2f351e3bc8b194f8959706c3555a7642e57c39b386b7`
- ZIP Size: `3,874,781 bytes`
- ZIP SHA-256: `cd3917189f6c0e1f658bdc4c8c6012973f759839553a1eec94dcd05f147b4c82`
- ZIP entries: `194`
- Expanded total: `5,112,337 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（防御・耐性値runtime保持＋術発動→敗北→title→context clear）**
- 反映先: `research/confirmed/SFC_ARMOR_RUNTIME_2026-09-21.md` / `checkpoints/SFC_armor_runtime_checkpoint_2026-09-21.md`
- `B4 00 55 BC 00 00` をAI選択まで保持。
- HP40000/stat8/mana/learned/actionを維持し、first action `81:07`。
- 水術実行でplayer HP60→0、title復帰、`7F:FF00..FF0F` all zero。
- 初回savestate callback misuseはfailure history。
- 個別耐性効果の網羅、勝利、normal event routeは未確認。

### SFC_Sheraha_display_2026-09-22.md / checkpoint ZIP
- Report Size: `6,849 bytes`
- Report SHA-256: `1f929359ab216869685705151af509f6358bba619c0c1e469515b903b1b17868`
- ZIP Size: `6,400,077 bytes`
- ZIP SHA-256: `edbbcd5c7c6a20514cf1da8b431b71e64799cefdc1b49e89f834e17e293e40e1`
- ZIP entries: `319`
- Expanded total: `8,002,675 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（WSC由来名称・画像・paletteを追加戦闘F5へ限定接続）**
- 反映先: `research/confirmed/SFC_SHERAHA_DISPLAY_2026-09-22.md` / `checkpoints/SFC_Sheraha_display_checkpoint_2026-09-22.md`
- WSC 88x112 / 154tile sourceをruntime RAMと照合。
- 色indexを保持してSNES planar4bppへ変換し右端透明8pxのみ追加。
- 対象選択画面で「シェラハ」を目視確認。
- HP40000/stat/defense-resistance/first AI actionを維持。
- 6D controlでactor256byteとscreen RGBが変更前後完全一致。
- normal event access、victory-field return、reward/BGMは未確認。

### SFC_Sheraha_victory_return_2026-09-23.md / checkpoint ZIP
- Report Size: `4,298 bytes`
- Report SHA-256: `e492c3e50da8850577413f2e6a4297845adb2d18c3b851aef68a4a329319145d`
- ZIP Size: `609,477 bytes`
- ZIP SHA-256: `615abc9691543a94db70adcd9d82ffd0c27623dcea4f2df125d43bf1a2724e24`
- ZIP entries: `25`
- Expanded total: `690,591 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（人工入口でenemy HP0→消去→cleanupを確認しfield非復帰を6D controlで切分け）**
- 反映先: `research/confirmed/SFC_SHERAHA_VICTORY_RETURN_2026-09-23.md` / `checkpoints/SFC_Sheraha_victory_return_checkpoint_2026-09-23.md`
- currentHP50/maxHP40000 fixture。Drain→剣→Blizzard→剣でHP0。
- enemy removal、`02:C001` cleanup、added context clear。
- original enemy6Dも同じ人工startから同じ `1D:807B` 終端・同じ淡色画面へ到達。
- actual field callerからの復帰は次成果物で確認。

### SFC_Sheryl_field_battle_connection_2026-09-23.md / checkpoint ZIP
- ZIP Size: `13,078,045 bytes`
- ZIP SHA-256: `9c082ca0ba97583344e93785adf6942f096573c8081766352358fccc36baf3ac`
- ZIP entries: `332`
- Expanded total: `16,827,528 bytes`
- ZIP CRC: pass
- レビュー結果: **採用（field会話→シェラハ戦→勝利→酒場復帰→戦闘後台詞→会話終了）**
- 反映先: `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md` / `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md`
- WSC0418戦闘前台詞→子event0800→専用戦闘→原版field復帰→WSC041A戦闘後台詞。
- battle messageと親event slot干渉をsave/restoreで修正。
- 戦闘後台詞は原版会話開始処理を新たに呼び表示状態を再初期化。
- final victory exampleはcurrentHP50/maxHP40000。HP0/resultは直接注入していない。
- `02:C001 -> 01:C139 -> 01:C164`、酒場再描画、戦闘後台詞、会話終了を観測。
- target外NPC control screenは画素単位一致。
- 7石、空き1枠、選択肢、E4報酬、完了状態、再訪、通常接近導線は未実装。
- HP2A/2Bの後続レビューによりreviewed arithmetic pathのHP40000 patch不要は別途確定。ただしこの統合勝利例自体は全40000を削り切ったものではない。

## レビュー完了位置

**元Workの開始から最終成果までの時系列レビューを完了。**

最終レビュー対象は2026-09-23の `SFC_Sheryl_field_battle_connection_2026-09-23`。未レビューの「次の元Work成果物」はない。

今後は旧Work成果の移行ではなく、`docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` の現行残作業をGitHub上の確認済み成果から継続する。

## 旧Work移行完了後の新規調査 — 2026-09-27

### SONG30_STRUCTURE_AND_SFC_CORE_2026-09-27

- 位置付け: 現行単位5の部分成果。旧Workレビューの再開ではない。
- 添付SFC/WSC ROMは記録済みsize/SHA-256と一致。
- 原版WSC parserの独立CPU fixture: 4 tracks、2,624音符/休符、即時状態/読み取り/loopの指定比較で差異0。
- 音声再生・実時間・通常ゲームの動的試験とは区別。
- SFC構造試作は3,487 bytes、原版bootstrap配置から見た4,096-byte gapに対して609 bytes残る。音色・tempo・envelope・modulationを含めた総容量は未確定。
- 完全IRや試作楽曲binaryはcommitせず、ROM入力で再生成するスクリプト、限定summary、hash、再現手順を保存。
- 単位5は進行中。確認済み部分だけを`research/confirmed/SONG30_STRUCTURE_AND_SFC_CORE_2026-09-27.md`へ記録。最終実装の承認境界は維持。

## 曲30の原版driver製造・試聴引き渡し — 2026-09-28

- 対象: `research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md` / `checkpoints/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md`。
- 承認済み4声baselineを維持し、既存WSC parser・音符/休符・loop・duration分割を再利用。原版SFC driver/BRR/DSP経路で128秒のSPC/WAVを製造・検証。
- sequence/control3,564 bytes、SPC `$2000..$2DEB`、残余532 bytes。dynamic BRR7,578 bytesは `$4800..$6599`。
- 原版CPUの4,933 segments /2,201 attacks一致、1,927 tie境界の不要KOFFなし、2回loop復帰。保存SPCの別libgme API再生、pin済みbackend再buildでのbyte再現も確認。
- 原版driver/sample bytes・入力ROM・既存曲を変更していない。ゲーム内転送/曲選択/イベント統合・実機音声・人間の聴感は未確認。
- **訂正:** 旧SFC構造probeのrest/tie符号が逆だった。正しくはrest=`B4..C2`、tie=`C3..D1`。builder/consumerを訂正。旧JSON/hashは歴史的記録として残し、訂正後証拠を `*_CORRECTED_2026-09-28.json` に保存。WSC parser証拠と訂正後3,487-byte容量値は維持。
- ROM、完全IR、楽曲binary、raw trace、SPC/WAVはcommitせず、再現script・集約検証・hashを保存。ユーザー向け試聴ファイルは別途提供済み。
- Unit5は「最初の実driver試聴版を提供、ユーザー試聴待ち」。最終完成・採用・Unit10承認ではない。この境界で停止。

## 曲30のユーザー試聴結果・研究出口 — 2026-09-28

- ユーザーは、提供済みSFC原版driverの4声曲30を試聴して「曲は完璧、これ以上はない。進めて」と明示評価した。現行音楽結果を採用し、音の追加調整は不要。
- `checkpoints/SONG30_LISTENING_ACCEPTANCE_2026-09-28.md` で判断の出所と適用範囲を明記。既存の製造・容量・実再生結果は `research/confirmed/SONG30_NATIVE_DRIVER_PREVIEW_2026-09-27.md` に保持。
- Unit 5は**研究/変換の計画上の出口でPASS**。ゲーム内65816 transfer/曲選択/統合/Mesen/最終ROMは別の未確認事項。Unit10の別承認は維持。
