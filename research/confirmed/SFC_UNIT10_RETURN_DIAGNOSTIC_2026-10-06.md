# Unit10 — 帰港時の初期化診断の限定調査 — 2026-10-06

状態：工程1の限定結果。旧8,075診断の全件無害・Unit9無条件完了・正式採用は主張しない。

## 入力と目的

Unit10 PLANの実行承認（Slack1791251456.295419）に基づく。基準mainは489b3e4b08673409da7ef3617424b5204554518e。ROM4a77a19e…、core177daa79…、runner024045ac…を固定し、既存の台詞待ちMSS6c8e00da…/RAM333d670e…を使用。観測側のゲームRAM/ROM変更、追加入力、九石再授与は0。旧8075ログはSHA e68b1f0969aa116483172290658c535dba2642fe94795f1542cbea117b8c5e7d。

## loggerの意味を固定coreで確認

固定ELFの9命令区間・9call/relocation・clock vtableを照合。volatile RAMでWriteStamp=0かつ検出有効の場合、ReadStamp=0の初回だけ警告し、その後は抑制する。metadataはphysical byte単位、ログ表示はCPU bus address。8,075件は8,075個のbus addressへの最初の警告で、総read回数や独立不具合数ではない。

検出有効flagはcounterの作成/reset時clock<1000で決まる。Luaのstream LoadStateはconsole状態を復元するが保存時のaccess-counter履歴を戻さない。filepath LoadStateのStateLoaded→ResetCountsとは区別する。Lua read callbackはcoreのcounter更新・警告処理の後なので、callback内のreadCountはpost-read値として扱う。過去12address×4counter×2caseもこの区別を示すが、今回8075全件の原因証明へ外挿しない。

## 同一入力の一回観測

同じ4a77/台詞待ちから旧405frameの帰港区間だけを再生し、9代表点の初回read、load前後の値/counter、DMA/HDMA設定、自然なgraphics転送入口D169を記録した。上限180秒、同条件反復なし。今回は診断0で旧8075は再現しなかった。旧と新の最終128KiB RAM、全getState TSV、OAM、人物/台詞/港画像がbyte一致。旧音parameter固定期待のFAILも保存し、0診断を修正成功にしない。

load後は値とclockが保存stateへ戻っても、代表9点の初期counterは0のまま。保存元D169時点では画面表10B48/11B48のwriteCount各3、OAM1A00は22、stack1F06は286。一方A800はread/writeとも0で、初期化済みの実write証拠とは扱わない。

## 大きな読取範囲の対応

旧ログの分類は7F:0000..0587内1,361、7F:0B48..1347と1B48..2347各2,048、7F:A800..ABFFが1,024、OAM00:1A00..1C1Fが544、stack00:1F06..1F1Fが26、追加/旧context4、その他1,020。最初の4群で6,481件。

原版と候補の15個の限定source spanがbyte一致。新観測では7F0000/0200/0010の代表readとchannel0/1のwindow/BG3 scroll HDMA設定が一致。2つの0800-byte領域はchannel7のVRAM DMA、OAM544byteはchannel6の転送元と実測した。「CPU」警告にはこうしたDMA/HDMAの読取りも含まれる。callbackPCは機械の観測状態で、転送元を読む通常CPU命令の先頭とは限らない。

A800はframe301に値00、X0800、callbackPC01:D17Cで読まれた。直前の原版LDA long,XはD178。01:D169..D18Dは7F:A000..DFFFの16KiBをVRAMへ送り、直前loaderが埋めるA000..A7FF/AC00..DFFFの間にA800..ABFFの1KiB gapがある。input/endpointのgapは全zero。原版00:818A..81CAにはbank7F全体のzero初期化も存在するが、旧state保存前の実write履歴を今回観測したとはしない。

## 比較と判定境界

自然取得したD169入口のMSS/RAM/CPU/PPU/clockと、原版/候補で同一の15source spanを照合した。SP1EF5、D1800、A8/X16、stack上の復帰BD34、1980=08、IRQ無効、NMI有効/未pendingが成立。候補4a77と原版c4f633を各一回、8frame/外側30秒上限で復元し、BD35実行前へ停止した。1MiB原版と2MiB候補の明示的な限定互換試験であり、外側のoverlayへ原版で戻る試験ではない。

