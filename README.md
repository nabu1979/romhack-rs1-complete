# rs1-complete

SFC版『ロマンシング サ・ガ』を基準に、WSC版で公式に追加・補完された要素を必要最小限の差分で統合する「完全版」プロジェクト。

## このプロジェクトで何をしているか

基準は **SFC版 Rev.1** とする。

目標は、SFC版の既存ストーリー、会話、イベント、ゲーム性、映像・音響上の雰囲気を可能な限り維持しながら、WSC版で公式に追加・補完された要素をSFC版へ戻すこと。

現在の主要対象には、少なくとも次が含まれる。

- シェラハ戦
- 光のダイアモンド
- 魔のエメラルド
- WSC版で正常化されたデステニィストーン関連機能
- 上記追加要素を成立させるために必要なイベント、敵、画像、音楽、状態管理

G&S 6.5等の既存改造は技術資料・比較対象として利用するが、実装基盤そのものとはしない。独自ストーリー、独自バランス調整、既存要素の無関係な改変は原則として対象外。

完成ROMそのものだけでなく、ROM解析、実装判断、検証方法を再現可能な形で残し、別のChat・Work・Codexでも継続できる状態を作ることも目的とする。

## 現在このリポジトリで行っていること

旧GPT Workで進めた解析・PoC・検証成果を、**古いものから1件ずつ時系列に再レビューしてGitHubへ移行している**。

各成果物について次を行う。

1. 元成果物そのものを確認する。
2. 必要な場合だけChatExportから前後関係、後続の訂正、失敗理由を検索する。
3. 現在のGitHub資料と照合する。
4. 確認済み事実、未確定事項、推論、設計判断、後に訂正された結果を分離する。
5. 確認できた内容だけを `research/confirmed/`、`tools/`、`checkpoints/` 等へ反映する。
6. `docs/review/REVIEWED_SOURCES.md` に「どこまでレビュー済みか」を記録する。

**時系列はレビュー順であり、正しさの優先順位ではない。** 後続成果物で古い結果が訂正された場合は、訂正関係をGitHub側へ反映する。

## 現在のレビュー位置

`docs/review/REVIEWED_SOURCES.md` が進捗の基準。

2026-09-27時点では、

**2026-09-16「拡張ROM定義→敵初期化→専用AI選択」までレビュー完了**

している。

直近で確認された内容は次の通り。

- 魔の島渡航分岐は、修正版fixtureでAD=0〜15の全16件が静的解析と一致。
- AD=0〜7は渡航依頼側、AD=8〜15はイベント02A8側。
- 以前の12一致/4不一致はゲーム仕様ではなく旧fixtureの入口設定問題。
- 同じ旧fixtureを使っていたシェリル・空き枠13ケースも修正版fixtureで13/13一致し、動的根拠を修復した。
- 7石条件は26/E0/E1/E2/E3/E6/E9。欠落時は終了側、7種所持時はC2=0/1で未取得側／取得済み側へ分岐。
- 空き枠境界は、通常の末尾連続空き配置で魔の島9枠、ダイアモンド側1枠。
- 仕様の変更はなく、旧fixtureで保留した動的証拠を修正版ログへ更新した。
- 魔の島0406の上段は0407の石消去系列、下段は拒否・C0=1・石消去なし。承諾側C0=2は石消去直後ではなく起床台詞と後続演出の後に設定される。
- 040Bは `26,E0,E1,E2,E3,E4,E6,E8,E9` の順に9種を復帰。石が呼び合う説明は付与後、Emerald返還要求はさらに後で、0072のAD完了状態へ接続する。
- 9/9終了条件監査では残件を3単位へ集約し、9/10再監査で2系統へ縮小。その後の字形/話者照合と最終評価により、B=追加台詞とC=Magic Island通常系列は充足。9/11の限定動的試験で、F7戦闘区間を挟いでpost-event情報と0400 NPCが保持され、0404→E4/C2→0405→通常field復帰まで接続することを確認し、**Aも充足。第1工程A/B/Cはすべて完了**。
- Magic Islandは0406の提案時空き9枠に加え、石消去後のmapF4 native接触側にも `C0=2 && 3F=0` を使う制限がある。通常復帰系列は0408から0072まで接続し、通常入力gateとAD再渡航抑止を合わせて説明する。全特殊経路の網羅は第1工程必須条件ではない。

