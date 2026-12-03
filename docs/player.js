(() => {
  const buttons = document.querySelectorAll('button[data-player]');
  if (!buttons.length || typeof HTMLDialogElement === 'undefined') return;
  const en = document.documentElement.lang === 'en';
  const text = (zh, english) => en ? english : zh;
  const library = new URL('vendor/hls-1.5.18.min.js', document.currentScript.src);
  let loading;
  function loadHls() {
    if (!loading) loading = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = library;
      script.onload = resolve;
      script.onerror = () => { loading = null; script.remove(); reject(new Error('load')); };
      document.head.append(script);
    });
    return loading;
  }

  const dialog = document.createElement('dialog');
  dialog.className = 'live-dialog';
  dialog.setAttribute('aria-labelledby', 'live-title');
  dialog.innerHTML = '<header><h2 id="live-title"></h2><button type="button" autofocus></button></header><div class="live-screen"></div><p role="status"></p><footer><a class="official-link"></a></footer>';
  document.body.append(dialog);
  const close = dialog.querySelector('button');
  const screen = dialog.querySelector('.live-screen');
  const status = dialog.querySelector('[role="status"]');
  const source = dialog.querySelector('.official-link');
  close.textContent = text('关闭', 'Close');
  source.textContent = text('打开电视台或发行方页面 ↗', 'Open the publisher’s page ↗');
  source.target = '_blank';
  source.rel = 'noopener';
  let hls, timer, opener, generation = 0;
  function stop() {
    generation++;
    clearTimeout(timer);
    hls?.destroy();
    hls = null;
    const video = screen.querySelector('video');
    if (video) { video.pause(); video.removeAttribute('src'); video.load(); }
    screen.replaceChildren();
  }
  dialog.addEventListener('close', () => { stop(); opener?.focus(); });
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) {
    const r = dialog.getBoundingClientRect();
    if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
  }});

  async function openPlayer(button) {
    stop();
    const run = generation;
    opener = button;
    const row = button.closest('.channel');
    const name = row.querySelector('strong').textContent;
    dialog.querySelector('h2').textContent = name;
    source.href = row.querySelector('.channel-link').href;
    dialog.showModal();
    if (button.dataset.player === 'embed') {
      const frame = document.createElement('iframe');
      frame.title = name;
      frame.allow = 'autoplay; fullscreen; encrypted-media; picture-in-picture';
      frame.allowFullscreen = true;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.src = button.dataset.url;
      screen.append(frame);
      status.textContent = text('点官方播放器内的播放键。若提示地区限制或无法加载，可打开来源页。', 'Press play in the official player. If access is restricted or the player stays blank, open the publisher’s page.');
      return;
    }
    const video = document.createElement('video');
    video.controls = true;
    video.playsInline = true;
    screen.append(video);
    status.textContent = text('正在连接直播…', 'Connecting to the live feed…');
    const fail = () => {
      if (run !== generation) return;
      stop();
      status.textContent = text('当前网络未能播放此台。可打开来源页，或关闭后重试。', 'Playback failed on this connection. Open the publisher’s page, or close and retry.');
    };
    const waiting = () => {
      if (run !== generation) return;
      clearTimeout(timer);
      timer = setTimeout(() => {
        if (run === generation) status.textContent = text('正在等待直播数据。也可以打开来源页。', 'Waiting for video. You can also open the publisher’s page.');
      }, 9000);
    };
    video.addEventListener('waiting', waiting);
    video.addEventListener('playing', () => { if (run === generation) { clearTimeout(timer); status.textContent = ''; } });
    video.addEventListener('error', fail);
    waiting();
    try {
      if (video.canPlayType('application/vnd.apple.mpegurl') && !window.chrome) {
        video.src = button.dataset.url;
      } else {
        await loadHls();
        if (run !== generation) return;
        if (window.Hls.isSupported()) {
          hls = new Hls({ capLevelToPlayerSize: true });
          hls.on(Hls.Events.ERROR, (_, error) => { if (error.fatal) fail(); });
          hls.loadSource(button.dataset.url);
          hls.attachMedia(video);
        } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
          video.src = button.dataset.url;
        } else { fail(); return; }
      }
      await video.play();
    } catch (e) {
      if (run !== generation) return;
      if (e.name === 'NotAllowedError') { clearTimeout(timer); status.textContent = text('点击视频中的播放键。', 'Press play in the video.'); }
      else fail();
    }
  }

  for (const button of buttons) {
    button.hidden = false;
    button.addEventListener('click', () => openPlayer(button));
  }
  const filter = document.querySelector('#onsite-only');
  if (filter) filter.closest('label').hidden = false;
})();
