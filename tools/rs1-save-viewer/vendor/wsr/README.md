# Vendored Mednafen WSR runtime

This directory contains the browser runtime used by the RS1 Save Viewer WSR player.

## Origin

Browser wrapper/build artifacts:

- repository: `webrcade/webrcade-app-mednafen`
- pinned commit: `4a1b81f6267c8d56ee8fe69987c4075a9fa72d03`
- `mednafen.js` source Git blob: `5436f93681744b727df8ca24c60ca0569b823390`
- `mednafen.wasm` source Git blob: `1d94d5c585796c1ad39ec40331da1718e0d19255`

The webЯcade application layer is Apache-2.0 licensed; see `LICENSE.webrcade.txt`.

The Emscripten build is based on the webЯcade branch of `raz0red/wii-mednafen`, whose underlying Mednafen code is GPL-2.0; see `LICENSE.mednafen.txt`.

## Why full Mednafen is used

The earlier prototype used the Libretro Beetle WonderSwan browser core. That core padded WSR-sized input but omitted Mednafen's WSR-specific startup state, notably loading the selected WSR song number into the V30MZ AX register during reset. It therefore produced silent output for this WSR.

Full Mednafen includes explicit WSR detection and startup handling and has been verified here with non-zero PCM output from selector `$30`.