`WSC第1工程_完了報告_2026-09-11.md` までレビュー済み。戦闘短縮のため敵側state wordへ0x8000をORした限定試験であり、通常攻撃だけによる実戦勝利や戦闘バランス確認とは扱わない。一方、1FA4/F0C0/E4/C2や0404/0405を直接変更せず、ROM自身の後処理で報酬・後続会話・field復帰まで進んだため、第1工程Aの残件を閉じる証拠として採用した。

元報告が参照する `WSC_stage1_completed_checkpoint.zip` は現在のGitHubへ未登録で、今回の再レビューでも未取得。ZIP内部は確認済み扱いにしない。

第2工程は開始済み。工程0・Unit1・Unit2A・Unit2BはPASS。Unit2Cではenemy loadout容量、WSC→SFC術格納変換、WSC通常AI、SFC/WSC AI差分、F5監査、native-call bridge、context RAM候補、event-origin handoff、context＋enemy-ID dispatch、WSC selector、selector→原版effect→次AIまで確認済み。続く9/16 definition-loader checkpointでは、行動入力をLuaで毎回作らず、拡張ROM `22:8100..810E` の15byteからHP40000・stat80・Drain64:09・5 spell pairをactor初期化時に展開し、synthetic event0800→battle startup→actor init→ROM read→AI selectionを270 framesの一走行で接続した。ROM展開後にWhirlpool81:07を選択し、fallback7件ではactor256byte、全8件ではA/X/Y/DP/DB/P/SPとcontextを前版と一致させている。original enemy-data regionも未変更。ただしframe106でactor IDのみ6D→F5をRAM上で一度変更するfixtureが残り、正式な追加formation/enemy generationではない。armor・他stats・resistance・graphics/name等の完全なWSC敵定義、自然導線、統合runでの行動発動、反復turn/full battle、最終RAM/PRNG/lifecycleは未完了。Unit2Cは進行中。本実装完了とは扱わない。画像・曲はprovenance完全解析を待たせず、save/RAM影響は配置確定前、容量確定は各資産形式の実測後。本実装開始は統合PoC報告後の別途明示承認が必要。

2026-09-11停止時点の軽量resume checkpointも回収済み。軽量化後ZIPは **1,772,875 bytes / 336 entries / SHA-256 `7938f4230fd39ce8852c64f427a5723da04f730ec9ae7f6d476b3509281f5c19`** でZIP CRCは正常。ただしZIP内の `FILELIST.tsv` / `SHA256SUMS` / `checkpoint/verify.py` はMesen一式削除前の3041-file版を前提としており、現在の軽量ZIPの完全性証明には使わない。再開に有用なメタ情報・第2工程の直接証拠・歴史的PoC sourceだけを `checkpoints/RS1_resume_2026-09-11/` と `research/evidence/` へ選別回収した。SFC停止直後savestate候補は後続v3でload成功を確認済み。binary本体はGitHubへ置かず、hash・復元結果・位置付けをcheckpoint台帳に残している。

## 2026-09-11 再開チェックポイント

旧Work停止時の軽量化checkpointから、GitHub継続に必要な情報だけを抽出済み。

