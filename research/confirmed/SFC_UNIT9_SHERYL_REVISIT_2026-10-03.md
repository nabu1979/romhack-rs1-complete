# Unit 9 Sheryl silent full-bag rejection and conditioned revisit

Execution UTC date:2026-10-03. Baseline main: `1a5000bf8cf9975b92139c001e6833a31d2fce5e`.

**Bounded PASS:** initial seven-stone eligibility with no free original common record now ends silently, as WSC event045A does. Completed B8=1..3 displays the official revisit response only while all seven stones remain held. Missing stones and reserved B8 values use original SFC dialogue. Native input, wait/close, unchanged inventory/equipment/B8/B9, initial choice regression and three original-dialogue ABI controls passed. Unit9 remains in progress.

## Correction: 045A contains no failure dialogue

Earlier README/plan/checkpoint wording called045A a full-bag failure **text**. Limited primary-ROM confirmation shows it is a silent cancellation event:

- WSC event descriptor at `0x4D2D0` resolves to `0x0BA6AC`, length5.
- Raw: `29 3F 01 00 FF` — set3F=1, then exit00FF.
- Record SHA-256: `3598a5076b2b872e78668c692323b2b373558e1d48cc9b3b49cec08678f1926b`.
- Event0401 at `0x0B9710` begins `1E03 283F11 045A`: its free-slot check can branch to045A before the initial NPC response.

Thus there is no official failure sentence to convert or invent. This corrects a task-description assumption; the confirmed free-slot requirement remains valid. The new SFC branch returns from the NPC wrapper without opening a dialogue, choice or battle. It does not recreate WSC flag3F as an additional SFC persistent flag.

The WSC boundary uses its64 common records; the approved SFC implementation continues to use the original **62-record** geometry and one free slot. Physical records62/63 are not extra gate capacity.

## Official revisit source and adopted presentation

Confirmed WSC context:

- `research/confirmed/WSC_SHERYL_DIALOGUE_STATE_MAPPING_2026-09-09.md`.
- `research/confirmed/WSC_SHERYL_POSTBATTLE_REVISIT_2026-09-09.md`.
- `research/confirmed/WSC_CONDITION_BOUNDARIES_2026-09-09.md`.

The official sequence checks `26/E0/E1/E2/E3/E6/E9` before deciding initial/completed state. Completed C2 goes to041D and its positional variants0415/0416/0417; no acceptance or repeated E4 reward is present. The response in all four records is byte-identical:

`おきをつけて‥‥`

The builder reads the identified WSC ROM's selected descriptors, verifies the0401 guard and exact045A body, and asserts that the same8-byte response occurs once in each of041D/0415/0416/0417. Public JSON records descriptor/record/text hashes; complete selected event bytes are not committed as data.

The SFC prototype wraps that response in the already used native NPC presentation prefix `13 0C 30 20`, explicit text-window command10, wait12 and close15. The resulting sequence is15 bytes at `22:BC00..BC0E` (exclusive endBC0F). WSC text bytes are unchanged. The native SFC capture was visually checked. This is the current map02 SFC presentation, not a reproduction of every WSC position-specific actor command or full world approach.

## Technical integration

The predecessor is the verified victory-only reward fixture, SHA-256 `bc35a2a7a31c22d2a131069c5f8c498e126ff725972caff65cf6d2e451261c15`. No previous parser, choice, gate/storage or victory helper is rebuilt conceptually or replaced by another design.

| Classifier result | Condition and behavior |
| --- | --- |
| 0 | Missing required stone, reserved B8>=4, or wrapper target mismatch: original SFC fallback |
| 1 | B8=0, all seven stones and a free original common record: unchanged choice/reward predecessor |
| 2 | B8=1..3 and all seven stones: official revisit response; no free-slot requirement |
| 3 | B8=0, all seven stones, original common records full: official silent rejection |

B8=1..3 follows the approved Unit7 logical states;4..15 remains reserved and fails closed. This is distinct from WSC C2's original completed-nibble encoding. The older gate's return02 remains a completion classification, **not** unconditional permission to display revisit text. No progress or inventory mutation is performed by the new classifier.

`21:C400` reuses the existing same-bank `scan_item` and `find_free` subroutines, including party equipment and original common geometry and DP scratch restoration. `21:C500` repeats the existing target predicate (X=00FF, map02/AA, current actor48, source00FF), saves the caller, and routes by the new classification. Eligible initial calls restore caller registers/P, replay the displaced first4 bytes and continue the untouched predecessor at `21:B004`. Missing/reserved cases restore the caller and jump to original00:980C. Full-bag cases restore A/X/Y/P and RTL directly to original NPC return.

For revisit only, scopeFF10=5A and phaseFF11=09 request one root. The new `21:C800` resolver prefix requires that scope/phase, X=00FF and Y=0; it registers22:BC00..BC0F and consumes phase0A. Other requests restore A/P, replay the displaced4-byte prefix and resume the preceding resolver at21:B204. After the native conversation returns, the wrapper clearsFF10/FF11. There is no child, choice, result test or reward call in this response path.

Phases09/0A are technical PoC choices using existing transient fields, not new user-approved permanent state. The inherited battle skeleton still has historical FF20..FF41; this task does not adopt those bytes into the Unit7 production allocation or convert the production hook architecture.

## Runtime evidence

Public summary: `research/evidence/UNIT9_SHERYL_REVISIT_2026-10-03.json`.
Public tools: `tools/unit9_sheryl_revisit_fixture.py`, `tools/unit9_sheryl_revisit_probe.lua`, `tools/unit9_sheryl_revisit_replay.py`.

