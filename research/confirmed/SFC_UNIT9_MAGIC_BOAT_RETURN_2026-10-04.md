# Unit9 魔の島 — 通常A接触から帰路へ接続（2026-10-04）

## 確認範囲

native船接触から既存の限定帰路resolverへ接続したbounded PASS。最新main基点は `d0b2f740dd0ffed040c8b5fbba16cf353489d506`、predecessorは2 MiB／SHA-256 `4164eb27a9e0dbd8c9deff64db52aeb052580602c5ddae7c57b7118a9d7d6a9b`。

新fixtureは `2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`。通常のA入力で帰路を開始し、石9種を1個ずつ返還、既存event0072脱出、map15/42:4E到着後にAD08／B8=3、scope解除まで確認した。event要求、PC、event cursor、選択結果を実行途中で強制しない。

開始条件は、歴史的 `magic_v3`／B8=2の人工boat setupから通常上陸したstate。所持品・B8・境界条件は明示的な初期fixture設定。最終fixtureの `accepted_field` から歩いて船へ戻るstory通し試験ではなく、全actor演出・Unit9全体・productionの完了でもない。

## 上陸位置と原版接触の確定

ユーザー確認：前方の茶色は岸壁。海を迂回し、側面の空いた緑へ接岸する。赤い松明のあるtileは通行を妨げる。

南岸30:45から西へ回り、1D:31の松明前を避けて1マス北の1D:30へ。右向きAで1E:30に上陸し、1F:30まで通常歩行できた。原版01:8C9B→01:C056、BF3→0を記録。陸1E:30から左向きAで元の船へ接触すると、predecessorは01:98A6→01:C056でBF0→3の再乗船だけを行い、0072を起動しなかった。

同じ5区間の入力を公開landing replayで再実行し、着岸stateのSHA-256 `7164eedc8f7280707d232022a2bcd4e0f56a03132ed60cb6a0e32a9b4db889c5`、RAM `9676ed3afd85eb67e7897e5c6b9ae3889d44f6d9e87a1c43653d1c74e9cdb9ba` が一致した。blocked区間は探索の推奨ではなく、試験入力identityの再現のためだけに保持する。

## 最小native hookとABI

原版01:98CB、parked vehicle座標一致と表示bit40検査の後、乗船命令生成の前の5bytes `8A 1A 29 0F 00` をJML＋NOPへ置換。追加helperは21:E700、201bytes、新規RAM割当0。

対象条件：vehicle indexX=2（番号3）、mapF4、BF=0、B8=2、depth0、scopeFF10/FF11=0、mode1684 bit01 clear、caller DP+F6=0。native callerのD=1800/DB=01を前提とする。公式WSCの番号3接触・空き9枠条件は既存 `WSC_MAGIC_ISLAND_CONTACT_ACTOR_CONDITIONS_2026-09-09.md` と `WSC_MAGIC_ISLAND_CONTACT_EXIT_CONNECTION_2026-09-09.md` に基づく。

共通所持品は101D..1098の62recordsのみを数え、idFFまたはcount0を空きとする。9枠未満なら接触を消費し、乗船・event要求・所持品・B8更新なしでfieldに残す。resolver側の既存9枠再検査も保持する。

許可時は、原版tile-eventと同じdeferred requestを設定する：DP+F0=0072、F6=41、F7=10（hex、16-frame待機）、0A=0004、15FA=(11A0&30)>>4、15FD=DP+26 low byte、DP+FD=0。scheduler01:8144→01:8005→native dispatcher→01:C0C4が正常なPHB/PHDを持ってC0D6へ入る。helperからC0D6へ直接jumpせず、event実行中にhelperの追加stack frameを残さない。NPC index15F9に依存するactor向き処理も呼ばない。

対象外はP/A/X/Yを復元し、退避した5bytesを実行して01:98D0へ戻す。対象側は復元後SEP20、原版01:98FE SEC/RTSで接触処理を返す。B8/B9／inventory／scopeをhelperから直接変更しない。

2回独立buildのbyte一致。original first1 MiBの変更はhook5bytesとchecksum4bytesだけ。他の既存code/data、font、音声、帰路resolverはpredecessorと同一。旧PoCのcontext機構をUnit7 production配置へ変換した結果ではない。

## 動的確認

- native21実行：空き9、count0空き9、A保持の帰還；空き8拒否と拒否後の1F:30歩行；Aなし／非正面；B8=0/1/3/4/15、他map、別vehicleのpredecessor対照。
- 帰還はroot0072を1回、depth1の元0072を経由。9種 `26/E0/E1/E2/E3/E4/E6/E8/E9` のcount1、到着後B8=3/B9=D、AD08、scope0。共通62枠の後ろ1099..109C不変。
- 対象外7組はoriginal fallback境界でCPU/live stack/他WRAM一致。差はused stack01F11/13/14/15/16/17の6bytesのみ。map／vehicle表の変更は初期条件を作る限定branch controlであり、別map／別vehicleの通常world到達は証明しない。
- guard6組／12実行：実際のnativeA接触で保存した98CB stateからdepth、scope各byte、mode、pending request、BFを初期設定。PC変更なしで元fallback境界まで実行し、同じCPU/live stack/他WRAM一致、used stack6bytes差を確認。busy状態の通常到達性は主張しない。
- 新fixtureで既存の承諾／拒否／明示帰路26ケースを再実行してPASS、最終verify-only PASS。
- 帰還後の追加観測で既存map15 NPC035Eの終了後に42:4Dへ歩行。inventory／B8/B9保持、再付与なし。

native21実行の未初期化読込み診断は0。guard scope10はtarget1387/control1379、既存回帰stage2/3/15は各6603、missing26は6682の診断を記録した。他guard／回帰は0。原因は未解決のまま保持し、診断ゼロ／全体回帰PASSへ昇格しない。

guard観測器の最初の試作は同一callback内でsnapshotを重複要求して停止した。採用観測器ではsnapshotを1回にし、終了を次の命令へ遅延して12実行を完了。失敗試作はPASS集合から除外する。拒否後に上へ歩く探索では位置不変と敵遭遇を観測したため、歩行証拠には使わず、既知の空きtileへ右移動する専用caseを採用した。

## 残件

承諾後accepted_fieldから帰路までの通し導線、WSC全actor演出、B8=2/3の通常SAVE/LOAD、他入口・party・中断保護、曲30のゲーム内接続、production変換・全体回帰は未完了。Unit10の別途明示承認、採用済みSFC ID7D逃走、既存font・4声曲30の方針は変更しない。

機械可読証拠：`research/evidence/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.json`。再現と次工程は `checkpoints/UNIT9_MAGIC_BOAT_RETURN_2026-10-04.md`。
