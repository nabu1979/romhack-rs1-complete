(() => {
  'use strict';

  const CORE_JS = '../../../vendor/wsr/mednafen.js';
  const CORE_WASM = '../../../vendor/wsr/mednafen.wasm';
  const GAME_PATH = '/game.wsr';
  const STATE_PATH = '/state';
  const TARGET_RATE = 48000;
  const DEFAULT_REFRESH_RATE = 75.5;
  const canvas = document.getElementById('canvas');
  const CI_PCM_TEST = new URLSearchParams(location.search).has('ci-pcm');

  let module = null;
  let coreReady = false;
  let coreStarted = false;
  let currentTrack = null;
  let emulationActive = false;
  let paused = false;
  let startStateReady = false;
  let loopTimer = 0;
  let refreshRate = DEFAULT_REFRESH_RATE;
  let lastError = null;

  let audioContext = null;
  let audioNode = null;
  const audioQueue = [];
  let currentBlock = null;
  let currentIndex = 0;
  let audioCallbackCount = 0;
  let audioSampleCount = 0;
  let nonZeroSampleCount = 0;
  let maxAbsSample = 0;

  function notify(type, extra = {}) {
    parent.postMessage({ source: 'rs1-wsr-runtime', type, ...extra }, '*');
  }

  function fail(error) {
    const text = error && error.message ? error.message : String(error);
    lastError = text;
    console.error('[WSR runtime]', error);
    notify('error', { message: text });
  }

  function clearAudio() {
    audioQueue.length = 0;
    currentBlock = null;
    currentIndex = 0;
  }

  function enqueueAudio(offset, length) {
    if (!module || !module.HEAP16 || length <= 0) return;
    audioCallbackCount++;
    audioSampleCount += length;

    const source = new Int16Array(module.HEAP16.buffer, offset, length);
    const copy = new Int16Array(length);
    copy.set(source);

    for (let i = 0; i < copy.length; i++) {
      const a = Math.abs(copy[i]);
      if (a !== 0) nonZeroSampleCount++;
      if (a > maxAbsSample) maxAbsSample = a;
    }

    audioQueue.push(copy);
    // About 0.7s of stereo 48kHz PCM is ample for this simple player.
    while (audioQueue.length > 80) audioQueue.shift();
  }

  function consumeAudio(event) {
    const left = event.outputBuffer.getChannelData(0);
    const right = event.outputBuffer.getChannelData(1);
    left.fill(0);
    right.fill(0);

    for (let frame = 0; frame < left.length; frame++) {
      while (!currentBlock || currentIndex + 1 >= currentBlock.length) {
        currentBlock = audioQueue.shift() || null;
        currentIndex = 0;
        if (!currentBlock) break;
      }
      if (!currentBlock) break;

      left[frame] = currentBlock[currentIndex++] / 32768;
      right[frame] = currentBlock[currentIndex++] / 32768;
    }
  }

  function ensureAudio() {
    if (!audioContext) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) throw new Error('Web Audio APIに対応していません。');
      audioContext = new AudioCtx({ sampleRate: TARGET_RATE });
      audioNode = audioContext.createScriptProcessor(2048, 0, 2);
      audioNode.onaudioprocess = consumeAudio;
      audioNode.connect(audioContext.destination);
    }
    return audioContext;
  }

  function unlockAudio() {
    const context = ensureAudio();
    const promise = context.resume();
    if (promise && typeof promise.catch === 'function') {
      promise.catch(error => fail(new Error('音声再生を開始できません: ' + (error && error.message ? error.message : error))));
    }
    return context.state;
  }

  async function requireRunningAudio() {
    const context = ensureAudio();
    // Headless CI validates generated PCM independently of browser autoplay policy.
    if (CI_PCM_TEST) return context;
    if (context.state !== 'running') {
      const timeout = new Promise((_, reject) =>
        setTimeout(() => reject(new Error('ブラウザが音声再生を許可していません。もう一度▶を押してください。')), 1500)
      );
      await Promise.race([context.resume(), timeout]);
    }
    if (context.state !== 'running') {
      throw new Error('ブラウザが音声再生を許可していません。もう一度▶を押してください。');
    }
    return context;
  }

  function patchTrack(buffer, track) {
    const bytes = new Uint8Array(buffer);
    if (bytes.length <= 0x20) throw new Error('WSRファイルが短すぎます。');
    const footer = bytes.length - 0x20;
    if (bytes[footer] !== 0x57 || bytes[footer + 1] !== 0x53 || bytes[footer + 2] !== 0x52 || bytes[footer + 3] !== 0x46) {
      throw new Error('WSRヘッダー（WSRF）を確認できません。');
    }
    const patched = new Uint8Array(bytes);
    patched[footer + 5] = track & 0xff;
    return patched;
  }

  function emulationStep() {
    if (!emulationActive || paused || !module) return;
    try {
      module._emStep();
    } catch (error) {
      fail(error);
      emulationActive = false;
      clearInterval(loopTimer);
      loopTimer = 0;
    }
  }

  function ensureLoop() {
    if (loopTimer) return;
    loopTimer = setInterval(emulationStep, 1000 / refreshRate);
  }

  function loadTrack(buffer, track) {
    const bytes = patchTrack(buffer, track);
    module.FS.writeFile(GAME_PATH, bytes);

    // Mednafen's LoadGame() closes the currently loaded game before opening
    // the new WSR. Reusing this Emscripten instance keeps the already-unlocked
    // AudioContext alive while changing selectors.
    const load = module.cwrap('LoadGame', 'number', ['string', 'string']);
    const rc = load(null, GAME_PATH);
    if (!rc) throw new Error('MednafenがWSRを読み込めませんでした。');

    coreStarted = true;
    currentTrack = track & 0xff;
    emulationActive = true;
    paused = false;
    startStateReady = false;

    try {
      module._emSaveState();
      startStateReady = module.FS.analyzePath(STATE_PATH).exists;
    } catch (_) {
      startStateReady = false;
    }
  }

  async function play(buffer, track) {
    if (!coreReady || !module) throw new Error('WSR再生エンジンはまだ準備中です。');
    await requireRunningAudio();
    clearAudio();

    if (!coreStarted || currentTrack !== (track & 0xff)) {
      loadTrack(buffer, track);
    } else if (startStateReady) {
      try { module._emLoadState(); } catch (_) {}
      emulationActive = true;
      paused = false;
    }

    ensureLoop();
    notify('started');
  }

  function pause() {
    if (!coreStarted || paused) return;
    paused = true;
    clearAudio();
    if (audioContext) audioContext.suspend().catch(() => {});
    notify('paused');
  }

  async function resume() {
    if (!coreStarted) throw new Error('まだWSRを読み込んでいません。');
    await requireRunningAudio();
    paused = false;
    emulationActive = true;
    ensureLoop();
    notify('resumed');
  }

  async function stop() {
    if (!coreStarted) {
      notify('stopped');
      return;
    }
    paused = true;
    clearAudio();
    if (startStateReady) {
      try { module._emLoadState(); } catch (_) {}
    }
    if (audioContext) await audioContext.suspend().catch(() => {});
    notify('stopped');
  }

  async function restart() {
    if (!coreStarted) throw new Error('まだWSRを読み込んでいません。');
    await requireRunningAudio();
    if (startStateReady) {
      try { module._emLoadState(); } catch (_) {}
    }
    clearAudio();
    paused = false;
    emulationActive = true;
    ensureLoop();
    notify('resumed');
  }

  window.system = {
    updateInputDeviceData() { return 0; },
    setRefreshRate(value) {
      if (Number.isFinite(value) && value > 1 && value < 1000) {
        refreshRate = value;
        if (loopTimer) {
          clearInterval(loopTimer);
          loopTimer = 0;
          ensureLoop();
        }
      }
    }
  };

  window.audioCallback = enqueueAudio;

  window.RS1WsrRuntime = {
    isReady: () => coreReady,
    play,
    pause,
    resume,
    stop,
    restart,
    unlockAudio,
    getStats: () => ({
      coreReady,
      coreStarted,
      currentTrack,
      emulationActive,
      paused,
      startStateReady,
      audioCallbackCount,
      audioSampleCount,
      nonZeroSampleCount,
      maxAbsSample,
      refreshRate,
      audioContextState: audioContext ? audioContext.state : 'none',
      lastError
    })
  };

  async function initCore() {
    if (typeof window.mednafen !== 'function') throw new Error('Mednafenの初期化関数を確認できません。');
    module = await window.mednafen({
      locateFile(path) {
        return path.endsWith('.wasm') ? new URL(CORE_WASM, location.href).href : path;
      }
    });
    module.canvas = canvas;
    module._emInit();
    if (typeof module._Wswan_SetLanguage === 'function') module._Wswan_SetLanguage(1);
    coreReady = true;
    notify('ready');
  }

  const coreScript = document.createElement('script');
  coreScript.src = CORE_JS;
  coreScript.onload = () => initCore().catch(fail);
  coreScript.onerror = () => fail(new Error('MednafenのJavaScriptを読み込めません。'));
  document.head.append(coreScript);

  addEventListener('beforeunload', () => {
    emulationActive = false;
    clearInterval(loopTimer);
    loopTimer = 0;
    if (audioNode) {
      try { audioNode.disconnect(); } catch (_) {}
    }
    if (audioContext) audioContext.close().catch(() => {});
  });
})();
