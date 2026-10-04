# Unit9 checkpoint — Magic Island bounded connection — 2026-10-04

**承諾・拒否・直接帰路eventの限定PASS。通常の船接触は未確認。Unit9は継続中。**

26ケースのnative-input／明示setup試験とverify-onlyを確認。承諾で8種消去→起床後B8=2、拒否で石とB8=1保持。提案の空き9/8、count0空き、8種各欠落、進行段階0/2/3/4/15、装備中8種、無入力待機を確認。

mapF4で明示的に要求した帰路event0072から9種返還→元0072の脱出→map15座標42:4E→AD bit08→B8=3を確認。帰路空き9/8/count0とB8=1/3委譲も検査。個数0の枠で原版付与命令が境界を越える失敗を修正し、返還には既知の62枠helperを使用する。

ユーザー指示によりfont拡張は中止。「救」→「すく」、「帰」→「かえ」。original fontは無変更。

Fixture SHA-256: `4164eb27a9e0dbd8c9deff64db52aeb052580602c5ddae7c57b7118a9d7d6a9b`。2 MiB、original差分はmapAA predecessorから既存hook宛先2 bytes＋checksum4 bytes。

正本:
- `research/confirmed/SFC_UNIT9_MAGIC_CONNECTION_2026-10-04.md`
- `research/evidence/UNIT9_MAGIC_CONNECTION_2026-10-04.json`
- `tools/unit9_magic_connection_fixture.py`
- `tools/unit9_magic_island_probe.lua`
- `tools/unit9_magic_connection_replay.py`

通常帰路を進めるには、南岸30:45で船が止まっている画像を示し、正しい上陸／乗船位置・操作を確認する。元の渡航event03F7の承諾からBF=3でmapF4/30:56へ到着し、上入力で30:45まで移動した状態。上・A・Bでは上陸せず。actor位置／表示を人工変更した試行を通常接触成功として使わない。

未完了：通常boat contact、全actor演出、B8=2/3 SAVE/LOAD、中断保護、他入口回帰、production。Unit10は別途明示承認。

次の作業は位置・操作確認後のnative boat contact→帰路接続。推奨 **GPT-6.1 Sol / High**（既知のevent接続をnative入口へ結ぶ追跡・回帰確認）。

私有証拠: `RS1_UNIT9_MAGIC_CONNECTION_EVIDENCE_2026-10-04.zip`、14066986 bytes / 475 entries / SHA-256 `3feba92eb03eba61a5f8cf33db3667f27790d5f6810fb9abd1c801a59562273f`。Library ID `libfile_60c728dda424819195cfd1f1534d753e`。ROM/core/runnerは含めず、26ケースのRAM/state/trace/job/observerと入力state・失敗したcount0対照を保持。ZIP CRCと全entry hash照合済み。

## 再開状態の読み分け（2026-10-04 整合性確認）

- このcheckpointが技術的な現在地点。map02/mapAA、LOAD、SAVE等の以前のcheckpointにある「次」は当時の履歴であり、この地点を巻き戻す指示ではない。
- evidence JSONの最上位 `status=BOUNDED_PASS` は保存された26ケースの判定。内側の `fixture.status=UNVERIFIED_BOUNDED_FIXTURE` はbuilder単体が実行前に出すmanifest分類であり、26ケースの結果を否定しない。逆にbuilder成功だけでruntime PASSとはしない。
- これは既存証拠・sourceの整合性整理で、新たなゲーム実行／26ケース再実行の結果ではない。旧fixtureのPASS範囲をnative船接触、全演出、productionへ拡張しない。
- Unit7の確定配置契約（B8、FF00..FF11）と、このfixtureが継承する歴史的PoCの実装を区別する。FF20..FF41の旧機構が残ることは、配置契約の撤回やproduction採用を意味しない。

### 船の画像・試行の位置付け

最新証拠ZIPの `boat_position/` は南岸30:45で止まった状況をユーザーへ示すための過去観測。identityが指す `magic_v3.sfc` は26ケースの最終fixtureとは別であり、そのROMと当時のobserverは同ZIPに含まれていない。この画像・BOUNDARY記録を最終4164eb…fixtureの通常船接触成功／失敗や再現済み結果に置き換えない。通常接触が未確認という境界は維持する。

private bundleの `states/magic/accepted_field.mss` は最終fixtureの承諾終了（mapF9/75:4A、8種消去、B8=2/B9=D、scope0）。一方 `states/magic/return_input.mss` はmapF4/2F:34への移動・乗物保存領域1015..1018の設定を含む人工入力で、明示event0072の試験用。`states/boat/arrival.mss` と `south_shore.mss` はB8=2をsetupした探索stateで、承諾後からの通常story通し状態ではない。`research/return_contact_actor` のactor表示・位置変更も接触PASSに使わない。旧 `magic_save1_target/original` はともにsaves=0で、B8=2/3の通常SAVE成功を証明しない。

### 必要なprivate入力の識別

