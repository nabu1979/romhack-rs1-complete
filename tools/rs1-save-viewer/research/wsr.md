# WSR browser playback

Status: implementation branch `feature/wsr-player`.

## Goal

Play the original WonderSwan Sound Rip (WSR) directly in the browser. No WAV/MP3/OGG pre-conversion is used.

Current source:

- file: `assets/audio/wsr/SWJ-SQRC07.wsr`
- known mapping: selector `$30` (`0x30`) = Battle with Sherah
- supplied M3U mapping: `SWJ-SQRC07.wsr::WSR,$30,...`

## WSR selector model

The WSR footer stores a one-byte initial song number. Full Mednafen detects the `WSRF` footer and, on reset, loads the selected song number into the V30MZ AX register before execution.

The WSR format does not contain a song count or built-in track-title table. The viewer therefore exposes the complete one-byte selector range:

- `$00` through `$FF`
- `$30` is labeled `Battle with Sherah` because that mapping is confirmed by the supplied M3U
- unknown selectors are shown by number only
- unused selectors, aliases, or silent selectors may exist; the viewer does not guess which are valid tracks

If a complete M3U/catalog is obtained later, selector labels can be added without changing playback architecture.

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

- pause/resume/restart/stop of the same selector reuse an initial Mednafen state
- changing selector destroys the hidden runtime and starts a clean Mednafen instance
- the new runtime loads a fresh in-memory WSR copy with the newly selected footer byte
- the original WSR file remains unchanged

## Controls

- selector dropdown: `$00` through `$FF`
- play / pause
- stop
- restart from the selected track's initial state

## Browser constraints

WSR playback uses WebAssembly and Web Audio and is intended for HTTP(S) hosting. Direct `file://` use is not supported.

The runtime is created before playback and play/restart remain disabled until ready. `unlockAudio()` is called synchronously inside the user's click before asynchronous work, preserving Chrome's transient user-gesture audio permission.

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

These checks prove that selector `$30` generates non-silent PCM in the browser runtime. They still do not substitute for human listening to confirm perceptual/musical correctness.

The CI uses a PCM-only test mode to separate core output verification from Chrome autoplay policy. Normal playback does not use that mode.

## IIS

For local IIS testing the viewer includes `web.config`:

- `.wasm` -> `application/wasm`
- `.wsr` -> `application/octet-stream`

## Merge condition

Do not treat the feature as confirmed on `main` until the user has heard the WSR successfully in a normal browser and confirmed that `$30` is the intended Battle with Sherah.
