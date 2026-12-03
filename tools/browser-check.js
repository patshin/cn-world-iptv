// Run in DevTools at the published site root. Inspect window.audit when audit.done is true.
(async () => {
  if (window.audit && !window.audit.done) throw new Error('A browser check is already running.');
  const script = document.createElement('script');
  script.src = 'vendor/hls-1.5.18.min.js';
  await new Promise((resolve, reject) => {
    script.onload = resolve;
    script.onerror = reject;
    document.head.append(script);
  });
  if (!Hls.isSupported()) throw new Error('Use a browser with Media Source Extensions.');
  const response = await fetch('verification.json');
  if (!response.ok) throw new Error('Could not load the verified feed list.');
  const { feeds } = await response.json();
  const audit = { origin: location.origin, checked_at: new Date().toISOString(), results: {} };
  window.audit = audit;
  const entries = Object.entries(feeds);
  async function check(url) {
    if (!url.startsWith('https://')) return { url, result: 'http' };
    const video = document.createElement('video');
    video.playsInline = true;
    video.muted = true;
    video.width = 180;
    document.body.prepend(video);
    const hls = new Hls({ capLevelToPlayerSize: true, maxBufferLength: 12 });
    let firstFrame, fatal, longest = 0, frames = 0, stalls = 0;
    const start = performance.now();
    video.onplaying = () => { firstFrame ??= performance.now(); };
    video.onwaiting = () => { if (firstFrame) stalls++; };
    hls.on(Hls.Events.ERROR, (_, error) => { if (error.fatal) fatal = error.details; });
    try {
      hls.loadSource(url);
      hls.attachMedia(video);
      video.play().catch(error => { fatal = error.name; });
      while (!fatal && performance.now() - start < 75000) {
        await new Promise(resolve => setTimeout(resolve, 500));
        const played = video.played;
        for (let i = 0; i < played.length; i++) {
          longest = Math.max(longest, played.end(i) - played.start(i));
        }
        frames = video.getVideoPlaybackQuality().totalVideoFrames;
        if (longest >= 45 && video.videoWidth > 0 && frames > 0) break;
        if (!firstFrame && performance.now() - start > 19000) break;
      }
      const passed = longest >= 45 && video.videoWidth > 0 && frames > 0;
      return {
        url, result: passed ? 'passed' : fatal || 'timeout',
        seconds: Number(longest.toFixed(2)), frames, stalls,
        width: video.videoWidth, height: video.videoHeight,
        startup: firstFrame ? Number(((firstFrame - start) / 1000).toFixed(2)) : null
      };
    } finally {
      hls.destroy();
      video.removeAttribute('src');
      video.load();
      video.remove();
    }
  }
  async function worker() {
    while (entries.length) {
      const [key, { url }] = entries.shift();
      audit.results[key] = await check(url);
    }
  }
  await Promise.all(Array.from({ length: 6 }, worker));
  audit.done = true;
  return audit;
})();
