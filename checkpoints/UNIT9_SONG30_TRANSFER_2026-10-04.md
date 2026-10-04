# Unit9 checkpoint — Song0x30 native transfer/selection — 2026-10-04

**採用済み4声payloadの原版65816転送・明示request seam選曲がbounded PASS。後続の固定payload4声/2loop再生も限定PASS。自然なシェラハ戦選曲は未確認。Unit9継続、Unit10別途明示承認。**

- 新fixtureは2MiB、SHA-256 `8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77`。
- predecessorは`2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7`。前段Magic/通常SAVEの既存結果はそのfixtureの履歴として維持し、新fixtureの全ゲーム回帰とはしない。
- hex0x30（decimal48）の未使用slotへdata-only登録。実登録3bytes＋checksum4bytes、追加sequence/length3566bytes。hook0/newRAM0/BRR複製0、既存曲置換0、音の調整0。
- 2回build byte一致、72 builder negatives、4主要native process/17requests/全exit0/診断0、10 runtime semantic negatives、normal/optimized Python verify-only PASS。
- 既存00/15/23/0Dの対照は72 complete artifactsでbyte一致、mask0。原版cache compactionも一致した。

## 確認内容

file118000..118DEDへnative長EC0D＋採用sequenceを置き、024890..024892を000021、024F80..024F83を01000800へ登録。原版04:85B5は格納pointer210000をCPU23:8000へ変換する。これは一時PoC配置でありproduction採用ではない。

原版loader/共通SPC driverを変更せず、cold→30、warm30→00→30→15→30→23→30→30を確認した。原版callerに通常入力で到達してからWRAM1700..1703だけへrequestを明示設定する試験seamであり、SPC RAM/port/PCを試験側から強制しない。自然なbattle routingではない。

native sequence packetとresident3564bytesが採用値に一致。9個のbootstrap block、固定sample、各BRR/relative-loop/tuning/ADSRを検査。coldではsample1/8は4800/587D、warmでは原版cacheに従って別位置となり、論理内容で一致を判定した。same-song30は原版どおり再転送/再始動せずvolume/control requestだけを処理。caller A/X/Y/DP/DB/live stackとSPを保持し、PLB後のN/Zは原版挙動として扱う。最後に通常Bでmenuを閉じfield継続を確認。

metadata開始は04:84C6（静的候補84C5を訂正）。portはDB04の04:2140..2143 callback値で観測し、debug-peekの0を転送データに使わない。初期API探索のtimeoutと2件の原版診断はconfirmedに履歴として保持し、主要4実行の0診断と混同しない。

## 正本・再現

- `research/confirmed/SFC_UNIT9_SONG30_TRANSFER_2026-10-04.md`
- `research/evidence/UNIT9_SONG30_TRANSFER_BUILD_2026-10-04.json`
- `research/evidence/UNIT9_SONG30_TRANSFER_RUNTIME_2026-10-04.json`
- `tools/unit9_song30_transfer_fixture.py`
- `tools/run_probe.py`
- `tools/unit9_song30_transfer_probe.lua`
- `tools/check_song30_transfer.py`

各portable command、input/source/runtime hashes、cold/warm条件、packet/metadata/ABI検査とnegative controlsはconfirmed/JSONに記録。toolsは標準Pythonと既存runtimeで動く。ROM/SPC/MSS/raw RAM/packet/PNG/runtimeをrepoへ置かない。所定の新規workへ生成し、保存証拠はfixture/checkerの`--verify-only`で確認する。

## 次の限定作業と承認境界

固定payloadのnative SPC側4声/control/pitch/KON/KOFF/2回loop復帰は下記の限定範囲で確認済み。次に、自然なシェラハ戦開始・終了/逃走/再入での選曲とfield音楽復帰を限定接続する。音色・tempo・balanceの追加調整、推定8声化、既存曲置換はしない。差異があれば原因と採用済み音への影響を報告し、勝手に音を変えて合わせない。

長いdungeonの逐次歩行はユーザー指摘で停止済み。Magicの正常map間伝播・連続story・全actor演出、他party/入口/中断、production legacy RAM変換、全体回帰は未確認のまま保持する。今回の転送PASSで完了基準を緩めず、Unit9全体PASSとしない。Unit10最終実装・最終配置・BPS releaseは別途明示承認。

推奨：GPT-6.1 Sol / High。原版driver観測と固定payloadの比較を優先し、新しい音の設計や不要な探索へ広げない。

## 後続：固定payload native playback（2026-10-04）

固定payloadのnative再生もbounded PASS（2026-10-04）。8,000frames/exit0/診断0、4声の5,107segments・812controls・2,278 DSP KON・1,997 ties・368 rest releasesが一致し、各声の原版F1 loop returnを2回確認。21 semantic negativesとnormal/optimized verify-only PASS。ROM変更0、9bootstrap blocks/sequence/sample不変。準備済みfield＋明示request seamであり、自然なシェラハ戦選曲は次工程。

2回目のloop returnは約125.827秒、採用native timing modelとの差は最大4.64ms。静かな既存field endpointをloadし、通常Yが原版04:8004へ到達した時だけ1700..1703を01/30/0F/00へ設定、通常Bで閉じる。SPC/port/PCは強制せず、実SPC opcode・pitch・DSP writes・F1 back edgeを観測した。元stateの人工lineageは維持する。

cold titleでは約93秒/frame5603で原版次曲へ移るため2loop不足。そこまでの1loop prefixは一致し、原版上位voice SFXはmusic4声を奪っていない。約62msのtiming差はscene動作として区別。coldと途中field試行は手動停止で完走PASSに含めない。初期180frame API探索はexit0/診断3060、主要fieldは0であり原因修正を主張しない。

正本：既存confirmedのplayback追記、`research/evidence/UNIT9_SONG30_PLAYBACK_2026-10-04.json`、`tools/run_song30_playback.py`、`tools/unit9_song30_playback.lua`、`tools/check_song30_playback.py`。新たな聴感承認/PCM一致、自然battle routing、全ゲーム回帰の主張はない。次は既存pending-originと正しいVM開始callを条件とする最小選曲接続を検証し、原版field曲復帰を保持する。Unit10境界は不変。
