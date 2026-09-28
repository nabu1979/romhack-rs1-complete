# Unit 6: 限定済みoverlay接続経路の照合（2026-09-28）

状態: **確認済みの限定経路の照合**。Unit 6全体のPASS、最終hook ABI、最終RAM配置、完成ROMの認定ではない。

## 入力と検査

- GitHub mainの `README.md`、承認済み残作業計画、9/11のoverlay契約候補、9/12の自然な親子復帰、9/15の戦闘由来handoff・文脈寿命、9/23のシェリル接続の確認済み報告を照合した。旧会話ログは使用していない。
- `checkpoints/SFC_Sheryl_field_battle_connection_checkpoint_2026-09-23.md` が記録するZIP（SHA-256 `9c082ca0ba97583344e93785adf6942f096573c8081766352358fccc36baf3ac`）のbuilder、manifest、最終走行trace、RAM、対象外NPC画像を再照合した。
- 一次SFC Rev.1 ROM 1,048,576 bytes、SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`。今回新しい試作ROMは生成していない。
- 再検査: `python3 tools/check_unit6_connection_checkpoint.py <9/23 checkpoint.zip> <SFC Rev.1 ROM> --output <結果.json>`。結果の非著作物要約: `research/evidence/UNIT6_CONNECTION_REVIEW_2026-09-28.json`。ZIP332件のCRC、manifest14編集、原ROM側の2 hook原バイト、trace順序と限定状態終了、比較NPC画面のRGB一致を検査。**既存走行記録の静的監査であり、新しいエミュレータ走行ではない**。

## 事実と境界

| 境界 | 確認できた範囲 | 追加実装への制約 |
|---|---|---|
| 元イベントと追加入口 | 9/23試作はmap02/AA、原版会話ID `00FF`、対象NPC画像ID `48` を条件とする。原版の会話入口は高IDを `03FF` でmaskする。map02の自然な会話入力からの経路を確認、mapAAは静的guardのみ | 元IDを数値しきい値で追加IDへ奪わない。特定文脈の入口だけを分岐させる |
| resolverと子 | 9/23試作は対象root `00FF` と文脈内の子 `0800` のみ追加segmentへ向け、対象外を元resolverへ渡す。原版の自然な別会話 `0130→0015→0130` は深さ `0→1→0` と親slot復帰を確認済み | 同じ深さやIDの再利用から追加由来を推定しない。子のdomainを親から無条件に引き継がない |
| nativeと呼戻し | 原版 `00:A184→A188/A18D` の限定runでDPが `1200→1800→1200` となり元event slotは保持。9/23試作は戦闘native開始中、親の `129B` と `129C..12BB` を退避し、独立した戦闘message評価後に復元 | nativeへの一時移行をroot終了と扱わず、保存すべき親slotを戦闘messageが上書きしないようにする。原版nativeのAを一律に巻き戻さない |
| 戦闘由来 | 9/15 PoCはowner、slot、bank、cursor、end、命令、selector照合後だけ一回のrequestをbattle startでconsumeし、active文脈がstartup復帰後も残る。9/23の統合runでは専用戦闘文脈とF5生成を伴う往復を観測 | 対象戦闘だけに文脈を限定し、battle startupからcleanupまでactive状態を保持。数値だけによるF5の全局改変をしない |
| 復帰と終了 | 9/23のtraceは `02:C001→01:C139→22:B100` の順で酒場復帰後台詞へ到達。元会話を終えて原版の会話開始処理を新たに使う。会話終了後 `7F:FF00..FF11` の有効領域と `FF41` が0。原版別経路の `40 4B→B861→STZ $9B→A0DE` は親に戻らず会話全体を終了 | 親へ戻る通常returnと全体終了を区別する。復帰後台詞を戦闘前の表示状態のまま続けない |
| 原版保護 | 9/23の既存checkerは編集をmanifestへ限定し元のmap/field event/pointer/enemy領域を比較。今回監査では添付原ROMのNPC hook原バイト、対象外NPCの画面RGB一致を別途再確認 | 画面1例の一致を全RAM/全NPC/全経路のbit一致と読み替えない |

9/23の最終勝利例は敵最大HP40000のまま残HP50へ下げた限定試験。公式の7石、枠、選択、E4付与、永続完了状態、再訪分岐は未実装。今回の監査はその未実装事項を埋めていない。

## 事実と混同しない実装上の候補

- 9/23の `7F:FF00..FF0F` 戦闘文脈、`FF10/FF11` 会話印、`FF20..FF41` 親slot退避は**試作用配置**。当該ZIPは通常ロードで有効印を消す処理を追加するが、全ゲームでの空きRAM・save/interrupt/abort一般解は未確認。Unit 7のRAM/save監査より前に確定配置としない。
- PoCで有効だった `21:B000/B200/B400/B600/B700/B800`、原版入口のguard/JSLは該当バイナリとfixtureの技術選択。別の会話や魔の島へ機械的に拡大しない。
- 原版以外の意図された対象経路では、WSC由来の台詞・戦闘・勝利後のシェリル保持という差が生じる。原版対象外について確かめた差分は特定NPCの画面一致と元データ領域の保持に限られる。以前の戦闘PoCで残ったWRAM差分18 bytesの無害性は一括承認しない。

Unit 6の未解決項目・安全な再開点は `checkpoints/UNIT6_OVERLAY_CONTRACT_PARTIAL_2026-09-28.md` を参照。
