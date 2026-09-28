# Unit 6: original resolver forwarding ABI, bounded runtime comparison

2026-09-29 JST. This is one confirmed **PoC boundary result**, not completion of Unit 6 or a final overlay specification. Predecessor: `research/confirmed/SFC_UNIT6_NEXT_ROOT_RUNTIME_2026-09-28.md`. Machine-readable evidence: `research/evidence/UNIT6_RESOLVER_ABI_RUNTIME_2026-09-29.json`; replay: `tools/unit6_resolver_abi_replay.py` and `tools/unit6_resolver_abi_probe.lua`.

## Identity and tested boundary

- Unmodified SFC Rev.1 ROM SHA-256 `c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b` versus the existing 9/23 2 MiB connection PoC SHA-256 `b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749`.
- Starting savestate `f79889cef6f4f9ee99aa9b20040ff501831534801e51ee6b3eb4a19964215e74`; MesenCore `15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57`. The replay checks these input hashes and runner/observer identity.
- Source NPC callback `01:C0D6` is explicitly changed once from `00FF` to `0204` in CPU X on **both** ROMs to reach original event handling. On first resolver entry `00:A01A`, each case injects X and matching existing direct-page index `(X*2) mod 65536`, optionally other registers, on both ROMs. Scope `7F:FF10..FF11` remains `0000`; backup byte `7F:FF41` remains zero.
- The original five bytes at `00:A01A..A01E` are `DA AF 1E A6 1C` (`PHX; LDA.l 1C:A61E`). The PoC replaces this with `JML 21:B200; NOP`; its original-path tail restores P/A, executes the displaced `PHX; LDA.l`, and jumps to `00:A01F`. The stop at `00:A01F` occurs **before** the rest of original pointer resolution. The observed case input is therefore a controlled ABI fixture, not a naturally reached high event ID.

## Result

All 20 runner processes (10 case pairs) exited zero. Every fixture reached `00:A01F`; PC, A, X, Y, P, DP, DB, SP, scope, backup and the active stack from `SP+1` through `$1FFF` matched its original-ROM control. For example, the `0204` pair entered with A=`FF00`, X=`0204`, P=`20`, DP=`1200`, DB=`00`, SP=`1F09`; both reached `00:A01F` with A=`FF6A`, X=`0204`, P=`20`, SP=`1F07`. All 131,072 WRAM bytes matched for that case.

| Case | Injected resolver X | Additional artificial register input | WRAM result at `00:A01F` |
| --- | --- | --- | --- |
| `natural_0204` | `0204` | none beyond source NPC fixture | full match |
| `low_0000` | `0000` | none | full match |
| `last_03ff` | `03FF` | none | full match |
| `threshold_0400` | `0400` | none | full match |
| `above_07ff` | `07FF` | none | full match |
| `higher_0800` | `0800` | none | full match |
| `wrap_ffff` | `FFFF` | none | full match |
| `a16_0400` | `0400` | A=`B731`, P=`00` | only `7E:1F07`: PoC `31`, original `00` |
| `flags_0400` | `0400` | A=`D722`, Y=`0004`, P=`A1` | only `7E:1F07`: PoC `22`, original `00` |
| `dp_db_0400` | `0400` | A=`C735`, Y=`0006`, DP=`1300`, DB=`7E` | only `7E:1F07`: PoC `35`, original `00` |

`7E:1F07` is **the current SP position after return**, the next location a push would overwrite; the live stack starts at `7E:1F08`. The three residue values are the injected A low byte. Thus the forwarding boundary preserves the tested CPU and live-stack ABI, but the stronger claim of full-WRAM identity is false for those artificial inputs. The comparison records each differing byte rather than silently ignoring it. A later routine reading an unused stack slot by an unusual stack-relative access has not been excluded.

The MesenCore runner logs contain `Uninitialized memory read` diagnostics in some cases (counts recorded per side in the JSON; up to 2,418), even when the checkpoint and CPU/WRAM comparisons pass. Their origin is unresolved and they are not proof of safe downstream dereference. No Lua exception or runner failure was reported in the final 20 executions.

## Scope and remaining work

This proves only the original-path **entry continuation** for these fixture states; it does not prove high IDs have valid pointers, a numerical range routing policy, an added-scope path, later original resolver processing, JSL/RTL or JML/RTS end-to-end return behavior, interrupt/reentry safety, or nested overlay→original child→overlay parent. The previous next-root and full-conversation comparisons cover different boundaries and are not replaced by this five-byte test.

No ROM, existing driver, song, event implementation, or RAM allocation was changed. The 9/23 PoC remains an experimental input. Unit 6 remains **in progress**. No final `7F:FFxx` reservation is inferred; Unit 7 RAM/flags/save confirmation still precedes final placement. Next: bounded scope-active native child and ordinary load success/failure/abort context-lifetime checks, then the necessary return/reentry cases. Do not extrapolate this result into production integration or Unit 10 approval.
