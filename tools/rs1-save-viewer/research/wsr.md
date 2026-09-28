# WSR browser playback

Status: implementation branch `feature/wsr-player`.

## Goal

Play the original WonderSwan Sound Rip (WSR) directly in the browser. No WAV/MP3/OGG pre-conversion is used.

Current source:

- file: `assets/audio/wsr/SWJ-SQRC07.wsr`
- known mapping: selector `$30` (`0x30`) = Battle with Sherah
- supplied M3U mapping: `SWJ-SQRC07.wsr::WSR,$30,...`

## WSR selector model

The WSR footer stores a one-byte initial song number, and the player starts the V30MZ with the requested song number in AX. The WSR format does not contain a song count or a built-in track-title table.

For that reason the viewer exposes the complete one-byte selector range:

- `$00` through `$FF` (256 selector values)
- `$30` is labeled `Battle with Sherah` because that mapping is confirmed by the supplied M3U
- unknown selectors are shown by number only
- unused selectors, duplicate aliases, or silent selectors may exist; the viewer does not guess which are musically valid

If a complete M3U/catalog is obtained later, selector labels can be added without changing the playback architecture.

## Architecture

The existing SPC player remains unchanged. WSR playback runs in a small same-origin iframe so that the Emscripten globals (`Module`, `FS`, emulator callbacks) cannot collide with the SPC player.

```
index.html
  -> assets/audio/wsr/wsr-player.js
      -> hidden wsr-runtime.html
          -> wsr-runtime.js
              -> vendor/wsr/mednafen_wswan_libretro.js
              -> vendor/wsr/mednafen_wswan_libretro.wasm
              -> Web Audio API
```

The WSR file itself is retained unchanged in the repository. On playback, a copy is made in browser memory and the WSR footer's initial song selector byte is set to the selected value. The original file bytes are not modified or written back.

The selector offset follows the WSR footer: footer starts at `fileSize - 0x20`, selector byte at footer `+0x05`.

## Track switching

A running WonderSwan core cannot simply reuse the previous initial state for a different selector because the song number is consumed during startup. Therefore:

- restart/stop/pause of the same selector reuse the initial emulation state
- changing to a different selector destroys the hidden runtime iframe
- the new runtime loads a fresh in-memory WSR copy with the newly selected footer byte
- the original WSR file remains unchanged

This isolates each selector's startup state and avoids cross-track contamination.

## Controls

- selector dropdown: `$00` through `$FF`
- play / pause
- stop
- restart from the selected track's initial emulation state

## Browser constraints

The WSR path uses WebAssembly and is intended for HTTP(S) hosting. The SRM reader remains independent and read-only. Direct `file://` use is not supported for WSR playback.

## Verification

`research/wsr-selftest.html` verifies WSR execution in a real headless browser.

The test starts fresh runtimes for selector `$00` and selector `$30`, confirming that both selector values can be injected independently and that the WonderSwan core advances and emits audio callbacks.

The transport test for `$30` also checks play / pause / resume / restart / stop.

A passing automated test proves browser execution and audio generation. It does **not** prove that every one of the 256 selector values maps to a distinct valid musical track. The WSR format itself does not provide that metadata. Human listening or an authoritative M3U/catalog is still needed to identify and name the valid repertoire.

Do not treat the feature as merged/confirmed on `main` until manual listening is complete.


## Real-browser audio permission

The first browser implementation passed CI with Chrome's autoplay restriction disabled. That did not prove that a normal interactive browser would allow Web Audio playback.

The current implementation therefore:

- creates the WSR runtime before playback and disables the play/restart buttons until the runtime is ready
- calls `unlockAudio()` synchronously from the user's actual play/restart click, before any `await`, fetch, or other promise boundary
- gives the hidden same-origin iframe `allow="autoplay"`
- reports an explicit error if the audio context is still not running after the user gesture

This must still be confirmed by manual listening in a normal browser.

## IIS

For local IIS testing the viewer includes `web.config` with explicit MIME mappings:

- `.wasm` -> `application/wasm`
- `.wsr` -> `application/octet-stream`

This avoids IIS rejecting the two WSR playback resources as unknown static file types.