秘密情報やbinaryをrepoへ追加せず、ユーザーが保管する入力を取得してSHA-256を照合する。Library IDは既存保管場所の補助情報であり、別環境から読めなければ下記の名前・hashでユーザーに供給を依頼する。過去の実行環境内の絶対／相対pathが、そのまま新環境にあるとは仮定しない。

| 入力 | SHA-256 | 用途・取得境界 |
|---|---|---|
| SFC Rev.1 原版、1,048,576 bytes | `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` | ユーザー管理ROM。原版対照・PoC再生成に必要。 |
| WSC 原版、4,194,304 bytes | `82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412` | ユーザー管理ROM。fixture builderがidentityを検査。 |
| 9/23 connection PoC入力 | `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749` | `--poc`。原版ROMや最新4164eb…fixtureで代用しない。bundle `private/connection_probe_2026-09-23.sfc` を取得・照合。 |
| `sources/choice.mss`（記録上`choice_1.mss`） | `95a8c6829c41e2a96aba03a1c8e4bc8fc374d4750c978b6279592c1dc84fa2fd` | `--choice-state`。最新証拠ZIP内、またはbundle `states/magic/choice_1.mss` を照合。 |
| `sources/return.mss`（記録上`return_contact_native/final.mss`） | `049b3d6f9ec694930516b4fa857202e133183c11cd8a072b04943bc4b6dae94a` | `--return-state`。bundleでは `states/magic/return_input.mss`。event0072明示要求用。通常船接触成功の証拠ではない。 |
| MesenCore.so | `177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7` | 記録済み実行時identity。最新証拠ZIPには含まれない。 |
| mesen_sfc_input_runner | `024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96` | 記録済み実行時identity。最新証拠ZIPには含まれない。 |

state/runtime hashの正本は `research/evidence/UNIT9_MAGIC_CONNECTION_2026-10-04.json` の各case `identity.inputs`、PoC/WSCのguardは `tools/unit9_sheryl_choice_fixture.py`。別buildのcore/runnerを使うなら旧実行と同一と報告せず、新環境のidentityと既存Unit0条件を確認する。`--verify-only`もPoC/WSC/state/core/runnerの供給・照合を要求するため、ROM2本とpublic JSONだけで完全再現済みとはしない。

### 供給済み分割bundleの復元と今回の検査

ユーザー管理の次の2ファイルを取得する。アクセスできない場合は名前・hashを示して供給を依頼し、公開repoからbinaryを取得しようとしない。

- `RS1_PRIVATE_HANDOFF_DOTS_2026-10-04.zip`: 29,237,109 bytes、SHA-256 `f281897c36d5fdb971732244ce8e7701f47a89fc72e796e8ce3989748db10a20`。
- `runtime.zip`: 23,354,126 bytes、SHA-256 `c07e77ac5ec0c6ff58698fd22f8c29c16e63b3614fc648d9e061fe544ca63bbf`。

新規directoryに展開し、main ZIPの `RS1_PRIVATE_HANDOFF_DOTS_2026-10-04/` root直下の `runtime/` に `MesenCore.so`、`mesen_sfc_input_runner`、`MESEN_LICENSE.txt` の3ファイルが揃うよう配置する。ZIP2個を親directoryに並べるだけではruntimeの位置が異なる。ユーザーがruntimeを別ZIPへ分離したもので、main ZIPだけの欠落を破損と判定しない。両方を合わせた325ファイルは既存manifestのsize/SHA-256と `SHA256SUMS.txt` の325行すべてに一致した。manifestとSHA256SUMS自身は一覧外。再梱包やmanifestの改変は行っていない。

入力state・原版ROM2本・PoC・最終fixture・core/runnerは上記identityに一致し、必要入力のbytesはこの整理時に取得できた。内包の26-case証拠ZIPも475 entries、manifest対象474ファイルのsize/hashに一致。publicのfixture/replay/observerとconfirmed本文はprivate snapshotと一致した。bundle内の旧 `saved_cases_verify.log` の `BUNDLE PASS 316` は当時の検査件数であり、今回の325ファイル照合や新しいゲーム実行の記録ではない。

再実行が別途許可された場合は、public `tools/unit9_magic_connection_replay.py` へ上表の `--poc/--wsc/--choice-state/--return-state/--core/--runner` と新規directoryの `--work` を渡す。最新fixtureの保管pathは `private/unit9_magic_fixture.sfc`（mapAA祖先は `private/unit9_mapaa_fixture.sfc`）。通常の承諾後からの探索には `accepted_field` を選び、人工return/boat setupと混同しない。

runtimeはLinux x86-64用。実行再開時はSDL2/X11/標準C/C++依存とrunner実行権限を確認する。別OS・新coreでの動作は未確認。保存証拠の再照合には既存bundleの `verify_bundle.py --repo REPO` があり、元job/identity内の履歴pathを改変せず、対応tool blobsを持つrepo sourceを用いる（bundleの基準commitは `da05b2cde802bab358c54b92afadc22040148af9`）。今回、このhelper・runtime・ゲームは実行していない。

