# SFC battle native-call bridge / action reconnect PoC — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- file: `SFC_battle_hook_design_2026-09-15.md`
- size: `13,781 bytes`
- SHA-256: `f54d7303de270f5b40b61b7901add8fa3b7f3bdaf0807e99f0363c77a960e305`

Checkpoint ZIP:

- file: `SFC_battle_hook_checkpoint_2026-09-15.zip`
- size: `692,160 bytes`
- SHA-256: `ce59ae4e0388fac350cc4bf2ff682c5e408702cc70687cfc5c9fb2aa2c1241f2`
- entries: `41`
- expanded total: `2,040,425 bytes`
- ZIP CRC: pass
- `checkpoint_files.json`: 40/40 listed payload hashes match
- ZIP report equals the separately supplied report byte-for-byte

SFC Rev.1 ROM SHA-256:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

No production hook, dedicated WSC AI implementation, formal context RAM allocation or finished ROM was created.

## Main conclusion

The original SFC battle VM already contains a machine-code call opcode that can be used as a bounded bridge to added ROM code and then explicitly reconnect to the original action path.

This means a full replacement of the common battle VM interpreter is **not required merely to obtain a Sheraha-specific action-selection callout**.

What is proven here is a local connection mechanism.

What is not proven here is the complete added-battle lifecycle or production hook.

## Existing VM machine-code call

Battle VM opcode03 has the four-byte form:

`03 <address low> <address high> <bank>`

Opcode-table entry03 points to native handler:

`00:DFD4`

The reviewed handler:

1. stores the three-byte destination in RAM `16B3..16B5`,
2. advances the VM cursor,
3. builds a `JSL <address>; RTS` trampoline at RAM `16B2..`,
4. saves P, DB, DP, A, X and Y,
5. invokes the trampoline,
6. expects the destination to return with RTL,
7. restores the saved CPU state and resumes VM execution.

Observed call-entry conditions for this path:

- A: 8-bit,
- X/Y: 16-bit,
- DP: `1200`,
- DB: `00`.

This is not a generic ABI proof for arbitrary register-width/DP states.

## VM call/return bank limitation

The normal VM subroutine call/return path stores only a two-byte return address in the VM stack.

It does not preserve the VM instruction bank `DP+71`.

Therefore moving the VM cursor into an added bank and expecting a normal VM return to restore the original bank is not treated as valid.

The PoC instead uses native code to restore the original VM cursor and bank explicitly.

## Eight-byte action-entry patch used by the PoC

Original bytes at VM `1D:8451..8458`:

`20 96 0C B1 E3 60 F4 1F`

PoC bytes:

`03 00 80 20 02 59 84 1F`

The first four bytes call native `20:8000`.

The PoC ROM is 2 MiB only for this experiment. That is not a final ROM-size decision.

The only original-ROM semantic hook location changed for the action bridge is this eight-byte region; header/checksum changes are build mechanics.

Common AI, common PRNG and original F5 definitions remain untouched in the PoC.

## Artificial context input

The PoC uses:

`7F:FF00`

as an artificial one-byte test input.

Values:

- 1 -> fixed Whirlpool result,
- 2 -> fixed Drain result,
- all other values -> original path.

The test also requires enemy ID `130C=F5`.

Important:

> `7F:FF00` is **not** an allocated production context address and is not established as free RAM.

The value does not prove added-event provenance.

## Fallback path

For a non-target case, native `20:8000` points the VM into added bank code at `20:8100`.

That added-bank VM code executes the overwritten original eight-byte instruction unchanged.

Native `20:8080` then explicitly restores:

- VM bank `1D`,
- VM cursor `8459`.

The data-reference bank RAM `1648` remains `1D` while the copied VM instruction is executed from the added instruction bank.

Thus VM instruction bank and data bank are explicitly separate in this PoC.

## Selected action reconnect

For the two target PoC values:

### Fixed spell

The native dispatcher writes:

- `1373=81`,
- `1374=07`,

and resumes original VM at:

`1D:853A`.

Original code generates target/action metadata and reaches:

`1D:864C`.

Observed:

- action `81:07`,
- metadata `B4`,
- original RNG state `37:05` unchanged by the fixed-action PoC.

### Fixed Drain

The native dispatcher writes:

- `1373=64`,
- `1376=07`,

and resumes original VM at:

`1D:8633`.

Original code generates basic-equipment action metadata and reaches:

`1D:864C`.

Observed:

- action `64:00`,
- metadata `10`,
- original RNG state `37:05` unchanged by the fixed-action PoC.

This confirms the bridge and reconnect locations, not the real WSC selector body.

## Original-path preservation test

Six fallback cases compare unmodified ROM vs PoC ROM.

Target-exclusion combinations:

- F5 + context00,
- enemy7D + context01,
- F5 + contextFF,

each at tested correction/rank values:

- 0,
- 15.

Confirmed for all six fallback cases:

- selected action matches original,
- target metadata matches original,
- resulting RNG state matches original,
- RAM `1300..13FF` matches at VM8459,
- RNG bytes match,
- reviewed VM stack bytes match,
- CPU SP matches,
- VM stack pointer matches,
- data bank matches.

Observed return state:

- CPU SP `1F0B`,
- VM stack pointer `165C`,
- data bank `1D`.

## Eighteen-byte fallback residue

