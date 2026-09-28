(() => {
  'use strict';

  const WSR_FILE = 'assets/audio/wsr/SWJ-SQRC07.wsr';
  const WSR_TRACK = 0x30;
  const RUNTIME_URL = 'assets/audio/wsr/wsr-runtime.html';
  const $ = id => document.getElementById(id);

  const playButton = $('wsrPlay');
  const stopButton = $('wsrStop');
  const restartButton = $('wsrRestart');
  const status = $('wsrStatus');
  if (!playButton || !stopButton || !restartButton || !status) return;

  let runtimeFrame = null;
  let runtimeReady = false;
  let wsrBuffer = null;
  let playing = false;
  let paused = false;
  let stopped = true;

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
    runtimeFrame.tabIndex = -1;
    document.body.append(runtimeFrame);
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

  async function startFromBeginning() {
    const [buffer, api] = await Promise.all([prepareWsr(), waitForReady()]);
    message('Battle with Sherah — 初期化中');
    await api.play(buffer.slice(0), WSR_TRACK);
  }

  playButton.addEventListener('click', async () => {
    try {
      const api = await waitForReady();
      if (playing && !paused && !stopped) {
        api.pause();
        return;
      }
      if (playing && paused && !stopped) {
        await api.resume();
        return;
      }
      await startFromBeginning();
    } catch (error) {
      message('WSR再生エラー: ' + (error && error.message ? error.message : error), true);
    }
  });

  stopButton.addEventListener('click', async () => {
    try {
      const api = await waitForReady();
      await api.stop();
    } catch (error) {
      message('WSR停止エラー: ' + (error && error.message ? error.message : error), true);
    }
  });

  restartButton.addEventListener('click', async () => {
    try {
      const api = await waitForReady();
      if (!playing) {
        await startFromBeginning();
      } else {
        await api.restart();
      }
    } catch (error) {
      message('WSR再生エラー: ' + (error && error.message ? error.message : error), true);
    }
  });

  addEventListener('message', event => {
    if (!runtimeFrame || event.source !== runtimeFrame.contentWindow) return;
    const data = event.data;
    if (!data || data.source !== 'rs1-wsr-runtime') return;
    if (data.type === 'ready') {
      runtimeReady = true;
      message('Battle with Sherah — 停止中');
      return;
    }
    if (data.type === 'started' || data.type === 'resumed') {
      playing = true; paused = false; stopped = false;
      syncPlayButton();
      message('Battle with Sherah — 再生中');
      return;
    }
    if (data.type === 'paused') {
      playing = true; paused = true; stopped = false;
      syncPlayButton();
      message('Battle with Sherah — 一時停止');
      return;
    }
    if (data.type === 'stopped') {
      playing = false; paused = false; stopped = true;
      syncPlayButton();
      message('Battle with Sherah — 停止');
      return;
    }
    if (data.type === 'error') {
      playing = false; paused = false; stopped = true;
      syncPlayButton();
      message('WSR再生エラー: ' + data.message, true);
    }
  });

  syncPlayButton();
  if (location.protocol === 'file:') {
    message('WSR再生はWASMを使用するため、HTTP(S)で公開したページから利用してください。');
  } else {
    message('WSR再生エンジンを準備しています…');
    prepareRuntime();
    prepareWsr().catch(error => message('WSR読込エラー: ' + error.message, true));
  }
})();
