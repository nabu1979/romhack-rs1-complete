# Unit 9 Sheryl victory-only Diamond connection

Execution UTC date: 2026-10-03. Baseline main: `908378943ec7143cb61b0263082a425093a0ae45`.

**Bounded PASS:** the preceding naturally accepted Sheryl conversation now continues through original battle initialization, native combat victory, cleanup and field redraw, grants one Diamond, updates B8 from0 to1 while preserving B9, runs the existing postbattle dialogue and returns to the field. Native defeat returns through original initialization to the title without invoking the reward; native conversation cancellation also gives no reward. Eight isolated authorization/storage controls reject invalid qualification, full inventory and completed progress. This does not close Unit9 or approve production layout.

## Inputs and evidence

- Current gate: `research/confirmed/SFC_UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.md` and `research/evidence/UNIT9_SHERYL_GATE_CONNECTION_2026-10-02.json`.
- Native choice: `research/confirmed/SFC_UNIT9_SHERYL_CHOICE_RUNTIME_2026-10-03.md`.
- Confirmed storage: `research/confirmed/SFC_UNIT9_SHERYL_GATE_REWARD_RUNTIME_2026-10-03.md`.
- Historical battle return: `research/confirmed/SFC_Sheryl_field_battle_connection_2026-09-23.md`.
- Persistent/transient contract: `research/confirmed/SFC_UNIT7_PERSISTENCE_RUNTIME_2026-10-03.md` and `research/confirmed/SFC_UNIT7_TRANSIENT_RAM_STATIC_2026-10-03.md`.
- This execution: `research/evidence/UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.json`; restart: `checkpoints/UNIT9_SHERYL_REWARD_CONNECTION_2026-10-03.md`.

The source accepted state is the preceding gate run's actual original `02:8000` boundary, SHA-256 `d6d3ba0ef0ba5a2b71b73b5ae0a7b4e7effd7dcf4fb3f47dd97f15943ac844da`. It was reached by normal conversation/choice input, not a forced choice, PC or event cursor. This task restores that recorded boundary; it does not replay the entire approach for the victory/defeat continuations. The separate cancellation case repeats native input under the new ROM.

## Technical connection adopted in this PoC

Existing gate, choice, official text conversion, storage routine and battle-return skeleton are reused. Three new helpers use the existing `7F:FF10` scope and `FF11` phase, without allocating another transient field. These phases are technical fixture choices, not newly approved permanent event state.

| FF11 phase | Meaning |
| --- | --- |
| 04 | Conversation accepted; native initialization not yet qualified |
| 05 | Native initialization returned with victory bit clear and expected battle context |
| 06 | Scoped victorious cleanup entry observed |
| 07 | Scoped nonvictorious cleanup entry; defensive branch only |
| 08 | Reward qualification consumed before calling storage |

`21:C000` (98 bytes) runs after the existing `21:B600` wrapper's original `JSL02:8000` returns. It requires scope5A, phase04, historical parent-backup validity `FF41=5A`, active context `FF04..06=A5/01/09`, and actual `$15F2` bit0 clear before arming05. Original field battle entry `01:C120` clears the result word. A limited original-ROM slice `01:C11A..C129`,16 bytes, has SHA-256 `66945c0a1909d9180befd2313ca57463f0077148ab27c9a5de7994bcaee2750f`.

`21:C100` (109 bytes) is prepended to the existing `20:8640` trampoline reached by original cleanup `02:C001`. It checks scope5A, phase05, the same active context/backup validity, and actual result bit0. It marks06 for victory or07 for a nonvictorious cleanup, then returns before the unchanged context-clear/displaced-original-prologue trampoline. Phase06 establishes **cleanup entry**, not completion; the later real return to the field wrapper and award call establish the observed completed return. `20:8500` is an alternate startup path and is left unchanged.

`21:C200` (76 bytes) replaces the old postbattle eligibility check through `21:BD00`. It requires scope5A, phase06 and actual victory bit0, consumes08, then calls the already confirmed storage body at `21:BE56`. Only that body's old terminal stop is changed to `RTL` at `21:BE8E`; its search, insertion and B8/B9 logic are unchanged. Storage success returns A8=1 to the existing wrapper's postbattle text path; failure returns0. A second call with consumed08 cannot award again. Full inventory or completed B8 also rejects, after consuming the qualification.

Arm/cleanup helpers save and restore full A/X/Y and P. The award helper restores X/Y, DP, DB and caller status except the intentional return-value N/Z, keeps the hidden high A byte for its observed M=1 caller, and returns low A=0/1. Runtime controls verify X/Y/DP/DB, the JSL stack return and all P bits except N/Z.

The historical `FF20..FF41` parent-backup mechanism remains inherited in this test skeleton. This is **not** adoption of that allocation into the approved Unit7 production design.

## Measured runtime results

MesenCore SHA-256 `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57` and the previously verified SNES-input runner were reused. Sixteen recorded invocations exit0: prepare1, victory4, defeat2, isolated controls8, native cancellation1. Full traces, RAM, states, captures, jobs and runner logs are private; identities and summary are public.

Preparation restores original equipment fixture bytes at the accepted boundary, then executes180 frames without input. Original initialization creates enemy maximum HP40000. At frame50, helper return `21:B620` records phase05 and result0100, whose bit0 is clear. No PC, event/choice or result injection occurs.