The same identified MesenCore and previously verified native-input runner were used. The source is the recorded prepared one-member map02 field state, SHA-256 `7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37`. Initial inventory/equipment/B8 are fixture assignments with B9=D. Afterwards all movement, conversation and choices use controller input; no PC, cursor, choice or battle result is injected.

**22 condition/input cases plus3 original-dialogue controls, all25 process exit codes0:**

- Original62 records full, last two physical records free, all seven stones equipped: silent field return, no native dialogue, root, choice or battle. A/X/Y/P/DP/DB match wrapper entry; SP advances by the expected3-byte RTL return.
- Same full inventory with26 missing: original dialogue, proving the seven-stone condition precedes the silent full-bag branch.
- Completed B8=1/2/3 with common stones; B8=1 with equipped or mixed stones: same official response, native close and field return.
- Completed B8=1 with original62 records full and equipped stones: response still displays; completion does not require a free bag slot.
- Completed B8=1 with each of seven stones removed independently: original dialogue, no revisit root or battle.
- B8=4/15 with all stones: original fallback, no reward or battle.
- Revisit120-frame idle: the native text remains waiting at22:BC0D with scope5A0A; no automatic close or mutation.
- Initial accept and decline: preceding choice remains functional; accept reaches actual02:8000 with scope5A04, decline closes and returns to field.
- A count0 common record is still free for initial eligibility; original choice waiting is maintained.
- Initial missing26 falls back to original dialogue.

Typical revisit: classification at frame96, root at101, capture after90 additional frames shows the response, native close command at210, NPC return at214, field stop at244. Final scope00, depth0 and dialogue mode0. Silent full-bag return occurs at96 and field stop126. All completed/denied/rejection/decline cases preserve inventory, equipment, B8/B9 and the pre-existing victorious15F2 bit; that stale bit causes no successful reward.

Three paired controls (completed missing26, reserved15, initial missing26) run the **previous reward ROM** with the same observer/input fixture. At original dialogue entry00:980C, PC/A/X/Y/P/DP/DB/SP match. Inventory/progress also match at final return. This is a bounded original-entry and storage comparison, not a whole-WRAM/frame-perfect regression claim.

Observer terminology: its raw `awards` count and `AWARD_ENTRY` tag count entry to the **authorization helper21:C200**, not successful item storage. Decline normally calls that helper once at scope5A01 and is rejected; the final inventory and B8/B9 are unchanged. Other new rejected/revisit branches never call it. Public case summaries normalize this to `authorization_calls` and explicitly record zero successful awards. An initial checker incorrectly required zero helper calls on decline; its assertion was corrected and the already completed, identity-matching cases reused. Final `--verify-only` passes without new emulator execution. No ROM or observer change was needed for that correction.

## Size, byte protection and reproduction

| Added allocation | CPU range | Bytes |
| --- | --- | ---: |
| Classifier | 21:C400..C476 | 119 |
| Route wrapper | 21:C500..C5A9 | 170 |
| Resolver prefix | 21:C800..C85F | 96 |
| Revisit sequence | 22:BC00..BC0E | 15 |
| Total incremental allocation | Previously FF expansion regions | **400** |

Two existing expansion-helper prefixes are replaced by4-byte JMLs; displaced operations are replayed. Independent builds reproduce identical output. The ROM remains2,097,152 bytes, SHA-256 `2e73210d552270dbcb8600ab983dd4dd4ddd65905b62f3806cc61436b662f117`.

The builder bounds all changes to the four new allocations, two expansion prefixes and checksum/complement. Original first1MiB incremental differences from the reward predecessor are **only007FDC..007FDF**. Choice sequence/helper, gate/storage body, victory helpers and all other bytes—including existing songs, driver/samples and enemy definitions—remain unchanged. This is an additional fixture allocation, not a new production capacity claim. Inherited original hooks in the predecessor are retained.

Private evidence: `RS1_UNIT9_SHERYL_REVISIT_EVIDENCE_2026-10-03.zip`,18,051,960 bytes, SHA-256 `5b0e0041d383f536b318a0724dacd12ea81e610e752252ecdd3465531e1981ea`;378 payload files plus manifest. Exact entry-set, size, SHA-256 and ZIP CRC passed. It includes traces/RAM/states/captures/jobs/logs, and excludes ROMs, runtime binaries/homes, public sources/report and the initial development trial. Library identifiers and runtime version/build provenance are in public JSON. Recorded debugger uninitialized-memory diagnostics are retained; this functional PASS is not global initialization-safety proof.

## Remaining boundary

No new combat outcome is claimed: this task regresses initial choice/cancel and protects the prior reward implementation byte-for-byte; native victory/defeat evidence remains in the preceding confirmed result. Actual LOAD/escape/interruption, other maps/party sizes, ordinary world approach, every WSC positional actor command, Diamond equipment/effect, Magic Island/Emerald, accepted Song30 in-game transfer/selection, menu saves, production architecture conversion and full Unit9 regression remain separate. Unit0–8 and accepted music are unchanged; Unit10 still needs explicit approval.

Next bounded task: the official Diamond E4 equipment-definition difference and its relevant original effect path, using the existing WSC/SFC record comparison and limited runtime controls. Do not generalize an8-byte table difference into proof of all stone effects. Recommended **GPT-6.1 Sol / High**: the data anchors are known, while the bit interpretation and original equipment/effect behavior need careful bounded validation.
