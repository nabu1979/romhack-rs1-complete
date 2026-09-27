# SFC added-battle context RAM candidate / clear-hook evidence — 2026-09-15

Reviewed: 2026-09-27

## Source identity

Report:

- file: `SFC_context_memory_2026-09-15.md`
- size: `10,151 bytes`
- SHA-256: `e561de725a7ad2c5bea9f0aef57a2002e598dff9cb87a15c4afbd587e7871e23`

Checkpoint ZIP:

- file: `SFC_context_memory_checkpoint_2026-09-15.zip`
- size: `299,875 bytes`
- SHA-256: `8e7d45f5b8ead00f7d97a5f0f0035cd634c48dc0e8bb2f1963ed5c0055146376`
- entries: `32`
- expanded total: `470,649 bytes`
- ZIP CRC: pass
- `checkpoint_files.json`: 31/31 payload entries match size and SHA-256
- ZIP report equals separately supplied report byte-for-byte

SFC Rev.1 ROM SHA-256:

`c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b`

No production RAM reservation, added-event request setter, full lifecycle implementation or finished ROM was created.

## Main conclusion

Candidate high-WRAM range:

`7F:FF00..FF0F` — 16 bytes.

For the reviewed original save/load/reset/battle-cleanup behavior:

- normal save does **not** persist this 16-byte range,
- normal load does **not** restore or clear it,
- original reset initialization clears bank7F including this range,
- original battle cleanup does not clear it.

Therefore transient added-battle context placed here would **not naturally expire across normal game load or battle end**.

Explicit clear logic is required if this range is ultimately adopted.

This is a **RAM candidate**, not a proven globally free allocation.

## Save/load/reset evidence

Reviewed original routines:

| operation | original CPU range | reviewed behavior |
|---|---|---|
| normal save | `00:8652..8701` | creates/updates 0A00-byte SRAM slot, compresses/copies character data and low RAM; does not copy bank7F as a whole |
| normal load | `00:8797..8865` | validates slot/checksum and restores character/low-RAM data; does not restore/clear the candidate high-WRAM range |
| checksum | `00:8866..887A` | 16-bit sum through slot offset09FB; checksum at09FC..09FD;09FE..09FF = CDCD |
| reset clear | `00:818A..81CA` | clears selected low RAM and all `7F:0000..FFFF` |
| battle cleanup | `02:C001..C023` | updates original battle state including16CD and7F:8020; does not clear candidate16 bytes |

The save format should not be simplified as a direct dump of the entire character work area; some values are packed/compressed.

## Candidate-window observation

A bounded natural battle-start observation reused the known field-ready state.

Observed window:

`7F:F000..FFFF`

From field/contact through return to battle VM `1D:80E2` over 251 frames:

- candidate-window callback accesses: `0`,
- positive-control accesses in `7F:6000..601F`: `45`.

Candidate subrange:

`7F:FF00..FF0F`.

This supports only:

> no observed access in this specific field/contact/start window.

It does **not** prove global non-use across:

- all fields,
- spells/effects,
- graphics,
- interrupts,
- DMA,
- abnormal routes,
- all gameplay states.

Zero initial content or absence of literal ROM address bytes is not treated as proof of free RAM.

## Clear-hook PoC

A separate non-release probe adds clear hooks only at:

- load entry `00:8797`,
- battle cleanup entry `02:C001`.

Each hook:

- clears exactly `7F:FF00..FF0F`,
- preserves adjacent sentinel bytes in the local probe,
- replays the displaced original instructions,
- returns to original flow.

The clearing routine preserves/restores:

- P,
- full 16-bit A,
- X.

DP and DB are not modified by the helper.

The load hook clears before load validity/checksum completion so invalid loads cannot retain transient context.

Reset needs no extra hook in this PoC because the original bank7F clear already covers the candidate.

## Five routine comparisons

Original and patched local execution each cover five routines:

1. save,
2. successful load,
3. checksum-rejected load,
4. reset clear,
5. battle cleanup.

Observed candidate behavior:

| operation | original | clear-hook PoC |
|---|---|---|
| save | marker survives | marker survives |
| successful load | marker survives | 16 bytes zero |
| rejected load | marker survives | 16 bytes zero |
| reset clear | 16 bytes zero | same |
| battle cleanup | marker survives | 16 bytes zero |

Native return observations match original for:

- A,
- P,
- SP,
- DP,
- DB.

Return A values remain:

- successful load: `FFFF`,
- checksum-rejected load: `0001`.

For load/invalid-load/cleanup clear hooks, adjacent sentinel bytes `69` and `96` remain unchanged.

Reset clears surrounding bank7F as expected, so those adjacent sentinels become zero there.

## Save-image equality

The test uses isolated probe SRAM files, not normal user saves.

Original and patched save outputs:

- size: `8,192 bytes`,
- SHA-256: `4b7fdb672c3c803927e4ba62b6d1d270481640939d616098a8d767cc7f77a5f4`,
- byte-for-byte identical.

The slot0 checksum and terminal `CD CD` markers were also verified.

Thus the clear hooks tested here do not alter the produced normal-save image.

## Validation result

`validation.json`:

- status: `PASS scoped checks`,
- native routines each: `5`,
- clear paths:
  - reset initializer,
  - successful load hook,
  - checksum-rejected load hook,
  - battle cleanup hook,
- native return registers equal: true,
- save images equal: true,
- watched window: `7F:F000-FFFF`,
- watched accesses: `0`,
- positive-control accesses: `45`,
- candidate: `7F:FF00-FF0F`,
- globally unused proven: false,
- battle-origin setting connected: false.

Probe limitation:

- routine entry states are artificial,
- IRQ/NMI are disabled for the local native probes,
- no full reset/title/menu-load/victory traversal was performed,
- only one battle-start observation window was monitored,
- initial timeout attempt is excluded from success evidence.

## Failed-attempt history

The first original reset-clear run exceeded the time budget because the observer queried state at every CPU instruction.

That partial attempt is retained in:

`original_timeout.tsv`

It is not counted as success evidence.

The corrected local test reduces observation overhead and disables IRQ/NMI for the bounded native-routine checks.

## Lifecycle design implication

This checkpoint strengthens the previous pending-request / active-context design direction.

If this candidate range is eventually approved, the intended transient state may include:

- next added-battle request,
- active added-battle definition/context,
- dedicated PRNG state,
- correction/rank input or equivalent selector state.

Exact offsets inside the 16 bytes are **not fixed yet**.

Current evidence-derived lifecycle conditions:

- an added event creates a one-shot request,
- request/start match must be checked before enemy definition resolution,
- active context survives battle startup return,
- cleanup clears active context,
- next battle start clears stale context defensively,
- normal load explicitly clears transient context,
- original reset clear is sufficient for reset,
- normal save does not persist transient context.

This still does **not** complete the lifecycle because the event-origin request setter and request-to-active promotion path are not connected.

## Unit 2C status

This materially advances Unit2C.

Confirmed now:

- a concrete 16-byte high-WRAM candidate,
- its reviewed save/load/reset/cleanup behavior,
- local load/cleanup clear hooks,
- save-image preservation in the probe,
- need for explicit clearing rather than relying on normal load/battle cleanup.

Still unresolved:

- global free-RAM proof for `7F:FF00..FF0F`,
- final RAM reservation/offset layout,
- added-event request setter,
- request-to-active promotion at battle start,
- full start/end/abort lifecycle,
- dedicated WSC selector/PRNG integration,
- interrupt/reentry/full-game equivalence,
- target/effect integration.

Therefore the range remains a **candidate**, not an approved reserved RAM block.

## Historical next-step text

The source proposes connecting the added-event request setter next.

That is historical workflow text, not a current user request, and is not automatically executed by this review.


## Later 2026-09-15 battle-origin handoff update

A later reviewed checkpoint connects the previously missing event-origin setter and request-to-active promotion path in a bounded PoC.

Confirmed there:

- exact synthetic event ID0800 ownership initializes the transient context,
- a pending request is armed only when event slot/bank/cursor/end/command checks match,
- original field-native processing still executes,
- the request survives unrelated internal native dispatch,
- matching battle startup consumes the request once and promotes it to active context,
- active context remains after original startup returns at VM80E2,
- tested mismatch/reuse cases fail closed,
- cleanup/load/alternate-start paths clear the 16-byte candidate,
- 22 guard/cleanup cases pass, including20 original-delegate register checks.

This closes the **local request-setting -> battle-start promotion** segment for the PoC.

It does not upgrade `7F:FF00..FF0F` to a proven globally free production allocation, nor does it integrate the dedicated Sheraha AI.

See:

`research/confirmed/SFC_BATTLE_ORIGIN_HANDOFF_2026-09-15.md`