For victory, combat current HP/stats and selector RNG are seeded once: hero999, enemy current50 with initialized maximum40000 retained. Thereafter native input/combat changes hero999→528 and enemy50→0; neither HP0 nor a victorious result is injected. Result becomes0001 through the native engine. At victory chunk2/frame315, actual `02:C001` records phase05 and bit0=1; `20:8644` records qualified06 before common context clearing. Chunk3/frame35 reaches award entry scope5A06, B8/B9=0D and result0001, then returns scope5A08, B8/B9=1D and low A=1.

Exactly one award call changes only the first free original common record (index7) to `E4,count01` at the helper boundary. Other inventory records and B9=D remain unchanged. Existing postbattle phases02/03 are traversed, NPC return `01:C0DA` occurs at chunk3/frame274, and field return at frame304 has scope00, overlay depth0, dialogue mode0 and B8/B9=1D. The final capture shows the original tavern field.

For defeat, setup seeds hero current1 and enemy current/maximum40000 once. Native combat reduces hero1→0. The observed loss **does not enter C001 cleanup**: chunk1/frame270 reaches original initialization `00:818A`, with B8/B9 still0D, phase05 and nonvictorious result0100. There is no qualification or award call. Original reset then clears B8/B9, inventory and `FF00..FF11` and returns to the original NEW GAME / LOAD title screen. That reset is original behavior, not reward progression; B9 preservation is not claimed across reset.

Native conversation cancellation on the new ROM closes the dialogue and returns to field without battle, inventory or B8/B9 mutation. A pre-existing victorious result bit remains unchanged and cannot authorize an award.

| Isolated condition at the authentic award-entry state | Result |
| --- | --- |
| Original62-record inventory full; physical records62/63 still free | No inventory/B8 change; qualification consumed08 |
| B8 already1 | No duplicate or progress change; consumed08 |
| Scope inactive | No award |
| Accepted04 plus stale victory bit | No award |
| Initialized05 plus stale victory bit | No award |
| Nonvictorious cleanup07 plus stale victory bit | No award |
| Already consumed08 | No award |
| Phase06 with actual victory bit clear | No award |

These controls restore the real captured `21:C200` entry with its native stack, and alter only the specified initial condition. They verify the helper boundaries; they are not actual game LOAD, escape or interrupted-battle workflows. Phase07 was exercised this way, not reached by the native defeat case.

## Capacity, permitted differences and reproduction

The builder independently reproduces identical ROM bytes twice. Output is2,097,152 bytes, SHA-256 `bc35a2a7a31c22d2a131069c5f8c498e126ff725972caff65cf6d2e451261c15`. Incremental allocation over the current gate specimen is **291 bytes**:98+109+76 helper bytes plus4 bytes each for the init wrapper and cleanup trampoline extensions. This is a fixture increment, not a replacement Unit8 production budget.

Allowed changes from gate predecessor: the three new helpers, init-wrapper extension, cleanup-trampoline extension, old eligibility entry, storage stop-to-return and four checksum bytes. The builder asserts no other byte differences. Within the original first1MiB, incremental changes are **only `007FDC..007FDF` checksum/complement**. No additional original code, song/driver/sample, enemy data or shared inventory implementation changes are introduced. Historical original-region hooks already present in the predecessor are retained; the overall PoC is not an unmodified original ROM.

Tools: `unit9_sheryl_reward_connection_fixture.py`, `unit9_sheryl_reward_connection_probe.lua`, `unit9_sheryl_reward_authorization_probe.lua`, `unit9_sheryl_reward_connection_replay.py`. The checkpoint gives the full command and private-source identities. Completed runs pass `--verify-only`, public Python tools compile, and repository Markdown validation passes. No GitHub Actions workflow is present at the baseline tree.

Private evidence archive: `RS1_UNIT9_SHERYL_REWARD_CONNECTION_EVIDENCE_2026-10-03.zip`,6,719,503 bytes, SHA-256 `9da9d85888df8c921c033e7f6516c11934934e560567380e8165004e255161b5`.172 payload files plus manifest, exact file-set/size/hash/ZIP CRC verified. No ROM, core/runner binary, runtime home or excluded development failure is included. Library identity is in evidence JSON.

Development ledger: an initial streaming observer lacked its tail; final observations write the buffered trace at termination. An initial incorrect `20:8500` hookup was corrected to actual `20:8640`, then rebuilt and both native outcomes rerun. The defeat checker was corrected to the observed original reset route. A screenshot attempt while restoring directly at the helper boundary timed out; a separate snapshot-only observer produced the eight successful controls. These excluded attempts are not PASS evidence. Recorded runner logs include uninitialized-memory debugger diagnostics; this bounded functional result is not proof of global memory-initialization safety.

## Remaining boundary

No full40000-HP depletion, normal balance/difficulty, all parties/maps, normal approach, actual load/escape/interruption, complete gameplay save regression, official045A full-bag failure text, seven-stone-conditioned revisit text, Diamond equipment/effect, Magic Island/Emerald, accepted Song30 transfer/selection, production RAM/hook conversion or final Unit9 regression is claimed. Song30 and Unit0–8 conclusions are unchanged. Unit10 still needs separate explicit approval.

Next bounded task: connect official full-bag045A and seven-stone-conditioned revisit dialogue using current confirmed WSC conditions; preserve original SFC fallback when conditions do not authorize an official branch. Do not rework this reward connection or begin another Unit. Recommended next model: **GPT-6.1 Sol / High**, for known event/dialogue mechanisms with careful progress, condition and window-lifetime validation.
