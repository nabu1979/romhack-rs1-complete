(() => {
  'use strict';

  const WSR_FILE = 'assets/audio/wsr/SWJ-SQRC07.wsr';
  const DEFAULT_TRACK = 0x30;
  const RUNTIME_URL = 'assets/audio/wsr/wsr-runtime.html';
  const WSR_TRACKS = [
    { track: 0x22, title: 'Overture (part 1)', duration: '1:22' },
    { track: 0x18, title: 'Overture (part 2)', duration: '1:43' },
    { track: 0x1F, title: 'Theme of Albert', duration: '1:14' },
    { track: 0x14, title: 'Theme of Sif', duration: '1:32' },
    { track: 0x07, title: 'Theme of Claudia', duration: '1:27' },
    { track: 0x10, title: 'Theme of Gray', duration: '1:14' },
    { track: 0x17, title: 'Theme of Jamil', duration: '1:56' },
    { track: 0x01, title: 'Theme of Aisha', duration: '1:50' },
    { track: 0x0B, title: 'Theme of Barbara', duration: '1:05' },
    { track: 0x09, title: 'Theme of Captain Hawk', duration: '1:02' },
    { track: 0x0E, title: 'Step Into the Unknown', duration: '2:04' },
    { track: 0x02, title: 'The Conflict', duration: '1:37' },
    { track: 0x1D, title: 'Victory!', duration: '0:31' },
    { track: 0x03, title: 'Glory of the Knight', duration: '2:43' },
    { track: 0x19, title: 'The Salute', duration: '0:15' },
    { track: 0x1C, title: 'Sailing the Ocean', duration: '1:32' },
    { track: 0x0C, title: 'Palace of the Dream', duration: '1:43' },
    { track: 0x11, title: 'Crystal City', duration: '1:26' },
    { track: 0x06, title: 'Lost in the Forest', duration: '1:31' },
    { track: 0x0F, title: 'The Conspiracy', duration: '0:41' },
    { track: 0x13, title: 'Hurry Out!', duration: '0:39' },
    { track: 0x1A, title: 'Shop Around the Town!', duration: '1:07' },
    { track: 0x05, title: 'Horrible Shadow', duration: '1:25' },
    { track: 0x1B, title: 'Dim Gleam of Emerald', duration: '1:20' },
    { track: 0x16, title: 'The Four Wills', duration: '1:37' },
    { track: 0x15, title: 'Beat Them Up!', duration: '2:52' },
    { track: 0x12, title: 'A Requiem', duration: '1:04' },
    { track: 0x04, title: 'Deserted Village', duration: '2:14' },
    { track: 0x08, title: 'Theme of Solitude', duration: '1:52' },
    { track: 0x00, title: 'Destined Fate', duration: '2:43' },
    { track: 0x23, title: 'Heartful Tears', duration: '2:16' },
    { track: 0x1E, title: 'The Forbidden Realm', duration: '1:15' },
    { track: 0x29, title: 'Beat of the Evil', duration: '1:14' },
    { track: 0x25, title: 'Coup de Grace', duration: '2:24' },
    { track: 0x2A, title: 'Ending Theme (part 1)', duration: '4:16' },
    { track: 0x20, title: 'Ending Theme (part 2)', duration: '1:58' },
    { track: 0x21, title: 'Ending Theme (part 3)', duration: '3:36' },
    { track: 0x26, title: "Barbara's Tango", duration: '0:18' },
    { track: 0x0D, title: 'Good Night!', duration: '0:06' },
    { track: 0x30, title: 'Battle with Sherah', duration: '2:06' }
  ];
  const TRACK_BY_ID = new Map(WSR_TRACKS.map(item => [item.track, item]));
  const $ = id => document.getElementById(id);

  const trackSelect = $('wsrSelect');
  const prevButton = $('wsrPrev');
  const playButton = $('wsrPlay');
  const stopButton = $('wsrStop');
  const restartButton = $('wsrRestart');
  const nextButton = $('wsrNext');
  if (!trackSelect || !prevButton || !playButton || !stopButton || !restartButton || !nextButton) return;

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
    const item = TRACK_BY_ID.get(Number(track));
    return item ? hexTrack(track) + ' — ' + item.title : hexTrack(track);
  }

  function populateTracks() {
    const fragment = document.createDocumentFragment();
    for (const item of WSR_TRACKS) {
      const option = document.createElement('option');
      option.value = String(item.track);
      option.textContent = hexTrack(item.track) + ' — ' + item.title;
      option.dataset.duration = item.duration;
      fragment.append(option);
    }
    trackSelect.replaceChildren(fragment);
    trackSelect.value = String(DEFAULT_TRACK);
  }

  function selectedTrack() {
    return Number(trackSelect.value) & 0xff;
  }

  function message(text, isError = false) {
    if (isError && globalThis.console) globalThis.console.error(text);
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

  function onTrackSelectionChange() {
    const track = selectedTrack();
    if (loadedTrack !== null && loadedTrack !== track) destroyRuntime();
    if (!runtimeFrame && location.protocol !== 'file:') prepareRuntime();
  }

  function moveTrackSelection(delta) {
    const current = selectedTrack();
    const currentIndex = Math.max(0, WSR_TRACKS.findIndex(item => item.track === current));
    const nextIndex = (currentIndex + delta + WSR_TRACKS.length) % WSR_TRACKS.length;
    trackSelect.value = String(WSR_TRACKS[nextIndex].track);
    onTrackSelectionChange();
  }

  trackSelect.addEventListener('change', onTrackSelectionChange);
  prevButton.addEventListener('click', () => moveTrackSelection(-1));
  nextButton.addEventListener('click', () => moveTrackSelection(1));

  addEventListener('message', event => {
    if (!runtimeFrame || event.source !== runtimeFrame.contentWindow) return;
    const data = event.data;
    if (!data || data.source !== 'rs1-wsr-runtime') return;
    const track = loadedTrack === null ? selectedTrack() : loadedTrack;
    if (data.type === 'ready') {
      runtimeReady = true;
      playButton.disabled = false;
      restartButton.disabled = false;
      return;
    }
    if (data.type === 'started' || data.type === 'resumed') {
      playing = true; paused = false; stopped = false;
      syncPlayButton();
      return;
    }
    if (data.type === 'paused') {
      playing = true; paused = true; stopped = false;
      syncPlayButton();
      return;
    }
    if (data.type === 'stopped') {
      playing = false; paused = false; stopped = true;
      syncPlayButton();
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
  if (location.protocol !== 'file:') {
    prepareRuntime();
    prepareWsr().catch(error => message('WSR読込エラー: ' + error.message, true));
  }
})();
