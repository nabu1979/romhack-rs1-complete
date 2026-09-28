# WSR browser playback

Status: implementation branch `feature/wsr-player`.

## Goal

Play the original WonderSwan Sound Rip (WSR) directly in the browser. No WAV/MP3/OGG pre-conversion is used.

Initial target:

- file: `assets/audio/wsr/SWJ-SQRC07.wsr`
- title: Battle with Sherah
- selector: `$30` (`0x30`)
- M3U source mapping supplied with the WSR: `SWJ-SQRC07.wsr::WSR,$30,...`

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

The WSR file itself is retained unchanged in the repository. On playback, a copy is made in browser memory and the WSR footer's initial song selector byte is set to `0x30`. The original file bytes are not modified or written back.

The selector offset follows the WSR footer used by the inspected Oswan/Modizer implementation: footer starts at `fileSize - 0x20`, song selector at footer `+0x05`.

## Controls

- play / pause
- stop
- restart from the initial emulation state

The first emulated state is saved after startup and is reused for stop/restart. This avoids recreating the whole Emscripten runtime for normal transport operations.

## Browser constraints

The WSR path uses WebAssembly and is intended for HTTP(S) hosting. The SRM reader remains independent and read-only. The WSR UI reports that direct `file://` use is not supported for the WSR runtime.

## Verification

`research/wsr-selftest.html` is a browser self-test. It loads the same runtime and WSR, selects `0x30`, runs the emulation loop, and reports PASS only when the runtime advances and WonderSwan audio callbacks are observed.

Do not treat the feature as merged/confirmed on `main` until this browser test and manual listening are complete.
