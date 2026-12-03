# CN World IPTV

Browse live TV channels from Mainland China, Hong Kong, Macao, Taiwan, the United States and elsewhere. Use this public URL in an app that supports remote M3U playlists and HLS, including IPTV apps on TVs, media boxes, phones and desktop computers.

```text
https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/live.m3u
```

[Channel directory](https://patshin.github.io/cn-world-iptv/#catalog) · [Playlist by genre](https://raw.githubusercontent.com/patshin/cn-world-iptv/main/docs/by-genre.m3u) · [Pages mirror](https://patshin.github.io/cn-world-iptv/live.m3u) · [简体中文](README.md)

[![CN World IPTV · verified M3U and broadcaster directory](assets/cover.png)](https://patshin.github.io/cn-world-iptv/)

## Subscribe

In an IPTV app, add the public URL as a remote M3U playlist. In VLC, open it as a network stream or download the M3U and open the file. Kodi users can add it via [IPTV Simple Client](https://kodi.wiki/view/Add-on%3APVR_IPTV_Simple_Client).

The directory includes CCTV, provincial and local TV in China, Hong Kong, Macao and Taiwan entries, plus American and international channels. Filter by region, lineup, genre or M3U availability. Web listings can lead to live players, schedules or distributor guides. Broadcasters set any location or account requirements.

The December 3, 2026 launch indexes 212 channels. The public M3U includes 84 channels, with source pages available for the other 128.

Every feed in the playlist passed at least 45 seconds of audio and video decoding, at playback speed, from the publishing network. See the [full verification report](docs/verification.json) and the [machine-readable channel index](docs/catalog.json). The genre and standard playlists contain the same channels.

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
