(() => {
  const links = document.querySelectorAll('a[data-player]');
  if (!links.length || typeof HTMLDialogElement === 'undefined') return;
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
  source.textContent = text('去官网 ↗', 'Official site ↗');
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
    source.href = button.dataset.source;
    dialog.showModal();
    if (button.dataset.player === 'embed') {
      const frame = document.createElement('iframe');
      frame.title = name;
      frame.allow = 'autoplay; fullscreen; encrypted-media; picture-in-picture';
      frame.allowFullscreen = true;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.src = button.dataset.url;
      screen.append(frame);
      status.textContent = text('点击播放器开始观看。', 'Press play to watch.');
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

  for (const link of links) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'channel-link watch-button';
    Object.assign(button.dataset, link.dataset, { source: link.href });
    button.setAttribute('aria-haspopup', 'dialog');
    button.setAttribute('aria-label', link.dataset.label + ' · ' + link.querySelector('strong').textContent);
    button.append(...link.childNodes);
    button.querySelector('.row-action i').textContent = '▶';
    button.querySelector('.row-action span').textContent = link.dataset.label;
    button.addEventListener('click', () => openPlayer(button));
    link.replaceWith(button);
  }
  const filter = document.querySelector('#onsite-only');
  if (filter) filter.closest('label').hidden = false;
})();