整合性確認の基点はrs1-complete `da05b2cde802bab358c54b92afadc22040148af9`、運用参照はagent-governance `963b351b9714aca6b37028ad8dd17f49d226daa7`。README／workflow／approved plan／checkpoint／confirmed／保存evidence／関連source／Issueを比較した。open Issueは0で、closed Issueの旧作業提案は新しい正本を上書きしない。文書差分の構造・リンクをpinしたrepo treeへ照合し、diffの空白検査を実施。source、ROM、確定仕様、保存evidenceの判定は変更しない。

当時のsandboxはこの状態の復元と整合性整理までで報告・停止した。上記の検査記録はその時点の履歴として維持する。

## 継続委任の更新（2026-10-04）

ユーザーの明示指示「では、エージェントガバナンスのrs1-complateを有効化し、作業を引き継いで進めよ」により、対象 `rs1-complete` の案件運営・継続実行は再委任された。旧sandbox限定の停止は現在の全作業停止指示ではない。現行Unit 9の承認済み範囲を継続し、Unit 10の別途明示承認、SFC原版＋公式WSC補完の範囲、確定済みfont・逃走・曲30方針は維持する。

保存済み `states/boat/south_shore.png` の実画像を提示し、ユーザーから次の操作回答を得た：「船の前方にある茶色い部分は岸壁を表している。側面に移動して緑の部分が露出しているところから上陸できるよ。海を迂回せよ。」この地形解釈と迂回方針はユーザー確認済み。画像のbytesは325-file manifestに一致し、画面の内容を確認した。これは旧 `magic_v3`／B8=2 setupの探索画像であり、最終4164eb…fixtureの通常play証拠へ昇格しない。回答に沿って海側から側面へ迂回し、画面・位置を観測しながら少数の合理的入力で上陸を確認する。再び位置・操作が不明なら新画像と状況を示して相談し、無根拠な反復をしない。新しいゲーム実行・26ケース再実行・native船接触PASSはこの委任更新には含まれない。

次は上記操作回答に沿い、最新mainとprivate入力のidentityを保ち、上陸とnative入口から帰路接続を限定検証する。推奨モデルはGPT-6.1 Sol / High（既知event接続と原版対照の追跡）。実行先・モデル選択は委任範囲内でorchestratorが判断する。

## 通常上陸・再乗船の限定観測（2026-10-04）

ユーザーから、前方の茶色は岸壁で海を迂回すること、接岸候補の赤いobjectは松明で通行を妨げることを確認した。旧 `magic_v3`／B8=2 setupの南岸30:45から通常入力だけで西側へ回り、松明前1D:31を避けて1マス北の1D:30へ移動。右向きAで空いた緑の1E:30へ上陸し、さらに右入力で1F:30へ歩行した。画面で船を海に残した主人公を確認、native01:8C9B→01:C056、BF3→0を記録した。

この着岸stateを最終4164eb…fixtureへ読み込み、1E:30へ通常歩行して左向きAで船へ接触した。01:98A6→01:C056、1D:30へ移動、BF0→3の再乗船を確認。ただしevent0072／MAGIC_RESOLVERは起動しなかった。通常の再乗船と、追加の石返還・帰路開始を区別する。帰路resolverが受ける明示event0072を通常船接触から呼ぶ接続は未完了。

6プロセスはexit0、Luaエラーなし。最初のscoutには未初期化読込み診断3763件、後続5実行は0件。全体回帰PASSではない。全stateの起源は旧人工boat setupであり、最終fixtureの承諾後 `accepted_field` からの通常story通し確認ではない。新しいROM変更は0。

機械可読記録：`research/evidence/UNIT9_BOAT_LANDING_OBSERVATION_2026-10-04.json`。入力ROM/state/observer/job、出力state/RAM/PNG/traceのhashを記録し、binaryは私有環境に保持する。次は原版の乗船分岐とWSC native接触条件を照合し、必要な限定帰路入口と対象外対照を検証する。位置推測の乗降反復へ戻らない。

## 後続の限定接続（2026-10-04）

通常A船接触からの帰路接続は、後続の `checkpoints/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md` でbounded PASSとなった。技術的な現在地点はそちら。上記の旧fixture・観測・未接続という記述は各工程時点の履歴として保持し、最終通しstory／全演出／Unit9全体の完了とは読み替えない。

## accepted_fieldの後続確認（2026-10-04）

`accepted_field.mss` は実承諾由来だが、180A=0004/18F0=02D0/18F6=C1/18F7=03の原版会話requestが保留中で、clear画像／scope0／depth0／mode0だけではquiescent fieldとは言えない。通常会話と確認済み第2選択で閉じ、原版対照でnormalization effectsを確認してからB8=2のSAVEを検証した。B8=2/3のslot1 SAVE/LOADの後続bounded PASSと現在地点は `checkpoints/UNIT9_MAGIC_MENU_SAVE_2026-10-04.md`。上記の旧saves0試行を成功へ読み替えない。
