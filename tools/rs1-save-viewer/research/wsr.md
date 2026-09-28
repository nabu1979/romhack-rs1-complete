# WSR browser playback

Status: implementation branch `feature/wsr-player`.

## Goal

Play the original WonderSwan Sound Rip (WSR) directly in the browser. No WAV/MP3/OGG pre-conversion is used.

Current source:

- file: `assets/audio/wsr/SWJ-SQRC07.wsr`
- supplied single-track M3U mapping: `SWJ-SQRC07.wsr::WSR,$30,Battle with Sherah,...`

## WSR selector model

The WSR footer stores a one-byte initial song number. Full Mednafen detects the `WSRF` footer and, on reset, loads the selected song number into the V30MZ AX register before execution.

The WSR format itself does not contain a song count or built-in title table.

## Titled playlist adopted for the viewer

A historical HCS64 forum post by Warpstar (2009-02-26) provides a "Fully titled and timed playlist for Romancing SaGa WSC" containing 40 selector entries.

Source:

- https://www.hcs64.com/mboard/forumlong.php?showpage=11&showthread=39
- metadata copy: `research/wsr-tracks.json`

The viewer now displays only those 40 catalogued selector values.

The HCS64 list is community-maintained metadata, not an official Square Enix track list. Therefore:

- selector values and timing come from the WSR archive playlist
- display titles are shortened to match the existing SFC/SPC naming style where an equivalent title exists
- the exact HCS64 wording is retained in `sourceTitle` inside `research/wsr-tracks.json`
- selectors absent from the playlist are hidden from the UI
- absence from the playlist is not, by itself, proof that every omitted selector is technically silent

This distinction matters because an attempted one-process automated scan of all `$00`–`$30` selectors did not complete within the browser harness. The scan failure is a harness limitation, not evidence about any individual selector.

The 40 adopted selectors are:

`$22 $18 $1F $14 $07 $10 $17 $01 $0B $09 $0E $02 $1D $03 $19 $1C $0C $11 $06 $0F $13 $1A $05 $1B $16 $15 $12 $04 $08 $00 $23 $1E $29 $25 $2A $20 $21 $26 $0D $30`

## Architecture

The existing SPC player remains unchanged. WSR playback runs in a same-origin hidden iframe so its Emscripten globals and audio runtime remain isolated from the SPC player.

```
index.html
  -> assets/audio/wsr/wsr-player.js
      -> hidden wsr-runtime.html
          -> wsr-runtime.js
              -> vendor/wsr/mednafen.js
              -> vendor/wsr/mednafen.wasm
              -> full Mednafen WonderSwan WSR handling
              -> PCM callback
              -> Web Audio API
```

The WSR file itself is retained unchanged in the repository. On playback, a copy is made in browser memory and the WSR footer's initial song selector byte is set to the selected value. The original file is never rewritten.

The selector offset is footer start `fileSize - 0x20`, byte `+0x05`.

## Why full Mednafen is required

The first prototype used the browser build of Libretro Beetle WonderSwan. That was an implementation mistake.

The inspected Beetle fork contains WSR-oriented ROM-size padding but does not include full Mednafen's WSR startup state. In particular it did not:

- detect `WSRF` and enter WSR mode
- retain a current WSR song number
- set V30MZ AX to that song number during reset

As a result, the prototype could advance the emulator and invoke audio callbacks while still producing silent PCM. The original CI only counted callbacks and therefore falsely passed.

Full Mednafen explicitly implements WSR detection and WSR reset semantics. It replaced the Beetle prototype.

## Track switching

The song selector is consumed during startup. Therefore:

- pause/resume of the same selector reuse the current Mednafen instance
- selector changes reuse the same hidden Mednafen/Web Audio runtime
- Mednafen `LoadGame()` closes the current WSR internally and loads a fresh in-memory copy with the newly selected footer byte
- the original WSR file remains unchanged

## Controls

- dropdown: the 40 HCS64-catalogued tracks
- previous track
- play / pause
- next track
- shuffle: toggles on/off; when enabled, advancing to the next track chooses a different catalogued track at random
- repeat: cycles one track → all tracks → off

WSR files do not emit a browser-visible natural track-end event because the emulated song can continue looping. The repeat controller therefore uses the HCS64 playlist duration recorded for each selector as the transition boundary. In repeat-off mode playback is stopped at that boundary; repeat-one reloads the same selector; repeat-all advances to the next catalogued selector.

## Browser constraints

WSR playback uses WebAssembly and Web Audio and is intended for HTTP(S) hosting. Direct `file://` use is not supported.

The runtime is created before playback and the play button remains disabled until ready. `unlockAudio()` is called synchronously inside the user's click before asynchronous work, preserving Chrome's transient user-gesture audio permission.

## Verification

The current CI requires actual non-zero PCM, not just callback activity.

Verified 2026-09-28 using full Mednafen and selector `$30`:

- callbacks: 384 after the initial playback interval
- PCM samples: 244,112
- non-zero PCM samples: 230,214
- maximum absolute sample: 12,951
- refresh rate: 75.5 Hz
- runtime error: none
- pause / resume / restart / stop: passed

An earlier isolated full-Mednafen probe also produced 510,683 non-zero samples with maximum amplitude 12,951.

The user subsequently confirmed normal audible playback on both XREA-hosted Chrome environments and identified that many unlisted selectors were silent in manual sampling. The current 40-track dropdown uses the historical WSR playlist as the catalog boundary rather than extrapolating from those partial listening checks.

The CI uses a PCM-only test mode to separate core output verification from Chrome autoplay policy. Normal playback does not use that mode.

## IIS

For local IIS testing the viewer includes `web.config`:

- `.wasm` -> `application/wasm`
- `.wsr` -> `application/octet-stream`

## Main integration

WSR playback was audibly confirmed by the user and integrated into `main`.
