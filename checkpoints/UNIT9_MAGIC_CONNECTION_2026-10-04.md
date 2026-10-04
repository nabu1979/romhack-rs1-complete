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