- `checkpoints/RS1_resume_checkpoint_2026-09-11.md` — 軽量化ZIP identity、integrity制限、抽出物一覧
- `docs/operations/RESUME_2026-09-11.md` — 停止位置と次の動的確認手順
- `checkpoints/SAVESTATE_INVENTORY_2026-09-11.json` — WSC保存状態とSFC RecentGames recovery状態のidentity・後続復元結果
- `research/evidence/ROM_INVENTORY_CORE_2026-09-11.json` — 再開に必要な主要ROM identity
- `research/evidence/SFC_STAGE2_ID_BOUNDARY_2026-09-11.json`
- `research/evidence/SFC_STAGE2_EVENT_CONTEXT_2026-09-11.json`
- `tools/sfc_call_context_v2.lua`
- `tools/restore_sfc_recent.lua`

軽量化ZIPは336 entries / 1,772,875 bytes、ZIP CRC自体は正常。ただしMesen関連削除後に内部 `FILELIST.tsv` / `SHA256SUMS` を再生成していないため、`checkpoint/verify.py` は削除済みファイルをMISSINGとして失敗する。したがってZIP全体をmanifest検証済みとは扱わず、上記の個別抽出物を直接hash確認した資料として扱う。

SFC RecentGamesの `Savestate.mss` は後続v3で実際にload成功し、そこからv5/v6の成功系列へ接続した。したがって「復元未検証」は解消。ただし元v2停止瞬間との完全同一性までは独立証明していない。

## 既存の後方基準

時系列レビューより先の2026-09-23には、シェリル会話からシェラハ戦、勝利、PUB復帰、戦闘後会話まで接続した既知正常状態がすでに存在する。

- `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md`
- `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md`

ただし、9/23の結果を使って9/8〜9/9の途中成果物を無条件に正当化しない。旧Work成果物は順番にレビューする。

## ChatExportの扱い

旧Work会話の一次ログを以下に保存している。

`archive/source-logs/ChatExport_2026-09-24.zip`

これは**正規仕様でも確認済み技術資料でもない**。

用途は、元Work成果物レビュー時に以下を検索すること。

- 前後関係
- 後の訂正
- 失敗理由
- offset / hash / filename
- 後続で維持されたか否定されたか

166,195行を毎回読み込まず、対象成果物名、日付、offset、hash、固有語などで必要箇所だけ検索する。

詳細な扱いは `docs/operations/WORKFLOW.md`、ファイル識別情報は `archive/source-logs/README.md` を参照する。

## Chat / Work / Codex / GitHub / Mesen の役割

- **Chat**: 要件整理、仕様判断、旧成果物レビュー、設計レビュー。
- **Work**: 未知の技術事項の探索・調査。
- **Codex**: 実装、builder、静的検証、自動化可能なテスト。
- **GitHub**: レビュー済み仕様、確認済み調査結果、実装、検証記録の共有基盤。
- **ユーザー + Mesen**: エミュレータ上の動的・最終確認。

詳細は `docs/operations/WORKFLOW.md` を参照する。

## 新しいChat / Work / Codexから再開する方法

長い会話HANDOFFを前提にしない。

1. この `README.md` を読む。
2. `docs/operations/WORKFLOW.md` で運用ルールを確認する。
3. `docs/review/REVIEWED_SOURCES.md` でレビュー済み位置を確認する。
4. 必要な `research/confirmed/` またはcheckpointを読む。
5. 次の未レビュー成果物から継続する。

これでChatが上限に達しても、GitHubを共有すれば再開できる。

## GitHubへ登録する基準

確認済み成果として扱うのは、原則として次のもの。

- ユーザーが確定した仕様・運用方針
- 根拠を確認しレビュー済みの技術資料
- 検証済みの実装・検証記録
- 既知正常状態を特定するhash、manifest、再現情報

推論、未検証実装、中断状態、検討途中の案は確認済み成果へ昇格させない。

例外として `archive/source-logs/` には、位置付けを明示した一次ログを未レビュー原資料として隔離保存できる。

## 現在の主要資料

