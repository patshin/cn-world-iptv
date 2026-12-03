# CN World IPTV

Which TV channels can you add to a player today, and which ones have a broadcaster viewing page? Browse Chinese and international television with dated audio and video measurements for every feed in the public M3U.

Select a channel name to watch. **Play** and **Official player** open a player in the directory. **Official site** opens the broadcaster’s website. [Browser playback checks](docs/browser-check.json)

```text
https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/live.m3u
```

[Browse all channels](https://patshin.github.io/cn-world-iptv/en/) · [US news in English](https://patshin.github.io/cn-world-iptv/en/guides/us-news/) · [Chinese satellite TV](https://patshin.github.io/cn-world-iptv/en/channels/provincial/) · [CCTV and CGTN](https://patshin.github.io/cn-world-iptv/en/channels/cctv/) · [简体中文](README.md)

**Playback check · 2026-12-03** — 212 channels indexed, 84 in the public playlist, 128 outside the M3U with publisher links. FFmpeg checked 96 candidate feeds against a 45-second audio and video threshold. The [report](docs/verification.json) records the network mode, startup time and decoded media for each selected feed.

[Import in VLC, Kodi or an IPTV app](https://patshin.github.io/cn-world-iptv/en/guides/import-m3u/) · [Playlist by genre](https://patshin.github.io/cn-world-iptv/by-genre.m3u) · [Pages playlist mirror](https://patshin.github.io/cn-world-iptv/live.m3u) · [How verification works](https://patshin.github.io/cn-world-iptv/en/guides/verification/) · [Deploy your copy](#deploy)

[![CN World IPTV channel directory](assets/cover.png)](https://patshin.github.io/cn-world-iptv/en/)

## Deploy

Fork the repository and publish `main:/docs` using GitHub Pages. Any static host can serve the same directory. Python 3.10+ builds the site. Install FFmpeg to recheck feeds.

```bash
python3 tools/atlas.py check
python3 tools/atlas.py build --output docs \
  --base-url https://YOUR-ACCOUNT.github.io/YOUR-REPO/ \
  --repository-url https://github.com/YOUR-ACCOUNT/YOUR-REPO \
  --subscription-url https://raw.githubusercontent.com/YOUR-ACCOUNT/YOUR-REPO/main/docs/live.m3u
```

Run `python3 tools/atlas.py refresh` on the network you want to measure, then rebuild. The tool retains the previous report if all candidates fail. The project publishes link data and tools. Broadcasters handle playback.

To recheck web playback, run the [browser test](tools/browser-check.js) in Chrome DevTools on the deployed home page. Update `origin`, `checked_at` and `results` in `data/browser-check.json` with the new measurements. Test publisher embeds separately and record them under `embeds`. A changed feed URL needs a new browser check before its watch button appears.