両側5frames/exit0/診断0、復元334fields一致。16,384byteの連番読取（D178/D180各8,192回）、最終64KiB VRAM/128KiB WRAM/全取得state、NMI履歴がbyte一致した。NMI→RTI→実復帰各5回、IRQ/未知PC0。最下位stack書込み1EE4は実測値で、一般的な最大depth保証ではない。観測側のゲームRAM/CPU書換えと入力は0。

保存元でwriteCountが正だった10B48/11B48/1A00/1F06は、両復元先で値保持・4counter項目0を確認した。したがって「この4点に存在したCPU書込履歴は、stateのゲーム値と一緒には復元されない」を実証した。A800の保存前writeはこの実験では観測しておらず、それを同じ4点の証明へ加えない。

読列SHA709354299aba70ae5723a8f3da4302fc10f85227693d7b0b494cf06e8ef8496b、final RAM SHA122a628f4efbfd8543bfdf3caad7be276fdfc4a2f226a39b248fd16de1ad42da、VRAM SHA23e666489bcde13fd1e011e375712e09e013f646fbd9a04ba4ef643c679eaeff。原版対照成立はこの転送区間に限る。

旧8075ログにはPC/frame/valueがないため、今回観測した読取元を旧全警告の実PCとして補完しない。検出器の復元/有効化条件と実データを分け、件数差だけでゲームを改変しない。未説明差や採用判断はPLANの停止条件へ戻す。正式採用・配布は別判断。

## 工程1の結論と次の判断

診断件数は再生後のゲーム障害数ではなく、別管理の初期化追跡に依存する。今回、ゲーム出力を変えずに8075→0となる一回観測と、実write履歴が復元されない4点、原版転送の一致を確認した。これを理由にゲームRAMを一律zero化したり、loggerを無効化したり、不要なdrain helperを採用したりしない。ROM/coreの修正は0。

旧runの検出有効flagがいつ設定されたか、旧8075全件のPC/frame/値・保存前初期化は未記録で、同条件反復から過去の事実を復元できない。全件無害/全ゲーム安全性は未証明。限定原版対照で候補固有の転送差は見つからなかったが、他の追加処理や全ての診断へ拡張しない。

PLAN工程1の限定結果を提出し、正式採用は保留。次は、旧ログの回復不能な部分を留保し、工程2の候補構築と工程3/4の前向き検証へ進む扱いを提示する。同条件反復・全story調査を追加目的にしない。後続への着手は旧8075全件の無害認定でも正式採用でもない。今回は結果提出で区切り、production実装にはまだ着手していない。

## 再現資料

- logger仕様：`research/evidence/UNIT10_LOGGER_SEMANTICS_2026-10-06.json` と `tools/unit10_return_diagnostic/check_saved_logger_evidence.py`。--core/--stdout/--historical-root/--evidenceを明示したread-only checker。
- 原版sourceと比較前提：`research/evidence/UNIT10_RETURN_DIAGNOSTIC_SOURCE_2026-10-06.json` と `tools/unit10_return_diagnostic/check_source.py`。--original/--candidate/--source、実capture確認には--state-tsv/--ramを使用。
- 新観測と原版pair：`research/evidence/UNIT10_RETURN_READ_COMPARISON_2026-10-06.json`、`tools/unit10_return_reads/check.py` と同directoryのprepare/run/観測source。実行版hash、入力来歴、旧FAIL、診断0/8075の区別を保持する。ROM/core/MSS/raw RAM/VRAM/読列binaryはprivateのまま。

### 回復不能な過去観測と前向きに確認できる条件

- 過去から回復できないもの：旧8075各readのPC/frame/value/直前writer、旧runで検出flagが作成されたclock、元state保存前の全CPU write履歴。保存していない情報を新runで「当時の事実」として再現したことにはしない。
- 新候補で評価できるもの：正常なcold boot/実LOADからの入力を用い、初期化writerと必要readの順、検出条件、保存復元時のcounter扱いを記録する。変更したtransient/actor/表示転送の値が初期化され、共有原版境界/保存内容/必要sceneが成立するかを対照で判断できる。全RAMの無限監査ではなく、production変換と今回の主要readに接する範囲を選ぶ。
- gate上の残留判断：工程1の全件過去原因は未確定なので無害として採用しない。一方、原版転送5frameの比較とmetadata欠落の実証は成立した。提案は、その限定結果を工程2への入力にし、新しい正式候補の採用は工程3/4の初期化・原版保護・save/中断の前向き証拠で判断すること。そこで候補固有の未初期化依存/未説明差が出れば局所修正または明示判断へ戻す。採用時にも残る技術的未確定事項の許容は本人の判断に残す。
