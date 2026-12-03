# CN World IPTV

Which TV channels can you add to a player today, and which ones have a broadcaster viewing page? Browse Chinese and international television with dated audio and video measurements for every feed in the public M3U.

```text
{{subscription}}
```

[Browse all channels]({{home}}en/) · [US news in English]({{home}}en/guides/us-news/) · [Chinese satellite TV]({{home}}en/channels/provincial/) · [CCTV and CGTN]({{home}}en/channels/cctv/) · [简体中文](README.md)

**Playback check · {{date}}** — {{count}} channels indexed, {{passed}} in the public playlist, {{web}} listed with a publisher page only. FFmpeg checked {{tested}} candidate feeds against a {{seconds}}-second audio and video threshold. The [report](docs/verification.json) records the network mode, startup time and decoded media for each selected feed.

[Import in VLC, Kodi or an IPTV app]({{home}}en/guides/import-m3u/) · [Playlist by genre]({{home}}by-genre.m3u) · [Pages playlist mirror]({{home}}live.m3u) · [How verification works]({{home}}en/guides/verification/) · [Deploy your copy](#deploy)

[![CN World IPTV channel directory](assets/cover.png)]({{home}}en/)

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
