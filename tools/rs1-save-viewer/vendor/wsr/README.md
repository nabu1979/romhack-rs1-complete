# Vendored WonderSwan / WSR runtime

This directory contains the browser runtime used only by the RS1 Save Viewer WSR player.

## Origin

- webЯcade application: `webrcade/webrcade-app-retro-mednafen-wswan`
- pinned source commit: `6e61b7fe87b9a2553dd5555a11bf7ee7cc37e7fd`
- files copied unchanged:
  - `mednafen_wswan_libretro.js`
  - `mednafen_wswan_libretro.wasm`
- source JS Git blob: `96570cbff7a216ea3338df1fdb39ca3d110eb4f5`
- source WASM Git blob: `8d21543bddaeae0b44e05d7a2743f34dd0afb9ba`

The webЯcade wrapper is Apache-2.0 licensed; its repository notes that the underlying Libretro Beetle WonderSwan code retains its own license. `LICENSE.webrcade.txt` and `COPYING.beetle-wswan.txt` are retained here.

The viewer-specific integration code is outside this directory under `assets/audio/wsr/`.