Full WRAM is **not identical** at VM8459.

Each fallback case retains 18 changed bytes:

- `121C` — VM-dispatch temporary,
- `16B3`, `16B5` — native-call trampoline arguments,
- `1EFE..1EFF`, `1F01..1F0B` — used CPU-stack contents below the restored SP,
- `7F:5800..5801` — interpreter-recorded prior VM cursor.

The reviewed continuation produced the same action result, but these bytes are **not declared harmless globally**.

Unproven:

- all-state equivalence,
- interrupt equivalence,
- reentrancy,
- timing equivalence,
- all alternate readers of these temporary/residual locations.

## Validation result

`validation.json`:

- original cases: 6,
- patched cases: 8,
- fallback matches: 6,
- selected reconnect returns: 2,
- fallback WRAM differences per case: 18,
- startup returns before action AI: true,
- production context allocated: false,
- lifecycle verified: false,
- dedicated AI implemented: false,
- status: `PASS within stated scope`.

The patched run reaches added native code by ROM execution and returns through the tested VM cursor paths.

The test does not force reconnect through an emulator callback.

## Battle-start observation

From the reviewed natural-start checkpoint:

- VM `1D:80DE` calls native `02:8000`,
- `02:8000 -> 02:BD3E`,
- enemy generation includes `02:BED8 -> 02:B82A`,
- display/start processing reaches `02:C066`,
- the call returns and VM continues at `1D:80E2`.

Observed in this saved-state run:

- frame202: `02:BD3E`,
- frame217: `02:C066`,
- frame251: return to VM before action AI.

This establishes that a context flag set only immediately before JSL02:8000 and cleared on its RTL would expire too early: action selection happens after that return.

An alternate start route exists:

`1D:80D7 -> 02:8050 -> 02:BD63`

It was statically identified but not dynamically completed in this unit.

## Cleanup candidates

VM `1D:9552` and `1D:95BA` each contain:

`03 04 80 02`

which calls:

`02:8004 -> 02:C001`.

That cleanup includes clearing RAM `16CD` and `7F:8020`.

These are candidate lifecycle boundaries.

This unit does **not** prove every victory/loss/escape/abort route reaches them.

RAM16CD is not accepted as an added-battle flag merely because it changes during normal battle startup.

## Proposed request / active-context lifecycle

The source proposes separating two temporary concepts:

1. a pending added-battle request,
2. the active added-battle context after the request is accepted by a matching battle start.

Proposed lifecycle:

- added event creates a bounded request tied to an expected start,
- before battle initialization, stale active context is cleared,
- only a matching request/start promotes to active context,
- pending request is one-shot and cleared,
- active context survives the startup native routine return,
- action selection gates on active added-battle context plus target enemy,
- cleanup clears active context and leftover request,
- the next battle start also clears stale active context defensively,
- reset and normal-save load clear temporary request/active state,
- normal save does not persist this transient context.

These are design conditions/proposals, not implemented lifecycle transitions.

## Emulator savestate distinction

A normal game save and an emulator savestate are separate concerns.

A production design should not put transient added-battle context into normal game save data.

However, an emulator savestate taken during an added battle must restore a mutually consistent ROM, active battle context and dedicated PRNG state.

This is a design requirement, not a tested implementation here.

## Design implication

This checkpoint narrows the production design:

- keep original F5 data,
- identify the added battle explicitly,
- use a bounded native-call bridge rather than modifying common AI globally,
- apply dedicated selection only to the intended F5 actor,
- reconnect through original metadata-generation code,
- keep added-battle provenance alive across battle startup until true battle end/abort/reset,
- fail closed to original behavior outside the valid added context.

The bridge mechanism is now experimentally supported.

The production context RAM, lifecycle, dedicated AI, target/effect equivalence and actual hook implementation are not complete.

## Unit 2C status

This materially advances Unit2C but does not complete it.

Confirmed now:

- a concrete original VM opcode can call added native code,
- the overwritten original action-entry instruction can be lifted into added VM space,
- non-target cases can return to original action selection,
- target spell/Drain cases can reconnect to original metadata preparation,
- major reviewed action state matches original in six fallback cases,
- full WRAM is not identical and the residual 18 bytes remain an explicit compatibility concern,
- battle-start lifetime extends beyond the startup native call.

Still unresolved:

- production RAM allocation for request/active context and dedicated PRNG,
- complete initialization/clear lifecycle,
- exact production hook code and preservation policy,
- dedicated WSC selector body,
- target/effect equivalence,
- interrupt/reentry implications,
- final F5/data-placement adoption.

No user value judgment was required by this checkpoint.


## Later 2026-09-15 context-memory update

A later reviewed checkpoint narrows the RAM/lifecycle question.

Confirmed there:

- candidate transient range `7F:FF00..FF0F` is outside the reviewed normal-save payload,
- normal load leaves it unchanged,
- original reset clear removes it,
- original battle cleanup leaves it unchanged,
- local hooks at `00:8797` and `02:C001` can clear exactly those 16 bytes while preserving the reviewed native return behavior,
- original and clear-hook probe SRAM images are byte-identical.

The candidate range still does **not** have a global free-RAM proof.

The added-event request setter and request-to-active battle-context promotion are also still unconnected.

See:

`research/confirmed/SFC_CONTEXT_MEMORY_LIFECYCLE_2026-09-15.md`
