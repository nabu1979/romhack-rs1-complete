(() => {
  'use strict';

  const WSR_FILE = 'assets/audio/wsr/SWJ-SQRC07.wsr';
  const DEFAULT_TRACK = 0x30;
  const RUNTIME_URL = 'assets/audio/wsr/wsr-runtime.html';
  const KNOWN_TITLES = new Map([
    [0x30, 'Battle with Sherah']
  ]);
  const $ = id => document.getElementById(id);

  const trackSelect = $('wsrSelect');
  const playButton = $('wsrPlay');
  const stopButton = $('wsrStop');
  const restartButton = $('wsrRestart');
  const status = $('wsrStatus');
  if (!trackSelect || !playButton || !stopButton || !restartButton || !status) return;

  let runtimeFrame = null;
  let runtimeReady = false;
  let wsrBuffer = null;
  let loadedTrack = null;
  let playing = false;
  let paused = false;
  let stopped = true;

  playButton.disabled = true;
  restartButton.disabled = true;

  function hexTrack(track) {
    return '$' + Number(track).toString(16).toUpperCase().padStart(2, '0');
  }

  function trackLabel(track) {
    const known = KNOWN_TITLES.get(Number(track));
    return known ? hexTrack(track) + ' — ' + known : hexTrack(track);
  }

  function populateTracks() {
    const fragment = document.createDocumentFragment();
    for (let track = 0; track <= 0xff; track++) {
      const option = document.createElement('option');
      option.value = String(track);
      option.textContent = trackLabel(track);
      fragment.append(option);
    }
    trackSelect.replaceChildren(fragment);
    trackSelect.value = String(DEFAULT_TRACK);
  }

  function selectedTrack() {
    return Number(trackSelect.value) & 0xff;
  }

  function message(text, isError = false) {
    status.textContent = text;
    status.classList.toggle('error', isError);
  }

  function syncPlayButton() {
    const showPlay = !playing || paused || stopped;
    playButton.textContent = showPlay ? '▶' : 'Ⅱ';
    playButton.title = showPlay ? '再生' : '一時停止';
    playButton.setAttribute('aria-label', showPlay ? '再生' : '一時停止');
  }

  function runtime() {
    try {
      return runtimeFrame && runtimeFrame.contentWindow && runtimeFrame.contentWindow.RS1WsrRuntime;
    } catch (_) {
      return null;
    }
  }

  function prepareRuntime() {
    if (runtimeFrame) return;
    runtimeFrame = document.createElement('iframe');
    runtimeFrame.className = 'wsr-runtime-frame';
    runtimeFrame.src = RUNTIME_URL;
    runtimeFrame.title = 'WSR playback runtime';
    runtimeFrame.setAttribute('aria-hidden', 'true');
    runtimeFrame.setAttribute('allow', 'autoplay');
    runtimeFrame.tabIndex = -1;
    document.body.append(runtimeFrame);
  }

  function destroyRuntime() {
    runtimeReady = false;
    playButton.disabled = true;
    restartButton.disabled = true;
    loadedTrack = null;
    playing = false;
    paused = false;
    stopped = true;
    syncPlayButton();
    if (!runtimeFrame) return;
    try {
      const api = runtime();
      if (api) api.stop();
    } catch (_) {}
    runtimeFrame.remove();
    runtimeFrame = null;
  }

  async function prepareWsr() {
    if (wsrBuffer) return wsrBuffer;
    const response = await fetch(WSR_FILE, { cache: 'force-cache' });
    if (!response.ok) throw new Error('WSRファイルを読み込めません（HTTP ' + response.status + '）。');
    wsrBuffer = await response.arrayBuffer();
    return wsrBuffer;
  }

  async function waitForReady(timeoutMs = 15000) {
    const started = performance.now();
    while (performance.now() - started < timeoutMs) {
      const api = runtime();
      if (runtimeReady && api && api.isReady()) return api;
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    throw new Error('WSR再生エンジンの初期化が完了しませんでした。');
  }

  async function ensureTrackRuntime(track) {
    if (loadedTrack !== null && loadedTrack !== track) {
      destroyRuntime();
    }
    prepareRuntime();
    return waitForReady();
  }

  async function startFromBeginning(track = selectedTrack()) {
    const apiPromise = ensureTrackRuntime(track);
    const [buffer, api] = await Promise.all([prepareWsr(), apiPromise]);
    message(trackLabel(track) + ' — 初期化中');
    await api.play(buffer.slice(0), track);
    loadedTrack = track;
  }

  playButton.addEventListener('click', async () => {
    try {
      // Browser audio permission is transient. Unlock it synchronously inside the
      // actual user click, before any await/fetch/promise boundary.
      const immediateApi = runtime();
      if (immediateApi && typeof immediateApi.unlockAudio === 'function') {
        immediateApi.unlockAudio();
      }
      const track = selectedTrack();
      if (loadedTrack === track) {
        const api = await waitForReady();
        if (playing && !paused && !stopped) {
          api.pause();
          return;
        }
        if (playing && paused && !stopped) {
          await api.resume();
          return;
        }
      }
      await startFromBeginning(track);
    } catch (error) {
      message('WSR再生エラー: ' + (error && error.message ? error.message : error), true);
    }
  });

  stopButton.addEventListener('click', async () => {
    try {
      if (!runtimeFrame || !runtimeReady) {
        message(trackLabel(selectedTrack()) + ' — 停止');
        return;
      }
      const api = await waitForReady();
      await api.stop();
    } catch (error) {
      message('WSR停止エラー: ' + (error && error.message ? error.message : error), true);
    }
  });

  restartButton.addEventListener('click', async () => {
    try {
      const immediateApi = runtime();
      if (immediateApi && typeof immediateApi.unlockAudio === 'function') {
        immediateApi.unlockAudio();
      }
      const track = selectedTrack();
      if (loadedTrack !== track || !playing) {
        await startFromBeginning(track);
      } else {
        const api = await waitForReady();
        await api.restart();
      }
    } catch (error) {
      message('WSR再生エラー: ' + (error && error.message ? error.message : error), true);
    }
  });

  trackSelect.addEventListener('change', () => {
    const track = selectedTrack();
    if (loadedTrack !== null && loadedTrack !== track) destroyRuntime();
    message(trackLabel(track) + ' — 停止中');
    if (!runtimeFrame && location.protocol !== 'file:') prepareRuntime();
  });

  addEventListener('message', event => {
    if (!runtimeFrame || event.source !== runtimeFrame.contentWindow) return;
    const data = event.data;
    if (!data || data.source !== 'rs1-wsr-runtime') return;
    const track = loadedTrack === null ? selectedTrack() : loadedTrack;
    if (data.type === 'ready') {
      runtimeReady = true;
      playButton.disabled = false;
      restartButton.disabled = false;
      message(trackLabel(selectedTrack()) + ' — 停止中');
      return;
    }
    if (data.type === 'started' || data.type === 'resumed') {
      playing = true; paused = false; stopped = false;
      syncPlayButton();
      message(trackLabel(track) + ' — 再生中');
      return;
    }
    if (data.type === 'paused') {
      playing = true; paused = true; stopped = false;
      syncPlayButton();
      message(trackLabel(track) + ' — 一時停止');
      return;
    }
    if (data.type === 'stopped') {
      playing = false; paused = false; stopped = true;
      syncPlayButton();
      message(trackLabel(track) + ' — 停止');
      return;
    }
    if (data.type === 'error') {
      playing = false; paused = false; stopped = true;
      syncPlayButton();
      message('WSR再生エラー: ' + data.message, true);
    }
  });

  populateTracks();
  syncPlayButton();
  if (location.protocol === 'file:') {
    message('WSR再生はWASMを使用するため、HTTP(S)で公開したページから利用してください。');
  } else {
    message(trackLabel(DEFAULT_TRACK) + ' — 停止中');
    prepareRuntime();
    prepareWsr().catch(error => message('WSR読込エラー: ' + error.message, true));
  }
})();