- `docs/operations/WORKFLOW.md` — 現行のGitHub中心運用
- `docs/reference/SFC_MANUAL_ANALYSIS.md` — SFC版48ページ取扱説明書を画像照合込みで構造化した原作一次資料由来リファレンス
- `docs/review/REVIEWED_SOURCES.md` — 元Work成果物のレビュー進捗
- `archive/source-logs/README.md` — ChatExport等の一次ログの識別情報
- `research/confirmed/GS65_STATIC_FACTS_2026-09-08.md` — G&S静的解析から抽出した確認済み事実
- `research/confirmed/WSC_PRIMARY_FACTS_2026-09-08.md` — WSC一次資料解析から抽出した確認済み事実
- `research/confirmed/OVERLAY_RESOLVER_POC_2026-09-08.md` — resolver overlay PoCの確認済み範囲
- `research/confirmed/WSC_MAGIC_ISLAND_COMPLETION_FLAG_2026-09-09.md` — 魔の島終了状態・渡航会話分岐と修正版16ケース
- `research/confirmed/WSC_CONDITION_BOUNDARIES_2026-09-09.md` — 7石条件・C2分岐・空き枠境界の修正版13ケース
- `research/confirmed/WSC_TRAVEL_NPC_CONNECTION_2026-09-09.md` — map15渡航NPCの配置条件と035E→03F7接続
- `research/confirmed/WSC_SHERYL_ENTRY_F7_CONNECTION_2026-09-09.md` — map02/AAの0400・0EF7配置と固定戦闘F7への静的接続
- `research/confirmed/WSC_SHERYL_POSTBATTLE_REVISIT_2026-09-09.md` — F7後event、E4/C2更新、再訪・再戦抑止、C3訂正
- `research/confirmed/WSC_BATTLE_RESULT_ORIGIN_2026-09-09.md` — battle結果code生成、RAM1FA4受渡し、結果01→state4の静的接続
- `research/confirmed/WSC_LOSS_DISPLAY_PATH_2026-09-09.md` — C000=0後の限定動的表示確認とstate4内部経路
- `research/confirmed/WSC_RESULT02_REWARD_DEPENDENCY_2026-09-09.md` — state0800書込元と結果02のpost-event報酬依存
- `research/confirmed/WSC_ESCAPE_EFFECT_F7_CONSTRAINT_2026-09-09.md` — index5呼出データとF7での通常「にげる」抑止
- `research/confirmed/WSC_ESCAPE_EXCEPTION_CANDIDATES_2026-09-09.md` — ID55通常選択不可とstate0008の保存data復帰分岐
- `research/confirmed/WSC_SHERYL_CHOICE_BRANCHES_2026-09-09.md` — event0402の選択肢表示順・承諾/終了分岐・B操作
- `research/confirmed/WSC_SHERYL_DIALOGUE_STATE_MAPPING_2026-09-09.md` — シェリル系列の台詞raw・発言順・event状態・話者証拠区分
- `research/confirmed/WSC_MAGIC_ISLAND_DIALOGUE_STATE_MAPPING_2026-09-09.md` — 魔の島の選択肢・石消去/復帰・C0・0072までの台詞/状態接続
- `research/confirmed/WSC_PHASE1_EXIT_CRITERIA_AUDIT_2026-09-09.md` — 第1工程A/B/Cの監査、完了に必要な3残件、完了条件から除外する範囲
- `research/confirmed/WSC_MAGIC_ISLAND_CONTACT_EXIT_CONNECTION_2026-09-09.md` — mapF4 native接触→0408、0072脱出先、AD通常渡航抑止、F0C8留保
- `research/confirmed/WSC_MAGIC_ISLAND_CONTACT_ACTOR_CONDITIONS_2026-09-09.md` — 4接触対象の保存map/座標/BF対応と公式BF=3→番号3/E17F接続
- `docs/review/WSC_MAGIC_ISLAND_SCOPE_REFINEMENT_2026-09-09.md` — Magic Island残件を0408→0072の通常復帰系列へ縮小した工程範囲修正
- `research/confirmed/WSC_MAGIC_ISLAND_RETURN_TO_EXIT_CONNECTION_2026-09-09.md` — 0408から0072までのevent graph、両位置経路の合流、付与後の選択肢/再付与branch不在
- `research/confirmed/WSC_MAGIC_ISLAND_INPUT_GATE_2026-09-09.md` — event実行stateと通常入力gate。通常進行では石復帰から0072まで自由操作へ戻らず継続することを強く支持
- `research/confirmed/WSC_MAGIC_ISLAND_SFC_EXISTING_TEXT_MATCHES_2026-09-10.md` — Magic Island 28断片のうち初回7断片をSFC既存本文として確認、句読点shift仮説訂正
- `research/confirmed/WSC_MAGIC_ISLAND_CONTEXT_TEXT_MATCHES_2026-09-10.md` — 空白・改行差を吸収してさらに2断片を既存本文と確認。計9断片
- `research/confirmed/WSC_MAGIC_ISLAND_NAME_REFERENCE_TEXT_AUDIT_2026-09-10.md` — 2D B0/E8の限定名称展開で残る19断片の追加一致0件。19断片は追加系列候補として保持し全域不存在証明はしない
- `research/confirmed/WSC_SHERYL_SFC_TEXT_COMPARISON_2026-09-10.md` — Sheryl 59断片を15種類へ集約。SFC部分対応候補2種類、追加系列候補13種類、原文保持
- `research/confirmed/WSC_PHASE1_EXIT_CRITERIA_REAUDIT_2026-09-10.md` — 第1工程必須残件をSheryl戦闘前後接続と台詞字形/話者の2系統へ再整理。Magic Island通常系列は工程上一区切り
- `research/confirmed/WSC_SHERYL_BATTLE_REFERENCE_RETENTION_2026-09-10.md` — 戦闘入口接触対象E06Eと後続0400 NPC再検索を分離し、F0C0の0404保持と0404→0405を静的接続
- `research/confirmed/WSC_SHERYL_FIELD_REENTRY_2026-09-10.md` — field復帰と全初期化の分離、F0C0のpost-event実行後clear、NPC後始末と0400会話ID保持の静的/推定区分
- `research/confirmed/WSC_DIALOGUE_GLYPH_SPEAKER_AUDIT_2026-09-10.md` — 87断片/97 codeのfont字形照合、話者/表示対象の証拠水準整理、040Bの特定話者非割当
- `research/confirmed/WSC_PHASE1_FINAL_GATE_EVALUATION_2026-09-10.md` — A未充足/B充足/C充足の最終評価。第1工程残件をF7戦闘前後の限定接続確認1点へ絞る
- `research/confirmed/WSC_SHERYL_F7_CONNECTION_START_STATE_2026-09-10.md` — ROM生成map02 fixtureから0EF7→0400→NPC再検索を動的再現。F7戦闘・報酬は未到達
- `research/confirmed/WSC_PHASE1_COMPLETION_2026-09-11.md` — F7戦闘区間を挟んだ0404→E4/C2→0405→field復帰の限定動的接続と、第1工程A/B/C完了
- `research/confirmed/SFC_PHASE2_EVENT_ID_DISCRIMINATION_BOUNDARY_2026-09-11.md` — 第2工程開始。数値だけの追加event判定を退け、追加側contextでの識別契約を第一候補として整理
- `research/confirmed/SFC_PHASE2_EVENT_CALL_CONTEXT_RETENTION_2026-09-11.md` — 04xx直接jumpのnative衝突と、9B depth＋8byte execution slotによる親子呼出し・復帰構造を静的確認
- `research/confirmed/SFC_PHASE2_ORIGINAL_CALL_RETURN_DYNAMIC_2026-09-11.md` — corrected-controller runnerでalternate tableのnested call-returnを動的確認。depth 1→2→3→2→1、親dispatch復帰まで
- `research/confirmed/SFC_PHASE2_NORMAL_DIALOGUE_RESOLVER_PROGRESS_2026-09-11.md` — 通常table resolverへ到達し0100/0278/0174を確認
- `research/confirmed/SFC_PHASE2_NORMAL_CALL_RETURN_DYNAMIC_2026-09-11.md` — 入口ID差し替えfixtureで0046→002E→0046、depth 0→1→0、親slot保持と親dispatch復帰を限定確認
- `docs/design/SFC_OVERLAY_DISPATCH_CONTRACT_CANDIDATE_2026-09-11.md` — original/overlay provenanceの入口・resolver・call/jump・return責務を整理した設計契約候補。RAM/hookは未確定
- `research/confirmed/SFC_PHASE2_NATIVE_BOUNDARY_RETENTION_2026-09-11.md` — native command0800の一往復でevent context保持、A非復元、WRAM差分を限定動的確認
- `docs/plans/SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md` — ユーザー承認済み残作業順・依存・終了条件・承認境界
- `docs/plans/SFC_HP_POLICY_APPROVED_2026-09-12.md` — HP40000維持/局所修正/安全上限fallbackの判断基準。32767・符号付き上限・修正必須はいずれも未確定
- `research/evidence/SFC_HP_LOAD_CANDIDATES_2026-09-12.md` — 0EA3EE周辺の16byte敵record読出し候補。HP格納先・40000可否は未確認
- `research/confirmed/SFC_HP_COPY_PATH_2026-09-12.md` — enemy record先頭word→7F:600E/6010の同値copyを確認。後続解析でcurrent/max HP役割を確定
- `research/confirmed/SFC_HP_ARITHMETIC_PATH_2026-09-12.md` — current/max HP、減算、回復上限、unsigned比較、HP0分岐を接続。Unit2A完了
- `research/confirmed/SFC_HP_BOUNDARY_RUNTIME_2026-09-12.md` — 32767/32768/40000の26境界ケースを原版演算経路で実行。reviewed pathはHP40000 patch不要、Unit2B完了
- `research/confirmed/SFC_AISHA_DEFEAT_RESCUE_2026-09-12.md` — 自然敗北でHP0分岐→草原復帰→救済加入→強制再戦開始を確認。Unit3原版loss baseline、target fixed battleは未確認
- `research/confirmed/SFC_LOADOUT_CAPACITY_2026-09-12.md` — SFC可変長敵loadout容量7組／spell-side5組とnatural native read pathを確認。WSC Shelah 6/5は数として収容、F5は既存loadoutあり
- `research/confirmed/SHERAHA_SPELL_STORAGE_MAPPING_2026-09-14.md` — WSC術5pairのうち `28 00→A8 00` 変換でSFC loaderのpower/learned配列が一致。12候補を列挙、AI/確率は未確認
- `research/confirmed/WSC_SHERAHA_ACTION_SELECTION_2026-09-14.md` — WSC通常状態AIを復元。系統/mana/AI閾値/learned scan/Drain fallback/PRNG/mana持越しを4096+27ケースでCPU一致、SFC同値性は未確認
- `research/confirmed/SFC_WSC_SHERAHA_ACTION_COMPARISON_2026-09-15.md` — SFC原版AIとの差を31局所ケースで確認。格納変換は維持するが無変更AI流用は不可、専用selectorは提案段階
- `research/confirmed/SFC_F5_DISPATCH_AUDIT_2026-09-15.md` — known normal/fixed formation1024 cellにF5なし。ただしdirect-ID経路あり。original F5保持＋added-context分岐を提案、853A/8633→864C再接続を3ケース確認
- `research/confirmed/SFC_BATTLE_HOOK_CONNECTION_POC_2026-09-15.md` — battle VM opcode03で追加bank native処理へ分岐し、fallback6件・selected2件を局所確認。18byte残差とcontext lifetime/RAMは未解決
- `research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md` — `7F:FF00..FF0F`をcontext候補としてsave/load/reset/cleanupを確認。load/cleanup clear hookと8192byte SRAM一致を局所確認、global free/正式配置は未確定
- `research/confirmed/SFC_BATTLE_ORIGIN_HANDOFF_2026-09-15.md` — synthetic added eventからpending requestをarmし、battle startでone-shot consume→active contextへ昇格。22 cases PASS、専用AI/正式RAMは未統合
- `research/confirmed/SFC_BATTLE_DISPATCH_BOUNDARY_2026-09-15.md` — active context＋enemy F5全一致時だけ固定test branch、fallback10件は原版AIと主要状態＋256byte work RAM一致。WSC AI/連続runは未完了
- `research/confirmed/SFC_WSC_AI_SELECTOR_2026-09-15.md` — WSC通常selectorをSFC65816で実装。4138/4138 model一致、canonical4096はWSC原版CPUとも一致。seed/RAM/連続battle integrationは未確定
- `research/confirmed/SFC_ACTION_EXECUTION_RETURN_TO_AI_2026-09-16.md` — Healing Water/Drain/Water Gunをselector選択後に原版effectへ通し、HP/mana更新→次AI入口まで確認。WSC効果量/自然battleは未確認
- `research/confirmed/SFC_DEFINITION_LOADER_2026-09-16.md` — 拡張ROM15byte定義からHP40000/stat80/Drain/spell5組をactor初期化へ展開し、synthetic event→AI選択81:07まで270fで接続。enemy IDはfixture上で6D→F5
- `research/evidence/SFC_ROOT_LIFECYCLE_PARTIAL_2026-09-11.md` — A0DE→9FB0→mode01 resolverの部分観測。試験不備のため完了証拠にはしない
- `research/confirmed/SFC_PHASE2_COMMON_TEST_GATE_2026-09-11.md` — v14 state、ROM/core/runner、入力、合法save、別run reload一致、clean stopを確認して工程0 PASS
- `research/evidence/SFC_FIELD_CONVERSATION_PENDING_2026-09-11.md` — 廊下でright/Aのgame-side到達を確認したが自然会話は未成立。受付条件を次に限定調査
- `research/confirmed/SFC_NATURAL_CALL_CANDIDATES_2026-09-12.md` — event0355が006E→0070を呼ぶ通常会話候補であることをROM直接確認。NPC/mapは未特定
- `research/confirmed/SFC_0355_PLACEMENT_REFERENCE_2026-09-12.md` — map index15のplacement record→0355を直接確認。map15=オービル・初期座標(60,77)は強い推定
- `research/confirmed/SFC_NATURAL_FIELD_CHILD_CALL_2026-09-12.md` — 自然入力でparent0130→child0015、depth0→1と親slot保持を確認。「のらない」側では通常parent再開は未確認
- `research/confirmed/SFC_BOAT_BOARD_BRANCH_STATIC_2026-09-12.md` — 「のらない」40 4B→B861でdepth0全体終了を確定。不足側も同様。「のる」成功側parent resumeは条件付き静的のみ
- `research/confirmed/SFC_NATURAL_FIELD_PARENT_RETURN_2026-09-12.md` — 「のる」成功側でchild0015終端→depth1→0→parent0130 A0A5復帰を自然経路で確認。Unit1完了
- `research/evidence/SFC_OVERLAY_DISPATCH_CONTRACT_SOURCE_2026-09-11.json` — 上記設計整理に同梱された機械可読source snapshot
- `research/evidence/rs1_wsc_structure_2026-09-08.yaml` — レビュー済みWSC構造checkpoint
- `tools/ips_tool.py` — IPS解析・適用補助
- `tools/wsc_probe.py` — WSC一次資料probe
- `tools/rs1_charset.py` / `tools/text_runs.py` — 文字列解析補助
- `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md` — 9/23の既知正常状態
- `checkpoints/RS1_resume_2026-09-11/README.md` — 9/11停止地点の軽量resume checkpoint回収台帳。軽量ZIP identity、未完了動的試験、savestate候補、runtime hash、回収sourceを記録
- `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md` — 9/23 checkpoint識別・検証情報
