(() => {
  'use strict';

  const CORE_JS = '../../../vendor/wsr/mednafen_wswan_libretro.js';
  const CORE_WASM = '../../../vendor/wsr/mednafen_wswan_libretro.wasm';
  const GAME_PATH = '/home/web_user/retroarch/game.bin';
  const STATE_PATH = '/home/web_user/retroarch/userdata/states/game.state';
  const canvas = document.getElementById('wsrCanvas');

  let coreReady = false;
  let coreStarted = false;
  let emulationActive = false;
  let paused = false;
  let startStateReady = false;
  let loopTimer = 0;
  let audioCallbackCount = 0;
  let audioFrameCount = 0;
  let mainLoopCount = 0;
  let lastError = null;

  let audioContext = null;
  let audioNode = null;
  const audioQueue = [];
  let currentAudio = null;
  let currentAudioIndex = 0;

  function notify(type, extra = {}) {
    parent.postMessage({ source: 'rs1-wsr-runtime', type, ...extra }, '*');
  }

  function fail(error) {
    const text = error && error.message ? error.message : String(error);
    lastError = text;
    console.error('[WSR runtime]', error);
    notify('error', { message: text });
  }

  function safeMkdir(path) {
    try { window.FS.mkdir(path); } catch (_) {}
  }

  function clearAudio() {
    audioQueue.length = 0;
    currentAudio = null;
    currentAudioIndex = 0;
  }

  function enqueueAudio(offset, frames) {
    if (!window.Module || !window.Module.HEAP16 || frames <= 0) return;
    audioCallbackCount++;
    audioFrameCount += frames;
    const sampleCount = frames << 1;
    const source = new Int16Array(window.Module.HEAP16.buffer, offset, sampleCount);
    const copy = new Int16Array(sampleCount);
    copy.set(source);
    audioQueue.push(copy);
    if (audioQueue.length > 32) audioQueue.splice(0, audioQueue.length - 24);
  }

  function consumeAudio(event) {
    const left = event.outputBuffer.getChannelData(0);
    const right = event.outputBuffer.getChannelData(1);
    left.fill(0); right.fill(0);
    for (let frame = 0; frame < left.length; frame++) {
      while (!currentAudio || currentAudioIndex >= currentAudio.length) {
        currentAudio = audioQueue.shift() || null;
        currentAudioIndex = 0;
        if (!currentAudio) break;
      }
      if (!currentAudio) break;
      left[frame] = currentAudio[currentAudioIndex++] / 32768;
      right[frame] = currentAudio[currentAudioIndex++] / 32768;
    }
  }

  function ensureAudio() {
    if (!audioContext) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) throw new Error('Web Audio APIに対応していません。');
      audioContext = new AudioCtx({ sampleRate: 44100 });
      audioNode = audioContext.createScriptProcessor(2048, 0, 2);
      audioNode.onaudioprocess = consumeAudio;
      audioNode.connect(audioContext.destination);
    }
    return audioContext.resume();
  }

  function patchTrack(buffer, track) {
    const bytes = new Uint8Array(buffer);
    if (bytes.length <= 0x20) throw new Error('WSRファイルが短すぎます。');
    const header = bytes.length - 0x20;
    if (bytes[header] !== 0x57 || bytes[header + 1] !== 0x53 || bytes[header + 2] !== 0x52 || bytes[header + 3] !== 0x46) {
      throw new Error('WSRヘッダー（WSRF）を確認できません。');
    }
    const patched = new Uint8Array(bytes);
    patched[header + 5] = track & 0xff;
    return patched;
  }

  function emulationStep() {
    if (!emulationActive || paused) return;
    try {
      window.Module._emscripten_mainloop();
      mainLoopCount++;
      if (!startStateReady) {
        try {
          window.Module._cmd_save_state();
          if (window.FS.analyzePath(STATE_PATH).exists) startStateReady = true;
        } catch (_) {}
      }
    } catch (error) {
      fail(error);
      emulationActive = false;
      clearInterval(loopTimer);
      loopTimer = 0;
    }
  }

  function ensureLoop() {
    if (loopTimer) return;
    loopTimer = setInterval(emulationStep, 1000 / 60);
  }

  async function play(buffer, track) {
    if (!coreReady) throw new Error('WSR再生エンジンはまだ準備中です。');
    await ensureAudio();
    clearAudio();

    if (!coreStarted) {
      const bytes = patchTrack(buffer, track);
      window.FS.writeFile(GAME_PATH, bytes);
      try {
        window.Module.callMain(['-v', GAME_PATH]);
      } catch (error) {
        if (error !== 'unwind' && !(error && error.name === 'ExitStatus')) throw error;
      }
      window.Module._rwebaudio_enable();
      window.Module._cmd_audio_reinit();
      coreStarted = true;
      emulationActive = true;
      paused = false;
      startStateReady = false;
      ensureLoop();
      notify('started');
      return;
    }

    if (startStateReady) {
      window.Module._cmd_load_state();
      clearAudio();
    }
    window.Module._cmd_unpause();
    paused = false;
    emulationActive = true;
    ensureLoop();
    notify('started');
  }

  function pause() {
    if (!coreStarted || paused) return;
    window.Module._cmd_pause();
    paused = true;
    clearAudio();
    notify('paused');
  }

  async function resume() {
    if (!coreStarted) throw new Error('まだWSRを読み込んでいません。');
    await ensureAudio();
    window.Module._cmd_unpause();
    paused = false;
    notify('resumed');
  }

  async function stop() {
    if (!coreStarted) { notify('stopped'); return; }
    window.Module._cmd_pause();
    paused = true;
    if (startStateReady) {
      try { window.Module._cmd_load_state(); } catch (_) {}
    }
    clearAudio();
    notify('stopped');
  }

  async function restart() {
    if (!coreStarted) throw new Error('まだWSRを読み込んでいません。');
    await ensureAudio();
    if (startStateReady) window.Module._cmd_load_state();
    clearAudio();
    window.Module._cmd_unpause();
    paused = false;
    notify('resumed');
  }

  window.emulator = {
    audioCallback: enqueueAudio,
    getHashFileExtension: () => 'wsr',
    getRaHash: () => null,
    getRomPointer: () => 0,
    getRomPointerLength: () => 0,
    isJapanese: () => true,
    isRotated: () => false,
    onCheatAdded: () => {},
    onCheatsLoadEnd: () => {},
    onCheatsLoadStart: () => {},
    raHttpRequest: () => {}
  };

  window.Module = {
    canvas,
    noInitialRun: true,
    locateFile(path) {
      return path.endsWith('.wasm') ? new URL(CORE_WASM, location.href).href : path;
    },
    print(text) { console.log('[WSR core]', text); },
    printErr(text) { console.warn('[WSR core]', text); },
    onAbort(message) { fail(new Error('WSR core abort: ' + message)); },
    onExit(code) { if (code) fail(new Error('WSR core exit: ' + code)); },
    preInit() {
      [
        '/home', '/home/web_user', '/home/web_user/retroarch',
        '/home/web_user/retroarch/system', '/home/web_user/retroarch/userdata',
        '/home/web_user/retroarch/userdata/system', '/home/web_user/retroarch/userdata/saves',
        '/home/web_user/retroarch/userdata/states', '/home/web_user/retroarch/userdata/shaders',
        '/home/web_user/retroarch/userdata/config'
      ].forEach(safeMkdir);
    },
    onRuntimeInitialized() {
      coreReady = true;
      notify('ready');
    }
  };

  window.RS1WsrRuntime = {
    isReady: () => coreReady,
    play,
    pause,
    resume,
    stop,
    restart,
    getStats: () => ({ coreReady, coreStarted, emulationActive, paused, startStateReady, audioCallbackCount, audioFrameCount, mainLoopCount, lastError })
  };

  const coreScript = document.createElement('script');
  coreScript.src = CORE_JS;
  coreScript.onerror = () => fail(new Error('WSRコアのJavaScriptを読み込めません。'));
  document.head.append(coreScript);

  addEventListener('beforeunload', () => {
    emulationActive = false;
    clearInterval(loopTimer);
    loopTimer = 0;
    if (audioContext) audioContext.close().catch(() => {});
  });
})();
