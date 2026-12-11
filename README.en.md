# CN World IPTV · Playback-tested M3U playlists

Find a feed that actually played. Compare time to first decoded frames, seconds of audio and video, and the longest pause in decoder progress for each channel.

**2026-12-11** · 80 channels in the M3U · 3.88 s median startup · 45 s minimum audio and video test. [Playback measurements](https://patshin.github.io/cn-world-iptv/en/guides/verification/)

```text
https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/live.m3u
```

[Channels that passed both tests](https://patshin.github.io/cn-world-iptv/en/guides/repeat-tested/) · [Browse all channels](https://patshin.github.io/cn-world-iptv/en/) · [US news in English](https://patshin.github.io/cn-world-iptv/en/guides/us-news/) · [Chinese satellite TV](https://patshin.github.io/cn-world-iptv/en/channels/provincial/) · [CCTV and CGTN](https://patshin.github.io/cn-world-iptv/en/channels/cctv/) · [简体中文](README.md)

The directory covers 212 channels. 132 have publisher links outside the playlist. Compare [decoder measurements](docs/verification.json) with the separate [browser tests](docs/browser-check.json). [Get the channel lookup skill](skills/cn-world-iptv/SKILL.md).

[Import in VLC, Kodi or an IPTV app](https://patshin.github.io/cn-world-iptv/en/guides/import-m3u/) · [Playlist by genre](https://patshin.github.io/cn-world-iptv/by-genre.m3u) · [Pages playlist mirror](https://patshin.github.io/cn-world-iptv/live.m3u) · [How verification works](https://patshin.github.io/cn-world-iptv/en/guides/verification/) · [Deploy your copy](#deploy)

[![CN World IPTV channel directory](assets/cover.png)](https://patshin.github.io/cn-world-iptv/en/)

The repeat-tested list compares the same feed URL in the same network mode on two dates. Your ISP, viewing time and player can affect playback.

If these measurements helped you find a working feed, you can star the project on GitHub.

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
